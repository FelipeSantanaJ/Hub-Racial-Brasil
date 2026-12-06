"""Aceite da R8.3.8 (Fase 3 do Rumo ao 8): nenhuma célula com `publicavel = True` e n efetivo de
Kish < 30 nos parquets regenerados; toda tabela do inventário tem n_kish. Roda sobre
`data/processed` (pulado se não houver)."""
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
PROCESSED = RAIZ / "data" / "processed"
INVENTARIO = RAIZ / "docs" / "auditoria" / "r8_f3_supressao_inventario.csv"

def test_data_processed_versionado_presente():
    assert (PROCESSED / "renda.parquet").exists(), "parquet versionado ausente (data/processed é versionado; Desvio 84)"


def _tabelas():
    return pd.read_csv(INVENTARIO)["tabela"].tolist()


@pytest.mark.parametrize("tabela", _tabelas())
def test_nenhuma_celula_publicada_com_n_kish_menor_que_30(tabela):
    df = pd.read_parquet(PROCESSED / tabela)
    kish = [c for c in df.columns if c.startswith("n_kish")]
    assert kish, f"{tabela}: sem coluna n_kish"
    pares = [(c, f"n_kish_{c.removeprefix('publicavel_')}") for c in df.columns
             if c.startswith("publicavel_") and f"n_kish_{c.removeprefix('publicavel_')}" in df.columns]
    if not pares:  # hiato ou bloco: `publicavel` vale para todos os n_kish da linha (NaN = fora da regra)
        pares = [("publicavel", c) for c in kish]
    for pub, nk in pares:
        ruins = df[df[pub].astype(bool) & (df[nk] < 30)]
        assert ruins.empty, f"{tabela}: {len(ruins)} linha(s) com {pub} e {nk} < 30"
