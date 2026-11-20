"""Fase 6 (Rumo ao 8): verificação independente da SA2 (regra 3 do mestre).

Recalcula em DuckDB SQL, escrito à parte, direto dos parquets do SIM/SINASC e do CSV de completude da SA0: TMI Negra e
Branca 2023+24 (raça do RN), razão N ÷ B e EP do log; RMM N ÷ B 2022–24; % 7+ consultas Negra e Branca 2024; diferença
padronizada (UF × idade da mãe) de 7+ consultas 2024 e seu EP. Saída: docs/auditoria/r8_f6_verif_sa2.csv.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_sa2_verif
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DS = (RAIZ / "data" / "raw" / "externos" / "datasus").as_posix()
SAIDA = RAIZ / "docs" / "auditoria"
Q = (SAIDA / "r8_f6_q_completude.csv").as_posix()

con = duckdb.connect()
con.sql(f"""create table fora as
select fonte, recorte, ano::int ano, lpad(uf::varchar, 2, '0') uf from read_csv_auto('{Q}', all_varchar = true)
where uf_acima_10 = 'True'""")
con.sql(f"""create table sim as
select substr(DTOBITO, 5, 4)::int ano, left(CODMUNRES, 2) uf, trim(RACACOR) r, trim(IDADE) i, trim(SEXO) s,
       left(CAUSABAS, 3) c3
from read_parquet('{DS}/sim/parquet_f6/sim_*.parquet')
where left(CODMUNRES, 2) in ('11','12','13','14','15','16','17','21','22','23','24','25','26','27','28','29',
                             '31','32','33','35','41','42','43','50','51','52','53')""")
con.sql(f"""create table nv as
select substr(DTNASC, 5, 4)::int ano, left(CODMUNRES, 2) uf, trim(RACACOR) rn, trim(RACACORMAE) m,
       try_cast(IDADEMAE as int) im, trim(CONSULTAS) cs
from read_parquet('{DS}/sinasc/parquet_f6/sinasc_*.parquet')
where left(CODMUNRES, 2) in ('11','12','13','14','15','16','17','21','22','23','24','25','26','27','28','29',
                             '31','32','33','35','41','42','43','50','51','52','53')""")

linhas = []


def reg(nome, pub, ind, tol):
    dif = abs(pub - ind)
    linhas.append({"ficha": "SA2", "numero": nome, "publicado": pub, "independente": ind, "tolerancia": f"{tol:g}",
                   "dif": dif, "resultado": "ok" if dif <= tol else "DIVERGE"})


def grupo(col):
    return f"case when {col} = '1' then 'B' when {col} in ('2', '4') then 'N' end"


# ------------------------------------------------------------------------------------- TMI 2023+24 (RN)
tmi = con.sql(f"""
with ex as (select distinct ano, uf from fora where (fonte = 'SIM' and recorte = '<1 ano')
                                               or (fonte = 'SINASC' and recorte = 'recem-nascido')),
o as (select {grupo('r')} g, count(*) d from sim
      where ano in (2023, 2024) and length(i) = 3
        and (left(i, 1) in ('0', '1', '3') or (left(i, 1) = '2' and try_cast(substr(i, 2, 2) as int) is not null))
        and (ano, uf) not in (select (ano, uf) from ex) group by 1),
n as (select {grupo('rn')} g, count(*) nv from nv
      where ano in (2023, 2024) and (ano, uf) not in (select (ano, uf) from ex) group by 1)
select o.g, d, nv, 1000.0 * d / nv t from o join n using (g) where o.g is not null""").df().set_index("g")
# ------------------------------------------------------------------------------------- RMM 2022–24
rmm = con.sql(f"""
with ex as (select distinct ano, uf from fora where (fonte = 'SIM' and recorte = 'materno')
                                               or (fonte = 'SINASC' and recorte = 'mae')),
o as (select {grupo('r')} g, count(*) d from sim
      where ano between 2022 and 2024 and s = '2' and try_cast(i as int) between 410 and 449
        and (c3 between 'O00' and 'O95' or c3 in ('O98', 'O99'))
        and (ano, uf) not in (select (ano, uf) from ex) group by 1),
n as (select {grupo('m')} g, count(*) nv from nv
      where ano between 2022 and 2024 and (ano, uf) not in (select (ano, uf) from ex) group by 1)
select o.g, d, nv, d * 1.0 / nv t from o join n using (g) where o.g is not null""").df().set_index("g")
# ------------------------------------------------------------------------------------- pré-natal 2024
con.sql(f"""create table pn as
with ex as (select distinct ano, uf from fora where fonte = 'SINASC' and recorte = 'mae'),
b as (select uf, case when im < 20 then 'a' when im <= 34 then 'b' else 'c' end f, {grupo('m')} g, cs
      from nv where ano = 2024 and im is not null and im <> 99 and (ano, uf) not in (select (ano, uf) from ex))
select * from b""")
bruto = con.sql("""select g, sum((cs = '4')::int) * 1.0 / count(*) p from pn
                   where cs in ('1','2','3','4') and g is not null group by g""").df().set_index("g")["p"]
pad = con.sql("""
with w as (select uf, f, count(*) w from pn group by all),
c as (select uf, f, g, sum((cs = '4')::int) * 1.0 / count(*) p, count(*) n from pn
      where cs in ('1','2','3','4') and g is not null group by all),
e as (select w.uf, w.f, w.w, cn.p pn, cn.n nn, cb.p pb, cb.n nb
      from w join c cn on cn.uf = w.uf and cn.f = w.f and cn.g = 'N' join c cb on cb.uf = w.uf and cb.f = w.f and cb.g = 'B')
select sum(w * (pn - pb)) / sum(w) d,
       sqrt(sum(w * w * (pn * (1 - pn) / nn + pb * (1 - pb) / nb))) / sum(w) ep from e""").fetchone()

# ------------------------------------------------------------------------------------- comparação
t = pd.read_csv(SAIDA / "r8_f6_sa2_tmi.csv")
t = t[(t["denominador"] == "RN") & (t["componente"] == "infantil")].set_index("raca")
reg("TMI Negra 2023+24 (RN, por mil)", t.at["Negra", "taxa"], tmi.at["N", "t"], 1e-9)
reg("TMI Branca 2023+24 (RN, por mil)", t.at["Branca", "taxa"], tmi.at["B", "t"], 1e-9)
reg("TMI razão N/B 2023+24", t.at["Negra", "razao"], tmi.at["N", "t"] / tmi.at["B", "t"], 1e-9)
reg("EP ln razão TMI", t.at["Negra", "ep_ln"], (1 / tmi.at["N", "d"] + 1 / tmi.at["B", "d"]) ** 0.5, 1e-6)
r = pd.read_csv(SAIDA / "r8_f6_sa2_rmm.csv")
r = r[(r["definicao"] == "principal") & (r["periodo"] == "2022-24") & (r["nivel"] == "Brasil")].set_index("raca")
reg("RMM razão N/B 2022-24", r.at["Negra", "razao_razao"], rmm.at["N", "t"] / rmm.at["B", "t"], 1e-9)
reg("RMM Negra 2022-24 (por 100 mil)", r.at["Negra", "taxa"], 1e5 * rmm.at["N", "t"], 1e-9)
p = pd.read_csv(SAIDA / "r8_f6_sa2_prenatal.csv")
p = p[(p["indicador"] == "7+ consultas") & (p["padronizacao"] == "UF x idade")].iloc[0]
reg("% 7+ consultas Negra 2024", p["p_N"], bruto["N"], 1e-9)
reg("% 7+ consultas Branca 2024", p["p_B"], bruto["B"], 1e-9)
reg("Dif. padronizada 7+ N-B 2024 (UF x idade)", p["pad"], pad[0], 1e-9)
reg("EP dif. padronizada 7+ 2024", p["ep_pad"], pad[1], 1e-6)

# ---------------------------------------------------------------- TabNet/DATASUS (tolerância 0)
# Consulta em 20/11/2026 (POST, formato prn): sinasc/cnv/nvuf.def (Linha Cor/raça, Nascim p/resid.mãe, nvuf23/24.dbf) e
# sim/cnv/inf10uf.def (Linha Cor/raça, Óbitos p/Residênc, infuf23/24.dbf), todas as UFs e categorias. Valores copiados
# da resposta (cópia em docs/auditoria/r8_f6_sa2_tabnet.txt). Chaves: código de cor; "ign" = vazio/fora de 1–5.
TABNET = {("NV", 2023): {"1": 840050, "2": 196325, "3": 11956, "4": 1413640, "5": 29623, "ign": 45982, "total": 2537576},
          ("NV", 2024): {"1": 789924, "2": 190023, "3": 10920, "4": 1333485, "5": 29143, "ign": 35830, "total": 2389325},
          ("<1 ano", 2023): {"1": 12187, "2": 1049, "3": 46, "4": 16012, "5": 766, "ign": 1957, "total": 32017},
          ("<1 ano", 2024): {"1": 11527, "2": 1043, "3": 38, "4": 15055, "5": 712, "ign": 1645, "total": 30020}}
cont = {}
for a in (2023, 2024):
    cont[("NV", a)] = dict(con.sql(f"""
        select case when coalesce(trim(RACACOR), '') in ('1','2','3','4','5') then trim(RACACOR) else 'ign' end, count(*)
        from read_parquet('{DS}/sinasc/parquet_f6/sinasc_{a}.parquet') group by 1""").fetchall())
    cont[("<1 ano", a)] = dict(con.sql(f"""
        select case when coalesce(trim(RACACOR), '') in ('1','2','3','4','5') then trim(RACACOR) else 'ign' end, count(*)
        from read_parquet('{DS}/sim/parquet_f6/sim_{a}.parquet')
        where length(trim(IDADE)) = 3 and left(trim(IDADE), 1) in ('0','1','2','3') group by 1""").fetchall())
nome_cor = {"1": "Branca", "2": "Preta", "3": "Amarela", "4": "Parda", "5": "Indígena", "ign": "ignorada", "total": "total"}
for (fonte, a), tn in TABNET.items():
    c = cont[(fonte, a)]
    c["total"] = sum(c.values())
    for k, n in tn.items():
        reg(f"{'Nascidos vivos (RN)' if fonte == 'NV' else 'Óbitos < 1 ano'} {a}, {nome_cor[k]} (parquet × TabNet)",
            float(c.get(k, 0)), float(n), 0)

v = pd.DataFrame(linhas)
arq = SAIDA / "r8_f6_verif_sa2.csv"
v.to_csv(arq, index=False)
print(v[["numero", "publicado", "independente", "dif", "resultado"]].to_string())
