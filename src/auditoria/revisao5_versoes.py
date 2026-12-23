"""Revisão 5, item 9: compara os resultados entre versões publicadas (desenho em `revisao5_item9_desenho.md`).

Lê os arquivos de resultado com `git show <ref>:<caminho>` (sem checkout, sem `data/raw`), compara célula a
célula com tolerância 1e-9 e procura registro de cada mudança nas linhas de documentação acrescentadas no par.
Não altera nenhum resultado. Grava `docs/auditoria/revisao5_item9.csv` e `docs/auditoria/revisao5_item9.md`.
Uso: python -m src.auditoria.revisao5_versoes
"""
from __future__ import annotations

import csv
import io
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
A = RAIZ / "docs" / "auditoria"
CSV = A / "revisao5_item9.csv"
MD = A / "revisao5_item9.md"
GRAFO = RAIZ / "docs" / "proveniencia" / "grafo_dependencias.csv"
TOL = 1e-9
# Commits fixos: a comparação é de versões publicadas, não de refs móveis.
VERSOES = {"V0": ("baseline-20261020", "862de5f"), "V1": ("v-rumo8", "8aff781"),
           "V2": ("main em 22/12/2026", "dfe2f60"), "V3": ("PR #27 (auditoria/revisao5)", None)}
PARES = [("V0", "V1"), ("V1", "V2"), ("V2", "V3")]
PASTAS = ("data/processed", "docs/auditoria")
EXT = (".parquet", ".csv", ".json")
# Arquivos do próprio item: a V3 os acrescenta, e compará-los consigo mesmos não diz nada.
PROPRIOS = {"docs/auditoria/revisao5_item9.csv"}
META = re.compile(r"(commit|gerado|hora|timestamp|sha|data_execucao|executado_em|versao_codigo|duracao|segundos)",
                  re.I)

# Notas da revisão (minhas, 23/12/2026), escritas depois de olhar os casos em que o arquivo não é citado pelo nome
# e o registro está só no commit que o mudou. Chave = commit.
NOTAS_COMMIT: dict[str, str] = {
    "b5cf5e6": ("r25 A1: sorteio determinístico (ordem das UPAs fixada antes do Rao–Wu, hot-deck e segregação); "
                "registrado em docs/auditoria/r25_reproducao.md §A1 e PR #20. Estimativas pontuais iguais; mudam EP, "
                "IC e p. Revisão: nenhuma flag de significância mudou (colunas booleanas iguais); a única classe de "
                "decisão que mudou é a de EF7 2025T3–2026T2 Parda PPML, de 'comparáveis' para 'A maior parte fica "
                "dentro do nível', já registrada no r25. As maiores diferenças relativas são de valores perto de zero "
                "(p-valores de 1e-69, diferenças de 1e-17)."),
}
# Conferência à mão (23/12/2026) de dez arquivos "registrada" sorteados do CSV (random_state=20261223).
AMOSTRA_CONFERIDA = (
    "Sorteio de dez linhas \"registrada\" do CSV (`sample(10, random_state=20261223)`), todas do par V0→V1. Em sete "
    "(`hiato_geracao_todas`, `hiato_genero_geracao_pretaparda`, `hiato_capital_interior`, `hiato_faixa_etaria_todas`, "
    "`hiato_genero_faixa_etaria_escolaridade_todas`, `hiato_genero_todas`, `sobrequalificacao`) o arquivo está na "
    "tabela de `antes_depois_fase1.tabela.md`, que diz o que mudou. Nas outras três a citação pelo nome está num "
    "inventário ou num desenho, e o que mudou foi conferido no dado: `extremos_renda_racial` só ganhou as colunas "
    "`n_kish`, `cv` e `publicavel` (R8.3.8, CHANGELOG de 14/11); `renda_completa` ganhou `n_kish_renda` e mudou "
    "`publicavel_renda` (mesma regra); `desocupacao_por_escolaridade` tem 26 células `NaN → 0` (Desvio 75, extensão "
    "do 74). Nenhum falso \"registrada\" na amostra; o casamento por nome, sozinho, não garante que o registro "
    "explique a mudança, e por isso a conferência foi feita no dado.")
# Linhas "Antes/Depois" do CHANGELOG de 25/11 (Fase 1) conferidas contra os valores nas tags. Mapeamento meu, à mão:
# (descrição, arquivo, série exata, termo, coluna (métrica hiato_pct), versão, valor publicado no CHANGELOG, casas).
B1 = "data/processed/b1_degraus_hiato.parquet"
CONFERE_CHANGELOG = [
    ("P1 B×N degrau 2022T1, estimativa", B1, "P1 · Branca × Negra", "degrau_2022T1", "estimativa", "V0", -5.0, 1),
    ("P1 B×N degrau 2022T1, IC inferior antes", B1, "P1 · Branca × Negra", "degrau_2022T1", "ic_inferior", "V0", -6.8, 1),
    ("P1 B×N degrau 2022T1, IC superior antes", B1, "P1 · Branca × Negra", "degrau_2022T1", "ic_superior", "V0", -3.1, 1),
    ("P1 B×N degrau 2022T1, q antes", B1, "P1 · Branca × Negra", "degrau_2022T1", "p_valor_bh", "V0", 0.003, 3),
    ("P1 B×N degrau 2022T1, IC inferior depois", B1, "P1 · Branca × Negra", "degrau_2022T1", "ic_inferior_simulado",
     "V1", -9.0, 1),
    ("P1 B×N degrau 2022T1, IC superior depois", B1, "P1 · Branca × Negra", "degrau_2022T1", "ic_superior_simulado",
     "V1", -0.9, 1),
    ("P1 B×N degrau 2022T1, q depois", B1, "P1 · Branca × Negra", "degrau_2022T1", "p_valor_bh", "V1", 0.064, 3),
    ("P4 B×N degrau 2022T1, estimativa", B1, "P4 · Branca × Negra", "degrau_2022T1", "estimativa", "V0", -10.3, 1),
    ("P4 B×N degrau 2022T1, IC inferior antes", B1, "P4 · Branca × Negra", "degrau_2022T1", "ic_inferior", "V0", -16.9, 1),
    ("P4 B×N degrau 2022T1, IC superior antes", B1, "P4 · Branca × Negra", "degrau_2022T1", "ic_superior", "V0", -3.6, 1),
    ("P4 B×N degrau 2022T1, IC inferior depois", B1, "P4 · Branca × Negra", "degrau_2022T1", "ic_inferior_simulado",
     "V1", -24.8, 1),
    ("P4 B×N degrau 2022T1, IC superior depois", B1, "P4 · Branca × Negra", "degrau_2022T1", "ic_superior_simulado",
     "V1", 4.3, 1),
]
# (descrição, versão, coluna booleana, valor publicado): contagem sobre os termos degrau_*.
CONFERE_CONTAGEM = [("degraus significativos, nominal, antes", "V0", "significativo_nominal", 18),
                    ("degraus significativos, FDR, antes", "V0", "significativo_fdr", 14),
                    ("degraus significativos, nominal, depois", "V1", "significativo_nominal", 2),
                    ("degraus significativos, FDR, depois", "V1", "significativo_fdr", 0),
                    ("número de degraus", "V0", None, 54)]


def _git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, check=True).stdout


def _ref(v: str) -> str:
    return VERSOES[v][1] or "HEAD"


def arquivos(v: str) -> dict[str, str]:
    """Caminho → blob dos arquivos de resultado versionados na versão."""
    saida = {}
    for linha in _git("ls-tree", "-r", _ref(v), "--", *PASTAS).decode("utf-8").splitlines():
        info, caminho = linha.split("\t", 1)
        if caminho.endswith(EXT) and caminho not in PROPRIOS:
            saida[caminho] = info.split()[2]
    return saida


def _ler(v: str, caminho: str):
    b = _git("show", f"{_ref(v)}:{caminho}")
    if caminho.endswith(".parquet"):
        return pd.read_parquet(io.BytesIO(b))
    if caminho.endswith(".csv"):
        try:
            return pd.read_csv(io.BytesIO(b), low_memory=False)
        except (pd.errors.ParserError, UnicodeDecodeError, pd.errors.EmptyDataError):
            return b.decode("utf-8", errors="replace")
    return json.loads(b.decode("utf-8"))


def _achatar(o, prefixo="") -> dict:
    if isinstance(o, dict):
        d = {}
        for k, x in o.items():
            d.update(_achatar(x, f"{prefixo}/{k}"))
        return d
    if isinstance(o, list):
        d = {}
        for i, x in enumerate(o):
            d.update(_achatar(x, f"{prefixo}[{i}]"))
        return d
    return {prefixo: o}


def _num(x) -> bool:
    return isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, bool)


def _dif(a: float, b: float) -> tuple[bool, float, float]:
    """(diferente?, |Δ|, |Δ| relativo). NaN igual a NaN."""
    if pd.isna(a) and pd.isna(b):
        return False, 0.0, 0.0
    if pd.isna(a) or pd.isna(b):
        return True, float("inf"), float("inf")
    d = abs(float(b) - float(a))
    return d > TOL * max(1.0, abs(float(a))), d, d / abs(float(a)) if a else (0.0 if d == 0 else float("inf"))


def _comparar_json(a: dict, b: dict) -> dict:
    fa, fb = _achatar(a), _achatar(b)
    r = {"entraram": len(fb.keys() - fa.keys()), "sairam": len(fa.keys() - fb.keys()), "valores": 0,
         "diferentes": 0, "texto": 0, "meta": 0, "max_abs": 0.0, "max_rel": 0.0, "posicional": False, "exemplo": ""}
    for k in sorted(fa.keys() & fb.keys()):
        x, y = fa[k], fb[k]
        if _num(x) and _num(y):
            r["valores"] += 1
            dif, d, rel = _dif(x, y)
            if dif:
                if META.search(k):
                    r["meta"] += 1
                    continue
                r["diferentes"] += 1
                if d > r["max_abs"]:
                    r["max_abs"], r["exemplo"] = d, f"{k}: {x} → {y}"
                r["max_rel"] = max(r["max_rel"], rel)
        elif x != y:
            if META.search(k):
                r["meta"] += 1
            else:
                r["texto"] += 1
                if not r["exemplo"]:
                    r["exemplo"] = f"{k}: {str(x)[:60]} → {str(y)[:60]}"
    return r


def _booleana(s: pd.Series) -> bool:
    """Booleana, também quando tem nulo e o pandas a guarda como object."""
    if pd.api.types.is_bool_dtype(s.dtype):
        return True
    if s.dtype == object:
        x = s.dropna()
        return len(x) > 0 and x.map(lambda v: isinstance(v, (bool, np.bool_))).all()
    return False


def _chaves(a: pd.DataFrame, b: pd.DataFrame, comuns: list[str]) -> list[str]:
    ch = []
    for c in comuns:
        if META.search(c):
            continue
        ta, tb = a[c].dtype, b[c].dtype
        if pd.api.types.is_float_dtype(ta) or pd.api.types.is_float_dtype(tb):
            continue
        # booleanas são resultado (publicável, significativo), não chave: mudam com regra de supressão ou teste
        if _booleana(a[c]) or _booleana(b[c]):
            continue
        if pd.api.types.is_integer_dtype(ta) and pd.api.types.is_integer_dtype(tb):
            if a[c].nunique() > 200 or set(a[c].unique()) != set(b[c].unique()):
                continue
        ch.append(c)
    return ch


def _comparar_tabela(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    comuns = [c for c in a.columns if c in b.columns]
    r = {"entraram": len([c for c in b.columns if c not in a.columns]),
         "sairam": len([c for c in a.columns if c not in b.columns]),
         "valores": 0, "diferentes": 0, "texto": 0, "meta": 0, "max_abs": 0.0, "max_rel": 0.0,
         "posicional": False, "exemplo": "", "linhas": f"{len(a)}→{len(b)}"}
    chaves = _chaves(a, b, comuns)
    valores = [c for c in comuns if c not in chaves and not META.search(c)]
    r["meta"] = len([c for c in comuns if META.search(c) and not a[c].equals(b[c])])
    unica = bool(chaves) and not a.duplicated(chaves).any() and not b.duplicated(chaves).any()
    if unica:
        ka = a.set_index(chaves)
        kb = b.set_index(chaves)
        so_a, so_b = ka.index.difference(kb.index), kb.index.difference(ka.index)
        r["linhas_sairam"], r["linhas_entraram"] = len(so_a), len(so_b)
        idx = ka.index.intersection(kb.index)
        xa, xb = ka.loc[idx, valores], kb.loc[idx, valores]
    elif len(a) == len(b):
        r["posicional"] = True
        r["linhas_sairam"] = r["linhas_entraram"] = 0
        xa, xb = a[valores].reset_index(drop=True), b[valores].reset_index(drop=True)
        # chaves de texto viram valor na comparação por posição
        for c in chaves:
            xa_, xb_ = a[c].reset_index(drop=True), b[c].reset_index(drop=True)
            if ((xa_.astype(str) != xb_.astype(str)) & ~(xa_.isna() & xb_.isna())).any():
                r["texto"] += 1
    else:
        r["posicional"] = True
        r["linhas_sairam"] = r["linhas_entraram"] = None
        r["exemplo"] = "chave não única e número de linhas diferente: comparação célula a célula impossível"
        r["incomparavel"] = True
        return r
    for c in valores:
        sa, sb = xa[c], xb[c]
        if pd.api.types.is_numeric_dtype(sa) and pd.api.types.is_numeric_dtype(sb) \
                and not pd.api.types.is_bool_dtype(sa):
            fa, fb = sa.to_numpy(dtype=float), sb.to_numpy(dtype=float)
            nan_a, nan_b = np.isnan(fa), np.isnan(fb)
            d = np.abs(fb - fa)
            dif = np.where(nan_a & nan_b, False, np.where(nan_a | nan_b, True, d > TOL * np.maximum(1.0, np.abs(fa))))
            r["valores"] += len(fa)
            n = int(dif.sum())
            if n:
                r["diferentes"] += n
                dd = np.where(nan_a | nan_b, np.inf, d)
                dd = np.where(dif, dd, 0.0)
                i = int(np.argmax(dd))
                if dd[i] > r["max_abs"] or not r["exemplo"]:
                    r["max_abs"] = float(dd[i])
                    r["exemplo"] = f"{c}: {fa[i]:.6g} → {fb[i]:.6g}"
                with np.errstate(divide="ignore", invalid="ignore"):
                    rel = np.where(dif & (fa != 0), dd / np.abs(fa), np.where(dif, np.inf, 0.0))
                r["max_rel"] = max(r["max_rel"], float(np.nanmax(rel)))
        else:
            # nulo igual a nulo (None de um lado e NaN do outro não é mudança)
            ambos_nulos = (sa.isna().to_numpy() & sb.isna().to_numpy())
            n = int(((sa.astype(str).to_numpy() != sb.astype(str).to_numpy()) & ~ambos_nulos).sum())
            if n:
                r["texto"] += n
                if not r["exemplo"]:
                    r["exemplo"] = f"{c} (texto): {n} células"
    return r


def linhas_doc_acrescentadas(va: str, vb: str) -> str:
    """Linhas acrescentadas no par em README e docs/**/*.md: é onde o registro de uma mudança tem de estar."""
    saida = _git("diff", "-U0", _ref(va), _ref(vb), "--", "README.md", "docs/*.md", "docs/**/*.md").decode(
        "utf-8", errors="replace")
    texto, arquivo = [], ""
    for l in saida.splitlines():
        if l.startswith("+++ "):
            arquivo = l[6:]
        elif l.startswith("+") and not l.startswith("+++"):
            texto.append(f"{arquivo}\t{l[1:]}")
    return "\n".join(texto)


def _registro(caminho: str, corpus: str) -> str:
    nome = Path(caminho).name
    radical = Path(caminho).stem
    achados = []
    for l in corpus.splitlines():
        doc, txt = l.split("\t", 1)
        if nome in txt or re.search(rf"(?<![\w]){re.escape(radical)}(?![\w])", txt):
            if doc not in achados:
                achados.append(doc)
    return "; ".join(achados[:4]) + (f" (+{len(achados) - 4})" if len(achados) > 4 else "")


_DOCS_COMMIT: dict[str, list[str]] = {}


def _commits(va: str, vb: str, caminho: str) -> list[str]:
    return _git("log", "--format=%h", f"{_ref(va)}..{_ref(vb)}", "--", caminho).decode().split()


def _docs_do_commit(h: str) -> list[str]:
    """Documentos .md (README e docs/) mudados no mesmo commit: o registro genérico da mudança."""
    if h not in _DOCS_COMMIT:
        nomes = _git("show", "--name-only", "--format=", h).decode("utf-8").split()
        _DOCS_COMMIT[h] = [n for n in nomes if n.endswith(".md") and (n == "README.md" or n.startswith("docs/"))]
    return _DOCS_COMMIT[h]


def derivados() -> dict[str, list[str]]:
    d: dict[str, list[str]] = {}
    if GRAFO.exists():
        g = pd.read_csv(GRAFO)
        for o, dest in g.loc[g.tipo != "grava", ["origem", "destino"]].itertuples(index=False):
            d.setdefault(dest, []).append(o.split(" ", 1)[-1])
    return d


def comparar() -> list[dict]:
    der = derivados()
    linhas = []
    for va, vb in PARES:
        fa, fb = arquivos(va), arquivos(vb)
        corpus = linhas_doc_acrescentadas(va, vb)
        for c in sorted(fa.keys() | fb.keys()):
            base = {"par": f"{va}→{vb}", "arquivo": c, "derivados": "; ".join(sorted(set(der.get(c, []))))}
            if c not in fa or c not in fb:
                base.update(categoria="tabela nova" if c in fb else "removida", registro=_registro(c, corpus))
                linhas.append(base)
                continue
            if fa[c] == fb[c]:
                continue  # mesmo blob: igual byte a byte, não entra na tabela
            a, b = _ler(va, c), _ler(vb, c)
            if isinstance(a, pd.DataFrame) and isinstance(b, pd.DataFrame):
                r = _comparar_tabela(a, b)
            elif isinstance(a, (dict, list)) and isinstance(b, (dict, list)):
                r = _comparar_json(a, b)
            else:
                r = {"texto": int(a != b), "incomparavel": True, "exemplo": "arquivo não tabular"}
            mudou = r.get("diferentes", 0) or r.get("entraram", 0) or r.get("sairam", 0) \
                or r.get("linhas_entraram") or r.get("linhas_sairam") or r.get("texto", 0) or r.get("incomparavel")
            meta = c.endswith("._meta.json")
            reg = _registro(c.removesuffix("._meta.json") if meta else c, corpus)
            nota, commits = "", _commits(va, vb, c)
            if not mudou:
                cat = "só bytes ou metadados"
            elif meta:
                cat = "metadados do parquet"
            elif reg:
                cat = "registrada"
            elif any(_docs_do_commit(h) for h in commits):
                cat = "registrada no commit"
                reg = "; ".join(f"{h}: " + ", ".join(_docs_do_commit(h)[:3]) for h in commits if _docs_do_commit(h))
                nota = " ".join(NOTAS_COMMIT[h] for h in commits if h in NOTAS_COMMIT)
            else:
                cat = "sem registro"
            base.update({k: v for k, v in r.items() if k != "incomparavel"}, categoria=cat, registro=reg,
                        commits=" ".join(commits), nota=nota)
            linhas.append(base)
    return linhas


CAMPOS = ["par", "arquivo", "categoria", "linhas", "linhas_entraram", "linhas_sairam", "entraram", "sairam",
          "valores", "diferentes", "texto", "meta", "max_abs", "max_rel", "posicional", "exemplo", "registro",
          "commits", "derivados", "nota"]


def conferir_changelog() -> list[dict]:
    """Confere as linhas Antes/Depois da Fase 1 no CHANGELOG de 25/11 contra os valores lidos nas tags."""
    saida, cache = [], {}

    def tab(v):
        if v not in cache:
            cache[v] = _ler(v, B1)
        return cache[v]

    for desc, _, serie, termo, col, v, pub, casas in CONFERE_CHANGELOG:
        t = tab(v)
        x = t.loc[(t.serie == serie) & (t.metrica == "hiato_pct") & (t.termo == termo), col]
        val = float(x.iloc[0]) if len(x) == 1 else float("nan")
        saida.append({"linha": desc, "versao": v, "publicado": pub, "lido": val,
                      "confere": len(x) == 1 and round(val, casas) == pub})
    for desc, v, col, pub in CONFERE_CONTAGEM:
        t = tab(v)
        d = t[t.termo.str.startswith("degrau_")]
        val = len(d) if col is None else int(d[col].sum())
        saida.append({"linha": desc, "versao": v, "publicado": pub, "lido": val, "confere": val == pub})
    return saida


def _f(x) -> str:
    if isinstance(x, float):
        return f"{x:.4g}".replace(".", ",")
    return str(x)


def relatorio(linhas: list[dict], conf: list[dict]) -> str:
    d = pd.DataFrame(linhas)
    cats = ["registrada", "registrada no commit", "sem registro", "metadados do parquet", "só bytes ou metadados",
            "tabela nova", "removida"]
    o = ["# Revisão 5, item 9: comparação entre versões publicadas", "",
         "Gerado por `src/auditoria/revisao5_versoes.py`; desenho em `revisao5_item9_desenho.md`. Lista completa em "
         "`revisao5_item9.csv`. Nenhum resultado do Hub foi alterado.", "",
         "| Rótulo | Versão | Commit |", "|---|---|---|"]
    for k, (nome, h) in VERSOES.items():
        o.append(f"| {k} | {nome} | {h or 'HEAD do branch'} |")
    o += ["", "Arquivos `.parquet`, `.csv` e `.json` de `data/processed/` e `docs/auditoria/`, lidos do git. "
          f"Igual = |Δ| ≤ {TOL:g}·max(1, |valor|). Arquivos com o mesmo blob nas duas versões não entram na tabela.", "",
          "## Resumo por par", "", "| Par | " + " | ".join(cats) + " |", "|---" * (len(cats) + 1) + "|"]
    for par, g in d.groupby("par", sort=False):
        n = g.categoria.value_counts()
        o.append(f"| {par} | " + " | ".join(str(int(n.get(c, 0))) for c in cats) + " |")
    o += ["", "Categorias:", "",
          "- **registrada**: o arquivo é citado pelo nome numa linha de documentação acrescentada no par "
          "(README e `docs/**/*.md`);",
          "- **registrada no commit**: não é citado pelo nome, mas o commit que o mudou também mudou documentação; "
          "olhei os casos e a nota diz o que o registro cobre;",
          "- **sem registro**: mudou e nada o registra (defeito até explicado);",
          "- **metadados do parquet**: o `_meta.json` ao lado do parquet; segue a categoria do parquet;",
          "- **só bytes ou metadados**: blob diferente, valores iguais na tolerância.", ""]
    sem = d[d.categoria == "sem registro"]
    o += ["## Mudanças sem registro", ""]
    if sem.empty:
        o.append("Nenhuma: toda mudança numérica tem registro pelo nome ou no commit que a fez.")
    else:
        o += ["| Par | Arquivo | Exemplo |", "|---|---|---|"]
        o += [f"| {r.par} | `{r.arquivo}` | {r.exemplo} |" for r in sem.itertuples()]
    rc = d[d.categoria == "registrada no commit"]
    o += ["", "## Registradas só no commit", ""]
    for nota, g in rc.groupby(rc.nota.fillna(""), sort=False):
        o += [f"{len(g)} arquivos ({g.par.iloc[0]}), commits {', '.join(sorted(set(' '.join(g.commits).split())))}:",
              "", ", ".join(f"`{Path(a).name}`" for a in g.arquivo), "",
              f"Nota da revisão: {nota or 'sem nota (a avaliar)'}", ""]
    mm = d[d.categoria.isin(["registrada", "registrada no commit"])].copy()
    mm["mr"] = pd.to_numeric(mm.max_rel, errors="coerce")
    o += ["## Maiores mudanças registradas", "",
          "Dez maiores pela diferença relativa máxima (valores perto de zero inflam a relativa; o exemplo é a célula "
          "de maior diferença absoluta).", "", "| Par | Arquivo | Células diferentes | Máx. relativa | Exemplo |",
          "|---|---|---|---|---|"]
    for r in mm.sort_values("mr", ascending=False).head(10).itertuples():
        o.append(f"| {r.par} | `{Path(r.arquivo).name}` | {int(r.diferentes or 0)} de {int(r.valores or 0)} | "
                 f"{_f(r.mr)} | {r.exemplo} |")
    o += ["", "## Amostra conferida à mão (dez \"registrada\")", "", AMOSTRA_CONFERIDA, ""]
    o += ["## Mudanças feitas depois de ver a comparação", "",
          "Todas no script deste item, nenhuma em resultado do Hub:", "",
          "1. `_meta.json` ao lado do parquet virou categoria própria (\"metadados do parquet\"): na primeira rodada "
          "os 68 de V0→V1 caíam em \"sem registro\" porque o radical `x.parquet._meta` não casava com o nome citado.",
          "2. Categoria \"registrada no commit\" (fora do desenho): os 20 arquivos de V1→V2 regerados pelo r25 A1 não "
          "são citados pelo nome; o registro é o `r25_reproducao.md`, mudado no mesmo commit. Olhei os casos e "
          "escrevi a nota.",
          "3. Colunas booleanas (`publicavel`, `significativo_*`), também com nulo, deixaram de ser chave e passaram "
          "a valor; nulo de um lado e nulo do outro conta como igual. Antes, linhas com flag mudada sumiam da "
          "comparação, e `None` × `NaN` contava como mudança (falso positivo meu, achado em d4, d5 e EF2).",
          "4. Conferência do CHANGELOG: meu mapeamento não filtrava a métrica `hiato_pct` e usava a série por "
          "\"contém\"; corrigido, as 17 linhas conferem.",
          "5. O teste confere o relatório contra o CSV, não contra uma nova rodada do script: o script precisa das "
          "tags e do histórico completo, que o CI (clone raso) não tem.", ""]
    o += ["## Conferência do CHANGELOG de 25/11 (Fase 1)", "",
          "Linhas da tabela Antes/Depois da Fase 1 conferidas contra as tags (mapeamento de cada linha para a "
          "célula feito por mim, à mão; as linhas de G1 e c4 não foram conferidas).", "",
          "| Linha | Versão | Publicado | Lido na tag | Confere |", "|---|---|---|---|---|"]
    o += [f"| {c['linha']} | {c['versao']} | {_f(c['publicado'])} | {_f(c['lido'])} | "
          f"{'sim' if c['confere'] else 'NÃO'} |" for c in conf]
    v01 = d[(d.par == "V0→V1") & (d.categoria == "sem registro")]
    o += ["", "A frase \"todas as demais iguais (≤ 1e-9)\" fala da regeneração da Fase 1. No par V0→V1 inteiro, "
          f"{len(v01)} arquivos com mudança numérica ficam sem registro.", "",
          "## Muda conclusão?", "",
          "Não é decidido pelo script. Nas mudanças registradas pelo nome, a conclusão é a que o registro citado "
          "diz. Nas registradas só no commit, a nota acima é minha. V2→V3 (o PR #27) só acrescenta arquivos do "
          "item 8 e do rastro da etapa 5; nenhum resultado existente mudou.", ""]
    return "\n".join(o)


def gravar(linhas: list[dict]) -> None:
    with CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for l in linhas:
            l = dict(l)
            for k in ("max_abs", "max_rel"):
                if isinstance(l.get(k), float):
                    l[k] = f"{l[k]:.3g}"
            w.writerow(l)


def main() -> None:
    linhas = comparar()
    gravar(linhas)
    conf = conferir_changelog()
    MD.write_text(relatorio(linhas, conf), encoding="utf-8")
    d = pd.DataFrame(linhas)
    print(d.groupby(["par", "categoria"]).size().to_string())
    print("changelog confere:", sum(c["confere"] for c in conf), "de", len(conf))


if __name__ == "__main__":
    main()
