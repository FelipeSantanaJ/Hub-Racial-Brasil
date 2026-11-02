"""Golden com microdado REAL de um trimestre (Rumo ao 8, tarefa 1.5c; problema 8 do anexo A).

O microdado do IBGE não é versionado (`LICENSE-DATA.md`: o repositório não redistribui os microdados), então este
teste é LOCAL: roda só quando `data/raw/pnadc_extraido_v2/parquet/ano=2026/trimestre=2/` existe e é pulado no CI.
Roda a pipeline (`CRIAR_BASE` restrita a 2026T2 + quatro geradores) numa pasta temporária e compara, célula a célula,
com as linhas de 2026T2 dos parquets publicados em `data/processed/` (tolerância relativa 1e-9). Falha se o código
mudou um número publicado sem que os parquets tenham sido regenerados, ou se o parquet publicado não vem deste código.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
ANO, TRI = 2026, 2
BRUTO = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet" / f"ano={ANO}" / f"trimestre={TRI}"
PROCESSED = RAIZ / "data" / "processed"
TABELAS = {  # nome: (gerador, chaves)
    "hiato_racial": ("gerar_hiato_racial", ["ano", "trimestre"]),
    "theil_racial": ("gerar_theil_racial", ["ano", "trimestre"]),
    "gini_por_raca": ("gerar_gini_por_raca", ["ano", "trimestre", "raca_cor"]),
    "renda": ("gerar_renda", ["nivel_geografico", "geografia", "ano", "trimestre", "raca_cor", "sexo", "faixa_etaria"]),
}

pytestmark = pytest.mark.skipif(not BRUTO.exists(), reason="microdado real ausente (data/raw não é versionado)")


@pytest.fixture(scope="module")
def saidas(tmp_path_factory) -> dict[str, pd.DataFrame]:
    import duckdb

    from src.processing import agregacoes_pnadc as ag

    tmp = tmp_path_factory.mktemp("golden_real")
    glob = (BRUTO / "*.parquet").as_posix()
    sql = ag.CRIAR_BASE.replace(ag.PARQUET_GLOB, glob)
    assert sql != ag.CRIAR_BASE
    original = ag.OUTPUT_DIR
    ag.OUTPUT_DIR = tmp
    try:
        con = duckdb.connect()
        con.execute("PRAGMA disable_progress_bar")
        con.execute(sql)
        for gerador, _ in TABELAS.values():
            getattr(ag, gerador)(con)
    finally:
        ag.OUTPUT_DIR = original
    return {nome: pd.read_parquet(tmp / f"{nome}.parquet") for nome in TABELAS}


@pytest.mark.parametrize("nome", list(TABELAS))
def test_trimestre_real_bate_com_parquet_publicado(saidas, nome):
    chaves = TABELAS[nome][1]
    obtido = saidas[nome]
    publicado = pd.read_parquet(PROCESSED / f"{nome}.parquet")
    publicado = publicado[(publicado["ano"] == ANO) & (publicado["trimestre"] == TRI)]
    assert len(obtido) == len(publicado) > 0
    obtido = obtido.sort_values(chaves).reset_index(drop=True)
    publicado = publicado.sort_values(chaves).reset_index(drop=True)
    assert list(obtido.columns) == list(publicado.columns)
    for c in obtido.columns:
        a, b = obtido[c], publicado[c]
        if pd.api.types.is_numeric_dtype(a) and not pd.api.types.is_bool_dtype(a):
            np.testing.assert_allclose(a.to_numpy(float), b.to_numpy(float), rtol=1e-9, atol=1e-12, equal_nan=True,
                                       err_msg=f"{nome}.{c}")
        else:
            assert (a.astype(str) == b.astype(str)).all(), f"{nome}.{c}"
