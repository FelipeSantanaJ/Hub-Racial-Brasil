"""Fase 6 (Rumo ao 8): ficha HB0 — qualidade do campo raça na PNADC Visita 1 e na amostra pública do Censo 2022.

Leituras fixadas na §13 da ficha (commit f3306d5). Nenhum indicador de habitação por raça. Censo lido em pandas direto
do zip (só as colunas da §13); a verificação (r8_f6_hb0_verif.py) refaz em DuckDB SQL.
Saídas: docs/auditoria/r8_f6_hb0_{censo_uf,censo_marcas,pnadc}.csv.

Uso: .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_hb0
"""
from __future__ import annotations

import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
CENSO = RAIZ / "data" / "raw" / "externos" / "censo_2022" / "microdados"
V1 = RAIZ / "data" / "raw" / "pnadc_anual_visita1" / "parquet"
AUD = RAIZ / "docs" / "auditoria"
MARCAS = ["MD0190", "MD0210", "MD0240", "MD0250", "MD0260", "MD0270", "MD0280", "MD0300", "MD0310"]
GRUPO = {"1": "B", "2": "N", "4": "N", "3": "A", "5": "I"}


def _concordancia(pid: pd.Series, resp: pd.Series, cor: pd.Series, w_dom: pd.Series, grupo: bool) -> tuple[float, float]:
    """Soma dos pesos de domicílios concordantes e de todos os domicílios com responsável de cor declarada."""
    c = cor.map(GRUPO) if grupo else cor.where(cor.isin(list("12345")))
    df = pd.DataFrame({"d": pid.to_numpy(), "c": c.to_numpy(), "r": resp.to_numpy()})
    rc = df[df["r"]].drop_duplicates("d").set_index("d")["c"].dropna()
    dec = df[df["c"].notna()]
    disc = dec[dec["c"].to_numpy() != dec["d"].map(rc).to_numpy()]
    disc = set(disc.loc[disc["d"].isin(rc.index), "d"])
    w = w_dom.reindex(rc.index)
    return float(w[~rc.index.isin(disc)].sum()), float(w.sum())


def censo_uf(zp: Path) -> tuple[dict, dict]:
    z = zipfile.ZipFile(zp)
    uf = zp.name[:2]
    nd = next(n for n in z.namelist() if n.startswith("Domicilios_"))
    npes = next(n for n in z.namelist() if n.startswith("Pessoas_"))
    dom = pd.read_csv(z.open(nd), sep=";", usecols=["D0100", "D0110", "D0130"] + MARCAS, dtype=str)
    dom["D0110"] = dom["D0110"].astype(float)
    dppo = dom[dom["D0130"] == "01"].set_index("D0100")
    marcas = {"uf": uf, "dom_dppo": len(dppo), "w_dppo": dppo["D0110"].sum()}
    for m in MARCAS:
        ap = dppo[m] != "9"
        marcas[f"{m}_w_aplic"] = dppo.loc[ap, "D0110"].sum()
        marcas[f"{m}_w_imput"] = dppo.loc[ap & (dppo[m] == "1"), "D0110"].sum()
    p = pd.read_csv(z.open(npes), sep=";", usecols=["P0100", "P0110", "P0170", "P0210", "MP0210"], dtype=str)
    p = p[p["P0100"].isin(dppo.index)]
    w = p["P0110"].astype(float)
    ign = p["P0210"] == "9"
    imp = p["MP0210"] == "1"
    resp = p["P0170"] == "01"
    r = {"uf": uf, "pessoas": len(p), "w": w.sum(), "w_ign": w[ign].sum(), "w_imp": w[imp].sum(),
         "w_ign_ou_imp": w[ign | imp].sum(), "resp": int(resp.sum()), "w_resp": w[resp].sum(),
         "w_resp_ign": w[resp & ign].sum(), "w_resp_imp": w[resp & imp].sum(),
         "w_resp_ign_ou_imp": w[resp & (ign | imp)].sum(), "resp_por_dom_max": int(p[resp].groupby("P0100").size().max())}
    for nome, g in (("grupo", True), ("5cat", False)):
        r[f"conc_w_{nome}"], r[f"conc_base_{nome}"] = _concordancia(p["P0100"], resp, p["P0210"], dppo["D0110"], g)
    return r, marcas


def pnadc() -> pd.DataFrame:
    out = []
    for d in sorted(V1.glob("ano=*")):
        ano = int(d.name[4:])
        x = duckdb.sql(f"""select cast(UF as varchar) uf, UPA, V1008, V1014, V1032, V2005,
                                  cast(V2010 as varchar) V2010 from read_parquet('{d.as_posix()}/*.parquet')""").df()
        x["ign"] = ~x["V2010"].isin(list("12345"))
        x["resp"] = x["V2005"].astype(str).str.zfill(2) == "01"
        x["dom"] = x["UPA"].astype(str) + "_" + x["V1008"].astype(str)
        n_dom, n_dom14 = x["dom"].nunique(), (x["dom"] + "_" + x["V1014"].astype(str)).nunique()
        for uf, g in list(x.groupby("uf")) + [("BR", x)]:
            wr = g.loc[g["resp"]].drop_duplicates("dom").set_index("dom")["V1032"]
            cg = _concordancia(g["dom"], g["resp"], g["V2010"], wr, True)
            c5 = _concordancia(g["dom"], g["resp"], g["V2010"], wr, False)
            out.append({"ano": ano, "uf": uf, "pessoas": len(g),
                        "pct_ign": 100 * g.loc[g["ign"], "V1032"].sum() / g["V1032"].sum(),
                        "pct_ign_resp": 100 * g.loc[g["ign"] & g["resp"], "V1032"].sum() / g.loc[g["resp"], "V1032"].sum(),
                        "pct_conc_grupo": 100 * cg[0] / cg[1], "pct_conc_5cat": 100 * c5[0] / c5[1],
                        "dom_upa_v1008": n_dom, "dom_upa_v1008_v1014": n_dom14})
    r = pd.DataFrame(out)
    r["acima_1pct"] = (r["uf"] != "BR") & (r["pct_ign"] > 1)
    r["nacional_acima_5"] = (r["uf"] == "BR") & (r["pct_ign"] > 5)
    return r


def main() -> None:
    rs, ms = [], []
    for zp in sorted(CENSO.glob("*.zip")):
        r, m = censo_uf(zp)
        rs.append(r)
        ms.append(m)
        print(zp.name, r["pessoas"], flush=True)
    c = pd.DataFrame(rs)
    br = c.drop(columns=["uf", "resp_por_dom_max"]).sum()
    c = pd.concat([c, pd.DataFrame([{**br.to_dict(), "uf": "BR", "resp_por_dom_max": c["resp_por_dom_max"].max()}])],
                  ignore_index=True)
    for k in ("ign", "imp", "ign_ou_imp"):
        c[f"pct_{k}"] = 100 * c[f"w_{k}"] / c["w"]
        c[f"pct_resp_{k}"] = 100 * c[f"w_resp_{k}"] / c["w_resp"]
    for k in ("grupo", "5cat"):
        c[f"pct_conc_{k}"] = 100 * c[f"conc_w_{k}"] / c[f"conc_base_{k}"]
    c["acima_5_ign_imp"] = (c["uf"] != "BR") & (c["pct_ign_ou_imp"] > 5)
    c["nacional_acima_5"] = (c["uf"] == "BR") & (c["pct_ign"] > 5)
    c.to_csv(AUD / "r8_f6_hb0_censo_uf.csv", index=False)
    m = pd.DataFrame(ms)
    m = pd.concat([m, pd.DataFrame([{**m.drop(columns="uf").sum().to_dict(), "uf": "BR"}])], ignore_index=True)
    linhas = []
    for mk in MARCAS:
        for _, row in m.iterrows():
            pct = 100 * row[f"{mk}_w_imput"] / row[f"{mk}_w_aplic"]
            linhas.append({"marca": mk, "uf": row["uf"], "pct_imputado": pct, "acima_10": pct > 10})
    pd.DataFrame(linhas).to_csv(AUD / "r8_f6_hb0_censo_marcas.csv", index=False)
    pn = pnadc()
    pn.to_csv(AUD / "r8_f6_hb0_pnadc.csv", index=False)
    print(c[c.uf == "BR"][["pessoas", "pct_ign", "pct_imp", "pct_ign_ou_imp", "pct_resp_ign_ou_imp", "pct_conc_grupo",
                           "pct_conc_5cat", "resp_por_dom_max"]].to_string())
    print("UFs ign+imp > 5%:", " ".join(c.loc[c["acima_5_ign_imp"], "uf"]))
    print(pd.DataFrame(linhas).query("uf == 'BR'").to_string())
    print(pn[pn.uf == "BR"].to_string())
    print("PNADC UF-ano > 1%:", int(pn["acima_1pct"].sum()))


if __name__ == "__main__":
    main()
