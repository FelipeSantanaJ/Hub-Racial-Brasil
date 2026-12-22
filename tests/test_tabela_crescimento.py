"""Tabela de crescimento da renda (revisão independente de 22/12/2026, achado 4).

A tabela publicada não traz renda indígena da PNAD Contínua (C5, R8.2.9), e o slide do deck lê as contagens de
`tabela_crescimento.resumo()` em vez de digitá-las.
"""
from __future__ import annotations

import inspect

import pandas as pd

from src.processing import apresentacao_final, tabela_crescimento as tc


def test_tabela_publicada_sem_renda_indigena():
    t = pd.read_csv(tc.CSV, encoding="utf-8-sig")
    assert not [c for c in t.columns if "Indígena" in c or "B-I" in c]
    assert set(t["cresceu mais"].dropna()) <= {"Branca", "Negra", "—"}


def test_resumo_coerente_com_a_tabela():
    r = tc.resumo()
    t = pd.read_csv(tc.CSV, encoding="utf-8-sig")
    assert r["linhas"] == len(t)
    sem_dado = int((t["cresceu mais"] == "—").sum())
    assert r["negra_cresceu_mais"] + r["branca_cresceu_mais"] + sem_dado == r["linhas"]
    assert 0 < r["hiato_rs_subiu"] <= r["linhas"]


def test_slide_le_o_resumo_sem_numeros_digitados():
    fonte = inspect.getsource(apresentacao_final.slide_tabela_crescimento)
    assert "resumo()" in fonte
    for antigo in ("71 folhas", "Indígena em 56", "Branca em 46", "92 das 181"):
        assert antigo not in fonte


def test_resumo_bate_com_recontagem_independente():
    """Revisão 3 de 22/12/2026, achado 6: o rótulo "cresceu mais" e o "subiu" refeitos das colunas numéricas."""
    t = pd.read_csv(tc.CSV, encoding="utf-8-sig")
    r = tc.resumo()
    ok = t["cresc.% Negra"].notna() & t["cresc.% Branca"].notna()
    dif = (t["cresc.% Negra"] - t["cresc.% Branca"])[ok]
    # o CSV guarda o crescimento arredondado: empates no arredondamento não contradizem o rótulo
    assert int((dif > 0).sum()) <= r["negra_cresceu_mais"] <= int((dif >= 0).sum())
    assert int((dif < 0).sum()) <= r["branca_cresceu_mais"] <= int((dif <= 0).sum())
    sub = t["hiato B-N R$ 2026T2"] > t["hiato B-N R$ 2012T1"]
    assert int(sub.sum()) == r["hiato_rs_subiu"]


def test_plano_cita_as_contagens_da_tabela():
    """O parágrafo de `docs/PLANO.md` sobre a tabela traz os números de `resumo()` (antes, digitados e sem teste)."""
    plano = " ".join((tc.CSV.parents[1] / "docs" / "PLANO.md").read_text(encoding="utf-8").split())
    r = tc.resumo()
    sem_dado = r["linhas"] - r["negra_cresceu_mais"] - r["branca_cresceu_mais"]
    assert (f"A renda Negra cresceu mais (em %) que a Branca em {r['negra_cresceu_mais']} das {r['linhas']} folhas "
            f"({r['branca_cresceu_mais']} ao contrário; {sem_dado} sem dado em 2012), e a diferença em R\\$ aumentou "
            f"em {r['hiato_rs_subiu']}") in plano
