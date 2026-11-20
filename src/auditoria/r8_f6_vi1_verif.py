"""Fase 6 (Rumo ao 8): verificação independente da VI1 (regra 3 do mestre).

Recalcula em DuckDB SQL, escrito à parte, direto dos parquets do SIM, do JSON do SIDRA 9606 e da PNADC: TP Negra e
Branca 2022 (homicídio, todas as idades), R_b, R_as, R_asu, EP de ln R_asu, limite R_asu (+ 100% dos Y10–Y34), R_asu
15–29, taxa Y35 Negra e Branca 2022–2024 (Brasil), taxa bruta 15–29 Negra e Branca no universo do EF5 (contra o
publicado no EF5 R2) e R_as (iii) 2022 com denominador PNADC. As UFs fora saem da completude da VI0 lida aqui em SQL;
a faixa etária do SIDRA sai do número inicial do rótulo. Saída: docs/auditoria/r8_f6_verif_vi1.csv.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_vi1_verif
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
EXT = (RAIZ / "data" / "raw" / "externos").as_posix()
SAIDA = RAIZ / "docs" / "auditoria"
J = f"{EXT}/sidra_9606_censo2022_uf_cor_sexo_quinquenal.json"
PN = (RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet").as_posix() + "/ano=2022/trimestre=*/*.parquet"
Q = (SAIDA / "r8_f6_q_completude.csv").as_posix()
Z = 1.959963984540054

IDADE_SQL = """case when length(trim(IDADE)) = 3 and left(trim(IDADE), 1) in ('0','1','2','3') then 0
                    when try_cast(IDADE as int) >= 400 and try_cast(IDADE as int) < 600
                         then try_cast(IDADE as int) - 400 end"""
CAUSA_SQL = """case when left(CAUSABAS, 3) = 'Y35' then 'L'
                    when left(CAUSABAS, 3) between 'X85' and 'Y09' or left(CAUSABAS, 3) = 'Y36' then 'H'
                    when left(CAUSABAS, 3) between 'Y10' and 'Y34' then 'I' end"""

con = duckdb.connect()
con.sql(f"""
create table ob as
select cast(right(trim(DTOBITO), 4) as int) ano, left(CODMUNRES, 2) uf, trim(SEXO) s,
       case when trim(RACACOR) = '1' then 'B' when trim(RACACOR) in ('2','4') then 'N' end r,
       {CAUSA_SQL} c, ({IDADE_SQL}) idade
from read_parquet(['{EXT}/datasus/sim/parquet_f6/sim_2022.parquet', '{EXT}/datasus/sim/parquet_f6/sim_2023.parquet',
                   '{EXT}/datasus/sim/parquet_f6/sim_2024.parquet'])
where ({CAUSA_SQL}) is not null and left(CODMUNRES, 2) between '11' and '53'""")
con.sql(f"""
create table sidra as
select NC, D1C uf, D4N cor, case D5N when 'Homens' then '1' else '2' end s,
       least(regexp_extract(D6N, '^(\\d+)')::int // 5, 16) a, try_cast(V as double) v
from read_json_auto('{J}') where NC in ('1', '3')""")
con.sql("create table w as select a, s, sum(v) w from sidra where NC = '1' and cor = 'Total' group by all")
con.sql("""create table popr as
select uf, a, s, case when cor = 'Branca' then 'B' else 'N' end r, sum(v) p
from sidra where NC = '3' and cor in ('Branca','Preta','Parda') group by all""")
con.sql("create table popt as select uf, a, s, sum(v) wt from sidra where NC = '3' and cor = 'Total' group by all")
con.sql(f"create table q as select * from read_csv('{Q}', types={{'uf': 'VARCHAR'}}) where fonte = 'SIM'")

linhas = []


def reg(nome, pub, ind, tol, rel=False):
    dif = abs(pub - ind) / (abs(ind) if rel else 1.0)
    linhas.append({"ficha": "VI1", "numero": nome, "publicado": pub, "independente": ind,
                   "tolerancia": f"{tol:g}{' (relativa)' if rel else ''}", "dif": dif,
                   "resultado": "ok" if dif <= tol else "DIVERGE"})


def fora(recorte: str, anos: str) -> str:
    return f"(select uf from q where recorte = '{recorte}' and ano in ({anos}) and uf_acima_10)"


def base(causas: str, recorte: str, amin: int = 0, amax: int = 16) -> None:
    con.sql(f"""create or replace table b as
    select uf, r, s, least(idade // 5, 16) a from ob
    where ano = 2022 and c in ({causas}) and s in ('1','2') and idade is not null and r is not null
      and least(idade // 5, 16) between {amin} and {amax} and uf not in {fora(recorte, '2022')}""")
    con.sql(f"create or replace table uf_ok as select distinct uf from popt where uf not in {fora(recorte, '2022')}")
    con.sql(f"create or replace table faixa as select {amin} lo, {amax} hi")


def tp_as() -> pd.DataFrame:
    return con.sql("""
    with d as (select r, a, s, count(*) d from b group by all),
         p as (select r, a, s, sum(p) p from popr where uf in (select uf from uf_ok)
               and a between (select lo from faixa) and (select hi from faixa) group by all),
         ww as (select * from w where a between (select lo from faixa) and (select hi from faixa))
    select p.r, sum(ww.w * coalesce(d.d, 0) / p.p) / sum(ww.w) * 1e5 tp,
           sum(ww.w * ww.w * coalesce(d.d, 0) / (p.p * p.p)) / (sum(ww.w) * sum(ww.w)) * 1e10 var_tp,
           sum(coalesce(d.d, 0)) dd, sum(p.p) pp
    from p join ww using (a, s) left join d using (r, a, s) group by p.r""").df().set_index("r")


def r_asu() -> tuple[float, float]:
    x = con.sql("""
    with d as (select uf, r, a, s, count(*) d from b group by all),
         e as (select t.uf, t.a, t.s, t.wt, p.r, p.p from popt t join popr p using (uf, a, s)
               where t.uf in (select uf from uf_ok) and t.a between (select lo from faixa) and (select hi from faixa))
    select e.r, sum(e.wt * coalesce(d.d, 0) / e.p) tp, sum(e.wt * e.wt * coalesce(d.d, 0) / (e.p * e.p)) v
    from e left join d using (uf, r, a, s) group by e.r""").df().set_index("r")
    rz = x.loc["N", "tp"] / x.loc["B", "tp"]
    ep = np.sqrt(x.loc["N", "v"] / x.loc["N", "tp"] ** 2 + x.loc["B", "v"] / x.loc["B", "tp"] ** 2)
    return float(rz), float(ep)


p = pd.read_csv(SAIDA / "r8_f6_vi1_principal.csv").set_index("regra_id")
# ------------------------------------------------------------------ homicídio, todas as idades
base("'H', 'L'", "homicidio")
t = tp_as()
P = p.loc["homicidio"]
reg("TP Negra 2022, homicídio (por 100 mil)", P["tp_negra"], t.loc["N", "tp"], 1e-9, rel=True)
reg("TP Branca 2022, homicídio (por 100 mil)", P["tp_branca"], t.loc["B", "tp"], 1e-9, rel=True)
reg("R_b Negra÷Branca 2022, homicídio", P["r_b"],
    (t.loc["N", "dd"] / t.loc["N", "pp"]) / (t.loc["B", "dd"] / t.loc["B", "pp"]), 1e-9)
reg("R_as Negra÷Branca 2022, homicídio", P["r_as"], t.loc["N", "tp"] / t.loc["B", "tp"], 1e-9)
rz, ep = r_asu()
reg("R_asu Negra÷Branca 2022, homicídio", P["r_asu"], rz, 1e-9)
reg("EP de ln R_asu 2022, homicídio", P["ep_log_r_asu"], ep, 1e-6)
reg("IC inferior R_asu 2022, homicídio", P["r_asu_ic_inf"], rz * np.exp(-Z * ep), 1e-6)
base("'H', 'L', 'I'", "homicidio")
rz, ep = r_asu()
reg("Limite R_asu (+100% Y10–Y34) 2022", P["lim_r_asu"], rz, 1e-9)
reg("Limite R_asu IC superior 2022", P["lim_r_asu_ic_sup"], rz * np.exp(Z * ep), 1e-6)
# ------------------------------------------------------------------ 15–29
base("'H', 'L'", "homicidio 15-29", 3, 5)
rz, _ = r_asu()
reg("R_asu Negra÷Branca 2022, homicídio 15–29", p.loc["homicidio 15-29", "r_asu"], rz, 1e-9)
t = tp_as()
reg("R_as Negra÷Branca 2022, homicídio 15–29", p.loc["homicidio 15-29", "r_as"],
    t.loc["N", "tp"] / t.loc["B", "tp"], 1e-9)

# ------------------------------------------------------------------ Y35 2022–2024 (todas as idades/sexos válidos)
y = pd.read_csv(SAIDA / "r8_f6_vi1_y35_taxas.csv").set_index(["regiao", "raca"])
x = con.sql(f"""
with o as (select r, count(*) n from ob where c = 'L' and s in ('1','2') and idade is not null and r is not null
           and uf not in {fora('intervencao legal Y35', '2022, 2023, 2024')} group by r),
     pp as (select r, sum(p) p from popr where uf not in {fora('intervencao legal Y35', '2022, 2023, 2024')} group by r)
select r, n, p, n / 3.0 / p * 1e5 taxa from o join pp using (r)""").df().set_index("r")
reg("Taxa Y35 Negra 2022–2024, Brasil (por 100 mil/ano)", y.loc[("Brasil", "Negra"), "taxa_anual_100mil"],
    x.loc["N", "taxa"], 1e-9, rel=True)
reg("Taxa Y35 Branca 2022–2024, Brasil (por 100 mil/ano)", y.loc[("Brasil", "Branca"), "taxa_anual_100mil"],
    x.loc["B", "taxa"], 1e-9, rel=True)

# ------------------------------------------------------------------ âncora EF5 R2 (universo do EF5: sexo qualquer)
ef5 = json.loads((SAIDA / "r8_f5_ef5_decisao.json").read_text(encoding="utf-8"))["R2"]["nacional"]
anc = json.loads((SAIDA / "r8_f6_vi1_ancora_ef5.json").read_text(encoding="utf-8"))
x = con.sql("""
with o as (select r, count(*) n from ob where ano = 2022 and c in ('H', 'L') and idade between 15 and 29
           and r is not null group by r),
     pp as (select r, sum(p) p from popr where a between 3 and 5 group by r)
select r, n / p * 1e5 taxa from o join pp using (r)""").df().set_index("r")
reg("Taxa bruta 15–29 Negra 2022 (VI1, universo EF5) × EF5 R2", anc["ef5_taxa_negra"], ef5["taxa_negra_100mil"],
    1e-9, rel=True)
reg("Taxa bruta 15–29 Branca 2022 (VI1, universo EF5) × EF5 R2", anc["ef5_taxa_branca"], ef5["taxa_branca_100mil"],
    1e-9, rel=True)
reg("Taxa bruta 15–29 Negra 2022 (SQL) × EF5 R2", x.loc["N", "taxa"], ef5["taxa_negra_100mil"], 1e-9, rel=True)
reg("Taxa bruta 15–29 Branca 2022 (SQL) × EF5 R2", x.loc["B", "taxa"], ef5["taxa_branca_100mil"], 1e-9, rel=True)

# ------------------------------------------------------------------ série (iii), 2022, denominador PNADC
s = pd.read_csv(SAIDA / "r8_f6_vi1_serie_pnadc.csv").set_index("ano")
base("'H', 'L'", "homicidio")
k = con.sql(f"select count(distinct trimestre) k from read_parquet('{PN}', hive_partitioning = 1)").fetchone()[0]
con.sql(f"""
create or replace table pn as
select case when V2010 = '1' then 'B' else 'N' end r, least(V2009::int // 5, 16) a, V2007 s, sum(V1028) / {k} p
from read_parquet('{PN}', hive_partitioning = 1)
where V2010 in ('1','2','4') and V2007 in ('1','2') and V2009 is not null
  and UF not in {fora('homicidio', '2022')} group by all""")
x = con.sql("""
with d as (select r, a, s, count(*) d from b group by all)
select pn.r, sum(w.w * coalesce(d.d, 0) / pn.p) / sum(w.w) tp
from pn join w using (a, s) left join d using (r, a, s) group by pn.r""").df().set_index("r")
reg("R_as (iii) 2022, homicídio, denominador PNADC", s.loc[2022, "r_as"], x.loc["N", "tp"] / x.loc["B", "tp"], 1e-9)

v = pd.DataFrame(linhas)
v.to_csv(SAIDA / "r8_f6_verif_vi1.csv", index=False)
print(v.to_string())
print(f"{(v['resultado'] == 'ok').sum()}/{len(v)} ok")
