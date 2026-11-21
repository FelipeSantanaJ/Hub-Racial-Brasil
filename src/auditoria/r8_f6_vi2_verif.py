"""Fase 6 (Rumo ao 8): verificação independente da VI2 (regra 3 do mestre; §5 e §13 da ficha).

Recalcula em DuckDB SQL, escrito à parte, direto dos parquets do SIM, dos microdados do Censo 2022 (lidos do zip e
registrados como tabela) e do JSON do SIDRA 9606: razões Negra ÷ Branca por nível no principal (repartição dos ignorados
por janela SQL), taxas Negra e Branca em L3, razões dos limites em L1 e L3, razão bruta e a taxa 15–29 de 2022 do EF5
R2 (contra o JSON do EF5). EP de ln R dos 3 níveis: recalculado das réplicas salvas (numpy, var amostral) + Poisson.
Saída: docs/auditoria/r8_f6_verif_vi2.csv.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_vi2_verif
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
EXT = (RAIZ / "data" / "raw" / "externos").as_posix()
SAIDA = RAIZ / "docs" / "auditoria"
Q = (SAIDA / "r8_f6_q_completude.csv").as_posix()
J = f"{EXT}/sidra_9606_censo2022_uf_cor_sexo_quinquenal.json"
MICRO = RAIZ / "data" / "raw" / "externos" / "censo_2022" / "microdados"

con = duckdb.connect()
con.sql(f"create table q as select * from read_csv('{Q}', types={{'uf': 'VARCHAR'}}) where fonte = 'SIM'")
con.sql("""create table fora as select distinct uf from q
           where recorte = 'homicidio 15-29' and ano between 2022 and 2024 and uf_acima_10""")
fora = {r[0] for r in con.sql("select uf from fora").fetchall()}

con.sql(f"""
create table ob as
select left(CODMUNRES, 2) uf, trim(SEXO) s, trim(RACACOR) rc, ESC esc, try_cast(IDADE as int) idade, right(trim(DTOBITO), 4)::int ano
from read_parquet('{EXT}/datasus/sim/parquet_f6/sim_202[234].parquet')
where (left(CAUSABAS, 3) >= 'X85' and left(CAUSABAS, 3) <= 'Y09' or left(CAUSABAS, 3) in ('Y35', 'Y36'))
  and try_cast(IDADE as int) >= 415 and try_cast(IDADE as int) <= 429""")
con.sql("""
create table h as
select uf, (idade - 415) // 5 g, case when rc = '1' then 'B' else 'N' end r,
       case when trim(esc) in ('1','2','3') then 'L1' when trim(esc) = '4' then 'L2' when trim(esc) = '5' then 'L3'
            else 'IGN' end nv, count(*) n
from ob
where uf in ('11','12','13','14','15','16','17','21','22','23','24','25','26','27','28','29','31','32','33','35',
             '41','42','43','50','51','52','53')
  and s in ('1','2') and rc in ('1','2','4') and uf not in (select uf from fora)
group by all""")
# repartição: proporção dos conhecidos em r × uf × g; sem conhecido → r × g Brasil
con.sql("""
create table conh as select r, uf, g, nv, sum(n) n from h where nv <> 'IGN' group by all""")
con.sql("""
create table prin as
with cel as (select r, uf, g, sum(n) filter (where nv <> 'IGN') k, coalesce(sum(n) filter (where nv = 'IGN'), 0) i
             from h group by all),
     nac as (select r, g, nv, sum(n) / sum(sum(n)) over (partition by r, g) p from conh group by r, g, nv),
     niv as (select unnest(['L1','L2','L3']) nv),
     grade as (select cel.*, niv.nv from cel cross join niv)
select grade.r, grade.nv,
       sum(coalesce(c.n, 0) + case when coalesce(grade.k, 0) > 0 then grade.i * coalesce(c.n, 0) / grade.k
                                   else grade.i * coalesce(nac.p, 0) end) d
from grade left join conh c using (r, uf, g, nv) left join nac using (r, g, nv)
group by all""")
con.sql("""
create table lim as
select r, case when nv = 'IGN' then 'L1' else nv end nv_baixo, case when nv = 'IGN' then 'L3' else nv end nv_alto, n
from h""")

# Censo: pessoas 15–29 Negra/Branca
fr = []
for zp in sorted(MICRO.glob("*.zip")):
    if zp.name[:2] in fora:
        continue
    z = zipfile.ZipFile(zp)
    nome = [n for n in z.namelist() if n.startswith("Pessoas_")][0]
    x = pd.read_csv(z.open(nome), sep=";", usecols=["P0110", "P0180", "P0210", "P0760"], dtype=str)
    fr.append(x[x["P0180"].isin(["04", "05", "06"]) & x["P0210"].isin(["1", "2", "4"])])
pes = pd.concat(fr, ignore_index=True)  # noqa: F841 (usado no SQL)
con.sql("""
create table pp as
select case when P0210 = '1' then 'B' else 'N' end r,
       case when trim(P0760) in ('1','2') then 'L1' when trim(P0760) in ('3','4','5') then 'L2'
            when trim(P0760) in ('6','7') then 'L3' else 'X' end nv, sum(P0110::double) p
from pes group by all""")

linhas = []


def reg(nome, pub, ind, tol, rel=False):
    dif = abs(pub - ind) / (abs(ind) if rel else 1.0)
    linhas.append({"ficha": "VI2", "numero": nome, "publicado": pub, "independente": ind,
                   "tolerancia": f"{tol:g}{' (relativa)' if rel else ''}", "dif": dif,
                   "resultado": "ok" if dif <= tol else "DIVERGE"})


def tx(sql_d: str) -> pd.DataFrame:
    return con.sql(f"""
    with d as ({sql_d}) select d.r, d.nv, d.d / 3 / pp.p * 1e5 t from d join pp using (r, nv)""").df() \
        .set_index(["r", "nv"])["t"]


t = pd.read_csv(SAIDA / "r8_f6_vi2_taxas.csv").set_index(["cenario", "nivel"])
p = tx("select r, nv, d from prin")
for n in ("L1", "L2", "L3"):
    reg(f"Razão N÷B {n}, principal", t.loc[("principal", n), "razao"], p[("N", n)] / p[("B", n)], 1e-9, rel=True)
reg("Taxa Negra L3, principal (por 100 mil/ano)", t.loc[("principal", "L3"), "taxa_negra"], p[("N", "L3")], 1e-9,
    rel=True)
reg("Taxa Branca L3, principal (por 100 mil/ano)", t.loc[("principal", "L3"), "taxa_branca"], p[("B", "L3")], 1e-9,
    rel=True)
lb = tx("select r, nv_baixo nv, sum(n) d from lim group by all")
la = tx("select r, nv_alto nv, sum(n) d from lim group by all")
for n in ("L1", "L3"):
    reg(f"Razão N÷B {n}, limite baixo", t.loc[("limite_baixo", n), "razao"], lb[("N", n)] / lb[("B", n)], 1e-9,
        rel=True)
    reg(f"Razão N÷B {n}, limite alto", t.loc[("limite_alto", n), "razao"], la[("N", n)] / la[("B", n)], 1e-9,
        rel=True)
br = con.sql("""with d as (select r, sum(n) d from h group by r), p as (select r, sum(p) p from pp group by r)
                select r, d / 3 / p * 1e5 t from d join p using (r)""").df().set_index("r")["t"]
reg("Razão N÷B bruta 15–29", t.loc[("principal", "bruta"), "razao"], br["N"] / br["B"], 1e-9, rel=True)

# EP de ln R: réplicas salvas + Poisson
R = pd.read_csv(SAIDA / "r8_f6_vi2_replicas_lnpop.csv")
for n in ("L1", "L2", "L3"):
    dif = R[f"Negra|{n}"].to_numpy() - R[f"Branca|{n}"].to_numpy()
    v = float(np.sum((dif - dif.mean()) ** 2) / (len(dif) - 1))
    d = con.sql(f"select r, d from prin where nv = '{n}'").df().set_index("r")["d"]
    reg(f"EP ln R {n}, principal", t.loc[("principal", n), "ep_log"], float(np.sqrt(1 / d["N"] + 1 / d["B"] + v)),
        1e-6)

# âncora EF5 R2 (2022, universo do EF5: UF válida, 15–29, sexo qualquer; denominador SIDRA 9606)
con.sql(f"""
create table sidra as select D4N cor, regexp_extract(D6N, '^(\\d+)')::int ini, try_cast(V as double) v
from read_json_auto('{J}') where NC = '3'""")
a = con.sql("""
with d as (select case when rc = '1' then 'B' else 'N' end r, count(*) d from ob
           where ano = 2022 and rc in ('1','2','4') and uf between '11' and '53'
             and uf in ('11','12','13','14','15','16','17','21','22','23','24','25','26','27','28','29','31','32',
                        '33','35','41','42','43','50','51','52','53') group by 1),
     p as (select case when cor = 'Branca' then 'B' else 'N' end r, sum(v) p from sidra
           where cor in ('Branca','Preta','Parda') and ini between 15 and 25 group by 1)
select r, d / p * 1e5 t from d join p using (r)""").df().set_index("r")["t"]
ef5 = json.loads((SAIDA / "r8_f5_ef5_decisao.json").read_text(encoding="utf-8"))["R2"]["nacional"]
reg("Taxa 15–29 Negra 2022 (SQL) × EF5 R2", ef5["taxa_negra_100mil"], a["N"], 1e-9, rel=True)
reg("Taxa 15–29 Branca 2022 (SQL) × EF5 R2", ef5["taxa_branca_100mil"], a["B"], 1e-9, rel=True)

out = pd.DataFrame(linhas)
out.to_csv(SAIDA / "r8_f6_verif_vi2.csv", index=False)
print(out.to_string())
print(f"{(out['resultado'] == 'ok').sum()}/{len(out)} ok")
