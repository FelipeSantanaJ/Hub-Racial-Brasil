"""Referências bibliográficas das fichas e do código já foram conferidas (revisão de 17/12/2026, achado 18; T9).

Falha se aparecer "a confirmar" perto de um par autor-ano. Marcas sobre dado, variável, tabela ou acesso restrito
(ex.: "Censo 2022 [tabela a confirmar]") não contam.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
AUTOR_ANO = re.compile(r"\b([A-Z][a-zà-ú]+)(?:[-–][A-Z][a-zà-ú]+)*(?: (?:&|e) [A-Z][a-zà-ú'’]+)?(?: et al\.)?,? \(?(?:19|20)\d\d\b")
NAO_AUTOR = {"Censo", "Lei", "Decreto", "Portaria", "Medida"}


def _arquivos():
    yield from sorted((RAIZ / "docs" / "studies").glob("*/ficha.md"))
    yield from sorted((RAIZ / "src").rglob("*.py"))


def _pendentes():
    for f in _arquivos():
        for i, linha in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for m in re.finditer(r"a confirmar", linha):
                trecho = linha[max(0, m.start() - 90): m.end() + 60]
                if any(a.group(1) not in NAO_AUTOR for a in AUTOR_ANO.finditer(trecho)):
                    yield f"{f.relative_to(RAIZ)}:{i}: {trecho.strip()}"


def test_sem_referencia_a_confirmar():
    pend = list(_pendentes())
    assert not pend, "referência ainda marcada 'a confirmar':\n" + "\n".join(pend)


def test_padrao_pega_referencia_e_ignora_dado():
    assert AUTOR_ANO.search("Gelbach (2016) *(a confirmar)*")
    assert AUTOR_ANO.search("(Imbens & Manski 2004 — a confirmar)")
    assert all(a.group(1) in NAO_AUTOR for a in AUTOR_ANO.finditer("Censo 2022 [tabela a confirmar]"))
