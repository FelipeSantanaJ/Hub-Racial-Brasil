"""C5 nos gráficos (Fase 8, 8.2 ii; Desvio 72 a): a PNADC não é usada para renda indígena em nenhuma peça.

Regra e tabelas fixadas antes do código em `docs/auditoria/r8_f8_c5_graficos_desenho.md`. Os scripts de
gráfico leem as tabelas de renda da PNADC só por `ler()`/`sem_indigena()`; nenhum parquet muda.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = REPO_ROOT / "data" / "processed"
ROTULO = "Indígena"


@dataclass(frozen=True)
class Regra:
    coluna_grupo: str
    colunas_renda: tuple[str, ...] | None = None  # None = remove a linha; tupla = só essas colunas viram NaN


_RENDA_HORA = ("renda_por_hora_real_media", "renda_por_hora_nominal_media", "n_renda_hora", "n_kish_renda_hora",
               "cv_renda_hora", "peso_renda_hora", "publicavel_renda_hora")

TABELAS: dict[str, Regra] = {
    **{n: Regra("raca_cor") for n in (
        "renda", "renda_completa", "renda_completa_geracao", "renda_por_escolaridade", "renda_por_geracao",
        "renda_multidimensional_faixa", "renda_multidimensional_geracao", "gini_por_raca", "faixas_salario_minimo",
        "extremos_distribuicao_racial")},
    "horas_trabalhadas": Regra("raca_cor", _RENDA_HORA),
    **{n: Regra("comparacao") for n in (
        "hiato_arvore", "a2_metricas_hiato", "sensibilidade_hiato_populacao", "s14_margens_intensiva_extensiva",
        "s15_selecao_no_tempo")},
    **{n: Regra("raca") for n in (
        "a3_hiato_quantis", "a5_representacao_decimos", "t4_decimos_renda_domiciliar", "d1_aninhada")},
    **{n: Regra("grupo") for n in ("t1_renda_domiciliar_per_capita", "t2_pobreza")},
}
# I1: só a barra da PNADC de "Branca × Indígena" sai; a do Censo é a referência (C5).
I1 = "i1_censo_pnadc"


def _e_indigena(s: pd.Series) -> pd.Series:
    return s.astype("string").str.contains(ROTULO, regex=False).fillna(False).astype(bool)


def sem_indigena(df: pd.DataFrame, tabela: str) -> pd.DataFrame:
    """Tira a renda indígena da PNADC de `df` (tabela `tabela`); tabela fora do registro passa igual."""
    if tabela == I1:
        # "% Indígena" é composição (não é renda): fica
        fora = (df["fonte"].astype("string").str.contains("PNAD", case=False).fillna(False)
                & _e_indigena(df["medida"]) & ~df["medida"].astype("string").str.startswith("%").fillna(False))
        return df[~fora.to_numpy()].copy()
    regra = TABELAS.get(tabela)
    if regra is None:
        return df
    ind = _e_indigena(df[regra.coluna_grupo]).to_numpy()
    if regra.colunas_renda is None:
        return df[~ind].copy()
    out = df.copy()
    cols = [c for c in regra.colunas_renda if c in out.columns]
    for c in cols:
        if out[c].dtype.kind in "fc":
            out.loc[ind, c] = np.nan
        else:  # marca booleana / contagem inteira: vira objeto com nulo (nunca True para Indígena)
            out[c] = out[c].astype(object)
            out.loc[ind, c] = None
    return out


def ler(tabela: str) -> pd.DataFrame:
    """`read_parquet` de data/processed com a regra do C5 aplicada."""
    return sem_indigena(pd.read_parquet(PROCESSED / f"{tabela}.parquet"), tabela)
