"""Filtra comparacao.csv aos arquivos regravados pelos passos (data de modificação depois do arquivo de referência).
Uso (da raiz do clone, depois de comparar.py): python docs/auditoria/revisao6_reproducao/filtrar_regravados.py [referência]
Referência padrão: insumos_copiados.csv desta pasta; noutra máquina, use um arquivo criado logo antes dos passos.
Saída: comparacao_regravados.csv nesta pasta."""
import os, sys
from pathlib import Path
import pandas as pd
d = Path("docs/auditoria/revisao6_reproducao")
t0 = Path(sys.argv[1] if len(sys.argv) > 1 else d/"insumos_copiados.csv").stat().st_mtime
c = pd.read_csv(d/"comparacao.csv", sep=None, engine="python")
print(c.columns.tolist(), len(c))
c["regravado"] = [Path(a).exists() and Path(a).stat().st_mtime > t0 for a in c["arquivo"]]
f = c[c.regravado | ~c.classe.isin(["igual_bytes"])]
print(f.groupby(["classe","regravado"]).size())
print(f[~f.regravado][["arquivo","classe"]].to_string())
f.drop(columns="regravado").to_csv(d/"comparacao_regravados.csv", index=False, sep=",")
print(f[f.classe!="so_metadado"][["arquivo","classe","nota"]].to_string())
