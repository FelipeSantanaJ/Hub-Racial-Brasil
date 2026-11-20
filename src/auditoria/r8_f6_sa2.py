"""Fase 6 (Rumo ao 8): SA2 — mortalidade infantil, materna e pré-natal por raça (SIM × SINASC).

Leituras fixadas na §13 da ficha (commit ee3af42; Desvio 60 (a): regra da TMI em 2023 + 2024) antes de rodar.
Saídas em docs/auditoria/r8_f6_sa2_*.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_sa2
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parents[2]
DS = RAIZ / "data" / "raw" / "externos" / "datasus"
SIM = (DS / "sim" / "parquet_f6").as_posix() + "/sim_*.parquet"
SINASC = (DS / "sinasc" / "parquet_f6").as_posix() + "/sinasc_*.parquet"
SAIDA = RAIZ / "docs" / "auditoria"
COMPLETUDE = SAIDA / "r8_f6_q_completude.csv"
PREFIXO = "r8_f6_sa2"
Z95 = 1.959963984540054
FATOR_EMD = 2.80
MIN_OBITOS = 20
UFS = ["11", "12", "13", "14", "15", "16", "17", "21", "22", "23", "24", "25", "26", "27", "28", "29", "31", "32",
       "33", "35", "41", "42", "43", "50", "51", "52", "53"]
RACAS = {"Branca": ("1",), "Preta": ("2",), "Parda": ("4",), "Negra": ("2", "4"), "Indigena": ("5",)}
REGIAO = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}
PERIODOS_RMM = {"2015-17": (2015, 2016, 2017), "2018-19": (2018, 2019), "2020-21 (covid)": (2020, 2021),
                "2022-24": (2022, 2023, 2024)}
ANOS_TMI = (2023, 2024)
ANO_PN = 2024


def out(nome: str) -> Path:
    return SAIDA / f"{PREFIXO}_{nome}"


# ===================================================================================================== #
# dados
# ===================================================================================================== #
def obitos() -> pd.DataFrame:
    """Óbitos < 1 ano (neonatal/pós-neonatal) e maternos (principal/sensibilidade) por ano × UF × raça."""
    return duckdb.sql(f"""
    with s as (
      select cast(substr(DTOBITO, 5, 4) as int) ano, substr(CODMUNRES, 1, 2) uf, coalesce(trim(RACACOR), '') rc,
             trim(IDADE) idade, trim(SEXO) sexo, coalesce(CAUSABAS, '') cb,
             coalesce(trim(OBITOGRAV), '') grav, coalesce(trim(OBITOPUERP), '') puerp
      from read_parquet('{SIM}')),
    t as (
      select *,
        case when length(idade) = 3 and substr(idade, 1, 1) in ('0', '1') then 'neonatal'
             when length(idade) = 3 and substr(idade, 1, 1) = '2' and try_cast(substr(idade, 2, 2) as int) < 28
                  then 'neonatal'
             when length(idade) = 3 and substr(idade, 1, 1) = '2' and try_cast(substr(idade, 2, 2) as int) >= 28
                  then 'posneonatal'
             when length(idade) = 3 and substr(idade, 1, 1) = '3' then 'posneonatal'
             when length(idade) = 3 and substr(idade, 1, 1) = '2' then 'lt1_invalido'
        end infantil,
        sexo = '2' and try_cast(idade as int) between 410 and 449
          and ((substr(cb, 1, 3) between 'O00' and 'O95') or (substr(cb, 1, 3) between 'O98' and 'O99')) mat_p,
        sexo = '2' and try_cast(idade as int) between 410 and 449 and (
          ((substr(cb, 1, 3) between 'O00' and 'O95') or (substr(cb, 1, 3) between 'O98' and 'O99'))
          or substr(cb, 1, 3) in ('A34', 'F53') or substr(cb, 1, 4) = 'M830'
          or ((grav = '1' or puerp = '1')
              and (substr(cb, 1, 3) between 'B20' and 'B24' or substr(cb, 1, 4) in ('D392', 'E230')))) mat_s
      from s)
    select ano, uf, rc, infantil, mat_p, mat_s, count(*) n
    from t where infantil is not null or mat_p or mat_s group by all""").df()


def nascidos() -> pd.DataFrame:
    """Nascidos vivos por ano × UF × raça do RN × raça da mãe × idade da mãe × escolaridade × pré-natal."""
    return duckdb.sql(f"""
    select cast(substr(DTNASC, 5, 4) as int) ano, substr(CODMUNRES, 1, 2) uf,
           coalesce(trim(RACACOR), '') rc_rn, coalesce(trim(RACACORMAE), '') rc_mae,
           case when try_cast(IDADEMAE as int) is null or try_cast(IDADEMAE as int) = 99 then 'ign'
                when try_cast(IDADEMAE as int) < 20 then '<20'
                when try_cast(IDADEMAE as int) <= 34 then '20-34' else '35+' end fx,
           case when trim(ESCMAE2010) in ('0','1','2','3','4','5') then trim(ESCMAE2010) else 'ign' end esc,
           case when trim(CONSULTAS) in ('1','2','3','4') then trim(CONSULTAS) else 'ign' end cons,
           case when try_cast(trim(CONSPRENAT) as int) between 0 and 98
                then (try_cast(trim(CONSPRENAT) as int) >= 7)::int end c7s,
           case when trim(MESPRENAT) in ('01','02','03') then 1
                when trim(MESPRENAT) in ('04','05','06','07','08','09') then 0 end mes,
           count(*) n
    from read_parquet('{SINASC}') group by all""").df()


def fora() -> dict[str, set[tuple[int, str]]]:
    """UF-anos com > 10% de cor ignorada, por recorte da SA0."""
    c = pd.read_csv(COMPLETUDE, dtype={"uf": str})
    c = c[c["uf_acima_10"].astype(str) == "True"]
    return {r: set(zip(g["ano"].astype(int), g["uf"].str.zfill(2))) for r, g in c.groupby("recorte")}


# ===================================================================================================== #
# estatística
# ===================================================================================================== #
def ic_poisson(d: float) -> tuple[float, float]:
    lo = stats.chi2.ppf(0.025, 2 * d) / 2 if d > 0 else 0.0
    hi = stats.chi2.ppf(0.975, 2 * d + 2) / 2
    return lo, hi


def wilson(x: float, n: float) -> tuple[float, float]:
    p = x / n
    den = 1 + Z95 ** 2 / n
    c = (p + Z95 ** 2 / (2 * n)) / den
    h = Z95 * np.sqrt(p * (1 - p) / n + Z95 ** 2 / (4 * n * n)) / den
    return c - h, c + h


def p_z(z: float) -> float:
    return float(2 * stats.norm.sf(abs(z)))


def bh(p: list[float]) -> list[float]:
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    q = p[o] * m / np.arange(1, m + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    r = np.empty(m)
    r[o] = np.minimum(q, 1)
    return list(r)


def taxa(d: float, nv: float, k: float) -> dict:
    lo, hi = ic_poisson(d)
    ok = d >= MIN_OBITOS
    return {"obitos": d, "nascidos": nv, "taxa": k * d / nv if ok else np.nan,
            "ic_inf": k * lo / nv if ok else np.nan, "ic_sup": k * hi / nv if ok else np.nan, "publicavel": ok}


def razao(dn: float, nvn: float, db: float, nvb: float) -> dict:
    if min(dn, db) < MIN_OBITOS:
        return {"razao": np.nan, "ep_ln": np.nan, "ic_inf": np.nan, "ic_sup": np.nan, "p": np.nan}
    r = (dn / nvn) / (db / nvb)
    ep = np.sqrt(1 / dn + 1 / db)
    return {"razao": r, "ep_ln": ep, "ic_inf": r * np.exp(-Z95 * ep), "ic_sup": r * np.exp(Z95 * ep),
            "p": p_z(np.log(r) / ep), "emd_fator": float(np.exp(FATOR_EMD * ep))}


def soma_raca(df: pd.DataFrame, col: str, raca: str, val: str = "n") -> float:
    return float(df.loc[df[col].isin(RACAS[raca]), val].sum())


# ===================================================================================================== #
# TMI
# ===================================================================================================== #
def filtra(df: pd.DataFrame, excl: set[tuple[int, str]]) -> pd.DataFrame:
    chave = df["ano"].astype(str) + "-" + df["uf"]
    ok = df["uf"].isin(UFS) & ~chave.isin({f"{a}-{u}" for a, u in excl})
    return df[ok]


def tmi(ob: pd.DataFrame, nv: pd.DataFrame, fo: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    inf = ob[ob["infantil"].isin(["neonatal", "posneonatal"])]
    linhas, excl_lin = [], []
    for denom, col, rec in (("RN", "rc_rn", "recem-nascido"), ("mae", "rc_mae", "mae")):
        excl = {x for x in fo.get("<1 ano", set()) | fo.get(rec, set()) if x[0] in ANOS_TMI}
        for a, u in sorted(excl):
            excl_lin.append({"denominador": denom, "ano": a, "uf": u,
                             "sim_lt1": (a, u) in fo.get("<1 ano", set()), "sinasc": (a, u) in fo.get(rec, set())})
        o = filtra(inf[inf["ano"].isin(ANOS_TMI)], excl)
        n = filtra(nv[nv["ano"].isin(ANOS_TMI)], excl)
        n = n.groupby(["uf", col], as_index=False)["n"].sum().rename(columns={col: "rc"})
        for comp, oo in (("infantil", o), ("neonatal", o[o["infantil"] == "neonatal"]),
                         ("posneonatal", o[o["infantil"] == "posneonatal"])):
            for raca in RACAS:
                linhas.append({"denominador": denom, "componente": comp, "raca": raca,
                               **taxa(soma_raca(oo, "rc", raca), soma_raca(n, "rc", raca), 1000)})
    t = pd.DataFrame(linhas)
    rz = []
    for (denom, comp), g in t.groupby(["denominador", "componente"], sort=False):
        g = g.set_index("raca")
        for raca in ("Negra", "Preta", "Parda", "Indigena"):
            rz.append({"denominador": denom, "componente": comp, "raca": raca,
                       **razao(g.at[raca, "obitos"], g.at[raca, "nascidos"], g.at["Branca", "obitos"],
                               g.at["Branca", "nascidos"])})
    # por UF, 2023 + 2024, só UFs dentro nos dois anos (denominador RN)
    excl = fo.get("<1 ano", set()) | fo.get("recem-nascido", set())
    uf_lin = []
    for u in UFS:
        if any((a, u) in excl for a in ANOS_TMI):
            continue
        o = inf[(inf["uf"] == u) & inf["ano"].isin(ANOS_TMI)]
        n = nv[(nv["uf"] == u) & nv["ano"].isin(ANOS_TMI)]
        dn, db = soma_raca(o, "rc", "Negra"), soma_raca(o, "rc", "Branca")
        nn, nb = soma_raca(n, "rc_rn", "Negra"), soma_raca(n, "rc_rn", "Branca")
        uf_lin.append({"uf": u, "obitos_N": dn, "nascidos_N": nn, "obitos_B": db, "nascidos_B": nb,
                       "tmi_N": 1000 * dn / nn if dn >= MIN_OBITOS else np.nan,
                       "tmi_B": 1000 * db / nb if db >= MIN_OBITOS else np.nan, **razao(dn, nn, db, nb)})
    # série: nacional 2023 e 2024; 2015–2022 por UF (UF-anos ≤ 10%), descritivo
    serie = []
    for a in range(2015, 2025):
        o_a, n_a = inf[inf["ano"] == a], nv[nv["ano"] == a]
        if a in ANOS_TMI:
            o, n = filtra(o_a, excl), filtra(n_a, excl)
            dn, db = soma_raca(o, "rc", "Negra"), soma_raca(o, "rc", "Branca")
            nn, nb = soma_raca(n, "rc_rn", "Negra"), soma_raca(n, "rc_rn", "Branca")
            serie.append({"ano": a, "nivel": "Brasil", "uf": "", "tmi_N": 1000 * dn / nn, "tmi_B": 1000 * db / nb,
                          "obitos_N": dn, "obitos_B": db, **razao(dn, nn, db, nb)})
        for u in UFS:
            if (a, u) in excl:
                continue
            o, n = o_a[o_a["uf"] == u], n_a[n_a["uf"] == u]
            dn, db = soma_raca(o, "rc", "Negra"), soma_raca(o, "rc", "Branca")
            nn, nb = soma_raca(n, "rc_rn", "Negra"), soma_raca(n, "rc_rn", "Branca")
            serie.append({"ano": a, "nivel": "UF", "uf": u,
                          "tmi_N": 1000 * dn / nn if dn >= MIN_OBITOS else np.nan,
                          "tmi_B": 1000 * db / nb if db >= MIN_OBITOS else np.nan,
                          "obitos_N": dn, "obitos_B": db, **razao(dn, nn, db, nb)})
    return t.merge(pd.DataFrame(rz), how="outer", on=["denominador", "componente", "raca"],
                   suffixes=("", "_razao")), pd.DataFrame(uf_lin), pd.DataFrame(serie), pd.DataFrame(excl_lin)


# ===================================================================================================== #
# RMM
# ===================================================================================================== #
def rmm(ob: pd.DataFrame, nv: pd.DataFrame, fo: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    excl = fo.get("materno", set()) | fo.get("mae", set())
    linhas = []
    for defin, col in (("principal", "mat_p"), ("sensibilidade", "mat_s")):
        o_all = filtra(ob[ob[col]], excl)
        n_all = filtra(nv, excl)
        for per, anos in PERIODOS_RMM.items():
            o, n = o_all[o_all["ano"].isin(anos)], n_all[n_all["ano"].isin(anos)]
            for nivel in ["Brasil"] + list(REGIAO):
                oo = o if nivel == "Brasil" else o[o["uf"].str[0] == nivel]
                nn = n if nivel == "Brasil" else n[n["uf"].str[0] == nivel]
                nome = nivel if nivel == "Brasil" else REGIAO[nivel]
                g = {r: (soma_raca(oo, "rc", r), soma_raca(nn, "rc_mae", r)) for r in RACAS}
                for r in RACAS:
                    if r == "Indigena" and nivel != "Brasil":
                        continue
                    linhas.append({"definicao": defin, "periodo": per, "nivel": nome, "raca": r,
                                   **taxa(g[r][0], g[r][1], 100000),
                                   **({f"{k}_razao": v for k, v in razao(*g[r], *g["Branca"]).items()}
                                      if r != "Branca" else {})})
    ex = pd.DataFrame([{"ano": a, "uf": u, "sim_materno": (a, u) in fo.get("materno", set()),
                        "sinasc_mae": (a, u) in fo.get("mae", set())} for a, u in sorted(excl)])
    return pd.DataFrame(linhas), ex


# ===================================================================================================== #
# pré-natal
# ===================================================================================================== #
INDICADORES = {
    "7+ consultas": (lambda d: d["cons"] != "ign", lambda d: d["cons"] == "4"),
    "7+ consultas (CONSPRENAT)": (lambda d: d["c7s"].notna(), lambda d: d["c7s"] == 1),
    "1o trimestre": (lambda d: d["mes"].notna() | (d["cons"] == "1"), lambda d: d["mes"] == 1),
    "1o trimestre (so MESPRENAT)": (lambda d: d["mes"].notna(), lambda d: d["mes"] == 1),
}


def padronizada(nv_a: pd.DataFrame, ind: str, estratos: list[str]) -> dict:
    valido, sim = INDICADORES[ind]
    base = nv_a[nv_a["fx"] != "ign"]
    w = base.groupby(estratos)["n"].sum()
    d = base[valido(base)].copy()
    d["x"] = d["n"] * sim(d)
    d["g"] = np.where(d["rc_mae"].isin(RACAS["Negra"]), "N", np.where(d["rc_mae"].isin(RACAS["Branca"]), "B", ""))
    d = d[d["g"] != ""]
    c = d.groupby(estratos + ["g"])[["x", "n"]].sum().unstack("g").fillna(0)
    xn, nn, xb, nb = c[("x", "N")], c[("n", "N")], c[("x", "B")], c[("n", "B")]
    tot_n, tot_b = nn.sum(), nb.sum()
    pn_s = (xn / nn).where(nn > 0)
    pb_s = (xb / nb).where(nb > 0)
    ambos = (nn > 0) & (nb > 0)
    ws = w.reindex(c.index).fillna(0).where(ambos, 0)
    ws = ws / ws.sum()
    pn, pb = xn.sum() / tot_n, xb.sum() / tot_b
    bruta = pn - pb
    pad = float((ws * (pn_s - pb_s)).where(ambos, 0).sum())
    vn = (pn_s * (1 - pn_s) / nn).where(nn > 0, 0)
    vb = (pb_s * (1 - pb_s) / nb).where(nb > 0, 0)
    var_pad = float((ws ** 2 * (vn + vb)).sum())
    var_bruta = float(((nn / tot_n) ** 2 * vn + (nb / tot_b) ** 2 * vb).sum())
    sg = np.sign(bruta)
    kn = (ws - 0.5 * nn / tot_n) * sg
    kb = (-ws + 0.5 * nb / tot_b) * sg
    k = (pad - 0.5 * bruta) * sg
    var_k = float((kn ** 2 * vn + kb ** 2 * vb).sum())
    ep, ep_b, ep_k = np.sqrt(var_pad), np.sqrt(var_bruta), np.sqrt(var_k)
    wn, wb = wilson(xn.sum(), tot_n), wilson(xb.sum(), tot_b)
    return {"n_N": tot_n, "n_B": tot_b, "p_N": pn, "p_N_inf": wn[0], "p_N_sup": wn[1], "p_B": pb,
            "p_B_inf": wb[0], "p_B_sup": wb[1], "bruta": bruta, "ep_bruta": ep_b, "pad": pad, "ep_pad": ep,
            "pad_inf": pad - Z95 * ep, "pad_sup": pad + Z95 * ep, "bruta_inf": bruta - Z95 * ep_b,
            "bruta_sup": bruta + Z95 * ep_b, "razao_pad_bruta": pad / bruta if bruta != 0 else np.nan,
            "K": k, "ep_K": ep_k, "K_sup": k + Z95 * ep_k, "p_pad": p_z(pad / ep) if ep > 0 else np.nan,
            "emd_pp": FATOR_EMD * ep, "estratos_usados": int(ambos.sum()), "estratos_fora": int((~ambos).sum())}


def prenatal(nv: pd.DataFrame, fo: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    excl = fo.get("mae", set())
    linhas, serie = [], []
    for a in range(2015, 2025):
        nv_a = filtra(nv[nv["ano"] == a], excl)
        for ind in INDICADORES:
            for padr, est in (("UF x idade", ["uf", "fx"]), ("UF x idade x escolaridade", ["uf", "fx", "esc"])):
                if a != ANO_PN and (padr != "UF x idade" or "(" in ind):
                    continue
                r = {"ano": a, "indicador": ind, "padronizacao": padr, **padronizada(nv_a, ind, est)}
                (linhas if a == ANO_PN else serie).append(r)
    return pd.DataFrame(linhas), pd.DataFrame(serie)


# ===================================================================================================== #
# regras e FDR
# ===================================================================================================== #
def regras(t: pd.DataFrame, rm: pd.DataFrame, pn: pd.DataFrame) -> pd.DataFrame:
    ti = t[(t["denominador"] == "RN") & (t["componente"] == "infantil") & (t["raca"] == "Negra")].iloc[0]
    rr = rm[(rm["definicao"] == "principal") & (rm["periodo"] == "2022-24") & (rm["nivel"] == "Brasil")
            & (rm["raca"] == "Negra")].iloc[0]
    sel = pn[pn["padronizacao"] == "UF x idade"].set_index("indicador")
    lin = [{"regra": "TMI N/B 2023+24 (RN)", "estimativa": ti["razao"], "ic_inf": ti["ic_inf_razao"],
            "ic_sup": ti["ic_sup_razao"], "p": ti["p"], "tipo": "razao"},
           {"regra": "RMM N/B 2022-24", "estimativa": rr["razao_razao"], "ic_inf": rr["ic_inf_razao"],
            "ic_sup": rr["ic_sup_razao"], "p": rr["p_razao"], "tipo": "razao"}]
    for ind in ("7+ consultas", "1o trimestre"):
        s = sel.loc[ind]
        lin.append({"regra": f"Pre-natal {ind} 2024 (pad UF x idade)", "estimativa": s["pad"], "ic_inf": s["pad_inf"],
                    "ic_sup": s["pad_sup"], "p": s["p_pad"], "tipo": "prenatal", "bruta": s["bruta"],
                    "bruta_inf": s["bruta_inf"], "bruta_sup": s["bruta_sup"], "razao_pad_bruta": s["razao_pad_bruta"],
                    "K": s["K"], "K_sup": s["K_sup"]})
    r = pd.DataFrame(lin)
    r["q_bh"] = bh(r["p"].tolist())
    sai = []
    for _, x in r.iterrows():
        if x["tipo"] == "razao":
            exclui = x["ic_inf"] > 1 or x["ic_sup"] < 1
            if exclui and x["q_bh"] < 0.05:
                sai.append("maior entre negros" if x["ic_inf"] > 1 else "menor entre negros")
            elif exclui:
                sai.append("indeterminado (FDR)")
            else:
                sai.append("não detectada")
        else:
            if x["bruta_inf"] <= 0 <= x["bruta_sup"]:
                sai.append("indeterminado (bruta inclui 0)")
            elif (x["ic_inf"] > 0 or x["ic_sup"] < 0) and x["q_bh"] < 0.05 and x["razao_pad_bruta"] >= 0.5:
                sai.append("persiste")
            elif x["razao_pad_bruta"] < 0.5 and x["K_sup"] < 0:
                sai.append("acompanha a composição")
            else:
                sai.append("indeterminado")
    r["saida"] = sai
    return r


# ===================================================================================================== #
def exploratoria_ignorados(ob: pd.DataFrame, nv: pd.DataFrame, fo: dict) -> pd.DataFrame:
    """EXPLORATÓRIA (acrescentada em 20/11/2026 DEPOIS de ver a TMI N ÷ B < 1; fora do FDR e da regra): limites da
    razão TMI N ÷ B 2023+24 com os óbitos < 1 ano sem cor (∉ {1,…,5}) alocados todos a Negra ou todos a Branca, e os
    nascidos vivos sem cor do RN alocados ao extremo oposto. Mesmos UF-anos do principal."""
    excl = {x for x in fo.get("<1 ano", set()) | fo.get("recem-nascido", set()) if x[0] in ANOS_TMI}
    o = filtra(ob[ob["infantil"].isin(["neonatal", "posneonatal"]) & ob["ano"].isin(ANOS_TMI)], excl)
    n = filtra(nv[nv["ano"].isin(ANOS_TMI)], excl)
    dn, db = soma_raca(o, "rc", "Negra"), soma_raca(o, "rc", "Branca")
    nn, nb = soma_raca(n, "rc_rn", "Negra"), soma_raca(n, "rc_rn", "Branca")
    di = float(o.loc[~o["rc"].isin(["1", "2", "3", "4", "5"]), "n"].sum())
    ni = float(n.loc[~n["rc_rn"].isin(["1", "2", "3", "4", "5"]), "n"].sum())
    lin = []
    for cen, a, b in (("principal", (dn, nn), (db, nb)),
                      ("ignorados -> Negra (obitos); NV ignorados -> Branca", (dn + di, nn), (db, nb + ni)),
                      ("ignorados -> Branca (obitos); NV ignorados -> Negra", (dn, nn + ni), (db + di, nb))):
        lin.append({"cenario": cen, "obitos_ign": di, "nascidos_ign": ni, "obitos_N": a[0], "nascidos_N": a[1],
                    "obitos_B": b[0], "nascidos_B": b[1], "razao": (a[0] / a[1]) / (b[0] / b[1])})
    return pd.DataFrame(lin)


def descartes(ob: pd.DataFrame, nv: pd.DataFrame) -> pd.DataFrame:
    lin = []
    for a in range(2015, 2025):
        o, n = ob[ob["ano"] == a], nv[nv["ano"] == a]
        inf = o[o["infantil"].notna()]
        lin.append({"ano": a, "obitos_lt1": inf["n"].sum(), "lt1_idade_invalida": inf.loc[inf["infantil"] == "lt1_invalido", "n"].sum(),
                    "lt1_uf_invalida": inf.loc[~inf["uf"].isin(UFS), "n"].sum(),
                    "lt1_raca_ign_ou_amarela": inf.loc[~inf["rc"].isin(["1", "2", "4", "5"]), "n"].sum(),
                    "maternos_p": o.loc[o["mat_p"], "n"].sum(), "maternos_s": o.loc[o["mat_s"], "n"].sum(),
                    "maternos_raca_ign_ou_amarela": o.loc[o["mat_p"] & ~o["rc"].isin(["1", "2", "4", "5"]), "n"].sum(),
                    "nascidos": n["n"].sum(), "nv_uf_invalida": n.loc[~n["uf"].isin(UFS), "n"].sum(),
                    "nv_rn_ign_ou_amarela": n.loc[~n["rc_rn"].isin(["1", "2", "4", "5"]), "n"].sum(),
                    "nv_mae_ign_ou_amarela": n.loc[~n["rc_mae"].isin(["1", "2", "4", "5"]), "n"].sum(),
                    "nv_idade_mae_ign": n.loc[n["fx"] == "ign", "n"].sum(),
                    "nv_consultas_ign": n.loc[n["cons"] == "ign", "n"].sum(),
                    "nv_conspren_ign": n.loc[n["c7s"].isna(), "n"].sum(),
                    "nv_mesprenat_ign": n.loc[n["mes"].isna(), "n"].sum(),
                    "nv_mesprenat_ign_sem_prenatal": n.loc[n["mes"].isna() & (n["cons"] == "1"), "n"].sum(),
                    "nv_esc_ign": n.loc[n["esc"] == "ign", "n"].sum()})
    return pd.DataFrame(lin)


def main() -> None:
    ob, nv = obitos(), nascidos()
    for c in ("mat_p", "mat_s"):
        ob[c] = ob[c].fillna(False).astype(bool)
    fo = fora()
    t, tuf, ts, tex = tmi(ob, nv, fo)
    rm, rex = rmm(ob, nv, fo)
    pn, pns = prenatal(nv, fo)
    rg = regras(t, rm, pn)
    for nome, df in (("tmi", t), ("tmi_uf", tuf), ("tmi_serie", ts), ("tmi_exclusoes", tex), ("rmm", rm),
                     ("rmm_exclusoes", rex), ("prenatal", pn), ("prenatal_serie", pns), ("regras", rg),
                     ("exploratoria_ignorados", exploratoria_ignorados(ob, nv, fo)),
                     ("descartes", descartes(ob, nv))):
        df.to_csv(out(f"{nome}.csv"), index=False)
    print(rg[["regra", "estimativa", "ic_inf", "ic_sup", "q_bh", "saida"]].to_string())


if __name__ == "__main__":
    main()
