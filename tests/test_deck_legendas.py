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


# ---- T7 (revisão de 17/12/2026, achado 19): "Outras análises" sem número digitado --------------------------------- #
# Rótulos que não são números de resultado: percentis/quartis (P10, Q4), códigos (grupos 04–09), contagens fixas do
# desenho (7 níveis, 3 controles, 3–4 grupos, 60+ anos, 8 trimestres), datas e trimestres, ondas e fichas.
ROTULOS = re.compile(r"\b[PQ]\d+\b|\bgrupos? \d+–\d+|\b\d+ (níveis|controles|grupos|bens|trimestres)\b|\b3–4 grupos"
                     r"|\b\d+\+ anos|\b(19|20)\d\d(T\d| T\d)?\b|\bOnda \d|\b[A-Z]{1,2}\d(\.\d+)*\b|\d+º")


def _sem_rotulos(legenda: str) -> str:
    return ROTULOS.sub(" ", legenda)


def test_legendas_outras_sem_numero_digitado():
    from src.processing.legendas_outras import numeros as outras
    valores = set(outras().values()) | set(numeros().values())
    valores.add(numeros()['topo10_sem_rateio'].split(',')[0])   # inteiro, como no README (test_readme_faseR)
    soltos = []
    for leg in _legendas(af.OUTRAS):
        resto = _sem_rotulos(leg)
        ids = _ids_de_ficha(leg)
        ficha = " ".join((FICHAS / i / "ficha.md").read_text(encoding="utf-8") for i in ids)
        for v in sorted(valores, key=len, reverse=True):
            if re.search(r"\d", v):
                resto = re.sub(rf"(?<![\d,]){re.escape(v.replace('R$', ''))}(?![\d,])", " ", resto.replace("R$", ""))
        soltos += [(n, leg[:60]) for n in NUM.findall(resto) if n not in ficha]
    assert not soltos, soltos


def test_legenda_t4_le_os_numeros_do_readme():
    n = numeros()
    t4 = next(leg for leg in _legendas_ondas() if leg.endswith("(T4)."))
    assert f"{n['t4_rc']} em 2025 e {n['t4_rc_2012']} em 2012" in t4


# ---- Conferência das legendas das ONDAS (19/12/2026): números das legendas vêm de `legendas_ondas` ou do README --- #
# Lê o código-fonte: nas legendas de ONDAS, todo número fora de `{...}` tem de ser rótulo (faixa de idade ou de anos,
# ano, percentil, série escolar, ficha, "os 10% com maior renda", escala "em 10 partes").
ROTULOS_ONDAS = re.compile(r"\b\d+–\d+\b|\b[PQ]\d+\b|\b(19|20)\d\d(T\d)?\b|\b[A-Z]{1,2}\d(\.\d+)*\b|\d+º"
                           r"|\b\d+ a \d+ anos|\baos \d+(–\d+)?\b|em 10 partes|\b10% com maior renda")


def _partes_fixas_das_ondas():
    import ast
    fonte = (RAIZ / "src" / "processing" / "apresentacao_final.py").read_text(encoding="utf-8")
    no = next(n for n in ast.parse(fonte).body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "ONDAS")
    for grupo in no.value.elts:
        for img in grupo.elts[2].elts:
            leg = img.elts[1]
            pedacos = leg.values if isinstance(leg, ast.JoinedStr) else [leg]
            yield img.elts[0].value, " ".join(p.value for p in pedacos if isinstance(p, ast.Constant))


def test_legendas_ondas_sem_numero_digitado():
    soltos = [(arq, NUM.findall(ROTULOS_ONDAS.sub(" ", fixo))) for arq, fixo in _partes_fixas_das_ondas()]
    soltos = [s for s in soltos if s[1]]
    assert not soltos, soltos


def test_legendas_ondas_montadas_com_os_numeros_do_script():
    from src.processing.legendas_ondas import numeros as ondas
    o = ondas()
    textos = " ".join(_legendas_ondas())
    for k in ("b4_2012", "t1_ini", "d1_assoc_ppml", "e1_medio19", "h2_reducao", "i1_pearson", "h34_variavel", "c1_p4"):
        assert o[k] in textos, k


# ---- Divisor da Onda 5 (19/12/2026): números da decisão C3 do G1, lidos por `legendas_ondas` ------------------------ #
ROTULOS_DIVISOR = re.compile(r"Ondas? \d( a \d)?|\b(19|20)\d\d–(19|20)\d\d\b|\bG1\b")


def _partes_fixas_do_divisor():
    import ast
    fonte = (RAIZ / "src" / "processing" / "apresentacao_final.py").read_text(encoding="utf-8")
    no = next(n for n in ast.parse(fonte).body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "DIVISOR_ONDAS")
    pedacos = no.value.values if isinstance(no.value, ast.JoinedStr) else [no.value]
    return " ".join(p.value for p in pedacos if isinstance(p, ast.Constant))


def test_divisor_onda5_sem_numero_digitado():
    soltos = NUM.findall(ROTULOS_DIVISOR.sub(" ", _partes_fixas_do_divisor()))
    assert not soltos, soltos


def test_divisor_onda5_montado_com_a_decisao_do_g1():
    from src.processing.legendas_ondas import numeros as ondas
    o = ondas()
    assert (f"mudou entre {o['g1_ponto_ini']} e {o['g1_ponto_fim']} p.p. em 2016–2019; com a incerteza, "
            f"de {o['g1_ic_ini']} a {o['g1_ic_fim']} p.p.") in af.DIVISOR_ONDAS
    assert (o["g1_ponto_ini"], o["g1_ponto_fim"], o["g1_ic_ini"], o["g1_ic_fim"]) == ("−3", "+15", "−19", "+25")
