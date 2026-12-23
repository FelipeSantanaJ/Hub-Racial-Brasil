"""Revisão 5 (22/12/2026), achados A1–A3: no deck publicado, título, subtítulo, legenda e fonte são caixas de texto em
todos os slides com gráfico, e o texto das figuras não carrega leituras revogadas.

Antes, as 61 figuras das seções "Leitura principal" e "Outras análises" traziam título, subtítulo e fonte
rasterizados; alguns títulos contradiziam as fichas (B1 "estável em 2012–2020", D1 "caiu em 2022").
"""
import hashlib
import json
import re
from pathlib import Path

import pytest
from pptx import Presentation
from pptx.util import Inches, Pt

from src.auditoria import faseR_numeros_readme as fr
from src.auditoria import r8_f8_lint as lint
from src.processing import apresentacao_final as F
from src.processing.figuras_deck import FIGURAS_DECK_EDITAVEIS

RAIZ = Path(__file__).resolve().parents[1]
IMG = RAIZ / "docs" / "img"
DECK = RAIZ / "docs" / "Datahub_Racial_Brasil_Fase1.pptx"
TEXTOS = json.loads((IMG / "deck" / "textos.json").read_text(encoding="utf-8"))

# Versões com título (docs/img, usadas fora do deck) em que algum texto passa da largura da figura e sai cortado.
# Já eram assim antes da revisão 5; no deck o texto está em caixas e não é cortado. Corrigir uma = tirá-la daqui.
TRANSBORDAM_CONHECIDAS = {
    "oaxaca_blinder_quantis.png", "raca_faixa_etaria_escolaridade.png", "raca_faixa_etaria_ocupacao.png",
    "raca_genero_geracao.png", "raca_genero_ocupacao.png", "raca_geracao_escolaridade.png",
    "raca_geracao_ocupacao.png",
}


@pytest.fixture(scope="module")
def slides():
    estado, _, motivo = fr.estado_pptx(DECK)
    assert estado == "ok", f"deck publicado não verificado ({estado}): {motivo}"
    return list(Presentation(str(DECK)).slides)


def test_lista_igual_as_secoes_do_deck():
    arqs = [a for _, _, i in F.ONDAS for a, _ in i] + [a for _, _, i in F.OUTRAS for a, _ in i]
    assert len(arqs) == len(set(arqs)) == 61
    assert set(arqs) == FIGURAS_DECK_EDITAVEIS


def test_textos_registrados_e_figuras_cruas_presentes():
    assert set(TEXTOS) == FIGURAS_DECK_EDITAVEIS
    for arq, t in TEXTOS.items():
        assert t["titulo"] and t["titulo"].strip(), arq
        assert t["rodape"], f"{arq}: sem fonte registrada"
        assert (IMG / "deck" / arq).exists(), arq


def _titulo_editavel(slide) -> bool:
    for sh in slide.shapes:
        if sh.has_text_frame and sh.top is not None and sh.top < Inches(0.9) and sh.text_frame.text.strip():
            p = sh.text_frame.paragraphs[0]
            if p.font.bold and p.font.size and p.font.size >= Pt(18):
                return True
    return False


def test_todo_slide_com_grafico_tem_titulo_editavel(slides):
    sem = [i for i, s in enumerate(slides, 1)
           if any(sh.shape_type == 13 for sh in s.shapes) and not _titulo_editavel(s)]
    assert not sem, f"slides com imagem e sem caixa de título: {sem[:10]} ({len(sem)})"


def test_deck_usa_as_versoes_cruas(slides):
    com_titulo = {hashlib.sha1((IMG / a).read_bytes()).hexdigest(): a for a in FIGURAS_DECK_EDITAVEIS}
    no_deck = [sh.image.sha1 for s in slides for sh in s.shapes if sh.shape_type == 13]
    assert not [com_titulo[h] for h in no_deck if h in com_titulo]
    assert len(no_deck) == len(set(no_deck)), "imagem repetida no deck (README: cada imagem em exatamente um slide)"


def test_texto_das_figuras_nao_transborda():
    assert {a for a, t in TEXTOS.items() if t["transborda"]} == TRANSBORDAM_CONHECIDAS


def test_b1_titulo_com_o_numero_do_readme():
    n = fr.numeros()
    assert f"cerca de {n['queda_2021_q4q4']} p.p. do fim de 2020 ao fim de 2021" in TEXTOS["onda2_b1_rampa_hiato.png"]["titulo"]


@pytest.mark.parametrize("arq,proibido", [
    ("onda2_b1_rampa_hiato.png", r"estável|queda gradual de cerca de um ano"),
    ("onda3_d1_serie_aninhada.png", r"caiu em 2022|ficou parada"),
    ("onda4_h2_residuo_com_origem.png", r"responde por"),
    ("oaxaca_blinder_decomposicao.png", r"\bexplica"),
    ("decomposicao_hiato_ocupacional.png", r"\bexplica"),
])
def test_leituras_revogadas_nao_voltam(arq, proibido):
    t = TEXTOS[arq]
    assert not re.search(proibido, f"{t['titulo']} {t['subtitulo']}", re.I)


def test_textos_das_figuras_passam_no_lint(tmp_path):
    cfg = lint.carregar_regras()
    md = tmp_path / "textos_figuras.md"
    md.write_text("\n\n".join(f"{t['titulo']}\n{t['subtitulo'] or ''}" for t in TEXTOS.values()), encoding="utf-8")
    oc = lint.lint_md(md, cfg, tmp_path)
    assert not oc, [(o.regra, o.trecho) for o in oc] if oc and hasattr(oc[0], "regra") else oc
