"""Fase 8, tarefa 8.5: texto para o Felipe colar no documento estado-atual do Project de conteúdo. Idempotente.

Escreve `docs/auditoria/r8_f8_texto_estado_atual.md`. Nada é digitado:
- "o que mudou" = parágrafos do README.md (frases aprovadas na §11 das fichas e aplicadas na 8.1), localizados
  por âncora e copiados sem edição; o script falha se uma âncora sumir ou casar com mais de um parágrafo;
- "o que ainda não pode ser dito" = o `por_que` de cada regra de `tests/frases_proibidas.toml`, os estudos
  bloqueados lidos do `docs/studies/INDICE.md` e a decisão de 21/11/2026 sobre a Fase 6.
"""

import re
import tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "r8_f8_texto_estado_atual.md"

# (tema, âncora única no README)
TEMAS = [
    ("Manchete (C1)", "**Leitura principal (revista em"),
    ("Forma da queda (B1)", "O hiato caiu cerca de 10 p.p. ao longo de 2021"),
    ("Decomposição nas duas escalas (C2)", "a parte associada é 78%"),
    ("Cotas, G1 (C3)", "o conjunto vai de −19 a +25 p.p."),
    ("Censo × PNADC, I1 (C4), e renda indígena (C5)", "o Censo 2022 e a PNAD Contínua ficam a 3,3 p.p."),
    ("Educação: SAEB, superior e Medicina (E3, E6, EF6)", "a proporção dos negros que entram em Medicina"),
]


def paragrafos(texto: str) -> list[str]:
    blocos = re.split(r"\n\s*\n", texto.replace("\r\n", "\n"))
    return [" ".join(l.strip().lstrip("> ").strip() for l in b.splitlines()).strip() for b in blocos if b.strip()]


def achar(pars: list[str], ancora: str) -> str:
    hits = list(dict.fromkeys(p for p in pars if ancora in p))  # cópias idênticas (citação no topo) contam uma vez
    if len(hits) != 1:
        raise SystemExit(f"âncora {ancora!r}: {len(hits)} parágrafos no README (esperado 1)")
    return hits[0]


def bloqueados() -> list[str]:
    idx = (RAIZ / "docs" / "studies" / "INDICE.md").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r"^\| (\S+) \| ([^|]+?) \|.*?\| ([^|]*Bloqueado[^|]*) \| \[", idx, re.M):
        out.append(f"{m.group(1)} ({m.group(3).strip()}): {m.group(2).strip()}")
    return out


def texto() -> str:
    pars = paragrafos((RAIZ / "README.md").read_text(encoding="utf-8"))
    regras = tomllib.loads((RAIZ / "tests" / "frases_proibidas.toml").read_text(encoding="utf-8"))["regra"]
    linhas = [
        "# Texto para o estado-atual do Project (Rumo ao 8, Fase 8)",
        "",
        "Gerado por `src/auditoria/r8_f8_estado_atual.py`. Bloco abaixo da linha é para colar no documento "
        "estado-atual do Project de conteúdo (fora do repositório). Os trechos citados são cópia do README.md, "
        "com as frases aprovadas pelo Felipe na §11 das fichas.",
        "",
        "---",
        "",
        "## Rumo ao 8 — o que mudou no Hub-Racial (revisão concluída na Fase 8)",
        "",
        "A revisão externa de 20/10/2026 apontou 10 defeitos; todos foram tratados (lista e números antes/depois em "
        "`docs/CHANGELOG_METODOLOGICO.md`, entrada de 25/11/2026). Daqui em diante, as frases abaixo são as versões "
        "que podem ir para peça. Cada uma vem do README e da ficha citada nela.",
        "",
    ]
    for tema, ancora in TEMAS:
        linhas += [f"**{tema}.** {achar(pars, ancora)}", ""]
    linhas += [
        "## O que ainda NÃO pode ser dito",
        "",
        *[f"- {r['por_que']}" for r in regras],
        "- Nenhum número da Fase 6 (saúde, habitação, violência) vira conteúdo até decisão do Felipe (21/11/2026).",
        "- Estudos bloqueados (não sustentam peça):",
        *[f"  - {b}" for b in bloqueados()],
        "",
        "## O que falta",
        "",
        "- Aprovação final do Felipe (gate da Fase 8) antes de qualquer publicação; depois, push e tag `v-rumo8`.",
        "- Reavaliação independente (Fase R) numa sessão nova, sem este histórico.",
        "",
    ]
    return "\n".join(linhas)


def escrever() -> bool:
    novo = texto()
    if SAIDA.exists() and SAIDA.read_bytes().decode("utf-8").replace("\r\n", "\n") == novo:
        return False
    SAIDA.write_bytes(novo.encode("utf-8"))
    return True


if __name__ == "__main__":
    print("texto alterado:", escrever())
