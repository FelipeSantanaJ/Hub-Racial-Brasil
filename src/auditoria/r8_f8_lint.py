"""Lint de frases proibidas nos textos públicos (Rumo ao 8, Fase 8, tarefa 8.4).

A lista de regras fica em ``tests/frases_proibidas.toml`` (versionada). Este módulo é usado por
``tests/test_frases_proibidas.py`` e pode rodar sozinho para listar as ocorrências:

    python -X utf8 -m src.auditoria.r8_f8_lint            # lista tudo
    python -X utf8 -m src.auditoria.r8_f8_lint --resumo   # contagem por regra e arquivo
"""

from __future__ import annotations

import re
import sys
import tomllib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
REGRAS = RAIZ / "tests" / "frases_proibidas.toml"

_LINT_OK = re.compile(r"<!--\s*lint-ok:(.*?)-->", re.I)
_TITULO = re.compile(r"^\s{0,3}#{1,6}\s+(.*)$")
_CERCA = re.compile(r"^\s{0,3}(```|~~~)")
# Trechos entre aspas/crases são menção, não uso. Aspas simples só quando não forem apóstrofo.
_CITACOES = [
    re.compile(r"`[^`\n]*`"),
    re.compile(r"\"[^\"\n]*\""),
    re.compile(r"“[^”\n]*”"),
    re.compile(r"‘[^’\n]*’"),
    re.compile(r"(?<![\wÀ-ÿ])'[^'\n]+'(?![\wÀ-ÿ])"),
]


@dataclass(frozen=True)
class Ocorrencia:
    arquivo: str
    linha: str  # número da linha (md) ou "slide N" (pptx)
    regra: str
    trecho: str

    def __str__(self) -> str:
        return f"{self.arquivo}:{self.linha}: [{self.regra}] {self.trecho}"


def carregar_regras(caminho: Path = REGRAS) -> dict:
    with open(caminho, "rb") as f:
        cfg = tomllib.load(f)
    for r in cfg["regra"]:
        r["_rx"] = re.compile(r["padrao"], re.I)
        r["_exc"] = [re.compile(e, re.I | re.S) for e in r.get("exceto_se", [])]
    cfg["escopo"]["_isentas"] = re.compile(cfg["escopo"]["secoes_isentas"], re.I)
    cfg["escopo"]["_aspas_valem"] = re.compile(cfg["escopo"]["secoes_aspas_valem"], re.I)
    return cfg


_NEGA_ANTES = re.compile(r"(nunca|proibid[oa]s?|não diga|não usar|em vez de|evitar)\W[^.]{0,40}$", re.I)


def _sem_citacoes(texto: str, so_negadas: bool = False) -> str:
    """Apaga trechos citados (mesmo comprimento). Com ``so_negadas``, só os precedidos de 'nunca', 'proibido' etc."""
    for rx in _CITACOES:
        def troca(m):
            if so_negadas and not _NEGA_ANTES.search(texto[max(0, m.start() - 60) : m.start()]):
                return m.group(0)
            return " " * len(m.group(0))

        texto = rx.sub(troca, texto)
    return texto


def arquivos_md(cfg: dict, raiz: Path = RAIZ) -> list[Path]:
    esc = cfg["escopo"]
    ign_p = [raiz / p for p in esc["ignorar_pastas"]]
    ign_a = {raiz / a for a in esc["ignorar_arquivos"]}
    saida = [raiz / a for a in esc["arquivos"]]
    for pasta in esc["pastas"]:
        for p in sorted((raiz / pasta).rglob("*.md")):
            if p in ign_a or any(p.is_relative_to(i) for i in ign_p):
                continue
            saida.append(p)
    return saida


_BLOCO_INI = re.compile(r"<!--\s*lint-ok-inicio:(.*?)-->", re.I)
_BLOCO_FIM = re.compile(r"<!--\s*lint-ok-fim\s*-->", re.I)


def _sem_blocos_isentos(linhas: list[str]) -> tuple[list[str], list[int]]:
    """Apaga (mantendo a numeração) os trechos entre lint-ok-inicio e lint-ok-fim.

    Devolve as linhas e a lista de linhas com marcador de início sem motivo ou sem fim."""
    saida, ruins, dentro, ini = [], [], False, 0
    for i, l in enumerate(linhas, 1):
        m = _BLOCO_INI.search(l)
        if m:
            if not m.group(1).strip():
                ruins.append(i)
            dentro, ini = True, i
            saida.append("")
            continue
        if _BLOCO_FIM.search(l):
            dentro = False
            saida.append("")
            continue
        saida.append("" if dentro else l)
    if dentro:
        ruins.append(ini)
    return saida, ruins


def paragrafos_md(texto: str):
    """Gera (linha_inicial, [linhas], titulo_corrente); pula blocos de código. Cada título também sai como um
    parágrafo de uma linha, com ele mesmo como título corrente (revisão 3 de 22/12/2026, achado 5: títulos não eram
    lidos e "### … ocupação explica, …" passava)."""
    titulo, bloco, inicio, em_cerca = "", [], 0, False
    for i, linha in enumerate(texto.splitlines(), 1):
        if _CERCA.match(linha):
            em_cerca = not em_cerca
            if bloco:
                yield inicio, bloco, titulo
                bloco = []
            continue
        if em_cerca:
            continue
        m = _TITULO.match(linha)
        if m or not linha.strip():
            if bloco:
                yield inicio, bloco, titulo
                bloco = []
            if m:
                titulo = m.group(1)
                yield i, [titulo], titulo
            continue
        if not bloco:
            inicio = i
        bloco.append(linha)
    if bloco:
        yield inicio, bloco, titulo


def _checar(
    arquivo: str, inicio: int | None, linhas: list[str], cfg: dict, rotulo=None, aspas_isentam=True
) -> list[Ocorrencia]:
    oc: list[Ocorrencia] = []
    limpas = []
    for k, l in enumerate(linhas):
        m = _LINT_OK.search(l)
        if m:
            if not m.group(1).strip():
                oc.append(Ocorrencia(arquivo, rotulo or str(inicio + k), "lint_ok_sem_motivo", l.strip()[:160]))
            limpas.append(" " * len(l))
        else:
            limpas.append(l)
    original = "\n".join(linhas)
    juntas = "\n".join(limpas)
    # quebras de linha dentro do parágrafo não separam frases nem citações (mesmo comprimento: posições valem)
    plano = juntas.replace("\n", " ")
    plano = _sem_citacoes(plano, so_negadas=not aspas_isentam)
    for r in cfg["regra"]:
        for m in r["_rx"].finditer(plano):
            if any(e.search(original) for e in r["_exc"]):
                break
            pos = juntas[: m.start()].count("\n")
            num = rotulo or str(inicio + pos)
            ini = max(0, m.start() - 60)
            oc.append(Ocorrencia(arquivo, num, r["id"], plano[ini : m.end() + 60].strip()))
    return oc


def lint_md(caminho: Path, cfg: dict, raiz: Path = RAIZ) -> list[Ocorrencia]:
    rel = caminho.relative_to(raiz).as_posix()
    isentas = cfg["escopo"]["_isentas"]
    linhas_arq, ruins = _sem_blocos_isentos(caminho.read_text(encoding="utf-8").splitlines())
    oc = [Ocorrencia(rel, str(i), "lint_ok_bloco_invalido", "lint-ok-inicio sem motivo ou sem lint-ok-fim") for i in ruins]
    for inicio, linhas, titulo in paragrafos_md("\n".join(linhas_arq)):
        if titulo and isentas.search(titulo):
            continue
        aspas = not (titulo and cfg["escopo"]["_aspas_valem"].search(titulo))
        oc += _checar(rel, inicio, linhas, cfg, aspas_isentam=aspas)
    return oc


def lint_pptx(caminho: Path, cfg: dict, raiz: Path = RAIZ) -> list[Ocorrencia]:
    from pptx import Presentation

    rel = caminho.relative_to(raiz).as_posix()
    oc = []
    for n, slide in enumerate(Presentation(str(caminho)).slides, 1):
        textos = []
        for shp in slide.shapes:
            if shp.has_text_frame:
                textos.append(" ".join(p.text for p in shp.text_frame.paragraphs))
        if slide.has_notes_slide:
            textos.append(slide.notes_slide.notes_text_frame.text)
        for t in textos:
            if t.strip():
                oc += _checar(rel, None, [t], cfg, rotulo=f"slide {n}")
    return oc


def rodar(raiz: Path = RAIZ, regras: Path = REGRAS) -> list[Ocorrencia]:
    cfg = carregar_regras(regras)
    oc = []
    for p in arquivos_md(cfg, raiz):
        oc += lint_md(p, cfg, raiz)
    for a in cfg["escopo"]["pptx"]:
        p = raiz / a
        # revisão 5 (A4): deck do escopo ausente era pulado em silêncio; agora é erro
        if not p.exists():
            raise FileNotFoundError(f"{a} está no escopo do lint e não existe")
        oc += lint_pptx(p, cfg, raiz)
    return oc


def main(argv: list[str]) -> int:
    oc = rodar()
    if "--resumo" in argv:
        print(f"{len(oc)} ocorrências")
        for k, v in Counter(o.regra for o in oc).most_common():
            print(f"  {k}: {v}")
        for k, v in Counter(o.arquivo for o in oc).most_common():
            print(f"  {v:4d}  {k}")
    else:
        for o in oc:
            print(o)
    return 1 if oc else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
