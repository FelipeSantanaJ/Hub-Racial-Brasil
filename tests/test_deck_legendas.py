"""Revisão independente de 17/12/2026, T1: as legendas do deck não podem voltar a divergir das fichas.

- As legendas da leitura principal (`ONDAS`) citam a ficha entre parênteses; cada número delas tem de aparecer no texto
  dessa ficha ou entre os números do README (`faseR_numeros_readme`).
- O texto dos geradores passa pelo lint de frases proibidas.
- O deck publicado (versionado) não traz as redações retiradas.
"""
import re
from pathlib import Path

import pytest

from src.auditoria import r8_f8_lint as lint
from src.auditoria.faseR_numeros_readme import numeros
from src.processing import apresentacao_final as af

RAIZ = Path(__file__).resolve().parents[1]
FICHAS = RAIZ / "docs" / "studies"
PUBLICADO = RAIZ / "docs" / "Datahub_Racial_Brasil_Fase1.pptx"
RETIRADAS = ("queda gradual de cerca de um ano", "De 2012 a 2020 ficou estável", "2110", "frágil a omitidas",
             "não é robusta a omitidas", "caiu em 2022", "confirma o hiato", "desistem de procurar")
NUM = re.compile(r"\d+(?:,\d+)?")


def _ids_de_ficha(legenda: str) -> list[str]:
    ids = {p.name for p in FICHAS.iterdir() if p.is_dir() and not p.name.startswith("_")}
    achados = re.findall(r"\b([A-Z]{1,2}\d(?:\.\d+)*(?:\.\d+)?)\b", legenda)
    # partes de uma ficha (T1, T2 → ficha T) caem na ficha-mãe
    return [i if i in ids else re.sub(r"\d.*", "", i) for i in achados
            if i in ids or re.sub(r"\d.*", "", i) in ids]


def _legendas(grupo):
    return [leg for _, _, imgs in grupo for _, leg in imgs]


def _legendas_ondas():
    return _legendas(af.ONDAS)


@pytest.mark.parametrize("legenda", _legendas_ondas())
def test_numeros_das_legendas_vem_da_ficha(legenda):
    ids = _ids_de_ficha(legenda)
    assert ids, f"legenda sem ficha citada: {legenda[:80]}"
    texto = " ".join((FICHAS / i / "ficha.md").read_text(encoding="utf-8") for i in ids)
    readme = set(numeros().values())
    soltos = [n for n in NUM.findall(legenda)
              if n not in texto and n not in readme and not re.fullmatch(r"(19|20)\d\d", n)]
    assert not soltos, f"números sem origem na ficha {ids}: {soltos} — {legenda[:80]}"


def test_legenda_b1_le_os_numeros_do_readme():
    n = numeros()
    b1 = next(leg for leg in _legendas_ondas() if leg.endswith("(B1)."))
    assert f"cerca de {n['queda_2021_q4q4']} p.p." in b1
    assert f"(IC de {n['data_ic_ini']} a {n['data_ic_fim']})" in b1


def test_geradores_passam_no_lint(tmp_path):
    cfg = lint.carregar_regras()
    textos = [t for grupo in (af.ONDAS, af.OUTRAS) for titulo, nota, imgs in grupo
              for t in (titulo, nota or "", *(leg for _, leg in imgs))]
    p = tmp_path / "legendas.md"
    p.write_text("\n\n".join(textos), encoding="utf-8")
    assert [str(o) for o in lint.lint_md(p, cfg, tmp_path)] == []


@pytest.mark.parametrize("frase", RETIRADAS)
def test_geradores_sem_redacao_retirada(frase):
    textos = " ".join(t for grupo in (af.ONDAS, af.OUTRAS) for titulo, nota, imgs in grupo
                      for t in (titulo, nota or "", *(leg for _, leg in imgs)))
    textos += (RAIZ / "src" / "processing" / "graficos_aprofundamentos.py").read_text(encoding="utf-8")
    textos = re.sub(r"#.*", "", textos)   # comentários de registro podem citar a frase
    assert frase not in textos


def test_deck_publicado_sem_redacao_retirada():
    from pptx import Presentation
    prs = Presentation(str(PUBLICADO))
    achados = []
    for i, s in enumerate(prs.slides, 1):
        t = " ".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
        achados += [(i, f) for f in RETIRADAS if f in t]
    assert not achados, achados
