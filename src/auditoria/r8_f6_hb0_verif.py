"""Fase 6 (Rumo ao 8): verificação independente do HB0 em DuckDB SQL (regra 3; §13 da ficha).

O principal (r8_f6_hb0.py) lê o Censo em pandas; aqui cada CSV é extraído para uma pasta temporária e agregado em SQL,
com a concordância calculada por GROUP BY domicílio (o principal usa mapeamento em pandas). PNADC também em SQL.
Saída: docs/auditoria/r8_f6_verif_hb0.csv.

Uso: .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_hb0_verif [pasta_temporaria]
(sem a pasta, usa uma temporária que é apagada no fim)
"""
from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

import duckdb
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
CENSO = RAIZ / "data" / "raw" / "externos" / "censo_2022" / "microdados"
V1 = RAIZ / "data" / "raw" / "pnadc_anual_visita1" / "parquet"
AUD = RAIZ / "docs" / "auditoria"
TOL = 1e-9
GRP = "case P0210 when '1' then 'B' when '2' then 'N' when '4' then 'N' when '3' then 'A' when '5' then 'I' end"


def main(tmp: Path) -> None:
    tot = dict(w=0.0, w_ii=0.0, wr=0.0, wr_imp=0.0, d_ap=0.0, d_imp=0.0, c_ok=0.0, c_base=0.0)
    for zp in sorted(CENSO.glob("*.zip")):
        z = zipfile.ZipFile(zp)
        pasta = tmp / zp.stem
        pasta.mkdir(parents=True, exist_ok=True)
        for n in z.namelist():
            if n.startswith(("Pessoas_", "Domicilios_")):
                z.extract(n, pasta)
        dcsv = next(pasta.glob("Domicilios_*.csv")).as_posix()
        pcsv = next(pasta.glob("Pessoas_*.csv")).as_posix()
        con = duckdb.connect()
        con.sql(f"""create view d as select D0100, cast(D0110 as double) wd, MD0250 from
                    read_csv('{dcsv}', delim=';', header=true, all_varchar=true) where D0130 = '01'""")
        con.sql(f"""create view p as select P0100, cast(P0110 as double) wp, P0170, P0210, MP0210 from
                    read_csv('{pcsv}', delim=';', header=true, all_varchar=true) where P0100 in (select D0100 from d)""")
        r = con.sql("""select sum(wp), sum(wp) filter (where P0210 = '9' or MP0210 = '1'),
                              sum(wp) filter (where P0170 = '01'), sum(wp) filter (where P0170 = '01' and MP0210 = '1')
                       from p""").fetchone()
        dm = con.sql("select sum(wd) filter (where MD0250 <> '9'), sum(wd) filter (where MD0250 = '1') from d").fetchone()
        cc = con.sql(f"""
            with g as (select P0100, P0170, {GRP} grp from p),
                 rr as (select P0100, grp gr from g where P0170 = '01' and grp is not null),
                 agg as (select g.P0100, bool_and(g.grp = rr.gr) filter (where g.grp is not null) ok
                         from g join rr using (P0100) group by g.P0100)
            select sum(d.wd) filter (where agg.ok), sum(d.wd) from agg join d on d.D0100 = agg.P0100""").fetchone()
        con.close()
        shutil.rmtree(pasta)
        for k, v in zip(("w", "w_ii", "wr", "wr_imp", "d_ap", "d_imp", "c_ok", "c_base"), (*r, *dm, *cc)):
            tot[k] += v or 0.0
        print(zp.name, flush=True)

    c = pd.read_csv(AUD / "r8_f6_hb0_censo_uf.csv", dtype={"uf": str}).set_index("uf").loc["BR"]
    mk = pd.read_csv(AUD / "r8_f6_hb0_censo_marcas.csv", dtype={"uf": str})
    pn = pd.read_csv(AUD / "r8_f6_hb0_pnadc.csv", dtype={"uf": str})
    v = []

    def reg(nome, p, i):
        v.append({"ficha": "HB0", "numero": nome, "publicado": p, "independente": i, "dif": abs(p - i),
                  "tolerancia": TOL, "resultado": "ok" if abs(p - i) <= TOL else "FALHA"})

    reg("Censo, % cor ignorada ou imputada (pessoas, Brasil)", c["pct_ign_ou_imp"], 100 * tot["w_ii"] / tot["w"])
    reg("Censo, % cor imputada entre responsáveis (Brasil)", c["pct_resp_imp"], 100 * tot["wr_imp"] / tot["wr"])
    reg("Censo, % imputado em D0250 (DPPO, Brasil)",
        mk[(mk.marca == "MD0250") & (mk.uf == "BR")]["pct_imputado"].iloc[0], 100 * tot["d_imp"] / tot["d_ap"])
    reg("Censo, % domicílios concordantes (grupo, Brasil)", c["pct_conc_grupo"], 100 * tot["c_ok"] / tot["c_base"])
    for ano in (2016, 2025):
        i = duckdb.sql(f"""select 100 * sum(V1032) filter (where coalesce(cast(V2010 as varchar), '') not in
                           ('1','2','3','4','5')) / sum(V1032)
                           from read_parquet('{(V1 / f'ano={ano}').as_posix()}/*.parquet')""").fetchone()[0]
        reg(f"PNADC Visita 1 {ano}, % cor ignorada (Brasil)",
            pn[(pn.ano == ano) & (pn.uf == "BR")]["pct_ign"].iloc[0], i)
    out = pd.DataFrame(v)
    out.to_csv(AUD / "r8_f6_verif_hb0.csv", index=False)
    print(out.to_string())
    print(f"{(out.resultado == 'ok').sum()}/{len(out)} ok")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(Path(sys.argv[1]))
    else:  # sem argumento, pasta temporária própria (roteiro de reprodução; r25 A6)
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            main(Path(tmp))
