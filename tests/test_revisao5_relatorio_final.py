"""Revisão 5, Fase F: o relatório final tem a estrutura pedida e os números batem com os registros versionados.

O gerador precisa do histórico do git (o CI clona raso); o teste confere o relatório versionado sem rodá-lo.
"""
import re

from src.auditoria import proveniencia_readme as P
from src.auditoria import revisao5_relatorio_final as F

TEXTO = F.SAIDA.read_text(encoding="utf-8")


def test_estrutura_da_missao():
    secoes = ["Nota", "Problemas encontrados", "Alterações feitas", "Testes", "Validação independente",
              "Rastreabilidade", "Reprodução", "Documentação", "Riscos", "Dez prioridades", "Veredito"]
    titulos = [l for l in TEXTO.splitlines() if l.startswith("## ")]
    assert len(titulos) == len(secoes)
    for t, s in zip(titulos, secoes):
        assert s in t, (t, s)
    prioridades = TEXTO.split("## 10.")[1].split("## 11.")[0]
    assert len(re.findall(r"^\d+\. ", prioridades, flags=re.M)) == 10


def test_rastreabilidade_separa_identificada_e_reproduzido():
    k = P.indicadores()
    assert f"| {k['identificados']} |" in TEXTO and f"| {k['testados']} |" in TEXTO
    assert "Identificada\" não é \"reproduzido\"" in TEXTO


def test_nao_declara_mais_do_que_foi_feito():
    assert "Nenhum resultado científico, estimando ou número publicado foi alterado" in TEXTO
    assert "DEPENDE DE ACESSO\nRESTRITO" in TEXTO or "DEPENDE DE ACESSO RESTRITO" in TEXTO
    assert "Não está pronto para ser citado como verificado de ponta a ponta" in TEXTO
    assert "Não feito: reprodução em outra máquina" in TEXTO
