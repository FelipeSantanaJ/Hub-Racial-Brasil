"""Rumo ao 8, fichas R8.2.7 (medida de renda), R8.2.8 (universo: grade, Manski, hot-deck) e R8.2.10 (Preta × Parda).

Uso: python -m src.auditoria.r8_f2_renda [medida|universo|pretaparda|tudo]
Saídas em docs/auditoria: r8_f2_medida_renda.csv, r8_f2_topo.csv, r8_f2_universo_*.csv, r8_f2_preta_parda.csv.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria import r8_f2_base as b
from src.inference.multiplicidade import adicionar_fdr
from src.processing.bloco_a import multiplicadores_rao_wu
from src.processing.bloco_s import c_imbens_manski

N_MEDIDA, N_UNIV, N_PP = 500, 200, 500
pd.set_option("display.width", 240, "display.max_columns", 40, "display.max_rows", 300, "display.max_colwidth", 60)


def _q(y_ord, w_ord, q):
    c = np.cumsum(w_ord)
    return float(y_ord[min(np.searchsorted(c, q * c[-1] - 1e-12), len(y_ord) - 1)])


# ------------------------------------------------------------------ R8.2.7
EXTRA_R = ("VD4017", "VD4019", "VD4020")
CONCEITOS = {"a VD4016 habitual principal": ("VD4016", "defl_hab"), "b VD4017 efetiva principal": ("VD4017", "defl_efe"),
             "c VD4019 habitual todos": ("VD4019", "defl_hab"), "d VD4020 efetiva todos": ("VD4020", "defl_efe")}


class Medidas:
    def __init__(self, a: int, t: int):
        d = b.micro(a, t, EXTRA_R)
        d = d[d["raca"].isin(["Branca", "Preta", "Parda"])].reset_index(drop=True)
        self.nome = b.nome_q(a, t)
        self.u, self.mult = multiplicadores_rao_wu(d["UPA"].to_numpy(), d["Estrato"].to_numpy(), N_MEDIDA, a * 10 + t)
        self.w = d["w"].to_numpy(float)
        self.br = (d["raca"] == "Branca").to_numpy()
        self.ocup = d["ocup"].to_numpy(bool)
        self.vars = {}
        for nome, (v, de) in CONCEITOS.items():
            y = pd.to_numeric(d[v], errors="coerce").to_numpy(float) * d[de].to_numpy(float)
            ok = self.ocup & np.isfinite(y) & (y > 0)
            i = np.flatnonzero(ok)
            i = i[np.argsort(y[i], kind="stable")]
            self.vars[nome] = (y[i], i)

    def calcula(self, k=None) -> dict:
        wt = self.w if k is None else self.w * self.mult[self.u, k]
        out = {}
        for nome, (y, i) in self.vars.items():
            w, br = wt[i], self.br[i]
            mb, mn = np.average(y[br], weights=w[br]), np.average(y[~br], weights=w[~br])
            out[nome] = 100 * (mb / mn - 1)
            if nome.startswith("a"):
                c = np.cumsum(w) / w.sum()
                for rot, q in (("e até P99", .99), ("f até P99,9", .999)):
                    corte = y[min(np.searchsorted(c, q - 1e-12), len(y) - 1)]
                    s = y <= corte
                    out[rot] = 100 * (np.average(y[s & br], weights=w[s & br]) / np.average(y[s & ~br], weights=w[s & ~br]) - 1)
                for rot, q in (("g cauda de Pareto acima de P99", .99), ("g2 cauda de Pareto acima de P95", .95)):
                    u = y[min(np.searchsorted(c, q - 1e-12), len(y) - 1)]
                    ms = {}
                    for g, dom in (("B", br), ("N", ~br)):
                        alto = dom & (y > u)
                        alfa = w[alto].sum() / np.sum(w[alto] * np.log(y[alto] / u)) if alto.any() else np.nan
                        topo = u * alfa / (alfa - 1) if alfa > 1 else np.nan
                        ms[g] = (np.sum(w[dom & ~alto] * y[dom & ~alto]) + w[alto].sum() * topo) / w[dom].sum()
                    out[rot] = 100 * (ms["B"] / ms["N"] - 1)
                out["h diferença de ln (lp × 100)"] = 100 * (np.average(np.log(y[br]), weights=w[br]) - np.average(np.log(y[~br]), weights=w[~br]))
        return out


def medida() -> None:
    qs = {q: Medidas(*q) for q in [(2012, 1), (2012, 2), (2026, 1), (2026, 2)]}
    pt = {q: m.calcula() for q, m in qs.items()}
    rep = {q: pd.DataFrame([m.calcula(k) for k in range(N_MEDIDA)]) for q, m in qs.items()}
    print("réplicas ok", flush=True)
    ref = "a VD4016 habitual principal"
    linhas = []
    pares = {"2012T1→2026T2 (manchete)": ((2012, 1), (2026, 2)), "2012T1→2026T1 (mesmo trimestre)": ((2012, 1), (2026, 1)), "2012T2→2026T2 (mesmo trimestre)": ((2012, 2), (2026, 2))}
    for med in pt[(2012, 1)]:
        for q in ((2012, 1), (2026, 2)):
            dif = rep[q][med] - rep[q][ref]
            linhas.append({"medida": med, "estatistica": f"H {b.nome_q(*q)}", "valor": pt[q][med], "dif_vs_ref": pt[q][med] - pt[q][ref], "ep_dif": dif.std(ddof=1), "periodo": "manchete"})
        for nome, (q0, q1) in pares.items():
            v = pt[q0][med] - pt[q1][med]
            vr = pt[q0][ref] - pt[q1][ref]
            s = (rep[q0][med] - rep[q1][med]) - (rep[q0][ref] - rep[q1][ref])
            linhas.append({"medida": med, "estatistica": f"D {nome}", "valor": v, "dif_vs_ref": v - vr, "ep_dif": s.std(ddof=1), "periodo": nome})
    r = pd.DataFrame(linhas)
    com = r["medida"].ne(ref) & r["medida"].ne("h diferença de ln (lp × 100)") & r["ep_dif"].gt(0)
    r.loc[com, "p_valor"] = 2 * stats.norm.sf(np.abs(r.loc[com, "dif_vs_ref"] / r.loc[com, "ep_dif"]))
    r["p_valor"] = pd.to_numeric(r["p_valor"], errors="coerce")
    conf = r[r["periodo"].eq("manchete") | r["estatistica"].str.contains("manchete")]
    r.loc[conf.index, "q_bh"] = adicionar_fdr(conf, None)["p_valor_bh"]
    r["mexe"] = (r["q_bh"] < 0.05) & (r["dif_vs_ref"].abs() >= 1)
    r.to_csv(b.SAIDA / "r8_f2_medida_renda.csv", index=False)
    topo = []
    for q in [(2012, 1), (2026, 2)]:
        y, i = qs[q].vars[ref]
        w = qs[q].w[i]
        topo.append({"trimestre": b.nome_q(*q), "max_real": y.max(), "n_no_max": int((y == y.max()).sum()), "valores_distintos_top20": int(np.unique(y[-20:]).size), "P99": _q(y, w, .99), "P999": _q(y, w, .999),
                     "pct_massa_top1": 100 * (w * y)[y >= _q(y, w, .99)].sum() / (w * y).sum()})
    pd.DataFrame(topo).to_csv(b.SAIDA / "r8_f2_topo.csv", index=False)
    print(r.round(3).to_string())
    print(pd.DataFrame(topo).round(2).to_string())


# ------------------------------------------------------------------ R8.2.8
JANELAS = {"2012": [(2012, t) for t in (1, 2, 3, 4)], "2025T3–2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]}
COMPARA = [("Branca × Negra (total)", "Negra", None), ("Branca × Negra (homens)", "Negra", "1"), ("Branca × Negra (mulheres)", "Negra", "2"), ("Branca × Indígena", "Indígena", None)]
TETOS = {"P50": .5, "média": None, "P75": .75, "P90": .9}
PISOS = {"0": 0, "P5": .05, "P10": .10, "P25": .25}
YMAX = {"P95": .95, "P99": .99, "P99,9": .999}


def _stats(y, w, uni, p1):
    """p, média e quantis do grupo, dado o universo `uni` (massa total) e P1."""
    pp = p1 & uni
    wp = w[pp]
    p = wp.sum() / w[uni].sum()
    m = np.sum(wp * y[pp]) / wp.sum()
    out = {"p": p, "m": m}
    c = np.cumsum(wp)
    for q in (.05, .10, .25, .50, .75, .90):
        out[f"q{q}"] = y[pp][min(np.searchsorted(c, q * c[-1] - 1e-12), len(wp) - 1)]
    return out


def _lim(s, piso, teto):
    pis = 0.0 if piso == 0 else s[f"q{piso}"]
    tet = s["m"] if teto is None else s[f"q{teto}"]
    return s["p"] * s["m"] + (1 - s["p"]) * pis, s["p"] * s["m"] + (1 - s["p"]) * tet


def universo() -> None:
    linhas, hot = [], []
    for jan, tris in JANELAS.items():
        d = pd.concat([b.micro(a, t) for a, t in tris], ignore_index=True)
        y = d["renda"].to_numpy(float)
        o = np.argsort(np.nan_to_num(y), kind="stable")
        d, y = d.iloc[o].reset_index(drop=True), y[o]
        w = d["w"].to_numpy(float)
        p1 = d["p1"].to_numpy(bool) & np.isfinite(y)
        eleg = d["elegivel_nr"].to_numpy(bool) | p1
        u, mult = multiplicadores_rao_wu(d["UPA"].to_numpy(), d["Estrato"].to_numpy(), N_UNIV, 2012 if jan == "2012" else 2026)
        sexo = d["sexo"].to_numpy()
        doms = {}
        for rot, g, sx in COMPARA:
            f = np.ones(len(d), bool) if sx is None else sexo == sx
            doms[rot] = (b.dominio(d, "Branca") & f, b.dominio(d, g) & f)
        ymax = {k: _q(y[p1], w[p1], q) for k, q in YMAX.items()}
        for popn, base in (("A: ocupados elegíveis", eleg), ("B: todos os 18+", np.ones(len(d), bool))):
            for rot, (db, dg) in doms.items():
                def todos(wt):
                    return _stats(y, wt, base & db, p1), _stats(y, wt, base & dg, p1)
                sb, sg = todos(w)
                reps = [todos(w * mult[u, k]) for k in range(N_UNIV)]
                casos = [(f"piso {pn}, teto {tn}", pv, tv, None) for pn, pv in PISOS.items() for tn, tv in TETOS.items()
                         if not (pv and tv is not None and pv >= tv)]
                casos += [(f"Manski [0, {kn}]", 0, None, kv) for kn, kv in ymax.items()]
                for nome, pv, tv, ym in casos:
                    def hh(a, c):
                        if ym is None:
                            la, ua = _lim(a, pv, tv)
                            lc, uc = _lim(c, pv, tv)
                        else:
                            la, ua = a["p"] * a["m"], a["p"] * a["m"] + (1 - a["p"]) * ym
                            lc, uc = c["p"] * c["m"], c["p"] * c["m"] + (1 - c["p"]) * ym
                        return 100 * (la / uc - 1), 100 * (ua / lc - 1)
                    lo, hi = hh(sb, sg)
                    rr = np.array([hh(a, c) for a, c in reps])
                    e1, e2 = rr[:, 0].std(ddof=1), rr[:, 1].std(ddof=1)
                    cc = c_imbens_manski(hi - lo, max(e1, e2))
                    linhas.append({"janela": jan, "populacao": popn, "comparacao": rot, "cenario": nome, "p_branca": 100 * sb["p"], "p_grupo": 100 * sg["p"], "H_p1": 100 * (sb["m"] / sg["m"] - 1),
                                   "limite_inf": lo, "limite_sup": hi, "ep_inf": e1, "ep_sup": e2, "ic_inf": lo - cc * e1, "ic_sup": hi + cc * e2,
                                   "teto_ge_media": (ym is None) and (tv is None or tv >= .75), "falha": lo <= 0, "falha_ic": lo - cc * e1 <= 0})
                print(jan, popn[:1], rot, flush=True)
        hot += _hotdeck(d, y, w, p1, eleg, doms, jan)
    g = pd.DataFrame(linhas)
    g.to_csv(b.SAIDA / "r8_f2_universo_grade.csv", index=False)
    h = pd.DataFrame(hot)
    h.to_csv(b.SAIDA / "r8_f2_universo_hotdeck.csv", index=False)
    g2 = g[~g["cenario"].str.startswith("Manski")]
    res = g2.groupby(["janela", "populacao", "comparacao"]).agg(pontos=("falha", "size"), falha=("falha", "sum"), falha_ic=("falha_ic", "sum"), min_lim=("limite_inf", "min"), max_lim=("limite_sup", "max")).reset_index()
    res.to_csv(b.SAIDA / "r8_f2_universo_resumo.csv", index=False)
    print(res.round(2).to_string())
    print(g[g["cenario"].str.startswith("Manski")][["janela", "populacao", "comparacao", "cenario", "limite_inf", "limite_sup", "ic_inf", "ic_sup"]].round(1).to_string())
    print(h.round(2).to_string())


def _hotdeck(d, y, w, p1, eleg, doms, jan, m=20) -> list[dict]:
    """Hot-deck por célula raça × sexo × idade × instrução × UF (colapso: região, Brasil), m imputações, regra de Rubin. Suposição."""
    rng = np.random.default_rng(2082)
    upa, est = d["UPA"].to_numpy(), d["Estrato"].to_numpy()
    base = ["raca", "sexo", "fx", "instr"]
    chaves = {"uf": base + ["UF"], "reg": base + ["regiao"], "br": base}
    doadores = {}
    for nv, ch in chaves.items():
        doadores[nv] = {k: i for k, i in d[p1].groupby(ch, sort=False, observed=True).indices.items()}
    idx_p1 = np.flatnonzero(p1)
    saida = []
    for popn, recv in (("A: ocupados elegíveis", eleg & ~p1), ("B: todos os 18+", ~p1)):
        ir = np.flatnonzero(recv)
        lista = {nv: list(map(tuple, d.iloc[ir][ch].astype(object).to_numpy())) if len(ch) > 1 else None for nv, ch in chaves.items()}
        fontes = []
        for pos in range(len(ir)):
            esc = None
            for nv in ("uf", "reg", "br"):
                k = lista[nv][pos]
                g = doadores[nv].get(k)
                if g is not None and len(g) >= 30:
                    esc = g
                    break
            fontes.append(esc)
        for rot, (db, dg) in doms.items():
            ests, vars_ = [], []
            for _ in range(m):
                yi = np.where(p1, y, np.nan)
                for pos, g in zip(ir, fontes):
                    if g is not None:
                        gi = idx_p1[g]
                        yi[pos] = y[gi[rng.integers(len(gi))]]
                ok = np.isfinite(yi)
                h, ep, _, _ = b.hiato_ep(np.nan_to_num(yi), w, upa, est, db & ok & (p1 | recv), dg & ok & (p1 | recv))
                ests.append(h)
                vars_.append(ep ** 2)
            qb, ub, bb = np.mean(ests), np.mean(vars_), np.var(ests, ddof=1)
            tot = ub + (1 + 1 / m) * bb
            zero = np.where(p1, y, 0.0)
            hz, epz, _, _ = b.hiato_ep(zero, w, upa, est, db & (p1 | recv), dg & (p1 | recv))
            hp1, _, _, _ = b.hiato_ep(np.nan_to_num(y), w, upa, est, db & p1, dg & p1)
            saida.append({"janela": jan, "populacao": popn, "comparacao": rot, "H_p1": hp1, "H_hotdeck": qb, "ep_rubin": np.sqrt(tot), "dif_vs_p1": qb - hp1, "H_excluidos_em_zero": hz, "ep_zero": epz})
        print("hot-deck", jan, popn[:1], flush=True)
    return saida


# ------------------------------------------------------------------ R8.2.10
def pretaparda() -> None:
    per = {"2012T1": [(2012, 1)], "2026T2": [(2026, 2)], "2020T3": [(2020, 3)], "2021T4": [(2021, 4)], "2012": [(2012, t) for t in (1, 2, 3, 4)], "2025T3–2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]}
    dados = {}
    for i, (n, tris) in enumerate(per.items()):
        d = pd.concat([b.micro(a, t) for a, t in tris], ignore_index=True)
        y = d["renda"].to_numpy(float)
        p1 = d["p1"].to_numpy(bool) & np.isfinite(y)
        u, mult = multiplicadores_rao_wu(d["UPA"].to_numpy(), d["Estrato"].to_numpy(), N_PP, 7000 + i)
        dados[n] = dict(y=y, w=d["w"].to_numpy(float), u=u, mult=mult, **{g: b.dominio(d, g) & p1 for g in ("Branca", "Preta", "Parda", "Negra")})

    def med(n, k=None):
        x = dados[n]
        w = x["w"] if k is None else x["w"] * x["mult"][x["u"], k]
        out = {g: float(np.sum(w[x[g]] * x["y"][x[g]]) / w[x[g]].sum()) for g in ("Branca", "Preta", "Parda", "Negra")}
        out["sPr"] = w[x["Preta"]].sum() / w[x["Negra"]].sum()
        return out

    def calc(k=None):
        m = {n: med(n, k) for n in per}
        h = lambda n, g: 100 * (m[n]["Branca"] / m[n][g] - 1)  # noqa: E731
        o = {}
        for rot, a, c in (("2012T1→2026T2", "2012T1", "2026T2"), ("2020T3→2021T4", "2020T3", "2021T4"), ("2012→2025T3–2026T2 (anual)", "2012", "2025T3–2026T2")):
            for g in ("Preta", "Parda", "Negra"):
                o[f"H_{g} {a}"], o[f"H_{g} {c}"] = h(a, g), h(c, g)
                o[f"D_{g} {rot}"] = h(a, g) - h(c, g)
            o[f"D_Preta − D_Parda {rot}"] = o[f"D_Preta {rot}"] - o[f"D_Parda {rot}"]
            s0 = m[a]["sPr"]
            cf = s0 * m[c]["Preta"] + (1 - s0) * m[c]["Parda"]
            o[f"H_Negra {c}, composição interna de {a}"] = 100 * (m[c]["Branca"] / cf - 1)
            o[f"efeito composição interna em D_Negra {rot}"] = o[f"H_Negra {c}, composição interna de {a}"] - h(c, "Negra")
            o[f"% Preta em Negra {a}"], o[f"% Preta em Negra {c}"] = 100 * s0, 100 * m[c]["sPr"]
        return o

    pt = calc()
    rep = pd.DataFrame([calc(k) for k in range(N_PP)])
    r = pd.DataFrame({"estatistica": list(pt), "valor": list(pt.values()), "ep": [rep[c].std(ddof=1) for c in pt]})
    r["ic_inf"], r["ic_sup"] = r["valor"] - b.Z95 * r["ep"], r["valor"] + b.Z95 * r["ep"]
    fam = r["estatistica"].str.match(r"^D_(Preta|Parda|Preta − D_Parda) ") & ~r["estatistica"].str.contains("anual")
    r.loc[fam, "p_valor"] = 2 * stats.norm.sf(np.abs(r.loc[fam, "valor"] / r.loc[fam, "ep"]))
    r.loc[fam, "q_bh"] = adicionar_fdr(r[fam].copy(), None)["p_valor_bh"]
    r.to_csv(b.SAIDA / "r8_f2_preta_parda.csv", index=False)
    print(r.round(3).to_string())


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    if modo in ("medida", "tudo"):
        medida()
    if modo in ("pretaparda", "tudo"):
        pretaparda()
    if modo in ("universo", "tudo"):
        universo()
