"""IR1, F3 — correção do topo da PNADC pelo IRPF (Blanchet, Flores e Morgan, 2022), implementação própria.

Passos (ficha IR1, §5):
 1. Distribuição do IRPF a partir dos centis (c1–c99, m1–m9, dm1–dm10 da Tabela IV para M1 e I para M2) por
    interpolação de Pareto generalizada (Blanchet, Fournier e Piketty): φ(x) = −log ∫_p^1 Q, x = −log(1−p),
    interpolada por Hermite **cúbico** nos nós (φ e φ' = 1/b exatos nos limites dos centis); acima do último nó,
    Pareto com o b do dm10. O artigo usa spline quíntica (diferença declarada no relatório). Sensibilidade:
    quantil linear entre os limites. A distribuição vira uma "amostra" fina (200 mil células) em pessoas.
 2. θ = participação do IRPF ÷ participação da PNADC em faixas de renda da PNADC (centésimos; milésimos acima
    de P99) acima do limite de obrigatoriedade do AC. Ponto de junção = início do trecho final com θ ≥ 1 em
    todas as faixas (último cruzamento de θ por 1). Sensibilidades: junção fixa em P90 e P95.
 3. Pesos acima da junção × θ da faixa; abaixo, reescalados para manter a população.
 4. Acima do máximo da PNADC, observações sintéticas com renda do IRPF (≤ 200 grupos de massa igual) e raça
    por S0 (composição dos 0,1% mais ricos da PNADC no ano), S1 (todos brancos) ou S2 (todos negros); S3a/S3b
    (Desvio IR1-6): composição da faixa acima de R$ 1,2 mi do painel do IRPF de 2026, "não informado" todo
    branco / todo negro.
Unidade principal: declaração = pessoa (titular). Sensibilidades: renda das conjuntas dividida pelo casal
(como a SPE; só AC 2023–2024, que têm a contagem) e renda dividida entre titular e dependentes.
Incerteza: Rao–Wu (mesmas 500 réplicas e semente da F2), correção refeita em cada réplica; Δ pareado.

`--so-validacao`: só a validação (ii) (Desvio IR1-4), sem calcular o hiato.
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

from src.auditoria.ir1_f2_pnadc import ANOS, ANOS_SENS, AUD, B_REP, RAIZ, SEMENTE, carregar, participacoes
from src.auditoria.r8_f6_hb3 import multiplicadores_rao_wu

QTD, CONJ, DEP = "Quantidade de Contribu intes", "Quantidade de Declaracoes Conjuntas", "Quantidade de Dependentes"
MEDIDAS = {"M1": ("IV", "RB3 | Limite superior de RB3 do Centil", "RB3 | Soma de RB3 do Centil", "y_m1", "adulto"),
           "M2": ("I", "RTB (Renda Tributavel Bruta) | Limite superior de RTB do Centil",
                  "RTB (Renda Tributavel Bruta) | Soma da RTB do Centil", "y_trab", "p1")}
# limite de obrigatoriedade (rendimentos tributáveis) por AC — início do trecho confiável do IRPF
LIMITE = {2017: 28559.70, 2019: 28559.70, 2020: 28559.70, 2021: 28559.70, 2022: 28559.70,
          2023: 30639.90, 2024: 33888.00}
RACAS = ("Branca", "Negra", "Outra")
LIM_DEC = {"nivel": 2.0, "variacao": 1.0}
# Desvio IR1-4 (proposto): números já corrigidos do relatório da SPE para 2023
SPE_CORR_2023 = {"media": 39.1e3, "mediana": 18.0e3, "branca_c99": (79.8, 76.5, 82.7), "branca_c100": (78.6, 73.7, 82.8)}
TOL_MEDIA = 0.05
G_GRADE, N_SINT = 200_000, 200

IR = None


def _ir() -> pd.DataFrame:
    global IR
    if IR is None:
        IR = pd.read_parquet(RAIZ / "data/raw/externos/parquet/irpf_centis.parquet")
    return IR


# ---------------------------------------------------------------- passo 1: distribuição do IRPF
def colchetes(ac: int, med: str) -> pd.DataFrame:
    tab, c_lim, c_soma = MEDIDAS[med][:3]
    d = _ir()
    d = d[(d.ac == ac) & (d.tabela == tab)]
    p = d.pivot_table(index=["nivel", "ordem"], columns="coluna", values="valor")
    b = pd.concat([p.loc["c"].loc[1:99], p.loc["m"].loc[1:9], p.loc["dm"].loc[1:10]], ignore_index=True)
    out = pd.DataFrame({"n": b[QTD], "soma": b[c_soma], "lim": b[c_lim], "dep": b[DEP]})
    out["conj"] = b[CONJ] if CONJ in b else np.nan
    return out


def _hermite(xx, x, f, df):
    i = np.clip(np.searchsorted(x, xx) - 1, 0, len(x) - 2)
    h = x[i + 1] - x[i]
    t = (xx - x[i]) / h
    t2, t3 = t * t, t * t * t
    v = (2 * t3 - 3 * t2 + 1) * f[i] + (t3 - 2 * t2 + t) * h * df[i] + (-2 * t3 + 3 * t2) * f[i + 1] \
        + (t3 - t2) * h * df[i + 1]
    dv = (6 * t2 - 6 * t) / h * f[i] + (3 * t2 - 4 * t + 1) * df[i] + (-6 * t2 + 6 * t) / h * f[i + 1] \
        + (3 * t2 - 2 * t) * df[i + 1]
    alem = xx > x[-1]
    v[alem] = f[-1] + (xx[alem] - x[-1]) * df[-1]
    dv[alem] = df[-1]
    return v, dv


class DistIR:
    """Distribuição do IRPF como células (renda média, pessoas), ordenadas pela renda."""

    def __init__(self, b: pd.DataFrame, metodo: str = "gpi", divisao: str = "titular"):
        n, S, lim = b.n.to_numpy(float), b.soma.to_numpy(float), b.lim.to_numpy(float)
        D = n.sum()
        vtop = np.cumsum(n[::-1])[::-1] / D                  # fração de declarantes no colchete k ou acima
        Itop = np.cumsum(S[::-1])[::-1] / D
        k = np.arange(1, len(n))
        k = k[lim[k - 1] >= 1000]
        v, I, q = vtop[k], Itop[k], lim[k - 1]
        x, phi, dphi = -np.log(v), -np.log(I), q * v / I
        vg = np.geomspace(v[0], 1e-9, G_GRADE + 1)
        massa = -np.diff(vg) * D
        if metodo == "gpi":
            f, _ = _hermite(-np.log(vg), x, phi, dphi)
            J = np.exp(-f) * D                               # renda de quem está acima de cada ponto
            renda = -np.diff(J)
            y = renda / massa
            y_cauda = J[-1] / (vg[-1] * D)
        else:                                                # quantil linear entre limites; Pareto no topo
            vm = np.sqrt(vg[:-1] * vg[1:])
            b_K = 1 / dphi[-1]
            a_K = b_K / (b_K - 1)
            y = np.interp(-vm, -v, q)
            topo = vm < v[-1]
            y[topo] = q[-1] * (vm[topo] / v[-1]) ** (-1 / a_K)
            y_cauda = b_K * q[-1] * (vg[-1] / v[-1]) ** (-1 / a_K)
        y = np.append(y, y_cauda)
        m = np.append(massa, vg[-1] * D)
        vmid = np.append(np.sqrt(vg[:-1] * vg[1:]), vg[-1] / 2)
        col = np.clip(np.searchsorted(-vtop, -vmid, side="left") - 1, 0, len(n) - 1)   # colchete de cada célula
        if divisao == "conjuntas":
            fr = (b.conj.to_numpy(float) / n)[col]
            if np.isnan(fr).any():
                raise ValueError("AC sem contagem de declarações conjuntas")
            y, m = np.concatenate([y, y / 2]), np.concatenate([m * (1 - fr), 2 * m * fr])
        elif divisao == "dependentes":
            a = (1 + b.dep.to_numpy(float) / n)[col]
            y, m = y / a, m * a
        o = np.argsort(y, kind="stable")
        self.y, self.m = y[o], m[o]
        self.acima_cum = np.cumsum(self.m[::-1])[::-1]       # pessoas com renda ≥ y[i]
        self.renda_cum = np.cumsum((self.y * self.m)[::-1])[::-1]
        self.total = (b.n.sum(), b.soma.sum())

    def acima(self, z):
        """Pessoas com renda > z (interpolação na amostra fina)."""
        i = np.searchsorted(self.y, z, side="right")
        return np.where(i < len(self.y), self.acima_cum[np.minimum(i, len(self.y) - 1)], 0.0)

    def sinteticos(self, ymax: float):
        i = np.searchsorted(self.y, ymax, side="right")
        y, m = self.y[i:], self.m[i:]
        if len(y) == 0:
            return np.zeros(0), np.zeros(0)
        g = np.minimum((np.cumsum(m) / m.sum() * N_SINT).astype(int), N_SINT - 1)
        W = np.bincount(g, m, N_SINT)
        R = np.bincount(g, y * m, N_SINT)
        ok = W > 0
        return R[ok] / W[ok], W[ok]


# ---------------------------------------------------------------- passos 2–4
def _faixas(y, F, inicio):
    pg = np.concatenate([np.arange(0.01, 0.99 + 1e-9, 0.01), np.arange(0.991, 0.9995, 0.001)])
    e = y[np.minimum(np.searchsorted(F, pg), len(y) - 1)]
    return np.unique(np.concatenate([[inicio], e[e > inicio]]))


def corrigir(y, w, rc, ir: DistIR, y_conf, junc="endogena", replace=True, y_reserva=None, comp_fixa=None):
    """y ordenado; w pesos; rc código de raça (0 Branca, 1 Negra, 2 Outra). Devolve pesos novos e sintéticos."""
    N = w.sum()
    cw = np.concatenate([[0], np.cumsum(w)])
    F = cw[1:] / N
    inicio = y_conf if junc == "endogena" else y[np.searchsorted(F, junc)]
    e = _faixas(y, F, inicio)
    idx = np.searchsorted(y, e, side="left")
    s = np.diff(np.append(cw[idx], cw[-1])) / N
    ok = s > 0
    e, idx, s = e[ok], idx[ok], s[ok]
    ymax = y[-1]
    a = ir.acima(e) / N
    fim = ir.acima(ymax) / N if replace is True else 0.0
    t = a - np.append(a[1:], fim)
    theta = t / s
    if junc == "endogena":
        ruins = np.flatnonzero(theta < 1)
        j0 = 0 if len(ruins) == 0 else ruins[-1] + 1
        if j0 >= len(e):
            if y_reserva is None:
                raise ValueError("θ < 1 na última faixa: sem ponto de junção")
            j0 = min(int(np.searchsorted(e, y_reserva)), len(e) - 1)   # Desvio IR1-5
    else:
        j0 = 0
    wn = w.copy()
    fx = np.repeat(np.arange(len(e)), np.diff(np.append(idx, len(y))))
    wn[idx[j0]:] *= theta[fx[idx[j0] - idx[0]:]]
    wn[:idx[j0]] *= N * (1 - a[j0]) / w[:idx[j0]].sum()
    ys, ws = ir.sinteticos(ymax) if replace is True else (np.zeros(0), np.zeros(0))
    y_novo = None
    if replace == "posto":      # F4: como o bfmcorr — rendas do IRPF dadas às pessoas da PNADC acima da junção, por posto
        cm = np.concatenate([[0], np.cumsum(ir.m[::-1])])
        cr = np.concatenate([[0], np.cumsum((ir.y * ir.m)[::-1])])
        i0 = idx[j0]
        A = np.concatenate([np.cumsum(wn[i0:][::-1])[::-1], [0]])     # pessoas acima do início de cada observação
        R = np.interp(A, cm, cr)
        y_novo = y.copy()
        y_novo[i0:] = (R[:-1] - R[1:]) / wn[i0:]
    topo = F > 0.999
    comp = np.bincount(rc[topo], w[topo], 3) / w[topo].sum() if comp_fixa is None else comp_fixa
    return {"wn": wn, "ys": ys, "ws": ws, "y_novo": y_novo, "comp_s0": comp, "n_topo": int(topo.sum()), "y_junc": e[j0],
            "p_junc": float(cw[idx[j0]] / N), "theta": theta, "e": e, "j0": j0}


CENARIOS = ("S0", "S1", "S2", "S3a", "S3b")
_S3: dict[str, np.ndarray] = {}


def composicao_s3() -> dict[str, np.ndarray]:
    """Desvio IR1-6 (a): composição (branca, negra, outra) da faixa acima de R$ 1,2 mi do painel do IRPF, exercício
    2026, fixa em todos os anos; "não informado" todo branco (S3a) ou todo negro (S3b). Sai de `ir1_s3_f1`."""
    if not _S3:
        d = pd.read_csv(AUD / "ir1_s3_f1_composicao.csv")
        d = d[d.faixa == "Superior a R$ 1,2 mi"].set_index("S")
        for S in ("S3a", "S3b"):
            _S3[S] = d.loc[S, ["branca", "negra", "outra"]].to_numpy(float)
    return _S3


def combinado(y, rc, c, S="S0"):
    fixas = {"S1": np.array([1.0, 0, 0]), "S2": np.array([0, 1.0, 0])}
    comp = c["comp_s0"] if S == "S0" else fixas[S] if S in fixas else composicao_s3()[S]
    ns = len(c["ys"])
    Y = np.concatenate([y if c.get("y_novo") is None else c["y_novo"]] + [c["ys"]] * 3)
    W = np.concatenate([c["wn"]] + [c["ws"] * comp[r] for r in range(3)])
    R = np.concatenate([rc] + [np.full(ns, r) for r in range(3)])
    return Y, W, R


def hiato(Y, W, R):
    mb = np.sum((W * Y)[R == 0]) / W[R == 0].sum()
    mn = np.sum((W * Y)[R == 1]) / W[R == 1].sum()
    return (mb / mn - 1) * 100


def preparar(ano, med, d=None):
    univ, col = MEDIDAS[med][4], MEDIDAS[med][3]
    d = carregar(ano) if d is None else d
    u = d[d[univ]]
    A, cod = multiplicadores_rao_wu(u.upa.to_numpy(), u.estrato.to_numpy(), B_REP, SEMENTE + ano)
    o = np.argsort(u[col].to_numpy(), kind="stable")
    rc = u.raca.map({r: i for i, r in enumerate(RACAS)}).to_numpy()[o]
    return u[col].to_numpy()[o], u.w.to_numpy()[o], rc, A, cod[o]


# ---------------------------------------------------------------- validação (ii) — Desvio IR1-4
def validacao_ii(d2023) -> pd.DataFrame:
    linhas = []
    y, w, rc, _, _ = preparar(2023, "M1", d2023)
    for div in ("conjuntas", "titular"):
        ir = DistIR(colchetes(2023, "M1"), "gpi", div)
        c = corrigir(y, w, rc, ir, LIMITE[2023])
        Y, W, R = combinado(y, rc, c, "S0")
        o = np.argsort(Y, kind="stable")
        Y, W, R = Y[o], W[o], R[o]
        F = np.cumsum(W) / W.sum()
        media, mediana = np.sum(W * Y) / W.sum(), Y[np.searchsorted(F, 0.5)]
        br = lambda lo, hi: 100 * W[(F > lo) & (F <= hi) & (R == 0)].sum() / W[(F > lo) & (F <= hi)].sum()
        b99, b100 = br(0.98, 0.99), br(0.99, 1.0)
        principal = div == "conjuntas"
        for teste, val, alvo, ok in (
                ("(a) média anual, R$", media, SPE_CORR_2023["media"],
                 abs(media / SPE_CORR_2023["media"] - 1) <= TOL_MEDIA),
                ("(b) mediana anual, R$", mediana, SPE_CORR_2023["mediana"],
                 abs(mediana / SPE_CORR_2023["mediana"] - 1) <= TOL_MEDIA),
                ("(c) % brancos no centil 99", b99, SPE_CORR_2023["branca_c99"][0],
                 SPE_CORR_2023["branca_c99"][1] <= b99 <= SPE_CORR_2023["branca_c99"][2]),
                ("(c) % brancos no centil 100", b100, SPE_CORR_2023["branca_c100"][0],
                 SPE_CORR_2023["branca_c100"][1] <= b100 <= SPE_CORR_2023["branca_c100"][2])):
            linhas.append({"unidade": div, "conta_para_validacao": principal, "teste": teste, "ir1": val,
                           "spe_corrigido": alvo, "ok": bool(ok)})
        sh = participacoes(Y, W)
        sh0 = participacoes(y, w)
        for k in ("c1-c50", "c99-c100", "c99,9-c100"):
            linhas.append({"unidade": div, "conta_para_validacao": False, "teste": f"info: participação {k}, %",
                           "ir1": sh[k], "spe_corrigido": np.nan, "ok": np.nan, "sem_correcao": sh0[k]})
        linhas.append({"unidade": div, "conta_para_validacao": False, "teste": "info: junção (percentil PNADC)",
                       "ir1": 100 * c["p_junc"], "spe_corrigido": np.nan, "ok": np.nan, "sem_correcao": c["y_junc"]})
        linhas.append({"unidade": div, "conta_para_validacao": False,
                       "teste": "info: pop. sintética (% adultos)", "ir1": 100 * c["ws"].sum() / W.sum(),
                       "spe_corrigido": np.nan, "ok": np.nan})
        linhas.append({"unidade": div, "conta_para_validacao": False, "teste": "info: média sem correção, R$",
                       "ir1": np.sum(w * y) / w.sum(), "spe_corrigido": np.nan, "ok": np.nan})
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------- hiato, Δ, sensibilidades
def topo_racial(y, w, rc):
    """Peso por raça e n amostral dos 0,1% mais ricos (y ordenado)."""
    topo = np.cumsum(w) / w.sum() > 0.999
    return np.bincount(rc[topo], w[topo], 3), int(topo.sum())


def composicao_empilhada() -> dict:
    tot = {med: np.zeros(3) for med in MEDIDAS}
    for ano in ANOS:
        d = carregar(ano)
        for med in MEDIDAS:
            col, univ = MEDIDAS[med][3], MEDIDAS[med][4]
            u = d[d[univ]]
            o = np.argsort(u[col].to_numpy(), kind="stable")
            rc = u.raca.map({r: i for i, r in enumerate(RACAS)}).to_numpy()[o]
            tot[med] += topo_racial(u[col].to_numpy()[o], u.w.to_numpy()[o], rc)[0] / u.w.sum()
    return {med: v / v.sum() for med, v in tot.items()}


SENS = {"junção P90": dict(junc=0.90), "junção P95": dict(junc=0.95), "interpolação linear": dict(metodo="linear"),
        "sem replace": dict(replace=False), "conjuntas divididas": dict(divisao="conjuntas"),
        "dependentes divididos": dict(divisao="dependentes"),
        "replace por posto (F4)": dict(replace="posto"),
        "replace por posto + conjuntas divididas (F4)": dict(replace="posto", divisao="conjuntas")}


def rodar_ano(ano, d, pool):
    out, sens, theta = [], [], []
    for med in MEDIDAS:
        y, w, rc, A, cod = preparar(ano, med, d)
        b = colchetes(ano, med)
        ir = DistIR(b)
        cf = pool[med] if topo_racial(y, w, rc)[1] < 100 else None   # ficha §5: empilha 2017–2024 se n < 100
        h = {S: np.empty(B_REP + 1) for S in ("sem",) + CENARIOS}
        junc = np.empty(B_REP + 1)
        reserva = np.zeros(B_REP + 1, bool)
        for r in range(B_REP + 1):
            wr = w if r == 0 else w * A[r - 1, cod]
            try:
                c = corrigir(y, wr, rc, ir, LIMITE[ano], comp_fixa=cf)
            except ValueError:
                if r == 0:
                    raise
                c = corrigir(y, wr, rc, ir, LIMITE[ano], y_reserva=c0["y_junc"], comp_fixa=cf)
                reserva[r] = True
            h["sem"][r] = hiato(y, wr, rc)
            for S in CENARIOS:
                h[S][r] = hiato(*combinado(y, rc, c, S))
            junc[r] = c["p_junc"]
            if r == 0:
                c0 = c
                theta += [{"ano": ano, "medida": med, "y_ini": e, "theta": t, "acima_juncao": j >= c["j0"]}
                          for j, (e, t) in enumerate(zip(c["e"], c["theta"]))]
                Y0, W0, _ = combinado(y, rc, c, "S0")
                sh, sh0 = participacoes(Y0, W0), participacoes(y, w)
        out.append({"ano": ano, "medida": med, "reps": h, "reserva": reserva, "reps_reserva": int(reserva.sum()),
                    "y_junc": c0["y_junc"], "p_junc": c0["p_junc"],
                    "p_junc_ep": float(np.std(junc[1:], ddof=1)), "n_topo": c0["n_topo"],
                    "s0_empilhado": cf is not None,
                    "comp_s0_branca": c0["comp_s0"][0], "pop_sint_pct": 100 * c0["ws"].sum() / w.sum(),
                    "top1_sem": sh0["c99-c100"], "top1_corr": sh["c99-c100"]})
        for nome, kw in SENS.items():
            if kw.get("divisao") == "conjuntas" and ano not in (2023, 2024):
                continue
            ir_s = DistIR(b, kw.get("metodo", "gpi"), kw.get("divisao", "titular"))
            try:
                c = corrigir(y, w, rc, ir_s, LIMITE[ano], kw.get("junc", "endogena"), kw.get("replace", True), comp_fixa=cf)
            except ValueError:      # IRPF abaixo da PNADC até a última faixa: a correção não se aplica
                sens.append({"ano": ano, "medida": med, "sensibilidade": nome, "hiato_sem": h["sem"][0],
                             "hiato_corr_S0": np.nan, "delta": np.nan, "p_junc": np.nan,
                             "nota": "sem junção: θ < 1 na última faixa"})
                continue
            hc = hiato(*combinado(y, rc, c, "S0"))
            sens.append({"ano": ano, "medida": med, "sensibilidade": nome, "hiato_sem": h["sem"][0],
                         "hiato_corr_S0": hc, "delta": hc - h["sem"][0], "p_junc": c["p_junc"], "nota": ""})
        print(f"{ano} {med}: junção P{100 * c0['p_junc']:.1f}, Δ S0 {h['S0'][0] - h['sem'][0]:+.1f}", flush=True)
    return out, sens, theta


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--so-validacao", action="store_true")
    args = ap.parse_args()
    AUD.mkdir(exist_ok=True)
    d23 = carregar(2023)
    val = validacao_ii(d23)
    val.to_csv(AUD / "ir1_f3_validacao_ii.csv", index=False, float_format="%.3f")
    print(val.to_string(index=False))
    passou = bool(val[val.conta_para_validacao].ok.all())
    print("validação (ii):", "PASSA" if passou else "FALHA")
    if args.so_validacao or not passou:
        return 0 if passou else 1

    res, sens, theta = [], [], []
    pool = composicao_empilhada()
    print("S0 empilhado 2017–2024 (% branca):", {k: round(100 * v[0], 1) for k, v in pool.items()}, flush=True)
    for ano in ANOS + ANOS_SENS:
        o, s, t = rodar_ano(ano, d23 if ano == 2023 else carregar(ano), pool)
        res += o; sens += s; theta += t
    linhas = []
    reps = {(r["medida"], r["ano"]): r["reps"] for r in res}
    res_ = {(r["medida"], r["ano"]): r["reserva"] for r in res}
    for r in res:
        for S in CENARIOS:
            dl = r["reps"][S] - r["reps"]["sem"]
            linhas.append({"medida": r["medida"], "ano": r["ano"], "tipo": "nivel", "S": S,
                           "principal": r["ano"] in ANOS, "hiato_sem": r["reps"]["sem"][0],
                           "hiato_corr": r["reps"][S][0], "delta": dl[0], "ep_delta": float(np.std(dl[1:], ddof=1)),
                           "ep_corr": float(np.std(r["reps"][S][1:], ddof=1)), "reps_reserva": r["reps_reserva"],
                           "ep_delta_so_juncao_propria": float(np.std(dl[1:][~r["reserva"][1:]], ddof=1))})
    for med in MEDIDAS:
        for S in CENARIOS:
            vs = reps[(med, 2017)]["sem"] - reps[(med, 2024)]["sem"]
            vc = reps[(med, 2017)][S] - reps[(med, 2024)][S]
            dl = vc - vs
            ok = ~(res_[(med, 2017)][1:] | res_[(med, 2024)][1:])
            linhas.append({"medida": med, "ano": "2017→2024", "tipo": "variacao", "S": S, "principal": True,
                           "hiato_sem": vs[0], "hiato_corr": vc[0], "delta": dl[0],
                           "ep_delta": float(np.std(dl[1:], ddof=1)), "ep_corr": float(np.std(vc[1:], ddof=1)),
                           "reps_reserva": int((~ok).sum()), "ep_delta_so_juncao_propria": float(np.std(dl[1:][ok], ddof=1))})
    h = pd.DataFrame(linhas)
    h["ic_inf"], h["ic_sup"] = h.delta - 1.96 * h.ep_delta, h.delta + 1.96 * h.ep_delta
    h["p"] = 2 * norm.sf(np.abs(h.delta / h.ep_delta))
    fam = (h.S == "S0") & h.principal
    p = h.loc[fam, "p"].to_numpy()
    o = np.argsort(p)
    q = np.empty_like(p)
    q[o] = np.minimum.accumulate((p[o] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    h.loc[fam, "q"] = np.minimum(q, 1)
    lim = h.tipo.map(LIM_DEC)
    mexe = (h.q < 0.05) & (h.delta.abs() >= lim)
    nao = (h.ic_inf >= -lim) & (h.ic_sup <= lim)
    h["decisao"] = np.where(~fam, "", np.where(mexe, "mexe", np.where(nao, "não mexe", "inconclusivo")))
    h.to_csv(AUD / "ir1_f3_hiato.csv", index=False, float_format="%.3f")
    pd.DataFrame(sens).to_csv(AUD / "ir1_f3_sensibilidades.csv", index=False, float_format="%.3f")
    pd.DataFrame(theta).to_csv(AUD / "ir1_f3_theta.csv", index=False, float_format="%.4f")
    pd.DataFrame([{k: v for k, v in r.items() if k not in ("reps", "reserva")} for r in res]).to_csv(
        AUD / "ir1_f3_juncao.csv", index=False, float_format="%.4f")
    print(h.to_string(index=False))
    print(pd.DataFrame(sens).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
