"""Fase R (roteiro, passos 1 e 2): o README não pode voltar a derivar do código e das tabelas.

Os números vêm de src/auditoria/faseR_numeros_readme.py (tabelas versionadas em docs/auditoria e contagens do repo).
"""
import re
from pathlib import Path

import pytest

from src.auditoria import faseR_numeros_readme as fr
from src.auditoria import r8_f8_lint as lint

RAIZ = Path(__file__).resolve().parents[1]
README = (RAIZ / "README.md").read_text(encoding="utf-8")
N = fr.numeros()


def test_manchete_traz_faixa_e_cenario_adverso():
    assert f"entre {N['faixa_L']} e {N['faixa_U']} p.p." in README
    assert f"entre {N['adverso_min']} e {N['adverso_max']} p.p., e a queda deixa de ser afirmável" in README


def test_preta_parda_com_as_duas_janelas():
    assert f"({N['d_preta_2021']} e {N['d_parda_2021']} p.p.)" in README
    assert f"pessoas pardas ({N['d_parda_pontas']} p.p." in README
    assert f"pretas ({N['d_preta_pontas']} p.p." in README


def test_fim_de_2021():
    assert f"~{N['h_fim_2021']}% no fim de 2021" in README


def test_contagens_de_imagens():
    assert f"**{N['n_img']} imagens em `docs/img`** ({N['n_img_arvore']} da árvore `arv_*`" in README
    assert f"usa {N['n_img_galeria']} delas" in README


def test_slides_do_deck():
    if not N["n_slides_fase1"]:
        pytest.skip("python-pptx ou o deck indisponível")
    assert re.search(rf"Datahub_Racial_Brasil_Fase1\.pptx\), {N['n_slides_fase1']}\s+slides", README)


def test_extrato_citado_e_o_que_o_codigo_le():
    from src.processing import agregacoes_pnadc as ag
    extrato = Path(ag.PARQUET_GLOB).parts
    pasta = next(p for p in extrato if p.startswith("pnadc_extraido"))
    assert f"lê o extrato trimestral {'v2' if pasta.endswith('_v2') else 'v1'} (`data/raw/{pasta}`)" in README


def test_readme_nao_diz_graficos_desatualizados():
    assert "**Desatualizados** até a regeneração" not in README


def test_imagens_citadas_existem():
    faltam = [f for f in re.findall(r"docs/img/[\w.-]+\.png", README) if not (RAIZ / f).exists()]
    assert not faltam, faltam


@pytest.mark.parametrize(
    "frase, regra",
    [
        ("Considerando renda ausente, a queda fica entre 8,1 e 12,5 p.p.", "faixa_queda_sem_adverso"),
        ("A queda aparece entre pardas. Entre pessoas pretas não foi detectada.", "preta_parda_uma_janela"),
    ],
)
def test_lint_faseR_detecta(tmp_path, frase, regra):
    p = tmp_path / "x.md"
    p.write_text(frase, encoding="utf-8")
    assert regra in [o.regra for o in lint.lint_md(p, lint.carregar_regras(), tmp_path)]


def test_passo3_replicados_no_readme():
    assert (f"seriam {N['topo10_sem_rateio']}% (a diferença, {N['topo10_dif_convencao']} p.p., é maior que o erro "
            f"amostral, EP {N['topo10_ep']} p.p.") in README
    assert f"{N['quantis_massa']} dos {N['quantis_total']} percentis P10/P50/P90" in README
    assert f"EP {N['d_rep_pct_min']}% a {N['d_rep_pct_max']}% acima do Rao–Wu" in README
    assert f"EP por réplicas de {N['theil_ep_min']} a {N['theil_ep_max']} p.p." in README
    assert f"fora de ±10% em {N['quantis_fora']} de {N['quantis_com_ep']} casos" in README
    assert f"soma ~{N['theil_amarela']} p.p. ao % entre raças" in README
    assert "Amarela fora de Theil" not in README


def test_relatorio_passo3_regenera_igual():
    """O relatório do passo 3 sai do CSV: regenerar não pode mudar o arquivo versionado."""
    from src.auditoria import faseR_replicados as fr3
    atual = fr3.RELATORIO.read_text(encoding="utf-8")
    assert fr3.relatorio() == atual
