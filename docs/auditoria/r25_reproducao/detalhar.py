"""Detalha as diferenças de tabelas entre HEAD e o clone. Uso (no clone): python detalhar.py <arq.parquet> ..."""
import io, subprocess, sys
import numpy as np
import pandas as pd

for f in sys.argv[1:]:
    rd = pd.read_parquet if f.endswith(".parquet") else (lambda x: pd.read_csv(x, sep=None, engine="python"))
    a = rd(io.BytesIO(subprocess.run(["git", "show", f"HEAD:{f}"], capture_output=True).stdout))
    b = rd(f)
    log = subprocess.run(["git", "log", "-1", "--format=%h %ad %s", "--date=short", "--", f], capture_output=True, text=True, encoding="utf-8").stdout.strip()
    print(f"\n=== {f}  {a.shape}→{b.shape}\n  último commit do arquivo: {log}")
    print("  colunas só no novo:", sorted(set(b.columns) - set(a.columns)), " só no velho:", sorted(set(a.columns) - set(b.columns)))
    com = [c for c in a.columns if c in b.columns]
    chave = [c for c in com if not pd.api.types.is_float_dtype(a[c])]
    a2 = a[com].astype({c: str for c in chave}).sort_values(chave).reset_index(drop=True)
    b2 = b[com].astype({c: str for c in chave}).sort_values(chave).reset_index(drop=True)
    if len(a2) != len(b2):
        continue
    for c in com:
        if c in chave:
            n = (a2[c] != b2[c]).sum()
            if n: print(f"  {c}: {n} linhas de texto diferentes; ex.: {a2.loc[a2[c]!=b2[c], c].head(3).tolist()} → {b2.loc[a2[c]!=b2[c], c].head(3).tolist()}")
        else:
            x, y = a2[c].to_numpy(float), b2[c].to_numpy(float)
            nan = np.isnan(x) != np.isnan(y)
            d = np.abs(x - y); d[np.isnan(d)] = 0
            if nan.any() or d.max() > 1e-9:
                i = int(np.argmax(d))
                print(f"  {c}: NaN trocado em {nan.sum()} linhas; maior dif abs {d.max():.3g} (velho {x[i]:.6g} novo {y[i]:.6g}); linhas >1e-9: {(d>1e-9).sum()}")
