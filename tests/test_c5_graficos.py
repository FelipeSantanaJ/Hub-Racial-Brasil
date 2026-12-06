"""C5 nos gráficos (Fase 8, 8.2 ii): testes C5-T1 e C5-T2 de docs/auditoria/r8_f8_c5_graficos_desenho.md."""
import re
from pathlib import Path

import pandas as pd
import pytest

from src.processing import c5_graficos as c5

REPO = Path(__file__).resolve().parents[1]
PROC = REPO / "data" / "processed"
SCRIPTS = sorted((REPO / "src" / "processing").glob("graficos_*.py")) + sorted(
    (REPO / "src" / "processing").glob("apresentacao_*.py"))
TABELAS = sorted(set(c5.TABELAS) | {c5.I1})


# ---------------------------------------------------------------- C5-T1 (unitário, sintético)
def test_linhas_indigenas_saem_e_as_outras_ficam_iguais():
    df = pd.DataFrame({"raca_cor": ["Branca", "Indígena", "Negra"], "renda_habitual_real_media": [3.0, 1.0, 2.0]})
    out = c5.sem_indigena(df, "renda")
    assert out["raca_cor"].tolist() == ["Branca", "Negra"]
    pd.testing.assert_frame_equal(out.reset_index(drop=True), df.iloc[[0, 2]].reset_index(drop=True))


def test_comparacao_branca_x_indigena_sai():
    df = pd.DataFrame({"comparacao": ["Branca × Negra", "Branca × Indígena"], "hiato_percentual": [70.0, 40.0]})
    assert c5.sem_indigena(df, "sensibilidade_hiato_populacao")["comparacao"].tolist() == ["Branca × Negra"]


def test_horas_ficam_e_renda_por_hora_indigena_vira_nula():
    df = pd.DataFrame({"raca_cor": ["Indígena", "Branca"], "horas_semanais_media": [40.0, 41.0],
                       "renda_por_hora_real_media": [10.0, 20.0], "publicavel_renda_hora": [True, True]})
    out = c5.sem_indigena(df, "horas_trabalhadas")
    assert out["horas_semanais_media"].tolist() == [40.0, 41.0]
    assert pd.isna(out.loc[0, "renda_por_hora_real_media"]) and out.loc[1, "renda_por_hora_real_media"] == 20.0
    assert out.loc[0, "publicavel_renda_hora"] is None and out.loc[1, "publicavel_renda_hora"] is True


def test_i1_tira_so_a_pnadc_indigena_de_renda():
    df = pd.DataFrame({"fonte": ["Censo 2022", "PNADC 2022T3", "PNADC 2022T3", "PNADC 2022T3"],
                       "medida": ["Branca × Indígena: razão das médias − 1 (%)"] * 2 + ["% Indígena",
                                                                                         "Branca × Negra: razão das médias − 1 (%)"]})
    out = c5.sem_indigena(df, c5.I1)
    assert out.index.tolist() == [0, 2, 3]


def test_tabela_fora_do_registro_passa_igual():
    df = pd.DataFrame({"raca_cor": ["Indígena"], "pct_com_carteira": [30.0]})
    assert c5.sem_indigena(df, "informalidade") is df


# ---------------------------------------------------------------- C5-T1 (tabelas reais)
@pytest.mark.parametrize("tabela", TABELAS)
def test_tabela_real_sem_renda_indigena_e_resto_identico(tabela):
    arq = PROC / f"{tabela}.parquet"
    assert arq.exists(), "parquet versionado ausente (data/processed é versionado; Desvio 84): " + arq.name
    orig = pd.read_parquet(arq)
    out = c5.ler(tabela)
    if tabela == c5.I1:
        ind = out["fonte"].str.contains("PNAD") & out["medida"].str.contains("Indígena") & ~out["medida"].str.startswith("%")
        assert not ind.any()
        return
    regra = c5.TABELAS[tabela]
    ind_out = out[regra.coluna_grupo].astype("string").str.contains("Indígena").fillna(False).astype(bool)
    ind_orig = orig[regra.coluna_grupo].astype("string").str.contains("Indígena").fillna(False).astype(bool)
    if regra.colunas_renda is None:
        assert not ind_out.any()
    else:
        cols = [c for c in regra.colunas_renda if c in out.columns]
        assert out.loc[ind_out, cols].isna().all().all()
    # linhas não indígenas: idênticas ao parquet
    pd.testing.assert_frame_equal(out[~ind_out].reset_index(drop=True), orig[~ind_orig].reset_index(drop=True),
                                  check_dtype=False)


# ---------------------------------------------------------------- C5-T2 (estático)
def test_scripts_de_grafico_nao_leem_tabela_de_renda_sem_o_c5():
    falhas = []
    for s in SCRIPTS:
        texto = s.read_text(encoding="utf-8")
        for i, linha in enumerate(texto.splitlines(), 1):
            if "read_parquet" in linha and any(re.search(rf"\b{t}\b", linha) for t in TABELAS):
                falhas.append(f"{s.name}:{i}")
        # leitura dinâmica (nome em variável) num script que cita tabela do registro
        if re.search(r'read_parquet\([^)]*f"\{', texto) and any(f'"{t}"' in texto for t in TABELAS):
            for i, linha in enumerate(texto.splitlines(), 1):
                if re.search(r'read_parquet\([^)]*f"\{', linha):
                    falhas.append(f"{s.name}:{i} (leitura dinâmica)")
    assert not falhas, falhas
