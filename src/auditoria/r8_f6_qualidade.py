"""Fase 6 (Rumo ao 8): fichas SA0 e VI0 — qualidade do campo raça no SIM e no SINASC (e PNS, na SA0).

Leituras fixadas na §13 das fichas (commit f3306d5) antes de rodar. Só completude, contagens e limites de contagem;
nenhuma taxa por raça. Saídas em docs/auditoria/r8_f6_q_*.csv.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_qualidade
"""
from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DS = RAIZ / "data" / "raw" / "externos" / "datasus"
PNS = RAIZ / "data" / "raw" / "externos" / "pns"
SAIDA = RAIZ / "docs" / "auditoria"
UFS = ["11", "12", "13", "14", "15", "16", "17", "21", "22", "23", "24", "25", "26", "27", "28", "29", "31", "32",
       "33", "35", "41", "42", "43", "50", "51", "52", "53"]
ANOS = list(range(2015, 2025))


def _arqs(fonte: str) -> str:
    return str([str(p) for p in sorted((DS / fonte / "parquet_f6").glob(f"{fonte}_*.parquet"))])


def base_sim() -> None:
    duckdb.sql(f"""
    create or replace temp view sim as
    select cast(substr(DTOBITO, 5, 4) as int) ano, substr(CODMUNRES, 1, 2) uf, try_cast(IDADE as int) idade, trim(IDADE) idade_s,
           trim(SEXO) sexo, coalesce(trim(RACACOR), '') rc, substr(CAUSABAS, 1, 3) cb, coalesce(trim(ESC), '') esc
    from read_parquet({_arqs('sim')})""")
    duckdb.sql("""
    create or replace temp view sim_rec as
    select *, 'todas' rec from sim
    union all select *, '<1 ano' from sim where substr(idade_s, 1, 1) in ('0','1','2','3')
                                         and length(idade_s) = 3
    union all select *, 'materno' from sim where ((cb between 'O00' and 'O95') or cb in ('O98','O99'))
                                          and sexo = '2' and idade between 410 and 449
    union all select *, 'circulatorias' from sim where cb between 'I00' and 'I99'
    union all select *, 'neoplasias' from sim where cb between 'C00' and 'D48'
    union all select *, 'externas' from sim where cb between 'V01' and 'Y98'
    union all select *, 'infecciosas' from sim where cb between 'A00' and 'B99'
    union all select *, 'respiratorias' from sim where cb between 'J00' and 'J99'
    union all select *, 'endocrinas' from sim where cb between 'E00' and 'E90'
    union all select *, 'mal definidas' from sim where cb between 'R00' and 'R99'
    union all select *, '15-29' from sim where idade between 415 and 429
    union all select *, 'homicidio' from sim where (cb between 'X85' and 'Y09') or cb in ('Y35','Y36')
    union all select *, 'intervencao legal Y35' from sim where cb = 'Y35'
    union all select *, 'indeterminada Y10-Y34' from sim where cb between 'Y10' and 'Y34'
    union all select *, 'homicidio 15-29' from sim where ((cb between 'X85' and 'Y09') or cb in ('Y35','Y36'))
                                                  and idade between 415 and 429""")


def base_sinasc() -> None:
    duckdb.sql(f"""
    create or replace temp view sn as
    select cast(substr(DTNASC, 5, 4) as int) ano, substr(CODMUNRES, 1, 2) uf, try_cast(IDADEMAE as int) idm,
           coalesce(trim(RACACORMAE), '') rcm, coalesce(trim(RACACOR), '') rcn
    from read_parquet({_arqs('sinasc')})""")
    duckdb.sql("""
    create or replace temp view sn_rec as
    select ano, uf, rcm rc, 'mae' rec from sn
    union all select ano, uf, rcn, 'recem-nascido' from sn
    union all select ano, uf, rcm, 'mae 15-19' from sn where idm between 15 and 19""")


def completude(view: str, fonte: str) -> pd.DataFrame:
    q = f"""
    select '{fonte}' fonte, rec recorte, ano, coalesce(uf, 'BR') uf, count(*) n,
           sum(case when rc not in ('1','2','3','4','5') then 1 else 0 end) n_ign,
           sum(case when rc = '1' then 1 else 0 end) n_branca,
           sum(case when rc = '2' then 1 else 0 end) n_preta,
           sum(case when rc = '4' then 1 else 0 end) n_parda,
           sum(case when rc = '5' then 1 else 0 end) n_indigena,
           sum(case when rc not in ('', '9') and rc not in ('1','2','3','4','5') then 1 else 0 end) n_outro_codigo
    from {view} where ano between 2015 and 2024
    group by grouping sets ((rec, ano, uf), (rec, ano))"""
    df = duckdb.sql(q).df()
    df["pct_ignorado"] = 100 * df["n_ign"] / df["n"]
    df = df[(df["uf"] == "BR") | df["uf"].isin(UFS)].copy()
    df["uf_acima_10"] = (df["uf"] != "BR") & (df["pct_ignorado"] > 10)
    return df.sort_values(["fonte", "recorte", "ano", "uf"]).reset_index(drop=True)


def regras(c: pd.DataFrame) -> pd.DataFrame:
    """Por recorte × ano: nº de UFs > 10%, nacional > 10%, e as decisões da §5."""
    uf = c[c["uf"] != "BR"].groupby(["fonte", "recorte", "ano"]).agg(
        ufs_acima_10=("uf_acima_10", "sum"), ufs_com_dado=("uf", "nunique")).reset_index()
    br = c[c["uf"] == "BR"][["fonte", "recorte", "ano", "n", "pct_ignorado"]]
    r = br.merge(uf, on=["fonte", "recorte", "ano"], how="left")
    r["nacional_acima_10"] = r["pct_ignorado"] > 10
    r["mais_de_1_3_ufs"] = r["ufs_acima_10"] > 9
    r["decisao"] = np.select(
        [r["nacional_acima_10"], r["mais_de_1_3_ufs"]],
        ["Bloqueado (por dado) no recorte nacional", "nacional não avaliável (> 1/3 das UFs fora)"], "utilizável")
    return r


def _incl(x: np.ndarray, y: np.ndarray) -> float:
    x = x - x.mean()
    return float((x * (y - y.mean())).sum() / (x * x).sum())


def tendencia(c: pd.DataFrame) -> pd.DataFrame:
    br = c[c["uf"] == "BR"].copy()
    br["N"] = br["n_preta"] + br["n_parda"]
    br["r_n_max"] = (br["N"] + br["n_ign"]) / br["n_branca"]
    br["r_b_max"] = br["N"] / (br["n_branca"] + br["n_ign"])
    br["r_obs"] = br["N"] / br["n_branca"]
    linhas = []
    for (f, rec), g in br.groupby(["fonte", "recorte"]):
        g = g.sort_values("ano")
        a = g["ano"].to_numpy(float)
        sem = ~g["ano"].isin([2020, 2021]).to_numpy()
        d = {"fonte": f, "recorte": rec}
        for k in ("r_obs", "r_n_max", "r_b_max"):
            y = g[k].to_numpy(float)
            d[f"incl_{k}"] = _incl(a, y)
            d[f"pontas_{k}"] = float(y[-1] - y[0])
            d[f"incl_sem2021_{k}"] = _incl(a[sem], y[sem])
        for s in ("incl", "pontas", "incl_sem2021"):
            d[f"troca_{s}"] = bool(np.sign(d[f"{s}_r_n_max"]) != np.sign(d[f"{s}_r_b_max"]))
        d["classe"] = "tendência espúria possível" if d["troca_incl"] else "robusta à completude"
        linhas.append(d)
    return pd.DataFrame(linhas)


def vi0() -> dict[str, pd.DataFrame]:
    peso = duckdb.sql("""
    select ano, coalesce(uf, 'BR') uf,
           sum(case when (cb between 'X85' and 'Y09') or cb in ('Y35','Y36') then 1 else 0 end) hom,
           sum(case when cb between 'Y10' and 'Y34' then 1 else 0 end) indet
    from sim where ano between 2015 and 2024 group by grouping sets ((ano, uf), (ano))""").df()
    peso = peso[(peso["uf"] == "BR") | peso["uf"].isin(UFS)].copy()
    peso["peso_indet"] = peso["indet"] / (peso["hom"] + peso["indet"])
    peso["acima_20"] = (peso["uf"] != "BR") & (peso["peso_indet"] > 0.20)
    esc = duckdb.sql("""
    select ano, coalesce(uf, 'BR') uf, count(*) n,
           100.0 * avg(case when esc not in ('1','2','3','4','5') then 1 else 0 end) pct_esc_ign
    from sim_rec where rec = 'homicidio 15-29' and ano between 2015 and 2024
    group by grouping sets ((ano, uf), (ano))""").df()
    esc = esc[(esc["uf"] == "BR") | esc["uf"].isin(UFS)].sort_values(["ano", "uf"]).reset_index(drop=True)
    esc["acima_30"] = esc["pct_esc_ign"] > 30
    rc = duckdb.sql("""
    select ano, rec,
           sum(case when rc = '1' then 1 else 0 end) b,
           sum(case when rc in ('2','4') then 1 else 0 end) n
    from sim_rec where rec in ('homicidio', 'indeterminada Y10-Y34') and ano between 2015 and 2024
    group by ano, rec""").df().pivot(index="ano", columns="rec", values=["b", "n"])
    lim = pd.DataFrame({
        "ano": rc.index,
        "razao_0pct": rc[("n", "homicidio")] / rc[("b", "homicidio")],
        "razao_100pct": (rc[("n", "homicidio")] + rc[("n", "indeterminada Y10-Y34")])
        / (rc[("b", "homicidio")] + rc[("b", "indeterminada Y10-Y34")]),
    }).reset_index(drop=True)
    y35 = duckdb.sql("""
    select ano,
           sum(case when rc = '1' then 1 else 0 end) branca, sum(case when rc = '2' then 1 else 0 end) preta,
           sum(case when rc = '4' then 1 else 0 end) parda, sum(case when rc in ('2','4') then 1 else 0 end) negra,
           sum(case when rc = '5' then 1 else 0 end) indigena, count(*) total
    from sim_rec where rec = 'intervencao legal Y35' and ano between 2015 and 2024 group by ano order by ano""").df()
    tri = []
    for a0, a1 in ((2016, 2018), (2019, 2021), (2022, 2024)):
        s = y35[y35["ano"].between(a0, a1)].drop(columns="ano").sum()
        tri.append({"triênio": f"{a0}-{a1}", **s.to_dict()})
    return {"peso_indeterminada": peso.sort_values(["ano", "uf"]).reset_index(drop=True), "esc": esc,
            "limite_reclassificacao": lim, "y35_ano": y35, "y35_trienio": pd.DataFrame(tri)}


# ---------------------------------------------------------------- PNS
def layout_pns(ano: int) -> dict[str, tuple[int, int]]:
    """Posição (início 1-based) e largura de cada variável, do input SAS oficial."""
    txt = (Path(__file__).resolve().parents[2] / "data" / "raw" / "externos" / "pns" / str(ano))
    z = zipfile.ZipFile(next(txt.glob("Dicionario_e_input_*.zip")))
    nome = next(n for n in z.namelist() if n.lower().endswith(".sas"))
    sas = z.read(nome).decode("latin-1")
    out = {}
    for m in re.finditer(r"@0*(\d+)\s+(\w+)\s+\$?(\d+)\.", sas):
        out[m.group(2)] = (int(m.group(1)), int(m.group(3)))
    return out


def ler_pns(ano: int, cols: list[str]) -> pd.DataFrame:
    lay = layout_pns(ano)
    z = zipfile.ZipFile(next((PNS / str(ano)).glob("PNS_*.zip")))
    nome = next(n for n in z.namelist() if n.lower().endswith(".txt"))
    linhas = z.read(nome).decode("latin-1").splitlines()
    dados = {c: [ln[lay[c][0] - 1: lay[c][0] - 1 + lay[c][1]].strip() for ln in linhas] for c in cols}
    return pd.DataFrame(dados)


def pns() -> pd.DataFrame:
    out = []
    for ano in (2013, 2019):
        d = ler_pns(ano, ["V0001", "C009", "M001", "V00281", "V00291"])
        for c in ("V00281", "V00291"):
            d[c] = pd.to_numeric(d[c], errors="coerce")
        d["ign"] = ~d["C009"].isin(["1", "2", "3", "4", "5"])
        sel = d[(d["M001"] == "1") & d["V00291"].notna()]
        tod = d[d["V00281"].notna()]
        for nome, x, w in (("morador selecionado", sel, "V00291"), ("todos os moradores", tod, "V00281")):
            out.append({"ano": ano, "universo": nome, "linhas": len(x), "n_ign": int(x["ign"].sum()),
                        "pct_ign_ponderado": float(100 * (x[w] * x["ign"]).sum() / x[w].sum()),
                        "pct_ign_amostral": float(100 * x["ign"].mean())})
    r = pd.DataFrame(out)
    r["acima_1pct"] = r["pct_ign_ponderado"] > 1
    return r


def main() -> None:
    base_sim()
    base_sinasc()
    c = pd.concat([completude("sim_rec", "SIM"), completude("sn_rec", "SINASC")], ignore_index=True)
    c.to_csv(SAIDA / "r8_f6_q_completude.csv", index=False)
    rg = regras(c)
    rg.to_csv(SAIDA / "r8_f6_q_regras.csv", index=False)
    td = tendencia(c[~c["recorte"].isin(["homicidio 15-29"])])
    td.to_csv(SAIDA / "r8_f6_q_tendencia.csv", index=False)
    for k, v in vi0().items():
        v.to_csv(SAIDA / f"r8_f6_q_vi0_{k}.csv", index=False)
    p = pns()
    p.to_csv(SAIDA / "r8_f6_q_pns.csv", index=False)
    print("outros códigos de raça (≠ 1–5, '', '9'):", int(c.loc[c["uf"] == "BR", "n_outro_codigo"].sum()))
    print(rg[rg["decisao"] != "utilizável"].to_string())
    print(td[["fonte", "recorte", "incl_r_obs", "incl_r_n_max", "incl_r_b_max", "troca_incl", "troca_pontas",
              "troca_incl_sem2021", "classe"]].to_string())
    print(p.to_string())


if __name__ == "__main__":
    main()
