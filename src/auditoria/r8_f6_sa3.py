"""Fase 6 (Rumo ao 8): SA3 — autoavaliação de saúde, consulta médica e plano de saúde por raça (PNS 2013 e 2019).

Leituras fixadas na §13 da ficha (commit 50cf0ad) antes de rodar. Saídas em docs/auditoria/r8_f6_sa3_*.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_sa3
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria.r8_f6_qualidade import ler_pns
from src.inference import precisao, variancia

SAIDA = Path(__file__).resolve().parents[2] / "docs" / "auditoria"
PREFIXO = "r8_f6_sa3"
Z95 = 1.959963984540054
FATOR_EMD = 2.80
RACAS = {"Branca": ("1",), "Preta": ("2",), "Parda": ("4",), "Negra": ("2", "4"), "Indigena": ("5",)}
COLS = {2013: ["V0001", "V0024", "UPA_PNS", "C006", "C008", "C009", "M001", "V00281", "V00291", "VDD004A", "VDF003",
               "N001", "J011", "I001"],
        2019: ["V0001", "V0024", "UPA_PNS", "C006", "C008", "C009", "M001", "V00281", "V00291", "VDD004A", "VDF003",
               "N001", "J01101", "I00102"]}


def out(nome: str) -> Path:
    return SAIDA / f"{PREFIXO}_{nome}"


def carregar(ano: int) -> pd.DataFrame:
    d = ler_pns(ano, COLS[ano])
    for c in ("V00281", "V00291", "VDF003", "C008"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["fx"] = pd.cut(d["C008"], [17, 29, 39, 49, 59, 69, 200], labels=["18-29", "30-39", "40-49", "50-59", "60-69", "70+"])
    d["esc"] = d["VDD004A"].replace("", "ign")
    return d


def universos(d: pd.DataFrame, ano: int) -> dict[str, tuple[pd.DataFrame, str, str]]:
    """Por A: (linhas do universo com resposta válida, coluna 0/1 do desfecho, peso)."""
    adulto = d["C008"] >= 18
    sel = d[adulto & (d["M001"] == "1") & d["V00291"].notna()].copy()
    tod = d[adulto & d["V00281"].notna()].copy()
    a = {}
    x = sel[sel["N001"].isin(list("12345"))].copy()
    x["y"] = x["N001"].isin(["4", "5"]).astype(float)
    a["A1"] = (x, "V00291", int((~sel["N001"].isin(list("12345"))).sum()))
    jc = "J011" if ano == 2013 else "J01101"
    x = tod[tod[jc].isin(list("12345"))].copy()
    x["y"] = (x[jc] == "1").astype(float)
    a["A2"] = (x, "V00281", int((~tod[jc].isin(list("12345"))).sum()))
    ic_ = "I001" if ano == 2013 else "I00102"
    x = tod[tod[ic_].isin(["1", "2"])].copy()
    x["y"] = (x[ic_] == "1").astype(float)
    a["A3"] = (x, "V00281", int((~tod[ic_].isin(["1", "2"])).sum()))
    return a


def quintil_renda(x: pd.DataFrame, w: str) -> pd.Series:
    r = x["VDF003"]
    ok = r.notna()
    o = r[ok].sort_values()
    cw = x.loc[o.index, w].cumsum() / x.loc[o.index, w].sum()
    q = pd.Series("ign", index=x.index, dtype=object)
    q.loc[o.index] = np.minimum((cw * 5 - 1e-12).astype(int) + 1, 5).astype(str)
    # empates de renda recebem o mesmo quintil (o do primeiro da sequência)
    q.loc[o.index] = q.loc[o.index].groupby(o.values).transform("first")
    return q


def calcula(x: pd.DataFrame, w: str, estratos: list[str], g_a: tuple, g_b: tuple = RACAS["Branca"]) -> dict:
    W = x[w].to_numpy(float)
    y = x["y"].to_numpy(float)
    ga = x["C009"].isin(g_a).to_numpy()
    gb = x["C009"].isin(g_b).to_numpy()
    upa, est = x["UPA_PNS"].to_numpy(), x["V0024"].to_numpy()
    cel = x[estratos].astype(str).agg("|".join, axis=1).to_numpy() if estratos else np.zeros(len(x), dtype=object)
    cats, ci = np.unique(cel, return_inverse=True)
    k = len(cats)
    ws = np.bincount(ci, W, k)
    Xa, Xb = np.bincount(ci, W * ga, k), np.bincount(ci, W * gb, k)
    Ya, Yb = np.bincount(ci, W * y * ga, k), np.bincount(ci, W * y * gb, k)
    ambos = (Xa > 0) & (Xb > 0)
    wn = np.where(ambos, ws, 0)
    wn = wn / wn.sum()
    pa = np.divide(Ya, Xa, out=np.zeros(k), where=Xa > 0)
    pb = np.divide(Yb, Xb, out=np.zeros(k), where=Xb > 0)
    dp = float(np.sum(wn * (pa - pb)))
    za = np.where(ga, W * (y - pa[ci]) / np.where(Xa[ci] > 0, Xa[ci], 1), 0)
    zb = np.where(gb, W * (y - pb[ci]) / np.where(Xb[ci] > 0, Xb[ci], 1), 0)
    zp = wn[ci] * (za - zb)
    PA, PB = W[ga] @ y[ga] / W[ga].sum(), W[gb] @ y[gb] / W[gb].sum()
    zA = np.where(ga, W * (y - PA) / W[ga].sum(), 0)
    zB = np.where(gb, W * (y - PB) / W[gb].sum(), 0)
    db = PA - PB
    R = dp / db if db != 0 else np.nan
    zr = (zp - R * (zA - zB)) / db
    cov, diag = variancia.variancia_linearizada(np.column_stack([zp, zA - zB, zr, zA, zB]), upa, est)
    ep_p, ep_b, ep_r = (float(np.sqrt(max(cov[i, i], 0))) for i in range(3))
    # CV da razão PA/PB (delta) e n_kish dos domínios
    zl = zA / PA - zB / PB if PA > 0 and PB > 0 else np.zeros(len(x))
    cv_r = float(np.sqrt(max(variancia.variancia_linearizada(zl, upa, est)[0], 0)))
    nk_a, nk_b = precisao.n_kish(W[ga]), precisao.n_kish(W[gb])
    return {"n_a": int(ga.sum()), "n_b": int(gb.sum()), "nkish_a": nk_a, "nkish_b": nk_b, "p_a": PA, "p_b": PB,
            "ep_p_a": float(np.sqrt(max(cov[3, 3], 0))), "ep_p_b": float(np.sqrt(max(cov[4, 4], 0))),
            "delta_b": db, "ep_b": ep_b, "b_inf": db - Z95 * ep_b, "b_sup": db + Z95 * ep_b,
            "delta_p": dp, "ep_p": ep_p, "p_inf": dp - Z95 * ep_p, "p_sup": dp + Z95 * ep_p,
            "R": R, "ep_R": ep_r, "R_inf": R - Z95 * ep_r, "R_sup": R + Z95 * ep_r,
            "p_valor": float(2 * stats.norm.sf(abs(dp / ep_p))) if ep_p > 0 else np.nan,
            "emd_pp": FATOR_EMD * ep_b, "cv_razao": cv_r,
            "publicavel": bool(precisao.publicavel_hiato(nk_a, nk_b, cv_r)),
            "estratos_usados": int(ambos.sum()), "estratos_fora": int((~ambos & (ws > 0)).sum()),
            "n_upas": diag.n_upas, "estratos_upa_unica": diag.n_estratos_upa_unica}


def bh(p):
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    q = np.minimum.accumulate((p[o] * m / np.arange(1, m + 1))[::-1])[::-1]
    r = np.empty(m)
    r[o] = np.minimum(q, 1)
    return r


def ancoras(d: pd.DataFrame, ano: int) -> list[dict]:
    """Proporções no universo das tabelas SIDRA (4756: 18+ selecionado, boa/muito boa; 5061, 7573: todas as idades)."""
    lin = []
    sel = d[(d["C008"] >= 18) & (d["M001"] == "1") & d["V00291"].notna() & d["N001"].isin(list("12345"))]
    jc = "J011" if ano == 2013 else "J01101"
    tod = d[d["V00281"].notna()]
    casos = [("4756/4738 autoavaliação boa ou muito boa (18+)", sel, "V00291", sel["N001"].isin(["1", "2"]))]
    if ano == 2019:
        t2 = tod[tod[jc].isin(list("12345"))]
        t3 = tod[tod["I00102"].isin(["1", "2"])]
        casos += [("5061/5362 consultou médico em 12 meses (todas as idades)", t2, "V00281", t2[jc] == "1"),
                  ("7573/10908 plano de saúde médico (todas as idades)", t3, "V00281", t3["I00102"] == "1")]
    for nome, x, w, ind in casos:
        for cor, cod in (("Total", None), ("Branca", "1"), ("Preta", "2"), ("Parda", "4")):
            m = np.ones(len(x), bool) if cod is None else (x["C009"] == cod).to_numpy()
            lin.append({"ano": ano, "tabela": nome, "cor": cor,
                        "pct": float(100 * (x[w] * ind)[m].sum() / x[w][m].sum())})
    return lin


def main() -> None:
    res, anc, desc = [], [], []
    for ano in (2019, 2013):
        d = carregar(ano)
        anc += ancoras(d, ano)
        for a, (x, w, n_ign) in universos(d, ano).items():
            if ano == 2013 and a != "A1":
                tipo = "descritivo (2013, quesito não comparável)"
            else:
                tipo = "principal" if ano == 2019 else "comparação 2013"
            desc.append({"ano": ano, "A": a, "linhas_validas": len(x), "resposta_ignorada": n_ign,
                         "cor_amarela_ou_ign": int((~x["C009"].isin(["1", "2", "4", "5"])).sum())})
            x = x.copy()
            x["renda_q"] = quintil_renda(x, w)
            for padr, est in (("idade x sexo x UF", ["fx", "C006", "V0001"]),
                              ("idade x sexo x UF x escolaridade x renda", ["fx", "C006", "V0001", "esc", "renda_q"])):
                for raca in ("Negra", "Preta", "Parda", "Indigena"):
                    if raca != "Negra" and padr != "idade x sexo x UF":
                        continue
                    r = calcula(x, w, est, RACAS[raca])
                    res.append({"ano": ano, "A": a, "tipo": tipo, "padronizacao": padr, "raca": raca, **r})
    r = pd.DataFrame(res)
    fam = (r.ano == 2019) & (r.raca == "Negra") & (r.padronizacao == "idade x sexo x UF")
    r["q_bh"] = np.nan
    r.loc[fam, "q_bh"] = bh(r.loc[fam, "p_valor"])
    sai = []
    for _, x in r.iterrows():
        if not fam[_]:
            sai.append("")
        elif x.b_inf <= 0 <= x.b_sup:
            sai.append("sem diferença bruta detectada")
        elif (x.p_inf > 0 or x.p_sup < 0) and x.q_bh < 0.05 and x.R >= 0.5:
            sai.append("persiste")
        elif x.R < 0.5 and x.R_sup < 0.5:
            sai.append("acompanha a composição")
        else:
            sai.append("indeterminado")
    r["saida"] = sai
    r.to_csv(out("resultados.csv"), index=False)
    pd.DataFrame(anc).to_csv(out("ancoras_calc.csv"), index=False)
    pd.DataFrame(desc).to_csv(out("descartes.csv"), index=False)
    print(r.loc[fam, ["A", "p_a", "p_b", "delta_b", "delta_p", "R", "R_inf", "R_sup", "q_bh", "saida"]].to_string())


if __name__ == "__main__":
    main()
