"""Desvio 88 (revisão independente 4, achado 6): a leitura da H1 da D3 segue a regra fixada antes da sensibilidade.

Principal (`d3_segregacao`, 20 permutações) e sensibilidade (`d3_segregacao_200perm`, 200 permutações): se os ICs da
mudança do excesso de D (CBO-4) discordam sobre o zero, a ficha não pode dizer "refutada" nem "não mudou"; o IC de H
incluindo zero impede a confirmação. Os números da D3.2 na ficha são os das tabelas.
"""
import math
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
P = RAIZ / "data" / "processed"
FICHA = (RAIZ / "docs" / "studies" / "D3" / "ficha.md").read_text(encoding="utf-8")
CBO = "CBO 4 dígitos (V4010)"


def _br(x, nd):
    return f"{x:.{nd}f}".replace(".", ",").replace("-", "−")


def _ic_principal(ind):
    d = pd.read_parquet(P / "d3_segregacao.parquet")
    a = d[(d.periodo == "2012") & (d.nivel == CBO)].iloc[0]
    b = d[(d.periodo == "2025T3-2026T2") & (d.nivel == CBO)].iloc[0]
    m = b[f"{ind}_excesso"] - a[f"{ind}_excesso"]
    ep = math.hypot(a[f"{ind}_ep"], b[f"{ind}_ep"])
    return m, m - 1.96 * ep, m + 1.96 * ep


def test_leitura_da_h1_segue_a_regra_do_desvio_88():
    s = pd.read_parquet(P / "d3_segregacao_200perm.parquet")
    s = s[(s.nivel == CBO) & (s.periodo.str.startswith("mudança"))].set_index("indice")
    _, li, ls = _ic_principal("duncan_D")
    exclui_principal = ls < 0 or li > 0
    exclui_200 = s.loc["duncan_D", "ic_superior"] < 0 or s.loc["duncan_D", "ic_inferior"] > 0
    _, hli, hls = _ic_principal("theil_H")
    assert hli < 0 < hls  # H inclui zero: a H1 não é confirmada
    assert "não confirmada" in FICHA
    if exclui_principal != exclui_200:  # regra (2)
        assert "depende do sorteio do valor aleatório" in FICHA
        assert "**refutada** —" not in FICHA and "não mudou de forma distinguível" not in FICHA


def test_numeros_da_d32_vem_das_tabelas():
    d = pd.read_parquet(P / "d3_segregacao.parquet").set_index(["periodo", "nivel"])
    rec = "2025T3-2026T2"
    assert f"| {_br(d.loc[(rec, 'grupamento VD4011'), 'duncan_D_aleatorio'], 3)} |" in FICHA
    assert f"| {_br(d.loc[('2012', CBO), 'duncan_D_excesso'], 3)} | {_br(d.loc[(rec, CBO), 'duncan_D_excesso'], 3)} |" in FICHA
    m, li, ls = _ic_principal("duncan_D")
    assert f"Mudança do excesso de D (CBO-4): {_br(m, 3)}" in FICHA
    assert f"IC\n{_br(li, 3)} a {_br(ls, 5)}" in FICHA
    s = pd.read_parquet(P / "d3_segregacao_200perm.parquet")
    x = s[(s.nivel == CBO) & (s.indice == "duncan_D")].iloc[0]
    sup = ("+" if x.ic_superior > 0 else "") + _br(x.ic_superior, 3)
    assert f"a\nmudança é {_br(x.mudanca_excesso, 3)} e o IC, {_br(x.ic_inferior, 3)} a {sup}" in FICHA
