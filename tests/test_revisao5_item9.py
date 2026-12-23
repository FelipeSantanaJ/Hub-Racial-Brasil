"""Revisão 5, item 9: o relatório de comparação entre versões diz o que o CSV diz.

O script precisa das tags e do histórico completo (o CI clona raso), então o teste confere o relatório versionado
contra o CSV versionado e as regras do desenho, sem rodar a comparação.
"""
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
A = RAIZ / "docs" / "auditoria"
CSV = A / "revisao5_item9.csv"
MD = A / "revisao5_item9.md"


@pytest.fixture(scope="module")
def tab():
    return pd.read_csv(CSV)


def test_pr27_nao_muda_resultado_existente(tab):
    v3 = tab[tab.par == "V2→V3"]
    assert set(v3.categoria) <= {"tabela nova"}
    assert len(v3) > 0


def test_nenhuma_mudanca_sem_registro_e_commit_tem_nota(tab):
    assert not (tab.categoria == "sem registro").any()
    rc = tab[tab.categoria == "registrada no commit"]
    assert rc.nota.fillna("").str.len().gt(0).all()


def test_resumo_do_relatorio_bate_com_csv(tab):
    texto = MD.read_text(encoding="utf-8")
    for par, g in tab.groupby("par"):
        n = g.categoria.value_counts()
        linha = next(l for l in texto.splitlines() if l.startswith(f"| {par} |"))
        celulas = [c.strip() for c in linha.strip("|").split("|")][1:]
        cats = ["registrada", "registrada no commit", "sem registro", "metadados do parquet",
                "só bytes ou metadados", "tabela nova", "removida"]
        assert celulas == [str(int(n.get(c, 0))) for c in cats]


def test_changelog_conferido_e_sem_alteracao(tab):
    texto = MD.read_text(encoding="utf-8")
    assert "| NÃO |" not in texto
    assert "Nenhum resultado do Hub foi alterado" in texto
    assert "Amostra conferida à mão" in texto
