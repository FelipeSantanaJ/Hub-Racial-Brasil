"""Fase 6 (Rumo ao 8): verificação independente da SA3 (regra 3 do mestre).

Lê o .txt da PNS 2019 em DuckDB (cada linha como texto, `substr` pelas posições do input SAS, extraídas aqui com outra
expressão regular) e recalcula em SQL: A1–A3 Negra e Branca 2019 e Δ_p de A1 (1e-9). EP de Δ_p de A1 por segunda
implementação da linearização (totais por UPA com pandas `groupby`, variância entre UPAs no estrato; 1e-6). Âncoras:
tabelas SIDRA 4756/5061/7573 (API do IBGE) contra `r8_f6_sa3_ancoras_calc.csv` (0,05 p.p.).
Saída: docs/auditoria/r8_f6_verif_sa3.csv.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_sa3_verif
"""
from __future__ import annotations

import json
import re
import urllib.request
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PNS = RAIZ / "data" / "raw" / "externos" / "pns" / "2019"
SAIDA = RAIZ / "docs" / "auditoria"
TMP = RAIZ / "data" / "raw" / "externos" / "pns" / "_verif_sa3"

linhas = []


def reg(nome, pub, ind, tol):
    dif = abs(pub - ind)
    linhas.append({"ficha": "SA3", "numero": nome, "publicado": pub, "independente": ind, "tolerancia": f"{tol:g}",
                   "dif": dif, "resultado": "ok" if dif <= tol else "DIVERGE"})


# ------------------------------------------------------------------ posições (regex própria sobre o input SAS)
zd = zipfile.ZipFile(next(PNS.glob("Dicionario_e_input_*.zip")))
sas = zd.read(next(n for n in zd.namelist() if n.lower().endswith(".sas"))).decode("latin-1")
pos = {m[1]: (int(m[0]), int(m[2])) for m in re.findall(r"@(\d+)\s+([A-Z0-9_]+)\s+\$?(\d+)\.", sas)}

TMP.mkdir(exist_ok=True)
txt = TMP / "PNS_2019.txt"
if not txt.exists():
    zp = zipfile.ZipFile(next(PNS.glob("PNS_*.zip")))
    txt.write_bytes(zp.read(next(n for n in zp.namelist() if n.lower().endswith(".txt"))))


def s(v):
    a, n = pos[v]
    return f"trim(substr(l, {a}, {n}))"


con = duckdb.connect()
con.sql(f"""create table p as
select {s('V0001')} uf, {s('V0024')} est, {s('UPA_PNS')} upa, {s('C006')} sexo, try_cast({s('C008')} as int) idade,
       {s('C009')} cor, {s('M001')} m001, try_cast({s('V00281')} as double) w1, try_cast({s('V00291')} as double) ws,
       {s('N001')} n001, {s('J01101')} j, {s('I00102')} i
from read_csv('{txt.as_posix()}', columns = {{'l': 'VARCHAR'}}, header = false, delim = '{chr(1)}', quote = '',
              encoding = 'latin-1')""")
con.sql("""create table u as
select 'A1' a, uf, est, upa, sexo, idade, cor, ws w, (n001 in ('4','5'))::double y from p
 where idade >= 18 and m001 = '1' and ws is not null and n001 in ('1','2','3','4','5')
union all
select 'A2', uf, est, upa, sexo, idade, cor, w1, (j = '1')::double from p
 where idade >= 18 and w1 is not null and j in ('1','2','3','4','5')
union all
select 'A3', uf, est, upa, sexo, idade, cor, w1, (i = '1')::double from p
 where idade >= 18 and w1 is not null and i in ('1','2')""")
con.sql("""create table u2 as select *, case when cor = '1' then 'B' when cor in ('2','4') then 'N' end g,
  case when idade < 30 then 1 when idade < 40 then 2 when idade < 50 then 3 when idade < 60 then 4 when idade < 70 then 5
       else 6 end f from u""")
pt = con.sql("select a, g, sum(w * y) / sum(w) p from u2 where g is not null group by all").df()
dp = con.sql("""
with c as (select f, sexo, uf, sum(w) wt, sum(w * y) filter (where g = 'N') / sum(w) filter (where g = 'N') pn,
                  sum(w * y) filter (where g = 'B') / sum(w) filter (where g = 'B') pb
           from u2 where a = 'A1' group by all)
select sum(wt * (pn - pb)) / sum(wt) from c where pn is not null and pb is not null""").fetchone()[0]

r = pd.read_csv(SAIDA / "r8_f6_sa3_resultados.csv")
r = r[(r.ano == 2019) & (r.raca == "Negra") & (r.padronizacao == "idade x sexo x UF")].set_index("A")
for a in ("A1", "A2", "A3"):
    reg(f"{a} Negra 2019", r.at[a, "p_a"], pt[(pt.a == a) & (pt.g == "N")].p.iloc[0], 1e-9)
    reg(f"{a} Branca 2019", r.at[a, "p_b"], pt[(pt.a == a) & (pt.g == "B")].p.iloc[0], 1e-9)
reg("A1 Δ_p 2019 (idade x sexo x UF)", r.at["A1", "delta_p"], dp, 1e-9)

# ------------------------------------------------------------------ EP de Δ_p (A1) por totais de UPA em pandas
x = con.sql("select * from u2 where a = 'A1'").df()
x["cel"] = x["f"].astype(str) + "|" + x["sexo"] + "|" + x["uf"]
c = x.groupby("cel").apply(lambda d: pd.Series({
    "wt": d.w.sum(), "XN": d.w[d.g == "N"].sum(), "XB": d.w[d.g == "B"].sum(),
    "pN": (d.w * d.y)[d.g == "N"].sum() / d.w[d.g == "N"].sum() if (d.g == "N").any() else np.nan,
    "pB": (d.w * d.y)[d.g == "B"].sum() / d.w[d.g == "B"].sum() if (d.g == "B").any() else np.nan}))
c = c.dropna()
c["wn"] = c.wt / c.wt.sum()
x = x.join(c, on="cel", how="left")
x["z"] = 0.0
mN, mB = (x.g == "N") & x.wn.notna(), (x.g == "B") & x.wn.notna()
x.loc[mN, "z"] = x.wn * x.w * (x.y - x.pN) / x.XN
x.loc[mB, "z"] = -x.wn * x.w * (x.y - x.pB) / x.XB
t = x.groupby(["est", "upa"]).z.sum().reset_index()
g = t.groupby("est").z.agg(["count", "mean"])
t = t.join(g, on="est")
uni = t["count"] == 1
t.loc[uni, "mean"] = t.z.mean()  # mesma política do módulo para estrato de UPA única
fat = np.where(uni, 1.0, t["count"] / (t["count"] - 1).clip(lower=1))
ep = float(np.sqrt((fat * (t.z - t["mean"]) ** 2).sum()))
reg("EP de Δ_p A1 2019", r.at["A1", "ep_p"], ep, 1e-6)

# ------------------------------------------------------------------ âncoras SIDRA (0,05 p.p.)
calc = pd.read_csv(SAIDA / "r8_f6_sa3_ancoras_calc.csv")
SID = {"4756/4738 autoavaliação boa ou muito boa (18+)": (4756, 4738),
       "5061/5362 consultou médico em 12 meses (todas as idades)": (5061, 5362),
       "7573/10908 plano de saúde médico (todas as idades)": (7573, 10908)}
COR = {"Total": 95251, "Branca": 2776, "Preta": 2777, "Parda": 2779}
copia = {}
for nome, (tab, var) in SID.items():
    for ano in sorted(calc[calc.tabela == nome].ano.unique()):
        url = (f"https://servicodados.ibge.gov.br/api/v3/agregados/{tab}/periodos/{ano}/variaveis/{var}"
               f"?localidades=N1[all]&classificacao=86[all]|1[6795]")
        js = json.loads(urllib.request.urlopen(url, timeout=120).read().decode("utf-8"))
        copia[f"{tab}/{var}/{ano}"] = js
        res = js[0]["resultados"]
        for cor, cid in COR.items():
            v = next(float(rr["series"][0]["serie"][str(ano)]) for rr in res
                     if any(str(cid) in cl["categoria"] for cl in rr["classificacoes"] if cl["id"] == "86"))
            mine = calc[(calc.tabela == nome) & (calc.ano == ano) & (calc.cor == cor)].pct.iloc[0]
            reg(f"SIDRA {nome} {ano} {cor}", round(mine, 6), v, 0.05)
(SAIDA / "r8_f6_sa3_sidra.json").write_text(json.dumps(copia, ensure_ascii=False, indent=1), encoding="utf-8")

v = pd.DataFrame(linhas)
v.to_csv(SAIDA / "r8_f6_verif_sa3.csv", index=False)
print(v[["numero", "publicado", "independente", "dif", "resultado"]].to_string())
