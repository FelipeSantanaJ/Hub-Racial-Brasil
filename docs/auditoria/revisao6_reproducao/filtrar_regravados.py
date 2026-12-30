import os, sys
from pathlib import Path
import pandas as pd
d = Path("docs/auditoria/revisao6_reproducao")
t0 = (d/"insumos_copiados.csv").stat().st_mtime
c = pd.read_csv(d/"comparacao.csv", sep=None, engine="python")
print(c.columns.tolist(), len(c))
c["regravado"] = [Path(a).exists() and Path(a).stat().st_mtime > t0 for a in c["arquivo"]]
f = c[c.regravado | ~c.classe.isin(["igual_bytes"])]
print(f.groupby(["classe","regravado"]).size())
print(f[~f.regravado][["arquivo","classe"]].to_string())
f.drop(columns="regravado").to_csv(d/"comparacao_regravados.csv", index=False, sep=",")
print(f[f.classe!="so_metadado"][["arquivo","classe","nota"]].to_string())
