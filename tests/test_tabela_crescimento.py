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
