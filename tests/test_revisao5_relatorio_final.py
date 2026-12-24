"""Revisão 5, Fase F: o relatório final tem a estrutura pedida e os números batem com os registros versionados.

O gerador precisa do histórico do git (o CI clona raso); o teste confere o relatório versionado sem rodá-lo.
"""
import re

import pytest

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


REVISAO5_FIM = "f092f82"  # fim da revisão 5 na main: merge das PRs #27 e #28 (24/12/2026), com a Fase B dos textos


def _registro_na_revisao5():
    """O relatório retrata o README do fim da revisão 5; depois dele (24/12/2026) a seção da fase 6 acrescentou linhas
    ao registro. Sem o histórico (clone raso do CI) não há como ler aquele registro: o teste é pulado, não aprovado."""
    import csv
    import io
    import subprocess
    r = subprocess.run(["git", "show", f"{REVISAO5_FIM}:docs/proveniencia/numeros_readme.csv"], cwd=P.RAIZ,
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        pytest.skip(f"sem o commit {REVISAO5_FIM} (clone raso): registro do fim da revisão 5 indisponível")
    return list(csv.DictReader(io.StringIO(r.stdout)))


def test_rastreabilidade_separa_identificada_e_reproduzido():
    k = P.indicadores(_registro_na_revisao5())
    assert f"| {k['identificados']} |" in TEXTO and f"| {k['testados']} |" in TEXTO
    assert "Identificada\" não é \"reproduzido\"" in TEXTO


def test_nao_declara_mais_do_que_foi_feito():
    assert "Nenhum resultado científico, estimando ou número publicado foi alterado" in TEXTO
    assert "DEPENDE DE ACESSO\nRESTRITO" in TEXTO or "DEPENDE DE ACESSO RESTRITO" in TEXTO
    assert "Não está pronto para ser citado como verificado de ponta a ponta" in TEXTO
    assert "Não feito: reprodução em outra máquina" in TEXTO
