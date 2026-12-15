"""Compara os arquivos versionados que mudaram no clone limpo com a versão do git (HEAD), tolerância 1e-9.
Uso (de dentro do clone): python comparar.py [prefixo ...]  → comparacao.csv na pasta deste script.
Classes: igual_bytes (git não acusa), igual_1e9 (conteúdo igual dentro da tolerância), so_metadado (_meta.json:
só gerado_em/commit/hash de insumos), DIFERENTE, novo (não versionado), ilegivel."""
import io, json, subprocess, sys
from pathlib import Path

import numpy as np
import pandas as pd

TOL = 1e-9
pref = sys.argv[1:] or ["data/processed", "docs"]
saida = Path(__file__).with_name("comparacao.csv")


def git(*a, binario=False):
    r = subprocess.run(["git", *a], capture_output=True)
    return r.stdout if binario else r.stdout.decode("utf-8", "replace")


def ler(b: bytes, nome: str):
    if nome.endswith(".parquet"):
        return pd.read_parquet(io.BytesIO(b))
    if nome.endswith(".csv"):
        return pd.read_csv(io.BytesIO(b), sep=None, engine="python")
    return None


def iguais(a: pd.DataFrame, b: pd.DataFrame) -> tuple[bool, str]:
    if a.shape != b.shape or list(a.columns) != list(b.columns):
        return False, f"forma {a.shape}→{b.shape}"
    chave = [c for c in a.columns if not pd.api.types.is_float_dtype(a[c])]
    if chave:
        a = a.astype({c: str for c in chave}).sort_values(chave, kind="stable").reset_index(drop=True)
        b = b.astype({c: str for c in chave}).sort_values(chave, kind="stable").reset_index(drop=True)
    pior = 0.0
    for c in a.columns:
        x, y = a[c], b[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            x, y = x.to_numpy(float), y.to_numpy(float)
            nan = np.isnan(x) & np.isnan(y)
            d = np.abs(x - y) / np.maximum(1.0, np.abs(x))
            d = np.where(nan, 0, d)
            if np.isnan(d).any():
                return False, f"{c}: ausente diferente"
            pior = max(pior, float(d.max()) if len(d) else 0.0)
        elif not x.astype(str).equals(y.astype(str)):
            return False, f"{c}: texto diferente"
    return pior <= TOL, f"pior dif rel {pior:.2e}"


linhas = []
mod = [l[3:] for l in git("status", "--porcelain", "--", *pref).splitlines() if l[:2].strip() in ("M",)]
nov = [l[3:] for l in git("status", "--porcelain", "--untracked-files=all", "--", *pref).splitlines() if l.startswith("??")]
todos = git("ls-files", "--", *pref).splitlines()
for f in todos:
    if f not in mod:
        linhas.append((f, "igual_bytes", ""))
for f in mod:
    novo, velho = Path(f).read_bytes(), git("show", f"HEAD:{f}", binario=True)
    try:
        if f.endswith("_meta.json"):
            a, b = json.loads(velho), json.loads(novo)
            for d in (a, b):
                d.pop("gerado_em", None); d.get("codigo", {}).pop("commit", None)
                if isinstance(d.get("insumos"), dict):
                    d["insumos"].pop("hash", None); d["insumos"].pop("n_arquivos", None)
            dif = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
            linhas.append((f, "so_metadado" if a == b else "DIFERENTE", "chaves: " + ",".join(dif)))
            continue
        a, b = ler(velho, f), ler(novo, f)
        if a is None:
            linhas.append((f, "DIFERENTE", "binário/texto não tabular"))
            continue
        ok, nota = iguais(a, b)
        linhas.append((f, "igual_1e9" if ok else "DIFERENTE", nota))
    except Exception as e:  # noqa: BLE001
        linhas.append((f, "ilegivel", str(e)[:120]))
for f in nov:
    linhas.append((f, "novo", ""))
df = pd.DataFrame(linhas, columns=["arquivo", "classe", "nota"])
df.to_csv(saida, index=False, encoding="utf-8")
print(df.classe.value_counts().to_string())
print(df[df.classe.isin(["DIFERENTE", "ilegivel"])].to_string(index=False, max_colwidth=90))
