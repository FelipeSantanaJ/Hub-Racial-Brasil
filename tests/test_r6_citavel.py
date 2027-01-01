"""Revisão 6, Fase 4: arquivos para citar o Hub e o que ainda depende de outra pessoa."""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def ler(p):
    return (RAIZ / p).read_text(encoding="utf-8")


def test_citation_cff_tem_campos_e_bate_com_readme_e_licenca():
    c = ler("CITATION.cff")
    for campo in ("cff-version:", "message:", "title:", "authors:", "repository-code:", "license: MIT"):
        assert campo in c, campo
    titulo = re.search(r'^title: "(.+)"$', c, re.M).group(1)
    h1 = ler("README.md").splitlines()[0].removeprefix("# ")
    assert titulo.startswith(h1)
    nome = re.search(r"Copyright \(c\) \d{4} (.+)", ler("LICENSE")).group(1).strip()
    assert re.search(r"family-names: (.+)", c).group(1) in nome
    assert re.search(r"given-names: (.+)", c).group(1) in nome
    # sem DOI nem versão até haver release (docs/PROPOSTA_RELEASE.md)
    assert "doi:" not in c and "date-released:" not in c


def test_readme_como_citar_aponta_arquivos_que_existem():
    t = ler("README.md")
    sec = t.split("## Como citar", 1)[1].split("\n## ", 1)[0]
    for alvo in ("CITATION.cff", "docs/PROPOSTA_RELEASE.md", "docs/PROVENIENCIA_README.md",
                 "docs/RESUMO_REVISOR_HUMANO.md"):
        assert f"]({alvo})" in sec and (RAIZ / alvo).exists(), alvo
    assert "Ainda não há release nem DOI" in sec
    assert not re.search(r"\d", sec), "número no README precisa de registro de proveniência"


def test_proposta_de_release_nao_publicada():
    assert "Nada aqui foi\nexecutado" in ler("docs/PROPOSTA_RELEASE.md")


def test_situacao_nao_resolve_o_que_depende_de_outra_pessoa():
    linhas = {l.split("|")[1].strip(): l.split("|")[2].strip()
              for l in ler("docs/auditoria/revisao6_situacao.md").splitlines()
              if l.startswith("| ") and not l.startswith("| Achado")}
    assert linhas["M6 reprodução só nesta máquina; caminhos do Windows"] == "Parcial"
    assert linhas["Seção 3, item 6: reprodução por outra pessoa"] == "Aberto"
    assert linhas["Seção 3, item 7: revisão humana"] == "Aberto"
    assert linhas["Seção 3, item 1: versão citável"] == "Parcial"
