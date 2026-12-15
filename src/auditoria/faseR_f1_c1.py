"""Fase R, roteiro F1 (b): segundo cálculo independente da faixa e do IC da C1 (ficha R8.2.0), por cenário.

Reescrito a partir da ficha, sem importar `r8_f2_*`, `bloco_a` nem `bloco_s`. Difere do cálculo publicado em:
- microdado lido por SQL próprio;
- EP de cada limite pelos 200 pesos replicados do IBGE (2012T1 e 2026T2), Var = Σ(θ_r − θ̂)²/(R − 1), no lugar do
  bootstrap de Rao–Wu (500); P10/P90 das células fixos nas réplicas (mesma simplificação da ficha); com V1027, a
  réplica é V1027·V1028_r/V1028 (aproximação declarada em `faseR_f1_desenho.md`);
- c de Imbens–Manski por bisseção própria.
O ponto da grade (lado, t, seleção) que dá cada limite é escolhido com o peso principal e mantido nas réplicas.
Cenário (f) (janelas de 4 trimestres): só pontual.

Uso: python -m src.auditoria.faseR_f1_c1   → docs/auditoria/faseR_f1_c1.csv
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.stats import norm

RAIZ = Path(__file__).resolve().parents[2]
EXTRATO = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet"
REPLICADOS = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "pesos_replicados"
DEFLATOR = RAIZ / "data" / "processed" / "deflator_ibge.parquet"
AUD = RAIZ / "docs" / "auditoria"
SAIDA = AUD / "faseR_f1_c1.csv"
R = 200
MIN_N = 30
CHAVES = ["UPA", "V1008", "V1014", "V2003"]


def q_inf(y: np.ndarray, w: np.ndarray, p: float) -> float:
    """Menor y com peso acumulado ≥ p·total (tolerância 1e-12 no limiar, como a convenção do Hub)."""
    o = np.argsort(y, kind="stable"); c = np.cumsum(w[o])
    return float(y[o][min(np.searchsorted(c, p * c[-1] - 1e-12), len(y) - 1)])


def ler(ano: int, tri: int, replicas: bool) -> pd.DataFrame:
    rep = ", " + ", ".join(f"r.V1028{i:03d} AS r{i}" for i in range(1, R + 1)) if replicas else ""
    junta = (f"JOIN read_parquet('{REPLICADOS.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') r "
             f"USING ({', '.join(CHAVES)})") if replicas else ""
    if replicas:
        d = ler(ano, tri, False)
        n = len(d)
    out = duckdb.sql(f"""
        SELECT p.UF uf, p.V2007 sexo, p.V2009 idade, p.V2010 cor, p.VD3004 instr, p.V1027 v1027, p.V1028 v1028,
               p.VD4016 * d.deflator_habitual y,
               p.VD4002 = '1' AND p.VD4016 > 0 AS p1,
               p.VD4002 = '1' AND NOT (p.VD4016 > 0 AND p.VD4016 IS NOT NULL)
                 AND p.V4010 IS NOT NULL AND p.V4010 NOT IN ('0000', '0', '') AND coalesce(p.VD4009, '') <> '10' AS nr
               {rep}
        FROM read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') p
        JOIN read_parquet('{DEFLATOR.as_posix()}') d ON d.ano = {ano} AND d.trimestre = {tri} AND d.UF = p.UF
        {junta}
        WHERE p.V2009 >= 18 AND p.V2010 IN ('1', '2', '4')
        ORDER BY p.UPA, p.V1008, p.V1014, p.V2003""").df()  # ordem fixa (r25 A1)
    if replicas:
        assert len(out) == n, f"{ano}T{tri}: junção com as réplicas perdeu linhas ({len(out)} de {n})"
    return out


class Base:
    """Pessoas de P1 e sem resposta, quantis de célula e matriz de pesos (coluna 0 = principal)."""

    def __init__(self, d: pd.DataFrame, qs=(0.10, 0.90), peso="v1028", replicas=False):
        d = d.copy()
        d["p1"] = d["p1"].fillna(False).astype(bool); d["nr"] = d["nr"].fillna(False).astype(bool)
        d["raca"] = d.cor.map({"1": "B", "2": "P", "4": "Pa"})
        d["neg"] = d.cor.isin(["2", "4"])
        d["fx"] = pd.cut(d.idade.astype(int), [17, 29, 39, 49, 59, 200], labels=False)
        d["i4"] = d.instr.map({"1": 1, "2": 1, "3": 2, "4": 2, "5": 3, "6": 3, "7": 4}).fillna(0).astype(int)
        d["reg"] = d.uf.astype(str).str[0]
        d["w"] = d[peso].astype(float)
        resp = d[d.p1]
        d["qL"] = np.nan; d["qU"] = np.nan
        for extra in (["uf"], ["reg"], []):
            k = ["raca", "sexo", "fx", "i4"] + extra
            t = (resp.groupby(k, observed=True)
                 .apply(lambda x: pd.Series({"n": len(x), "L": q_inf(x.y.to_numpy(float), x.w.to_numpy(float), qs[0]),
                                             "U": q_inf(x.y.to_numpy(float), x.w.to_numpy(float), qs[1])}),
                        include_groups=False).reset_index())
            t = t[t.n >= MIN_N]
            m = d[k].merge(t, on=k, how="left")
            d["qL"] = d.qL.fillna(pd.Series(m.L.to_numpy(), index=d.index))
            d["qU"] = d.qU.fillna(pd.Series(m.U.to_numpy(), index=d.index))
        for neg in (False, True):
            x = resp[resp.neg == neg]; sel = d.neg == neg
            d.loc[sel, "qL"] = d.loc[sel, "qL"].fillna(q_inf(x.y.to_numpy(float), x.w.to_numpy(float), qs[0]))
            d.loc[sel, "qU"] = d.loc[sel, "qU"].fillna(q_inf(x.y.to_numpy(float), x.w.to_numpy(float), qs[1]))
        d = d[d.p1 | d.nr].reset_index(drop=True)
        self.y = np.nan_to_num(d.y.to_numpy(float)); self.qL = d.qL.to_numpy(float); self.qU = d.qU.to_numpy(float)
        self.p1 = d.p1.to_numpy(bool); self.nr = d.nr.to_numpy(bool); self.neg = d.neg.to_numpy(bool)
        self.w0 = d.w.to_numpy(float)
        if replicas:
            fator = (d[peso] / d.v1028).to_numpy(float)
            self.W = np.column_stack([self.w0] + [d[f"r{i}"].to_numpy(float) * fator for i in range(1, R + 1)])
        else:
            self.W = self.w0[:, None]

    def massas(self, teto=None, s=0.0) -> dict:
        """Por grupo (B, N): W (P1), M (média P1), Wnr, L, U — vetores sobre as colunas de peso."""
        out = {}
        for g, dom in (("B", ~self.neg), ("N", self.neg)):
            pp, nn = dom & self.p1, dom & self.nr
            Wp, Wn = self.W[pp].sum(0), self.W[nn].sum(0)
            soma = self.y[pp] @ self.W[pp]
            sl = np.zeros_like(soma) if teto is not None else self.qL[nn] @ self.W[nn]
            su = teto * Wn if teto is not None else self.qU[nn] @ self.W[nn]
            if s:
                sl = sl + s * (self.qL[pp] @ self.W[pp] - soma)
                su = su + s * (self.qU[pp] @ self.W[pp] - soma)
            out.update({f"W{g}": Wp, f"M{g}": soma / Wp, f"Wnr{g}": Wn,
                        f"L{g}": (soma + sl) / (Wp + Wn), f"U{g}": (soma + su) / (Wp + Wn)})
        return out


def h(mb, mn):
    return 100 * (mb / mn - 1)


def lim12(m):
    return h(m["LB"], m["UN"]), h(m["UB"], m["LN"])


def cf(m, lado, t, j, sel):
    """H com τ = t% de P1 (B+N, com sem resposta) devolvido de Negra para Branca com renda média ms."""
    mb, mn = (m["UB"], m["LN"]) if lado == "U" else (m["LB"], m["UN"])
    wb, wn = m["WB"] + m["WnrB"], m["WN"] + m["WnrN"]
    ms = sel(mb, mn)[j]
    tau = t / 100 * (wb + wn)
    return h((wb * mb + tau * ms) / (wb + tau), (wn * mn - tau * ms) / (wn - tau))


def lim26(m, grade, sel):
    pts = [(lado, t, j) for lado in ("L", "U") for t in grade for j in range(len(sel(1.0, 1.0)))]
    v = np.array([cf(m, *p, sel)[0] for p in pts])
    return v.min(), v.max(), pts[int(v.argmin())], pts[int(v.argmax())]


def ep_rep(th):
    return float(np.sqrt(np.sum((th[1:] - th[0]) ** 2) / (R - 1)))


def c_im(delta, sigma, nivel=0.95):
    if sigma <= 0:
        return norm.ppf(nivel)
    lo, hi = 0.0, 10.0
    for _ in range(200):
        c = (lo + hi) / 2
        if norm.cdf(c + delta / sigma) - norm.cdf(-c) < nivel:
            lo = c
        else:
            hi = c
    return (lo + hi) / 2


def degrau(x):
    return "sem ressalva" if x >= 4 else ("par de contexto" if x > 0 else "não afirmável")


def avalia(rot, b12, b26, grade, sel, s=0.0, alt=None, com_ic=True):
    cand = [(b12, b26)] + ([alt] if alt else [])
    res = []
    for x12, x26 in cand:
        m12, m26 = x12.massas(s=s), x26.massas(s=s)
        l12, u12 = lim12(m12); l26, u26, plo, phi = lim26(m26, grade, sel)
        res.append((x12, x26, m12, m26, l12, u12, l26, u26, plo, phi))
    iL = int(np.argmin([r[4][0] - r[7] for r in res]))       # pior caso para D_L
    iU = int(np.argmax([r[5][0] - r[6] for r in res]))       # pior caso para D_U
    rl, ru = res[iL], res[iU]
    dL_v = rl[4] - cf(rl[3], *rl[9], sel)                      # vetor sobre colunas de peso
    dU_v = ru[5] - cf(ru[3], *ru[8], sel)
    out = dict(cenario=rot, H_2012_L=rl[4][0], H_2012_U=ru[5][0], H_2026_L=ru[6], H_2026_U=rl[7],
               D_L=dL_v[0], D_U=dU_v[0], ponto_L=str(rl[9]), ponto_U=str(ru[8]))
    if com_ic:
        sl, su = ep_rep(dL_v), ep_rep(dU_v)
        c = c_im(dU_v[0] - dL_v[0], max(sl, su))
        out.update(ep_D_L=sl, ep_D_U=su, c_IM=c, LI=dL_v[0] - c * sl, LS=dU_v[0] + c * su, degrau_com_IC=degrau(dL_v[0] - c * sl))
    out["degrau_sem_IC"] = degrau(dL_v[0])
    return out


def main() -> pd.DataFrame:
    liq = pd.read_csv(AUD / "r8_f2_troca_liquida.csv").query("fluxo_liquido == 'B→N' and universo == 'P1 nos dois'").iloc[0]
    rho = pd.read_csv(AUD / "r8_f2_troca_rho.csv").query("transicao == 'B→N' and referencia == 'destino'").iloc[0]
    coo = pd.read_csv(AUD / "r8_f2_troca_coorte.csv").query("coorte <= 1990")
    t_coorte = float(-np.average(coo.dif_branca, weights=coo.massa))
    gt = np.linspace(min(0.0, liq.ic_inf), max(0.0, liq.ic_sup), 15)
    medido = lambda mb, mn: [rho.ic_inf * mn, rho.ic_sup * mn]  # noqa: E731
    origem = lambda mb, mn: [mb]  # noqa: E731

    d12, d26 = ler(2012, 1, True), ler(2026, 2, True)
    b12, b26 = Base(d12, replicas=True), Base(d26, replicas=True)
    a12, a26 = Base(d12, peso="v1027", replicas=True), Base(d26, peso="v1027", replicas=True)
    L = [avalia("REGRA: P10–P90, t medido, ρ medido, V1028 e V1027", b12, b26, gt, medido, alt=(a12, a26)),
         avalia("só não resposta P10–P90 (sem troca, V1028)", b12, b26, np.array([0.0]), medido),
         avalia("(só V1028) P10–P90, t medido, ρ medido", b12, b26, gt, medido),
         avalia("(b) t da coorte, ρ medido", b12, b26, np.linspace(0, t_coorte, 7), medido, alt=(a12, a26))]
    # (c) Manski: [0; P99 nacional de P1] em cada trimestre, pontual
    tetos = [q_inf(x.y[x.p1], x.w0[x.p1], 0.99) for x in (b12, b26)]
    m12, m26 = b12.massas(teto=tetos[0]), b26.massas(teto=tetos[1])
    l12, u12 = lim12(m12); l26, u26, _, _ = lim26(m26, gt, medido)
    L.append(dict(cenario="(c) Manski [0; P99 nacional] (pontual; sem IC)", H_2012_L=l12[0], H_2012_U=u12[0],
                  H_2026_L=l26, H_2026_U=u26, D_L=l12[0] - u26, D_U=u12[0] - l26, degrau_sem_IC=degrau(l12[0] - u26)))
    L.append(avalia("(d) P25–P75", Base(d12, (0.25, 0.75), replicas=True), Base(d26, (0.25, 0.75), replicas=True), gt, medido))
    L.append(avalia("(e) quem troca tem a média da origem (Branca), t = 3", b12, b26, np.array([0.0, 3.0]), origem))
    L.append(avalia("(e) quem troca tem a média da origem (Branca), t da coorte", b12, b26, np.array([0.0, t_coorte]), origem))
    for s in (0.05, 0.10, 0.20):
        L.append(avalia(f"(g) {int(s * 100)}% de P1 imputado, entre P10 e P90", b12, b26, gt, medido, s=s))
    j12 = Base(pd.concat([ler(2012, t, False) for t in (1, 2, 3, 4)], ignore_index=True))
    j26 = Base(pd.concat([ler(a, t, False) for a, t in ((2025, 3), (2025, 4), (2026, 1), (2026, 2))], ignore_index=True))
    L.append(avalia("(f) janelas anuais: 2012 × 2025T3–2026T2", j12, j26, gt, medido, com_ic=False))
    out = pd.DataFrame(L)
    pub = pd.read_csv(AUD / "r8_f2_c1.csv").set_index("cenario")
    for c in ["H_2012_L", "H_2012_U", "H_2026_L", "H_2026_U", "D_L", "D_U", "ep_D_L", "ep_D_U", "LI", "LS", "degrau_com_IC", "degrau_sem_IC"]:
        out[f"pub_{c}"] = out.cenario.map(pub[c])
    out["dif_max_pontual"] = out[[f"{c}" for c in ["H_2012_L", "H_2012_U", "H_2026_L", "H_2026_U", "D_L", "D_U"]]].sub(
        out[[f"pub_{c}" for c in ["H_2012_L", "H_2012_U", "H_2026_L", "H_2026_U", "D_L", "D_U"]]].to_numpy()).abs().max(axis=1)
    out["razao_ep_L"] = out.ep_D_L / out.pub_ep_D_L
    out["razao_ep_U"] = out.ep_D_U / out.pub_ep_D_U
    out.to_csv(SAIDA, index=False, float_format="%.10g")
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 40)
    r = main()
    print(r[["cenario", "D_L", "D_U", "dif_max_pontual", "ep_D_L", "pub_ep_D_L", "razao_ep_L", "razao_ep_U", "LI", "pub_LI",
             "LS", "pub_LS", "degrau_com_IC", "pub_degrau_com_IC"]].round(4).to_string())
