"""Rumo ao 8, fichas R8.2.1 (não resposta), R8.2.2 (janelas de coleta) e R8.2.5 (vintage): série de indicadores por trimestre.

Uso: python -m src.auditoria.r8_f2_series [serie|contrastes|tudo]
Saídas em docs/auditoria: r8_f2_serie.csv, r8_f2_nao_resposta.csv, r8_f2_nr_contrastes.csv, r8_f2_janelas.csv,
r8_f2_rotacao.csv, r8_f2_vintage.csv.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from src.auditoria import r8_f2_base as b
from src.inference.multiplicidade import adicionar_fdr
from src.processing.bloco_a import multiplicadores_rao_wu

ARQ = b.SAIDA / "r8_f2_serie.csv"
QS = (0.10, 0.50, 0.90)
N_BOOT = 200


def _quantil(y, w, q):
    o = np.argsort(y, kind="stable")
    c = np.cumsum(w[o])
    return float(y[o][min(np.searchsorted(c, q * c[-1] - 1e-12), len(y) - 1)])


def indicadores(d: pd.DataFrame) -> list[dict]:
    y, w, upa, est = d["renda"].to_numpy(float), d["w"].to_numpy(float), d["UPA"].to_numpy(), d["Estrato"].to_numpy()
    p1, eleg, nr = d["p1"].to_numpy(bool) & np.isfinite(y), d["elegivel_nr"].to_numpy(bool), d["nr"].to_numpy(bool)
    linhas = []

    def add(ind, grupo, val, n=None, kish=None, ep=None):
        linhas.append({"indicador": ind, "grupo": grupo, "valor": val, "ep": ep, "n": n, "n_kish": kish})

    for g in b.GRUPOS:
        dg = b.dominio(d, g)
        m, ep, n, k = b.media_ep(100.0 * nr, w, upa, est, dg & eleg)
        add("nr", g, m, n, k, ep)
        ocup = d["ocup"].to_numpy(bool)
        m, ep, n, k = b.media_ep(100.0 * (ocup & ~p1), w, upa, est, dg & ocup)
        add("nr_sem_exigencia", g, m, n, k, ep)
        m, ep, n, k = b.media_ep(100.0 * p1, w, upa, est, dg)
        add("pct_p1_18mais", g, m, n, k, ep)

    regiao, instr = d["regiao"].to_numpy(), d["instr"].to_numpy()
    idade = pd.to_numeric(d["V2009"]).to_numpy(float)
    vd9 = d["VD4009"].to_numpy(object)
    sim = {"idade_media": idade, "pct_superior": 100.0 * (instr == 4), "pct_ate_fund_inc": 100.0 * (instr == 1),
           "pct_nordeste": 100.0 * (regiao == "2"), "pct_sudeste": 100.0 * (regiao == "3"),
           "pct_com_carteira": 100.0 * np.isin(vd9, ["01", "03", "05"]), "pct_conta_propria": 100.0 * (vd9 == "09")}
    ln = np.log(np.where(p1, y, 1.0))
    for g in ("Branca", "Negra"):
        dg = b.dominio(d, g) & p1
        for nome, v in sim.items():
            m, ep, n, k = b.media_ep(v, w, upa, est, dg)
            add(nome, g, m, n, k, ep)
        m, ep, n, k = b.media_ep(ln, w, upa, est, dg)
        add("ln_renda_media", g, m, n, k, ep)
    m, ep, n, k = b.media_ep(100.0 * b.dominio(d, "Negra"), w, upa, est, p1)
    add("pct_negra_p1", "Total", m, n, k, ep)

    dom_b, dom_n = b.dominio(d, "Branca") & p1, b.dominio(d, "Negra") & p1
    h, ep, mb, mn = b.hiato_ep(y, w, upa, est, dom_b, dom_n)
    add("H", "Branca×Negra", h, int(dom_n.sum()), None, ep)
    add("media_real", "Branca", mb)
    add("media_real", "Negra", mn)

    # R8.2.5: fator de calibração e hiato com o peso antes da calibração
    w0 = d["V1027"].to_numpy(float)
    for g in ("Branca", "Preta", "Parda", "Negra", "Indígena"):
        dg = b.dominio(d, g)
        add("R_calibracao", g, float(w[dg].sum() / w0[dg].sum()))
        add("pct_18mais_v1028", g, float(100 * w[dg].sum() / w.sum()))
        add("pct_18mais_sem_peso", g, float(100 * dg.mean()))
    add("H_v1027", "Branca×Negra", b.hiato_p1(d, "Negra", w0))

    # R8.2.2: grupo de rotação (visita 1 × visitas 2 a 5)
    vis = pd.to_numeric(d["V1016"]).to_numpy()
    for rot, m_ in (("visita1", vis == 1), ("visitas2a5", vis >= 2)):
        h, ep, _, _ = b.hiato_ep(y, w, upa, est, dom_b & m_, dom_n & m_)
        add(f"H_{rot}", "Branca×Negra", h, int((dom_n & m_).sum()), None, ep)
        m, ep, n, k = b.media_ep(100.0 * (instr == 4), w, upa, est, p1 & m_)
        add(f"pct_superior_{rot}", "Total", m, n, k, ep)
        add(f"n_{rot}", "Total", float(m_.sum()))
        add(f"soma_v1028_{rot}", "Total", float(w[m_].sum()))
    return linhas


def quantis_boot(d: pd.DataFrame) -> list[dict]:
    """P10, P50, P90 de Branca e Negra com EP de Rao-Wu (R8.2.2); `q` sobre os valores ordenados, peso da réplica."""
    y, w = d["renda"].to_numpy(float), d["w"].to_numpy(float)
    p1 = d["p1"].to_numpy(bool) & np.isfinite(y)
    upa_cod, mult = multiplicadores_rao_wu(d["UPA"].to_numpy(), d["Estrato"].to_numpy(), N_BOOT, 0)
    out = []
    for g in ("Branca", "Negra"):
        i = np.flatnonzero(b.dominio(d, g) & p1)
        i = i[np.argsort(y[i], kind="stable")]
        yo, wo, uo = y[i], w[i], upa_cod[i]
        for q in QS:
            pt = _quantil(yo, wo, q)
            rep = []
            for k in range(N_BOOT):
                c = np.cumsum(wo * mult[uo, k])
                rep.append(yo[min(np.searchsorted(c, q * c[-1] - 1e-12), len(yo) - 1)])
            out.append({"indicador": f"P{int(q*100)}", "grupo": g, "valor": pt, "ep": float(np.std(rep, ddof=1)),
                        "n": len(i), "n_kish": None})
    return out


def trimestres_de_janela() -> set[tuple[int, int]]:
    s = {(2020, 1), (2020, 2), (2021, 2), (2021, 3)}
    for a in range(2013, 2020):
        s |= {(a, 1), (a, 2), (a, 3)}
    return s


def serie() -> pd.DataFrame:
    partes, janela = [], trimestres_de_janela()
    for a, t in b.pares_trimestres():
        d = b.micro(a, t)
        ls = indicadores(d)
        if (a, t) in janela:
            ls += quantis_boot(d)
        df = pd.DataFrame(ls)
        df.insert(0, "trimestre", t)
        df.insert(0, "ano", a)
        partes.append(df)
        print(b.nome_q(a, t), "ok", flush=True)
    out = pd.concat(partes, ignore_index=True)
    out.to_csv(ARQ, index=False)
    return out


def _valor(s: pd.DataFrame, ind: str, g: str, tris) -> tuple[float, float]:
    """Média simples dos trimestres e seu EP, somando variâncias (ignora a covariância do painel; ficha R8.2.1)."""
    x = s[(s.indicador == ind) & (s.grupo == g)].set_index(["ano", "trimestre"]).loc[list(tris)]
    return float(x["valor"].mean()), float(np.sqrt((x["ep"].astype(float) ** 2).sum()) / len(x))


PRE = [(2019, 2), (2019, 3), (2019, 4), (2020, 1)]
TEL = [(2020, 2), (2020, 3), (2020, 4), (2021, 1), (2021, 2)]
RET = [(2021, 3), (2021, 4), (2022, 1), (2022, 2)]


def contrastes_nr(s: pd.DataFrame) -> pd.DataFrame:
    linhas, cache = [], {}
    for g in ("Branca", "Preta", "Parda", "Negra", "Indígena"):
        p, ep = _valor(s, "nr", g, PRE)
        for nome, tris in (("telefone − pré", TEL), ("retorno − pré", RET)):
            v, ev = _valor(s, "nr", g, tris)
            cache[(g, nome)] = (v - p, np.hypot(ev, ep))
            linhas.append({"contraste": nome, "grupo": g, "pre": p, "periodo": v, "delta": v - p, "ep": np.hypot(ev, ep)})
    for nome in ("telefone − pré", "retorno − pré"):
        dn, en = cache[("Negra", nome)]
        db, eb = cache[("Branca", nome)]
        linhas.append({"contraste": nome, "grupo": "Negra − Branca", "delta": dn - db, "ep": np.hypot(en, eb)})
    c = pd.DataFrame(linhas)
    c["ic_inf"], c["ic_sup"] = c["delta"] - b.Z95 * c["ep"], c["delta"] + b.Z95 * c["ep"]
    from scipy import stats
    c["p_valor"] = 2 * stats.norm.sf(np.abs(c["delta"] / c["ep"]))
    c = adicionar_fdr(c, None)
    q = "q_valor" if "q_valor" in c else [x for x in c.columns if x.startswith("q")][0]
    c["mudou"] = (c[q] < 0.05) & (c["delta"].abs() >= 0.5)
    return c


INDICADORES_JANELA = [("nr", "Branca"), ("nr", "Negra"), ("pct_p1_18mais", "Branca"), ("pct_p1_18mais", "Negra"),
                      ("pct_negra_p1", "Total"), ("H", "Branca×Negra")]
INDICADORES_JANELA += [(i, g) for g in ("Branca", "Negra") for i in
                       ("idade_media", "pct_superior", "pct_ate_fund_inc", "pct_nordeste", "pct_sudeste",
                        "pct_com_carteira", "pct_conta_propria", "ln_renda_media", "P10", "P50", "P90")]
JANELAS = {"J1 2020T1→2020T2": ((2020, 1), (2020, 2)), "J2 2021T2→2021T3": ((2021, 2), (2021, 3))}


def janelas(s: pd.DataFrame) -> pd.DataFrame:
    from scipy import stats
    linhas = []
    for ind, g in INDICADORES_JANELA:
        x = s[(s.indicador == ind) & (s.grupo == g)].set_index(["ano", "trimestre"])
        val, ep = x["valor"].astype(float), x["ep"].astype(float)
        for nome, (q0, q1) in JANELAS.items():
            anos = range(2013, 2020)
            pl = np.array([val[(a, q1[1])] - val[(a, q0[1])] for a in anos])
            v_pl = np.array([ep[(a, q1[1])] ** 2 + ep[(a, q0[1])] ** 2 for a in anos])
            D = val[q1] - val[q0] - pl.mean()
            e = np.sqrt(ep[q1] ** 2 + ep[q0] ** 2 + v_pl.sum() / len(anos) ** 2)
            desv = pl - pl.mean()
            linhas.append({"janela": nome, "indicador": ind, "grupo": g, "delta": val[q1] - val[q0], "sazonal": pl.mean(),
                           "D": D, "ep": e, "ic_inf": D - b.Z95 * e, "ic_sup": D + b.Z95 * e,
                           "max_abs_placebo": np.abs(desv).max(), "p_valor": 2 * stats.norm.sf(abs(D / e))})
    j = adicionar_fdr(pd.DataFrame(linhas), None)
    q = [c for c in j.columns if c.startswith("q")][0]
    j["descontinuidade"] = (j[q] < 0.05) & (j["D"].abs() > j["max_abs_placebo"])
    return j


def rotacao(s: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    base = [(2019, t) for t in (1, 2, 3, 4)]
    for ind, g in (("H", "Branca×Negra"), ("pct_superior", "Total")):
        for periodo, tris in (("2019", base), ("telefone 2020T2–2021T2", TEL), ("retorno 2021T3–2022T2", RET)):
            v1, e1 = _valor(s, f"{ind}_visita1", g, tris)
            v2, e2 = _valor(s, f"{ind}_visitas2a5", g, tris)
            linhas.append({"indicador": ind, "periodo": periodo, "visita1": v1, "visitas2a5": v2, "dif": v1 - v2,
                           "ep_dif": np.hypot(e1, e2)})
    r = pd.DataFrame(linhas)
    base_ = r[r.periodo == "2019"].set_index("indicador")
    r["contraste_vs_2019"] = r["dif"] - r["indicador"].map(base_["dif"])
    r["ep_contraste"] = np.where(r.periodo == "2019", np.nan, np.hypot(r["ep_dif"], r["indicador"].map(base_["ep_dif"])))
    r["ic_inf"], r["ic_sup"] = r["contraste_vs_2019"] - b.Z95 * r["ep_contraste"], r["contraste_vs_2019"] + b.Z95 * r["ep_contraste"]
    v = s[s.indicador.isin(["n_visita1", "n_visitas2a5", "soma_v1028_visita1", "soma_v1028_visitas2a5"])]
    v.pivot_table(index=["ano", "trimestre"], columns="indicador", values="valor").reset_index().to_csv(
        b.SAIDA / "r8_f2_rotacao_contato.csv", index=False)
    return r


DATAS_REPUB = [(2015, 4), (2019, 2), (2020, 2), (2024, 2)]


def vintage(s: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    linhas = []
    for g in ("Branca", "Preta", "Parda", "Negra", "Indígena"):
        x = s[(s.indicador == "R_calibracao") & (s.grupo == g)].set_index(["ano", "trimestre"])["valor"].astype(float)
        for (a, t) in DATAS_REPUB:
            q0 = (a - 1, 4) if t == 1 else (a, t - 1)
            pl = np.array([x[(y, t)] - x[((y - 1, 4) if t == 1 else (y, t - 1))] for y in range(2013, 2020)])
            D = x[(a, t)] - x[q0] - pl.mean()
            linhas.append({"data": b.nome_q(a, t), "grupo": g, "D": D, "max_abs_placebo": np.abs(pl - pl.mean()).max(),
                           "salto": abs(D) > np.abs(pl - pl.mean()).max()})
    saltos = pd.DataFrame(linhas)
    h1 = s[(s.indicador == "H") & (s.grupo == "Branca×Negra")].set_index(["ano", "trimestre"])["valor"].astype(float)
    h0 = s[(s.indicador == "H_v1027")].set_index(["ano", "trimestre"])["valor"].astype(float)
    qs = [(2012, 1), (2020, 3), (2021, 4), (2026, 2)]
    t = pd.DataFrame({"trimestre": [b.nome_q(*q) for q in qs], "H_v1028": [h1[q] for q in qs], "H_v1027": [h0[q] for q in qs]})
    t["dif"] = t["H_v1027"] - t["H_v1028"]
    return saltos, t


def contrastes() -> None:
    s = pd.read_csv(ARQ)
    nr = s[s.indicador.isin(["nr", "nr_sem_exigencia"])]
    nr.to_csv(b.SAIDA / "r8_f2_nao_resposta.csv", index=False)
    c = contrastes_nr(s)
    c.to_csv(b.SAIDA / "r8_f2_nr_contrastes.csv", index=False)
    j = janelas(s)
    j.to_csv(b.SAIDA / "r8_f2_janelas.csv", index=False)
    r = rotacao(s)
    r.to_csv(b.SAIDA / "r8_f2_rotacao.csv", index=False)
    sv, tv = vintage(s)
    sv.to_csv(b.SAIDA / "r8_f2_vintage_saltos.csv", index=False)
    tv.to_csv(b.SAIDA / "r8_f2_vintage_v1027.csv", index=False)
    pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_rows", 200)
    print(c.round(3).to_string())
    print(j[j.descontinuidade].round(3).to_string())
    print(r.round(3).to_string())
    print(sv[sv.salto].round(5).to_string())
    print(tv.round(3).to_string())


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    if modo in ("serie", "tudo"):
        serie()
    if modo in ("contrastes", "tudo"):
        contrastes()
