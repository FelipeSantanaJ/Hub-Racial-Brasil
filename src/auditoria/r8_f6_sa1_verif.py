"""Fase 6 (Rumo ao 8): verificação independente da SA1 (regra 3 do mestre).

Recalcula em DuckDB SQL, escrito à parte, direto dos parquets do SIM, do JSON do SIDRA 9606 e dos parquets da PNADC:
TP Negra e Branca 2022 (todas), R_b, R_as, R_asu (todas), R_asu circulatórias, EP de ln R_asu (todas); na série (iii),
R_as 2019 (SQL) e seu EP com a linearização reescrita em pandas (somas por UPA). A faixa etária do SIDRA sai do número
inicial do rótulo (o principal usa a ordem das categorias). Saída: docs/auditoria/r8_f6_verif_sa1.csv.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_sa1_verif
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
EXT = (RAIZ / "data" / "raw" / "externos").as_posix()
SAIDA = RAIZ / "docs" / "auditoria"
J = f"{EXT}/sidra_9606_censo2022_uf_cor_sexo_quinquenal.json"
PN = (RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet").as_posix() + "/ano=2019/trimestre=*/*.parquet"

IDADE_SQL = """case when length(trim(IDADE)) = 3 and left(trim(IDADE), 1) in ('0','1','2','3') then 0
                    when try_cast(IDADE as int) >= 400 and try_cast(IDADE as int) < 600
                         then try_cast(IDADE as int) - 400 end"""


def preparar(ano: int, ufs_fora: tuple[str, ...]) -> None:
    fora = ",".join(f"'{u}'" for u in ufs_fora)
    con.sql(f"""
    create or replace table ob as
    select left(CODMUNRES, 2) uf, trim(SEXO) s,
           case when trim(RACACOR) = '1' then 'B' when trim(RACACOR) in ('2','4') then 'N' end r,
           left(CAUSABAS, 3) cb, least(({IDADE_SQL}) // 5, 16) a
    from read_parquet('{EXT}/datasus/sim/parquet_f6/sim_{ano}.parquet')
    where trim(SEXO) in ('1','2') and ({IDADE_SQL}) is not null and left(CODMUNRES, 2) not in ({fora})
      and left(CODMUNRES, 2) between '11' and '53'""")


con = duckdb.connect()
con.sql(f"""
create table sidra as
select NC, D1C uf, D4N cor, case D5N when 'Homens' then '1' else '2' end s,
       least(regexp_extract(D6N, '^(\\d+)')::int // 5, 16) a, try_cast(V as double) v
from read_json_auto('{J}') where NC in ('1', '3')""")
con.sql("""create table w as select a, s, sum(v) w from sidra where NC = '1' and cor = 'Total' group by all""")
con.sql("""create table popr as
select uf, a, s, case when cor = 'Branca' then 'B' else 'N' end r, sum(v) p
from sidra where NC = '3' and cor in ('Branca','Preta','Parda') group by all""")
con.sql("""create table popt as select uf, a, s, sum(v) wt from sidra where NC = '3' and cor = 'Total' group by all""")

linhas = []


def reg(nome, pub, ind, tol, rel=False):
    dif = abs(pub - ind) / (abs(ind) if rel else 1.0)
    linhas.append({"ficha": "SA1", "numero": nome, "publicado": pub, "independente": ind,
                   "tolerancia": f"{tol:g}{' (relativa)' if rel else ''}", "dif": dif,
                   "resultado": "ok" if dif <= tol else "DIVERGE"})


def tp_as(filtro: str) -> pd.DataFrame:
    return con.sql(f"""
    with d as (select r, a, s, count(*) d from ob where r is not null and {filtro} group by all),
         p as (select r, a, s, sum(p) p from popr where uf not in (select distinct uf from fora) group by all)
    select p.r, sum(w.w * coalesce(d.d, 0) / p.p) / sum(w.w) * 1e5 tp,
           sum(w.w * w.w * coalesce(d.d, 0) / (p.p * p.p)) / (sum(w.w) * sum(w.w)) * 1e10 var_tp,
           sum(coalesce(d.d, 0)) dd, sum(p.p) pp
    from p join w using (a, s) left join d using (r, a, s) group by p.r order by p.r""").df().set_index("r")


def r_asu(filtro: str) -> tuple[float, float]:
    x = con.sql(f"""
    with d as (select uf, r, a, s, count(*) d from ob where r is not null and {filtro} group by all),
         e as (select t.uf, t.a, t.s, t.wt, p.r, p.p from popt t join popr p using (uf, a, s)
               where t.uf not in (select distinct uf from fora))
    select e.r, sum(e.wt * coalesce(d.d, 0) / e.p) tp, sum(e.wt * e.wt * coalesce(d.d, 0) / (e.p * e.p)) v
    from e left join d using (uf, r, a, s) group by e.r""").df().set_index("r")
    rz = x.loc["N", "tp"] / x.loc["B", "tp"]
    ep = np.sqrt(x.loc["N", "v"] / x.loc["N", "tp"] ** 2 + x.loc["B", "v"] / x.loc["B", "tp"] ** 2)
    return float(rz), float(ep)


# ---------------------------------------------------------------- 2022 (ES fora pela SA0 em todas e circulatórias)
preparar(2022, ("32",))
con.sql("create or replace table fora as select '32' uf")
p = pd.read_csv(SAIDA / "r8_f6_sa1_principal.csv").set_index("grupo")
t = tp_as("true")
reg("TP Negra 2022, todas (por 100 mil)", p.loc["todas", "tp_negra"], t.loc["N", "tp"], 1e-9, rel=True)
reg("TP Branca 2022, todas (por 100 mil)", p.loc["todas", "tp_branca"], t.loc["B", "tp"], 1e-9, rel=True)
rb = (t.loc["N", "dd"] / t.loc["N", "pp"]) / (t.loc["B", "dd"] / t.loc["B", "pp"])
reg("R_b Negra÷Branca 2022, todas", p.loc["todas", "r_b"], rb, 1e-9)
reg("R_as Negra÷Branca 2022, todas", p.loc["todas", "r_as"], t.loc["N", "tp"] / t.loc["B", "tp"], 1e-9)
ep_as = np.sqrt(t.loc["N", "var_tp"] / t.loc["N", "tp"] ** 2 + t.loc["B", "var_tp"] / t.loc["B", "tp"] ** 2)
lo_as = t.loc["N", "tp"] / t.loc["B", "tp"] * np.exp(-1.959963984540054 * ep_as)
reg("R_as IC inferior 2022, todas", p.loc["todas", "r_as_ic_inf"], lo_as, 1e-6)
rz, ep = r_asu("true")
reg("R_asu Negra÷Branca 2022, todas", p.loc["todas", "r_asu"], rz, 1e-9)
reg("EP de ln R_asu 2022, todas", p.loc["todas", "ep_log_r_asu"], ep, 1e-6)
rz, _ = r_asu("cb between 'I00' and 'I99'")
reg("R_asu Negra÷Branca 2022, circulatórias", p.loc["circulatorias", "r_asu"], rz, 1e-9)
# externas: sem UF fora
con.sql("create or replace table fora as select '00' uf")
preparar(2022, ("00",))
rz, _ = r_asu("cb between 'V01' and 'Y98'")
reg("R_asu Negra÷Branca 2022, externas (sem UF fora)", p.loc["externas", "r_asu"], rz, 1e-9)

# ---------------------------------------------------------------- série (iii), 2019 (AL e ES fora pela SA0)
s = pd.read_csv(SAIDA / "r8_f6_sa1_serie_pnadc.csv").set_index("ano")
preparar(2019, ("27", "32"))
con.sql(f"""
create or replace table pn as
select Estrato e, UPA u, case when V2010 = '1' then 'B' else 'N' end r, least(V2009::int // 5, 16) a, V2007 s,
       V1028 / 4.0 z
from read_parquet('{PN}', hive_partitioning = 1)
where V2010 in ('1','2','4') and V2007 in ('1','2') and V2009 is not null and UF not in ('27','32')""")
x = con.sql("""
with d as (select r, a, s, count(*) d from ob where r is not null group by all),
     p as (select r, a, s, sum(z) p from pn group by all)
select p.r, p.a, p.s, p.p, coalesce(d.d, 0) d, w.w / (select sum(w) from w) w
from p join w using (a, s) left join d using (r, a, s) order by p.r, p.a, p.s""").df()
tp = x.assign(t=x["w"] * x["d"] / x["p"]).groupby("r")["t"].sum()
reg("R_as (iii) 2019, denominador PNADC", s.loc[2019, "r_as"], tp["N"] / tp["B"], 1e-9)

# EP: linearização reescrita (somas por UPA, centradas na média do estrato, fator n_h/(n_h−1))
up = con.sql("select e, u, r, a, s, sum(z) z from pn group by all").df()
x["g"] = np.where(x["r"] == "N", -x["w"] * x["d"] / x["p"] ** 2 / tp["N"], x["w"] * x["d"] / x["p"] ** 2 / tp["B"])
up = up.merge(x[["r", "a", "s", "g"]], on=["r", "a", "s"])
up["gz"] = up["g"] * up["z"]
tu = up.groupby(["e", "u"], as_index=False)["gz"].sum()
nh = tu.groupby("e")["gz"].transform("size")
dev = tu["gz"] - tu.groupby("e")["gz"].transform("mean")
assert (nh > 1).all(), "estrato com UPA única: tratar à parte"
var_pop = float(((nh / (nh - 1)) * dev ** 2).sum())
var_poi = sum(float((x[x["r"] == k]["w"] ** 2 * x[x["r"] == k]["d"] / x[x["r"] == k]["p"] ** 2).sum()) / tp[k] ** 2
              for k in ("N", "B"))
reg("EP de ln R_as (iii) 2019 (Poisson + linearização)", s.loc[2019, "ep_log"], np.sqrt(var_pop + var_poi), 1e-6)

# ---------------------------------------------------------------- TabNet/DATASUS (tolerância 0)
# Consulta em 20/11/2026: tabcgi.exe?sim/cnv/obt10uf.def, Linha = Cor/raça, Óbitos p/Residênc, obtuf22.dbf, todas
# as UFs e categorias (formato prn). Valores copiados da resposta (cópia em docs/auditoria/r8_f6_sa1_tabnet_2022.txt).
TABNET_2022 = {"1": 787363, "2": 131005, "3": 9261, "4": 582469, "5": 5343, "ign": 28825, "total": 1544266}
c = con.sql(f"""select case when trim(RACACOR) in ('1','2','3','4','5') then trim(RACACOR) else 'ign' end k, count(*) n
               from read_parquet('{EXT}/datasus/sim/parquet_f6/sim_2022.parquet') group by 1""").df().set_index("k")["n"]
c["total"] = c.sum()
nomes = {"1": "Branca", "2": "Preta", "3": "Amarela", "4": "Parda", "5": "Indígena", "ign": "ignorada", "total": "total"}
for k, n in TABNET_2022.items():
    reg(f"Óbitos 2022 por residência, {nomes[k]} (SIM parquet × TabNet)", float(c[k]), float(n), 0)

v = pd.DataFrame(linhas)
v.to_csv(SAIDA / "r8_f6_verif_sa1.csv", index=False)
print(v.to_string())
print(f"{(v['resultado'] == 'ok').sum()}/{len(v)} ok")
