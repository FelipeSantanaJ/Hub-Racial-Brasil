"""IR2 — quem ganha e quem paga com a reforma do IRPF de 2026 (Lei 15.270/2025), por raça. F1.

Incidência estática sobre a PNADC 2024 (5ª visita) corrigida pelo IR1 (M1, adultos 18+, Tabela IV/RB3, titular),
renda em R$ de 2024 contra os limites nominais da lei (Desvio IR2-1 (a), aprovado em 12/12/2026); IPCA 2024→2026
(IBGE/SIDRA 1737) só como sensibilidade.

(a) alívio: imposto mensal da tabela progressiva com desconto simplificado (R$ 607,20) sobre a renda tributável mensal
    (trabalho com posição formal, VD4009 ∈ 1, 3, 5, 7, + aposentadoria e pensão), regra de 2025 × regra de 2026
    (redução do art. 3º-A da Lei 9.250, incluído pela Lei 15.270), × 13 meses para quem tem 13º, 12 para os demais.
(b) imposto mínimo (art. 16-A): renda anual M1 > R$ 600 mil; alíquota (REND/60.000 − 10)%, teto 10% a partir de
    R$ 1,2 mi; menos o IR já pago (alíquota efetiva do centil da Tabela IV AC 2024, t(p) do IR3) e menos o redutor
    (art. 16-B) sobre a fração de lucros e dividendos do centil, com alíquota efetiva da empresa TAU_PJ (simplificação).
(c) saldo e hiato de renda líquida (Y − t(p)·Y antes; + alívio − imposto mínimo depois).

Validação (ficha, §8) antes de qualquer número por raça, com os parâmetros do PL 1.087/2025 (teto R$ 7.000), que são
os das estimativas oficiais: beneficiários (14 mi) e renúncia de 2026 (R$ 25,84 bi), ±25%; se falhar, sai com
código 1. Imposto mínimo (Desvio IR2-2 (a), aprovado em 12/12/2026): TAU_PJ calibrado para a arrecadação de 2026 bater
com a oficial (R$ 25,22 bi) — calibração, não validação; pagantes (oficial 141 mil) só declarados.
"""
from __future__ import annotations

import sys
import urllib.request
import json

import numpy as np
import pandas as pd
from scipy.stats import norm

from src.auditoria import ir1_f3_bfm as bfm
from src.auditoria import ir3_ir4_topo as t34
from src.auditoria.ir1_f2_pnadc import AUD, B_REP, RAIZ, carregar

ANO = 2024
IPCA_CSV = RAIZ / "data/raw/externos/ipca_sidra1737_2024_2026.csv"
SIDRA = "https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/202401-202612"

# tabela progressiva mensal vigente desde 05/2025 (Lei 15.191/2025), mantida em 2026
FAIXAS = [(2428.80, 0.0, 0.0), (2826.65, 0.075, 182.16), (3751.05, 0.15, 394.16), (4664.68, 0.225, 675.49),
          (np.inf, 0.275, 908.73)]
SIMPLIFICADO = 607.20
# redução mensal: (teto da isenção, redução máxima, a, b, teto da redução parcial) — redução = a − b·R
LEI = (5000.0, 312.89, 978.62, 0.133145, 7350.0)            # Lei 15.270/2025, art. 3º-A da Lei 9.250
PL = (5000.0, 312.89, 1095.11, 0.156445, 7000.0)             # PL 1.087/2025 (base das estimativas oficiais)
MIN_PISO, MIN_TETO = 600_000.0, 1_200_000.0
TAU_LIM = (0.24, 0.34)  # TAU_PJ calibrado neste intervalo (abaixo de 0,24 o redutor não atua)
DIV = t34.ISE + "Lucros e dividendos"
OFICIAL = {"beneficiarios": 14e6, "renuncia": 25.84e9, "pagantes_min": 141e3, "arrecadacao_min": 25.22e9}
TOL = 0.25


def fator_ipca() -> float:
    if not IPCA_CSV.exists():
        d = json.load(urllib.request.urlopen(SIDRA, timeout=60))
        IPCA_CSV.write_text("mes,ipca_indice\n" + "".join(f"{x['D3C']},{x['V']}\n" for x in d[1:]), encoding="utf-8")
    s = pd.read_csv(IPCA_CSV)
    a = s.mes // 100
    return float(s.ipca_indice[a == 2026].mean() / s.ipca_indice[a == 2024].mean())


def imposto_tabela(R):
    b = np.maximum(R - SIMPLIFICADO, 0)
    t = np.zeros_like(b)
    lo = 0.0
    for hi, aliq, ded in FAIXAS:
        m = (b > lo) & (b <= hi)
        t[m] = b[m] * aliq - ded
        lo = hi
    return np.maximum(t, 0)


def reducao(R, par):
    isen, rmax, a, b, teto = par
    r = np.where(R <= isen, rmax, np.where(R <= teto, a - b * R, 0.0))
    return np.maximum(r, 0)


def alivio(R, meses, par):
    t25 = imposto_tabela(R)
    t26 = np.maximum(t25 - reducao(R, par), 0)
    return (t25 - t26) * meses


def imposto_minimo(Y, p, cv: t34.Curvas, fdiv, tau):
    a = np.clip(Y / 60_000 - 10, 0, 10) / 100
    a = np.where(Y > MIN_PISO, a, 0.0)
    pago = cv.em(p, cv.t) * Y
    D = cv.em(p, fdiv) * Y
    red = D * np.maximum(tau + a - 0.34, 0)
    return np.where(Y > MIN_PISO, np.maximum(a * Y - pago - red, 0), 0.0)


def montar():
    d = carregar(ANO)
    y, w, rc, A, cod = bfm.preparar(ANO, "M1", d)
    u = d[d.adulto]
    o = np.argsort(u.y_m1.to_numpy(), kind="stable")
    u = u.iloc[o]
    f = fator_ipca()
    formal = u.pos.isin([1, 3, 5, 7]).to_numpy()
    m_trab = np.where(formal, u.vd4019.to_numpy() * u.f_habitual.to_numpy(), 0.0)
    m_inf = np.where(~formal, u.vd4019.to_numpy() * u.f_habitual.to_numpy(), 0.0)
    m_apos = u.V5004A2.to_numpy() * u.f_efetivo.to_numpy()
    tem13 = (formal & (m_trab > 0)) | (m_apos > 0)
    pes = {"R": m_trab + m_apos, "R_inf": m_trab + m_inf + m_apos, "m13": np.where(tem13, 13, 12)}
    b = t34.colchetes_ext(ANO)
    cv = t34.Curvas(b, w.sum())
    P = b[t34.RB3_PARTES].sum(axis=1).to_numpy(float)
    fdiv = np.where(P > 0, b[DIV].to_numpy(float) / np.where(P > 0, P, 1), 0.0)
    return y, w, rc, A, cod, pes, cv, fdiv, f


def medidas(y, wr, rc, c, S, pes, cv, fdiv, tau, f=1.0, par=LEI, renda="R", sem13=False, sem_pago=False):
    Y, W, R = bfm.combinado(y, rc, c, S)
    n = len(y)
    p = t34.posto(Y, W)
    meses = 12 if sem13 else pes["m13"]
    al = np.zeros(len(Y))
    al[:n] = alivio(pes[renda] * f, meses, par)
    Y26 = Y * f
    cv_ = cv
    if sem_pago:
        cv_ = t34.Curvas.__new__(t34.Curvas)
        cv_.__dict__.update(cv.__dict__)
        cv_.t = np.zeros_like(cv.t)
    mi = imposto_minimo(Y26, p, cv_, fdiv, tau)
    t = cv.em(p, cv.t)
    out = {"beneficiarios": float(W[:n][al[:n] > 0].sum()), "renuncia": float(np.sum(al * W)),
           "pagantes_min": float(W[mi > 0].sum()), "arrecadacao_min": float(np.sum(mi * W))}
    Wa = W.sum()
    for k, r in (("branca", 0), ("negra", 1)):
        m = R == r
        out[f"pop_{k}"] = 100 * W[m].sum() / Wa
        out[f"renda_{k}"] = 100 * np.sum((Y * W)[m]) / np.sum(Y * W)
        out[f"alivio_{k}"] = 100 * np.sum((al * W)[m]) / max(out["renuncia"], 1e-9)
        out[f"min_{k}"] = 100 * np.sum((mi * W)[m]) / max(out["arrecadacao_min"], 1e-9)
        out[f"alivio_ad_{k}"] = np.sum((al * W)[m]) / W[m].sum()
        out[f"min_ad_{k}"] = np.sum((mi * W)[m]) / W[m].sum()
        out[f"saldo_ad_{k}"] = out[f"alivio_ad_{k}"] - out[f"min_ad_{k}"]
    out["dif_part_negra"] = out["alivio_negra"] - out["pop_negra"]
    liq0 = Y26 * (1 - t)
    out["hiato_liq_antes"] = bfm.hiato(liq0, W, R)
    out["hiato_liq_depois"] = bfm.hiato(liq0 + al - mi, W, R)
    out["delta_hiato"] = out["hiato_liq_depois"] - out["hiato_liq_antes"]
    return out


def calibrar_tau(y, w, rc, c, pes, cv, fdiv) -> float:
    g = lambda tau: medidas(y, w, rc, c, "S0", pes, cv, fdiv, tau, par=PL)["arrecadacao_min"] - OFICIAL["arrecadacao_min"]
    lo, hi = TAU_LIM
    if g(lo) < 0 or g(hi) > 0:
        raise ValueError("arrecadação oficial fora do intervalo de TAU_PJ")
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def main() -> int:
    so_val = "--so-validacao" in sys.argv
    y, w, rc, A, cod, pes, cv, fdiv, f = montar()
    print(f"fator IPCA 2024→2026 (sensibilidade): {f:.4f}")
    ir = bfm.DistIR(bfm.colchetes(ANO, "M1"))
    c0 = bfm.corrigir(y, w, rc, ir, bfm.LIMITE[ANO])
    tau = calibrar_tau(y, w, rc, c0, pes, cv, fdiv)
    print(f"TAU_PJ calibrado: {tau:.4f}")
    v = medidas(y, w, rc, c0, "S0", pes, cv, fdiv, tau, par=PL)
    linhas = []
    for k, x in v.items():
        if k not in OFICIAL:
            continue
        papel = {"beneficiarios": "validação", "renuncia": "validação", "arrecadacao_min": "calibração",
                 "pagantes_min": "declarado"}[k]
        ok = abs(x / OFICIAL[k] - 1) <= TOL if papel == "validação" else np.nan
        linhas.append({"medida": k, "papel": papel, "estimado": x, "oficial": OFICIAL[k],
                       "dif_pct": 100 * (x / OFICIAL[k] - 1), "ok": ok})
    vd = pd.DataFrame(linhas)
    vd["tau_pj"] = tau
    vd.to_csv(AUD / "ir2_validacao.csv", index=False, float_format="%.4f")
    print(vd.to_string(index=False))
    ok = bool(vd.loc[vd.papel == "validação", "ok"].all())
    print("validação IR2:", "PASSA" if ok else "FALHA")
    if so_val or not ok:
        return 0 if ok else 1
    reps, sens = [], {}
    for r in range(B_REP + 1):
        wr = w if r == 0 else w * A[r - 1, cod]
        if r == 0:
            c = c0
        else:
            try:
                c = bfm.corrigir(y, wr, rc, ir, bfm.LIMITE[ANO])
            except ValueError:
                c = bfm.corrigir(y, wr, rc, ir, bfm.LIMITE[ANO], y_reserva=c0["y_junc"])
        linha = {"rep": r}
        for S in bfm.CENARIOS:  # Desvio IR2-3: + S3a/S3b
            for k, x in medidas(y, wr, rc, c, S, pes, cv, fdiv, tau).items():
                linha[f"{S}_{k}"] = x
        if r == 0:
            for nome, kw in (("com_ipca", {"f": f}), ("todo_trabalho", {"renda": "R_inf"}), ("sem_13", {"sem13": True}),
                             ("sem_ir_pago", {"sem_pago": True}), ("tau_pj_0,34", {"tau": 0.34}),
                             ("tau_pj_0", {"tau": 0.0})):
                kw = {"tau": tau, **kw}
                sens[nome] = medidas(y, wr, rc, c, "S0", pes, cv, fdiv, **kw)
        reps.append(linha)
        if r % 50 == 0:
            print(f"réplica {r}", flush=True)
    rp = pd.DataFrame(reps)
    res = []
    for col in rp.columns[1:]:
        v = rp[col].to_numpy()
        ep = float(np.std(v[1:], ddof=1))
        cen, med = col.split("_", 1)
        res.append({"cenario": cen, "medida": med, "estimativa": v[0], "ep": ep,
                    "ic_inf": v[0] - 1.96 * ep, "ic_sup": v[0] + 1.96 * ep})
    res = pd.DataFrame(res)
    m = (res.cenario == "S0") & (res.medida == "dif_part_negra")
    res.loc[m, "decisao"] = np.where(res.loc[m, "ic_inf"] >= -2, np.where(res.loc[m, "ic_sup"] <= 2, "H1", "inconclusivo"),
                                     np.where(res.loc[m, "ic_sup"] < -2, "H2", "inconclusivo"))
    m = (res.cenario == "S0") & (res.medida == "min_branca")
    res.loc[m, "decisao"] = np.where(res.loc[m, "estimativa"] >= 75, "H3 confirmada", "H3 refutada")
    m = (res.cenario == "S0") & (res.medida == "delta_hiato")
    q = 2 * norm.sf(np.abs(res.loc[m, "estimativa"] / res.loc[m, "ep"]))
    res.loc[m, "q"] = q
    mexe = (q < 0.05) & (res.loc[m, "estimativa"] <= -1)
    nao = (res.loc[m, "ic_inf"] >= -1) & (res.loc[m, "ic_sup"] <= 1)
    res.loc[m, "decisao"] = np.where(mexe, "H4 confirmada", np.where(nao, "H4 refutada", "inconclusivo"))
    res.to_csv(AUD / "ir2_resultados.csv", index=False, float_format="%.4f")
    pd.DataFrame(sens).T.to_csv(AUD / "ir2_sensibilidades.csv", float_format="%.4f")
    pd.set_option("display.width", 220)
    print(res[res.cenario == "S0"].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
