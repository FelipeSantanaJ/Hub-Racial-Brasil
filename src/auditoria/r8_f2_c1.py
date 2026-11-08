"""Rumo ao 8, ficha R8.2.0: faixa identificada da queda do hiato (2012T1→2026T2) e degrau do critério C1 do anexo C.

Lê a troca líquida e ρ de docs/auditoria/r8_f2_troca_*.csv (R8.2.4). Saídas: r8_f2_c1.csv (regra e sensibilidades) e
r8_f2_c1_nao_resposta.csv (limites por trimestre).

Uso: python -m src.auditoria.r8_f2_c1
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src.auditoria import r8_f2_base as b
from src.auditoria.r8_f2_painel import hiato_cf
from src.processing.bloco_a import multiplicadores_rao_wu
from src.processing.bloco_s import c_imbens_manski

N_BOOT = 500
GRADE_T = 15
MIN_N = 30


def _q_pond(y: np.ndarray, w: np.ndarray, q: float) -> float:
    o = np.argsort(y, kind="stable")
    c = np.cumsum(w[o])
    return float(y[o][min(np.searchsorted(c, q * c[-1] - 1e-12), len(y) - 1)])


def _quantis_celula(g: pd.DataFrame, chaves: list[str], qs: tuple[float, float]) -> pd.DataFrame:
    """Quantis ponderados de `renda` por célula, só para células com pelo menos MIN_N respondentes."""
    linhas = []
    for k, x in g.groupby(chaves, sort=False, observed=True):
        if len(x) >= MIN_N:
            y, w = x["renda"].to_numpy(float), x["peso"].to_numpy(float)
            linhas.append((*(k if isinstance(k, tuple) else (k,)), _q_pond(y, w, qs[0]), _q_pond(y, w, qs[1])))
    return pd.DataFrame(linhas, columns=[*chaves, "qL", "qU"])


class Trimestre:
    """Microdado de uma janela já reduzido às massas que os limites usam, com multiplicadores de Rao-Wu."""

    def __init__(self, tris: list[tuple[int, int]], seed: int, peso: str = "V1028", qs=(0.10, 0.90),
                 multiplicadores=None):
        d = pd.concat([b.micro(a, t) for a, t in tris], ignore_index=True)
        d["peso"] = d[peso].astype(float)
        d = d[d["raca"].isin(["Branca", "Preta", "Parda"])].copy()
        d["grupo"] = np.where(d["raca"] == "Branca", "Branca", "Negra")
        self.d = d
        self.qs = qs
        if multiplicadores is None:
            self.u, self.mult = multiplicadores_rao_wu(d["UPA"].to_numpy(), d["Estrato"].to_numpy(), N_BOOT, seed)
        else:
            self.u, self.mult = multiplicadores
        self._quantis()

    def _quantis(self) -> None:
        """qL e qU de cada pessoa da sua célula; colapso UF → região → Brasil quando há menos de MIN_N respondentes."""
        d = self.d
        p1 = d["p1"].to_numpy(bool) & np.isfinite(d["renda"].to_numpy(float))
        r = d[p1]
        base = ["raca", "sexo", "fx", "instr"]
        d["qL"], d["qU"] = np.nan, np.nan
        for extra in (["UF"], ["regiao"], []):
            q = _quantis_celula(r, base + extra, self.qs)
            if extra == []:
                x = d[base].merge(q, on=base, how="left")
            else:
                x = d[base + extra].merge(q, on=base + extra, how="left")
            d["qL"] = d["qL"].where(d["qL"].notna(), x["qL"].to_numpy())
            d["qU"] = d["qU"].where(d["qU"].notna(), x["qU"].to_numpy())
        for g, x in r.groupby("grupo"):
            m = (d["grupo"] == g).to_numpy()
            yy, ww = x["renda"].to_numpy(float), x["peso"].to_numpy(float)
            d.loc[m, "qL"] = d.loc[m, "qL"].fillna(_q_pond(yy, ww, self.qs[0]))
            d.loc[m, "qU"] = d.loc[m, "qU"].fillna(_q_pond(yy, ww, self.qs[1]))
        self.p1, self.nr = p1, d["nr"].to_numpy(bool)
        self.y = np.nan_to_num(d["renda"].to_numpy(float))
        self.qL, self.qU = d["qL"].to_numpy(float), d["qU"].to_numpy(float)
        self.w = d["peso"].to_numpy(float)
        self.gb = (d["grupo"] == "Branca").to_numpy()
        self.gn = (d["grupo"] == "Negra").to_numpy()

    def massas(self, k=None, teto_fixo=None, s: float = 0.0) -> dict:
        """W, M observados e M nos limites (`_L`, `_U`) de cada grupo. `s` = parcela de P1 tratada como imputada (grade g)."""
        w = self.w if k is None else self.w * self.mult[self.u, k]
        out = {}
        for g, dom in (("Branca", self.gb), ("Negra", self.gn)):
            pp, nn = dom & self.p1, dom & self.nr
            wp, wn = w[pp].sum(), w[nn].sum()
            soma = (w[pp] * self.y[pp]).sum()
            ql = self.qL[nn] if teto_fixo is None else np.zeros(nn.sum())
            qu = self.qU[nn] if teto_fixo is None else np.full(nn.sum(), teto_fixo)
            sl, su = (w[nn] * ql).sum(), (w[nn] * qu).sum()
            if s:
                sl += s * ((w[pp] * self.qL[pp]).sum() - soma)
                su += s * ((w[pp] * self.qU[pp]).sum() - soma)
            out[f"W_{g}"], out[f"M_{g}"] = wp, soma / wp
            out[f"W_nr_{g}"] = wn
            out[f"L_{g}"], out[f"U_{g}"] = (soma + sl) / (wp + wn), (soma + su) / (wp + wn)
        out["W_P1"] = out["W_Branca"] + out["W_Negra"]
        return out


def _h(mb: float, mn: float) -> float:
    return 100 * (mb / mn - 1)


def limites_2012(m: dict) -> tuple[float, float]:
    return _h(m["L_Branca"], m["U_Negra"]), _h(m["U_Branca"], m["L_Negra"])


def _dict_cf(m: dict, lado: str) -> dict:
    """Massas para `hiato_cf`, com os grupos no limite que maximiza (U) ou minimiza (L) o hiato."""
    b_, n_ = ("U_Branca", "L_Negra") if lado == "U" else ("L_Branca", "U_Negra")
    wb, wn = m["W_Branca"] + m["W_nr_Branca"], m["W_Negra"] + m["W_nr_Negra"]
    return {"W_Branca": wb, "W_Negra": wn, "W_P1": wb + wn, "M_Branca": m[b_], "M_Negra": m[n_]}


def limites_2026(m: dict, grade_t: np.ndarray, ms_func) -> tuple[float, float, tuple, tuple]:
    """(L, U) de H na grade de troca × seleção, e o ponto da grade que dá cada limite (t, índice da seleção)."""
    lo, hi, a_lo, a_hi = np.inf, -np.inf, None, None
    for lado in ("L", "U"):
        mm = _dict_cf(m, lado)
        for t in grade_t:
            for j, ms in enumerate(ms_func(mm, t)):
                h = hiato_cf(mm, t, ms, "N→B")
                if h < lo:
                    lo, a_lo = h, (t, j)
                if h > hi:
                    hi, a_hi = h, (t, j)
    return lo, hi, a_lo, a_hi


def avalia(t12: Trimestre, t26: Trimestre, grade_t: np.ndarray, ms_func, rotulo: str, s: float = 0.0, teto=None,
           t12_alt: Trimestre | None = None, t26_alt: Trimestre | None = None) -> dict:
    """D_L, D_U e o IC de Imbens–Manski. Com `*_alt` (V1027), os limites ficam com o pior caso das duas pesagens."""
    m12, m26 = t12.massas(None, teto, s), t26.massas(None, teto, s)
    l12, u12 = limites_2012(m12)
    l26, u26, a_lo, a_hi = limites_2026(m26, grade_t, ms_func)
    alt_L, alt_U = (t12, t26), (t12, t26)
    if t12_alt is not None:
        ma12, ma26 = t12_alt.massas(None, teto, s), t26_alt.massas(None, teto, s)
        la12, ua12 = limites_2012(ma12)
        la26, ua26, ab_lo, ab_hi = limites_2026(ma26, grade_t, ms_func)
        if la12 - ua26 < l12 - u26:
            l12, u26, a_hi, alt_L = la12, ua26, ab_hi, (t12_alt, t26_alt)
        if ua12 - la26 > u12 - l26:
            u12, l26, a_lo, alt_U = ua12, la26, ab_lo, (t12_alt, t26_alt)
    dl, du = l12 - u26, u12 - l26

    def rep_L(k):
        mm12, mm26 = alt_L[0].massas(k, teto, s), alt_L[1].massas(k, teto, s)
        d_ = _dict_cf(mm26, "U")
        return limites_2012(mm12)[0] - hiato_cf(d_, a_hi[0], ms_func(d_, a_hi[0])[a_hi[1]], "N→B")

    def rep_U(k):
        mm12, mm26 = alt_U[0].massas(k, teto, s), alt_U[1].massas(k, teto, s)
        d_ = _dict_cf(mm26, "L")
        return limites_2012(mm12)[1] - hiato_cf(d_, a_lo[0], ms_func(d_, a_lo[0])[a_lo[1]], "N→B")

    sl = float(np.std([rep_L(k) for k in range(N_BOOT)], ddof=1))
    su = float(np.std([rep_U(k) for k in range(N_BOOT)], ddof=1))
    c = c_imbens_manski(du - dl, max(sl, su))
    li, ls = dl - c * sl, du + c * su
    degrau = "sem ressalva" if li >= 4 else ("par de contexto" if li > 0 else "não afirmável")
    return {"cenario": rotulo, "H_2012_L": l12, "H_2012_U": u12, "H_2026_L": l26, "H_2026_U": u26, "D_L": dl, "D_U": du,
            "ep_D_L": sl, "ep_D_U": su, "c_IM": c, "LI": li, "LS": ls, "degrau_com_IC": degrau,
            "degrau_sem_IC": "sem ressalva" if dl >= 4 else ("par de contexto" if dl > 0 else "não afirmável"),
            "t_em_U26": a_hi[0], "selecao_em_U26": a_hi[1]}


def main() -> None:
    liq = pd.read_csv(b.SAIDA / "r8_f2_troca_liquida.csv")
    rho = pd.read_csv(b.SAIDA / "r8_f2_troca_rho.csv")
    tt = liq[(liq.fluxo_liquido == "B→N") & (liq.universo == "P1 nos dois")].iloc[0]
    rr = rho[(rho.transicao == "B→N") & (rho.referencia == "destino")].iloc[0]
    coo = pd.read_csv(b.SAIDA / "r8_f2_troca_coorte.csv")
    coo = coo[coo["coorte"] <= 1990]
    t_coorte = float(-np.average(coo["dif_branca"], weights=coo["massa"]))

    q12, q26 = [(2012, 1)], [(2026, 2)]
    t12, t26 = Trimestre(q12, 121), Trimestre(q26, 262)
    a12 = Trimestre(q12, 121, "V1027", multiplicadores=(t12.u, t12.mult))
    a26 = Trimestre(q26, 262, "V1027", multiplicadores=(t26.u, t26.mult))

    def medido(mm, t):
        return [rr.ic_inf * mm["M_Negra"], rr.ic_sup * mm["M_Negra"]]

    def origem(mm, t):
        return [mm["M_Branca"]]

    gt = np.linspace(min(0.0, tt.ic_inf), max(0.0, tt.ic_sup), GRADE_T)
    linhas = []
    sem = np.array([0.0])
    # linha de base, sem nenhum limite
    m12, m26 = t12.massas(), t26.massas()
    h12, h26 = _h(m12["M_Branca"], m12["M_Negra"]), _h(m26["M_Branca"], m26["M_Negra"])
    rep = [_h(*(lambda x: (x["M_Branca"], x["M_Negra"]))(t12.massas(k))) - _h(*(lambda x: (x["M_Branca"], x["M_Negra"]))(t26.massas(k)))
           for k in range(N_BOOT)]
    e0 = float(np.std(rep, ddof=1))
    base = {"H_2012T1": h12, "H_2026T2": h26, "D": h12 - h26, "ep_D": e0, "LI_sem_limites": h12 - h26 - b.Z95 * e0,
            "LS_sem_limites": h12 - h26 + b.Z95 * e0,
            "pct_nr_2012": {g: 100 * m12[f"W_nr_{g}"] / (m12[f"W_{g}"] + m12[f"W_nr_{g}"]) for g in ("Branca", "Negra")},
            "pct_nr_2026": {g: 100 * m26[f"W_nr_{g}"] / (m26[f"W_{g}"] + m26[f"W_nr_{g}"]) for g in ("Branca", "Negra")},
            "t_medido": tt.t_acumulado_pp, "t_ic": [tt.ic_inf, tt.ic_sup], "rho": rr.rho, "rho_ic": [rr.ic_inf, rr.ic_sup],
            "t_coorte": t_coorte}
    (b.SAIDA / "r8_f2_c1_base.json").write_text(json.dumps(base, ensure_ascii=False, indent=2), encoding="utf-8")
    print(base, flush=True)

    linhas.append(avalia(t12, t26, gt, medido, "REGRA: P10–P90, t medido, ρ medido, V1028 e V1027", t12_alt=a12, t26_alt=a26))
    print(linhas[-1], flush=True)
    linhas.append(avalia(t12, t26, sem, medido, "só não resposta P10–P90 (sem troca, V1028)"))
    linhas.append(avalia(t12, t26, gt, medido, "(só V1028) P10–P90, t medido, ρ medido"))
    linhas.append(avalia(t12, t26, np.linspace(0, t_coorte, 7), medido, "(b) t da coorte, ρ medido", t12_alt=a12, t26_alt=a26))
    y99 = _q_pond(t26.y[t26.p1], t26.w[t26.p1], 0.99)
    y99_12 = _q_pond(t12.y[t12.p1], t12.w[t12.p1], 0.99)
    # (c) Manski: teto = P99 nacional de cada trimestre
    m_ = avalia(t12, t26, gt, medido, "x", teto=y99)  # sobrescrito abaixo com o teto de 2012
    t12_c, t26_c = t12.massas(None, y99_12), t26.massas(None, y99)
    l_, u_ = limites_2012(t12_c)
    l6, u6, _, _ = limites_2026(t26_c, gt, medido)
    linhas.append({"cenario": "(c) Manski [0; P99 nacional] (pontual; sem IC)", "H_2012_L": l_, "H_2012_U": u_, "H_2026_L": l6, "H_2026_U": u6,
                   "D_L": l_ - u6, "D_U": u_ - l6, "degrau_sem_IC": "sem ressalva" if l_ - u6 >= 4 else ("par de contexto" if l_ - u6 > 0 else "não afirmável")})
    del m_
    t12d, t26d = Trimestre(q12, 121, qs=(0.25, 0.75)), Trimestre(q26, 262, qs=(0.25, 0.75))
    linhas.append(avalia(t12d, t26d, gt, medido, "(d) P25–P75"))
    for nome, g_t in (("t = 3", np.array([0.0, 3.0])), ("t da coorte", np.array([0.0, t_coorte]))):
        linhas.append(avalia(t12, t26, g_t, origem, f"(e) quem troca tem a média da origem (Branca), {nome}"))
    for s in (0.05, 0.10, 0.20):
        linhas.append(avalia(t12, t26, gt, medido, f"(g) {int(s * 100)}% de P1 imputado, entre P10 e P90", s=s))
        print(linhas[-1]["cenario"], round(linhas[-1]["LI"], 3), flush=True)
    j12, j26 = Trimestre([(2012, t) for t in (1, 2, 3, 4)], 1201), Trimestre([(2025, 3), (2025, 4), (2026, 1), (2026, 2)], 2601)
    linhas.append(avalia(j12, j26, gt, medido, "(f) janelas anuais: 2012 × 2025T3–2026T2"))
    r = pd.DataFrame(linhas)
    r.to_csv(b.SAIDA / "r8_f2_c1.csv", index=False)
    pd.set_option("display.width", 240, "display.max_columns", 30, "display.max_colwidth", 62)
    print(r[["cenario", "H_2012_L", "H_2012_U", "H_2026_L", "H_2026_U", "D_L", "D_U", "ep_D_L", "ep_D_U", "LI", "LS", "degrau_com_IC", "degrau_sem_IC"]].round(2).to_string())


if __name__ == "__main__":
    main()
