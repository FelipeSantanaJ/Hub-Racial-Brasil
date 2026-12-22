"""Revisão independente 4, melhoria 6: os números das cotas nos documentos saem das tabelas de DiD.

- `docs/ANALISE_CAUSAL_COTAS.md` contém, literalmente, cada trecho que `src.auditoria.numeros_cotas.trechos()` monta
  das tabelas `did_cotas_*` (se uma tabela mudar, o teste aponta o trecho);
- `docs/LIMITACOES_E_METODOLOGIA.md` (seções de cotas) e `docs/PLANO.md` (1.9) não trazem p digitado: remetem ao
  ANALISE_CAUSAL_COTAS (achado 1: lá ficou "+5,6%, p=0,030" de 12/10, que a tabela não dá mais).
"""
import re
from pathlib import Path

from src.auditoria import numeros_cotas as N

RAIZ = Path(__file__).resolve().parents[1]
_P_DIGITADO = re.compile(r"\bp\s*(=|≈)\s*0,\d")  # "p<0,05" é limiar, não valor


def test_analise_causal_contem_os_numeros_das_tabelas():
    assert N.faltando() == {}, "atualize docs/ANALISE_CAUSAL_COTAS.md com os trechos de src.auditoria.numeros_cotas"


def test_trecho_muda_quando_a_tabela_muda(monkeypatch):
    original = N._tabelas

    def alterada():
        t = original()
        h = t["servico_publico_heterogeneidade"].copy()
        m = (h.raca_cor == "Negra") & (h.outcome == "hiato_renda_pct") & (h.estrato == "Centro-Oeste")
        h.loc[m, "did_coef"] = 0.056  # o valor de 12/10 que ficou no LIMITACOES
        t["servico_publico_heterogeneidade"] = h
        return t

    monkeypatch.setattr(N, "_tabelas", alterada)
    assert "B_co_hiato" in N.faltando()


def _secao(texto: str, inicio: str, fim: str) -> str:
    i = texto.index(inicio)
    j = texto.index(fim, i + len(inicio))
    return texto[i:j]


def test_limitacoes_e_plano_nao_digitam_p_das_cotas():
    lim = (RAIZ / "docs" / "LIMITACOES_E_METODOLOGIA.md").read_text(encoding="utf-8")
    i = lim.index("## Leis de Cotas como variação exógena")
    j = lim.index("## Heterogeneidade geográfica no desenho causal exploratório")
    k = lim.find("\n## ", j + 5)
    sec = lim[i:k if k > 0 else None]
    assert not _P_DIGITADO.search(sec), _P_DIGITADO.search(sec)
    plano = (RAIZ / "docs" / "PLANO.md").read_text(encoding="utf-8")
    sec = _secao(plano, "### 1.9 ", "### 1.10 ")
    assert not _P_DIGITADO.search(sec), _P_DIGITADO.search(sec)
