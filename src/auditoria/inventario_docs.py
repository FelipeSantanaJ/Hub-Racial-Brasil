"""Inventário dos documentos que o README e o PAUTAS citam, com seis indicadores separados (revisão 5, 22/12/2026,
achado A6; a versão da revisão 4 tinha uma "situação" só, e "0 pendentes" podia ser lido como auditoria concluída).

Para cada documento que cita tabelas de `data/processed` (`nome.parquet` ou `nome` entre crases):

A. **Atualizado** — o último commit do texto é posterior (data e hora, UTC) à geração (`gerado_em` do `_meta.json`) de
   todas as tabelas citadas. Antes a comparação era por dia: tabela regerada no mesmo dia, depois do texto, saía
   "em dia". Texto com mudança sem commit conta com a hora atual. Só diz que o texto mudou depois; não que conferiu.
B. **Vinculado** — o `_meta.json` de cada tabela citada descreve o arquivo que está no repositório: mesmo nome e mesmo
   número de linhas do parquet.
C. **Conferido** — o número escrito foi comparado com a tabela: (teste) algum arquivo de `tests/` cita o documento;
   ou (marca) o documento tem `<!-- conferido-contra-tabelas: AAAA-MM-DD (motivo) -->` com data igual ou posterior ao
   dia da geração da tabela mais recente. A marca é declaração de quem conferiu, não verificação automática.
D. **Gerado por código versionado** — todas as tabelas citadas têm no `_meta.json` um commit limpo (40 hex, sem
   "-modificado"). Não quer dizer que a tabela foi reexecutada de forma independente: diz que o código que a gerou
   está no git.
E. **Validado de forma independente** — todas (ou parte) das tabelas citadas foram recalculadas por outra
   implementação (`VALIDACOES_INDEPENDENTES`), DEPOIS da geração da tabela atual. Validação anterior à última geração
   não vale (ex.: `renda`, regerada em 14/11, depois da R8.1.6 de 02/11).
F. **Depende de dados inacessíveis** — o documento traz "DEPENDE DE ACESSO RESTRITO" ou cita
   `FASE_P2_pedidos_restritos`.

Nenhum indicador, nem todos juntos, é auditoria científica concluída: estimando, população, desenho e leitura só se
conferem lendo a ficha. Documentos de `docs/auditoria/` são registros datados: A não se aplica.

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

import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "INVENTARIO_DOCS.md"
FONTES = ["README.md", "conteudo/PAUTAS.md"]
PROCESSED = RAIZ / "data" / "processed"
TESTES = RAIZ / "tests"

_LINK = re.compile(r"\]\(([^)#\s]+\.md)")
_CRASE = re.compile(r"`((?:docs|conteudo)/[^`\s]+\.md)`")
_CONFERIDO = re.compile(r"<!--\s*conferido-contra-tabelas:\s*(\d{4}-\d\d-\d\d)\s*\(([^)]+)\)\s*-->")
_RESTRITO = re.compile(r"DEPENDE DE ACESSO RESTRITO|FASE_P2_pedidos_restritos")
_COMMIT_LIMPO = re.compile(r"^[0-9a-f]{40}$")
REGISTROS = "docs/auditoria/"

# Reimplementações independentes registradas: (estudo, quando a comparação foi gravada no git, UTC, tabelas cobertas).
# R8.1.6: Polars, sem o SQL do Hub; 15 estatísticas (docs/studies/R8.1.6/ficha.md; docs/auditoria/r8_reimpl_comparacao.csv,
# commit 2040a37). Só entra aqui o que tem comparação versionada.
VALIDACOES_INDEPENDENTES = [
    ("R8.1.6", "2026-11-02T17:32:51+00:00",
     {"hiato_racial", "theil_racial", "gini_por_raca", "composicao_populacao_referencia", "renda",
      "sensibilidade_hiato_populacao"}),
]

INDICADORES = {
    "A": "atualizado (texto posterior à geração das tabelas)",
    "B": "vinculado (meta descreve o parquet do repositório)",
    "C": "conferido (teste ou marca de conferência)",
    "D": "gerado por código versionado (commit limpo no meta)",
    "E": "validado por implementação independente, depois da geração",
    "F": "depende de dados inacessíveis",
}


def _rel(p: Path) -> str:
    return p.resolve().relative_to(RAIZ.resolve()).as_posix()


def _utc(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


def _fmt(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def documentos() -> list[str]:
    """Documentos .md citados pelas FONTES (links relativos ao arquivo e caminhos entre crases a partir da raiz)."""
    saida = set()
    for f in FONTES:
        fp = RAIZ / f
        t = fp.read_text(encoding="utf-8")
        cands = [fp.parent / m for m in _LINK.findall(t)] + [RAIZ / m for m in _CRASE.findall(t)]
        saida |= {_rel(p) for p in cands if p.exists()}
    return sorted(saida - set(FONTES))


def metas() -> dict[str, dict]:
    """Nome da tabela (sem .parquet) → conteúdo do `_meta.json`."""
    return {p.name[: -len(".parquet._meta.json")]: json.loads(p.read_text(encoding="utf-8"))
            for p in PROCESSED.glob("*.parquet._meta.json")}


def geracao_tabelas() -> dict[str, str]:
    """Nome da tabela → `gerado_em` (ISO, com hora) do `_meta.json`."""
    return {n: m["gerado_em"] for n, m in metas().items() if m.get("gerado_em")}


def tabelas_citadas(doc: str, geracao: dict[str, str]) -> list[str]:
    t = (RAIZ / doc).read_text(encoding="utf-8")
    nomes = set(re.findall(r"([a-z0-9_]+)\.parquet", t)) | set(re.findall(r"`([a-z0-9_]+)`", t))
    return sorted(n for n in nomes if n in geracao)


def conferido_em(doc: str) -> str:
    """Data mais recente da marca de conferência no documento ('' se não houver; o motivo é obrigatório)."""
    datas = [m.group(1) for m in _CONFERIDO.finditer((RAIZ / doc).read_text(encoding="utf-8"))]
    return max(datas) if datas else ""


def citado_em_teste(doc: str) -> bool:
    """Algum arquivo de tests/ cita o documento: o caminho, ou `studies" / "ID"` / `studies/ID/` para fichas."""
    alvos = [doc]
    m = re.fullmatch(r"docs/studies/([^/]+)/ficha\.md", doc)
    if m:
        alvos += [f'studies" / "{m.group(1)}"', f"studies/{m.group(1)}/"]
    else:
        alvos.append(f'"{Path(doc).name}"')
    textos = [p.read_text(encoding="utf-8") for p in TESTES.glob("*.py")]
    return any(a in t for a in alvos for t in textos)


def vinculado(tab: str, meta: dict) -> bool:
    p = PROCESSED / f"{tab}.parquet"
    return p.exists() and meta.get("arquivo") == p.name and meta.get("n_linhas") == pq.read_metadata(p).num_rows


def validacao_independente(tab: str, gerada_em: str) -> str:
    """Estudo que validou a tabela atual ('' se nenhum, ou se a validação é anterior à última geração)."""
    for estudo, quando, tabs in VALIDACOES_INDEPENDENTES:
        if tab in tabs and _utc(quando) >= _utc(gerada_em):
            return estudo
    return ""


def _revisto_em(doc: str) -> str:
    sujo = subprocess.run(["git", "status", "--porcelain", "--", doc], cwd=RAIZ, capture_output=True, text=True,
                          check=True).stdout.strip()
    if sujo:
        return _fmt(dt.datetime.now(dt.timezone.utc))
    r = subprocess.run(["git", "log", "-1", "--format=%cI", "--", doc], cwd=RAIZ, capture_output=True, text=True,
                       check=True).stdout.strip()
    if not r:
        raise RuntimeError(f"sem histórico no git para {doc} (clone raso?)")
    return _fmt(_utc(r))


def _sim(b: bool) -> str:
    return "sim" if b else "não"


def linhas(revisto: dict[str, str] | None = None) -> list[dict]:
    """Uma linha por documento que cita tabela. `revisto` (doc → 'AAAA-MM-DD HH:MM' UTC) evita o git (teste/CI)."""
    ms = metas()
    geracao = {n: m["gerado_em"] for n, m in ms.items() if m.get("gerado_em")}
    out = []
    for d in documentos():
        tabs = tabelas_citadas(d, geracao)
        if not tabs:
            continue
        texto = (RAIZ / d).read_text(encoding="utf-8")
        recente = max(tabs, key=lambda n: (_utc(geracao[n]), n))
        rev = revisto[d] if revisto is not None else _revisto_em(d)
        registro = d.startswith(REGISTROS)
        marca = conferido_em(d)
        teste = citado_em_teste(d)
        marca_vale = bool(marca) and marca >= geracao[recente][:10]
        validadas = [t for t in tabs if validacao_independente(t, geracao[t])]
        out.append({
            "doc": d, "n_tabelas": len(tabs), "tabela_mais_recente": recente,
            "gerada_em": _fmt(_utc(geracao[recente])), "revisto_em": rev,
            "A": "n/a (registro datado)" if registro else _sim(rev >= _fmt(_utc(geracao[recente]))),
            "B": _sim(all(vinculado(t, ms[t]) for t in tabs)),
            "C": " + ".join(x for x, ok in (("teste", teste), ("marca", marca_vale)) if ok) or "não",
            "D": _sim(all(_COMMIT_LIMPO.match((ms[t].get("codigo") or {}).get("commit", "")) for t in tabs)),
            "E": "todas" if len(validadas) == len(tabs) else (f"{len(validadas)} de {len(tabs)}" if validadas else "não"),
            "F": _sim(bool(_RESTRITO.search(texto))),
        })
    return out


def contagens(ls: list[dict]) -> dict[str, int]:
    nao_reg = [l for l in ls if not l["doc"].startswith(REGISTROS)]
    return {
        "docs": len(ls), "registros": len(ls) - len(nao_reg),
        "A": sum(l["A"] == "sim" for l in nao_reg), "A_base": len(nao_reg),
        "B": sum(l["B"] == "sim" for l in ls),
        "C": sum(l["C"] != "não" for l in ls), "C_teste": sum("teste" in l["C"] for l in ls),
        "C_marca": sum("marca" in l["C"] for l in ls),
        "D": sum(l["D"] == "sim" for l in ls),
        "E": sum(l["E"] == "todas" for l in ls), "E_parte": sum(" de " in l["E"] for l in ls),
        "F": sum(l["F"] == "sim" for l in ls),
    }


def gerar(revisto: dict[str, str] | None = None) -> str:
    ls = linhas(revisto)
    c = contagens(ls)
    cab = [
        "# Inventário dos documentos citados pelo README e pelo PAUTAS",
        "",
        "<!-- Gerado por `python -m src.auditoria.inventario_docs`; não editar à mão. -->",
        "",
        "Gerado por `src/auditoria/inventario_docs.py` (revisão 5, 22/12/2026). Seis indicadores **separados**; as",
        "definições exatas estão no início do script. Horas em UTC.",
        "",
        "> **Nenhum indicador, nem todos juntos, é auditoria científica concluída.** A e B dizem se texto e tabela estão",
        "> sincronizados; C, se alguém ou algum teste comparou o número escrito com a tabela; D, se a tabela saiu de",
        "> código versionado (não que foi reexecutada); E, se outra implementação chegou ao mesmo número depois da",
        "> última geração; F, se depende de dado que o Hub não tem. Estimando, população e leitura se conferem na ficha.",
        "",
        "| Indicador | Documentos |",
        "|---|---|",
        f"| A. {INDICADORES['A']} | {c['A']} de {c['A_base']} (os {c['registros']} registros datados de "
        f"`docs/auditoria/` ficam fora) |",
        f"| B. {INDICADORES['B']} | {c['B']} de {c['docs']} |",
        f"| C. {INDICADORES['C']} | {c['C']} de {c['docs']} (teste: {c['C_teste']}; marca: {c['C_marca']}) |",
        f"| D. {INDICADORES['D']} | {c['D']} de {c['docs']} |",
        f"| E. {INDICADORES['E']} | {c['E']} de {c['docs']} com todas as tabelas; {c['E_parte']} com parte |",
        f"| F. {INDICADORES['F']} | {c['F']} de {c['docs']} |",
        "",
        "| Documento | Tabelas | Tabela gerada por último | Gerada em | Texto revisto em | A | B | C | D | E | F |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    corpo = [f"| `{l['doc']}` | {l['n_tabelas']} | `{l['tabela_mais_recente']}` | {l['gerada_em']} | {l['revisto_em']} | "
             f"{l['A']} | {l['B']} | {l['C']} | {l['D']} | {l['E']} | {l['F']} |" for l in ls]
    return "\n".join(cab + corpo) + "\n"


def ler_revisto(texto: str) -> dict[str, str]:
    """Doc → 'revisto em' a partir do arquivo versionado (para checar sem git)."""
    return {m.group(1): m.group(2) for m in re.finditer(
        r"^\| `([^`]+)` \|[^|]+\|[^|]+\|[^|]+\| (\d{4}-\d\d-\d\d \d\d:\d\d) \|", texto, re.M)}


def main() -> int:
    if "--checar" in sys.argv:
        ok = SAIDA.exists() and SAIDA.read_text(encoding="utf-8") == gerar()
        print("INVENTARIO_DOCS.md em dia" if ok else "INVENTARIO_DOCS.md desatualizado: rode python -m src.auditoria.inventario_docs")
        return 0 if ok else 1
    SAIDA.write_text(gerar(), encoding="utf-8")
    c = contagens(linhas(ler_revisto(SAIDA.read_text(encoding="utf-8"))))
    print(f"{c['docs']} documentos; A {c['A']}/{c['A_base']}, B {c['B']}, C {c['C']}, D {c['D']}, E {c['E']}, F {c['F']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
