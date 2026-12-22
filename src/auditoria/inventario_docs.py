"""Inventário dos documentos que o README e o PAUTAS citam (revisão independente 4, melhoria 5).

Para cada documento: as tabelas de `data/processed` que ele cita (`nome.parquet` ou `nome` entre crases), a data de
geração mais recente entre elas (`gerado_em` do `_meta.json`) e a data da última revisão do texto (último commit do
documento; hoje, se ele tem mudança ainda sem commit). O documento fica **pendente** quando alguma tabela citada foi
regenerada depois da última revisão do texto: o número escrito pode ter ficado para trás (foi o caso do LIMITACOES,
achado 1 da revisão 4).

Limite: "revisado" quer dizer "o arquivo mudou", não "os números foram conferidos". O inventário aponta onde olhar;
quem confere é a revisão.

Uso:
    python -m src.auditoria.inventario_docs            # regrava docs/INVENTARIO_DOCS.md (precisa do git)
    python -m src.auditoria.inventario_docs --checar   # só compara
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "INVENTARIO_DOCS.md"
FONTES = ["README.md", "conteudo/PAUTAS.md"]
PROCESSED = RAIZ / "data" / "processed"

_LINK = re.compile(r"\]\(([^)#\s]+\.md)")
_CRASE = re.compile(r"`((?:docs|conteudo)/[^`\s]+\.md)`")


def _rel(p: Path) -> str:
    return p.resolve().relative_to(RAIZ.resolve()).as_posix()


def documentos() -> list[str]:
    """Documentos .md citados pelas FONTES (links relativos ao arquivo e caminhos entre crases a partir da raiz)."""
    saida = set()
    for f in FONTES:
        fp = RAIZ / f
        t = fp.read_text(encoding="utf-8")
        cands = [fp.parent / m for m in _LINK.findall(t)] + [RAIZ / m for m in _CRASE.findall(t)]
        saida |= {_rel(p) for p in cands if p.exists()}
    return sorted(saida - set(FONTES))


def geracao_tabelas() -> dict[str, str]:
    """Nome da tabela (sem .parquet) → data de geração (AAAA-MM-DD) do `_meta.json`."""
    out = {}
    for p in PROCESSED.glob("*.parquet._meta.json"):
        g = json.loads(p.read_text(encoding="utf-8")).get("gerado_em", "")
        if g:
            out[p.name[: -len(".parquet._meta.json")]] = g[:10]
    return out


def tabelas_citadas(doc: str, geracao: dict[str, str]) -> list[str]:
    t = (RAIZ / doc).read_text(encoding="utf-8")
    nomes = set(re.findall(r"([a-z0-9_]+)\.parquet", t)) | set(re.findall(r"`([a-z0-9_]+)`", t))
    return sorted(n for n in nomes if n in geracao)


def _revisto_em(doc: str) -> str:
    sujo = subprocess.run(["git", "status", "--porcelain", "--", doc], cwd=RAIZ, capture_output=True, text=True,
                          check=True).stdout.strip()
    if sujo:
        return dt.date.today().isoformat()
    r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", doc], cwd=RAIZ, capture_output=True, text=True,
                       check=True).stdout.strip()
    if not r:
        raise RuntimeError(f"sem histórico no git para {doc} (clone raso?)")
    return r


def linhas(revisto: dict[str, str] | None = None) -> list[dict]:
    """Uma linha por documento que cita tabela. `revisto` (doc → data) evita o git (usado no teste)."""
    geracao = geracao_tabelas()
    out = []
    for d in documentos():
        tabs = tabelas_citadas(d, geracao)
        if not tabs:
            continue
        mais_recente = max(tabs, key=lambda n: (geracao[n], n))
        rev = revisto[d] if revisto is not None else _revisto_em(d)
        out.append({"doc": d, "n_tabelas": len(tabs), "tabela_mais_recente": mais_recente,
                    "gerada_em": geracao[mais_recente], "revisto_em": rev,
                    "situacao": "em dia" if geracao[mais_recente] <= rev else "pendente"})
    return out


def gerar(revisto: dict[str, str] | None = None) -> str:
    ls = linhas(revisto)
    pend = [l for l in ls if l["situacao"] == "pendente"]
    cab = [
        "# Inventário dos documentos citados pelo README e pelo PAUTAS",
        "",
        "<!-- Gerado por `python -m src.auditoria.inventario_docs`; não editar à mão. -->",
        "",
        "Gerado por `src/auditoria/inventario_docs.py` (revisão independente 4, melhoria 5). **Pendente** = alguma tabela",
        "citada foi regenerada depois da última mudança do texto; o número escrito pode ter ficado para trás. \"Revisto\"",
        "quer dizer que o arquivo mudou, não que os números foram conferidos.",
        "",
        f"{len(ls)} documentos citam tabelas; {len(pend)} pendentes.",
        "",
        "| Documento | Tabelas citadas | Tabela gerada por último | Gerada em | Texto revisto em | Situação |",
        "|---|---|---|---|---|---|",
    ]
    corpo = [f"| `{l['doc']}` | {l['n_tabelas']} | `{l['tabela_mais_recente']}` | {l['gerada_em']} | {l['revisto_em']} | "
             f"{l['situacao']} |" for l in ls]
    return "\n".join(cab + corpo) + "\n"


def ler_revisto(texto: str) -> dict[str, str]:
    """Doc → 'revisto em' a partir do arquivo versionado (para checar sem git)."""
    return {m.group(1): m.group(2) for m in re.finditer(r"^\| `([^`]+)` \|[^|]+\|[^|]+\|[^|]+\| (\d{4}-\d\d-\d\d) \|",
                                                         texto, re.M)}


def main() -> int:
    if "--checar" in sys.argv:
        ok = SAIDA.exists() and SAIDA.read_text(encoding="utf-8") == gerar()
        print("INVENTARIO_DOCS.md em dia" if ok else "INVENTARIO_DOCS.md desatualizado: rode python -m src.auditoria.inventario_docs")
        return 0 if ok else 1
    SAIDA.write_text(gerar(), encoding="utf-8")
    t = SAIDA.read_text(encoding="utf-8")
    print(t.splitlines()[8])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
