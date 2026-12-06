"""Desvio 80 (achados B1–B3 da R2.3): IC da data da queda (R2.1, T2) com erro de Monte Carlo, envelope de sementes e
sensibilidade a Σ_desenho. Desenho e regra fixados antes em `docs/auditoria/faseR2_d80_desenho.md`.

Lê só arquivos versionados (série publicada via `r8_quebra.series()`, `faseR2_r21_sigma.csv`, `r8_quebra_resumo.json`).
Uso: python -m src.auditoria.faseR2_d80_data              → docs/auditoria/faseR2_d80.csv
     python -m src.auditoria.faseR2_d80_data --relatorio  → docs/auditoria/faseR2_d80.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.auditoria import r8_quebra as Q
from src.auditoria.faseR2_r21_quebra import formas_mat

AUD = Path(__file__).resolve().parents[2] / "docs" / "auditoria"
SAIDA, RELATORIO = AUD / "faseR2_d80.csv", AUD / "faseR2_d80.md"
B_PRINC, SEM_PRINC = 20_000, 20261205
SEMENTES, B_SEM = range(1, 11), 2000
B_T3 = 2000
DEFLACAO = 1.070          # maior excesso do EP da diagonal de Σ sobre o Taylor por trimestre (achado B2)
CORTE = 0.025
SERIE = "P1 · Branca × Negra · hiato_pct"


def dados():
    s = Q.series()[SERIE]
    y = s.valor.to_numpy(float)
    lab = [Q.rotulo(a, b) for a, b in zip(s.ano, s.trimestre)]
    S = pd.read_csv(AUD / "faseR2_r21_sigma.csv", index_col=0).to_numpy()
    return y, s.ano.to_numpy(), s.trimestre.to_numpy(), lab, S


def ruido(S, rng, b):
    C = np.linalg.cholesky(S + 1e-10 * np.eye(len(S)))
    return C @ rng.standard_normal((len(S), b))


def t2(y, S, sem, b, i2022):
    """IC por percentis de τ̂* sob o modelo v, P(τ̂* ≥ 2022T1) e IC básico."""
    T = len(y)
    tau = int(Q.sup_wald(y[:, None])[1][0])
    Xv = Q._x_patamar(T, tau); bv = np.linalg.lstsq(Xv, y, rcond=None)[0]
    taus = Q.sup_wald((Xv @ bv)[:, None] + ruido(S, np.random.default_rng(sem), b))[1]
    lo, hi = np.quantile(taus, [0.025, 0.975])
    p = float((taus >= i2022).mean())
    return dict(ini=int(np.floor(lo)), fim=int(np.ceil(hi)), p=p, ep_mc=float(np.sqrt(p * (1 - p) / b)),
                basico_ini=int(np.floor(2 * tau - hi)), basico_fim=int(min(np.ceil(2 * tau - lo), T - 1)),
                frac_tau=float((taus == tau).mean()))


def main() -> pd.DataFrame:
    y, ano, tri, lab, S = dados()
    T = len(y); t = np.arange(T, dtype=float); i22 = lab.index("2022T1")
    L = []
    add = lambda item, valor, rotulo=None: L.append(dict(item=item, valor=valor, rotulo=rotulo))  # noqa: E731
    # 1. principal
    r = t2(y, S, SEM_PRINC, B_PRINC, i22)
    add("principal IC início", r["ini"], lab[r["ini"]]); add("principal IC fim", r["fim"], lab[r["fim"]])
    add("principal P(τ ≥ 2022T1)", r["p"]); add("principal EP Monte Carlo", r["ep_mc"])
    add("principal fração no τ̂ observado", r["frac_tau"])
    add("básico IC início", r["basico_ini"], lab[r["basico_ini"]]); add("básico IC fim", r["basico_fim"], lab[r["basico_fim"]])
    # 2. envelope de sementes
    env = [t2(y, S, s, B_SEM, i22) for s in SEMENTES]
    ini, fim = min(e["ini"] for e in env), max(e["fim"] for e in env)
    add("envelope IC início (menor)", ini, lab[ini]); add("envelope IC fim (maior)", fim, lab[fim])
    add("envelope sementes com fim ≥ 2022T1", sum(e["fim"] >= i22 for e in env))
    add("envelope P mínimo", min(e["p"] for e in env)); add("envelope P máximo", max(e["p"] for e in env))
    # regra
    e = 1.96 * r["ep_mc"]
    if r["p"] + e < CORTE and all(x["fim"] < i22 for x in env):
        classe = "fora"
    elif r["p"] - e > CORTE:
        classe = "dentro"
    else:
        classe = "borda"
    add("H6 classe", {"fora": 0, "borda": 1, "dentro": 2}[classe], classe)
    # 3. sensibilidade: Σ deflacionado
    Sd = S / DEFLACAO ** 2
    rd = t2(y, Sd, SEM_PRINC, B_PRINC, i22)
    add("Σ/1,07² IC início", rd["ini"], lab[rd["ini"]]); add("Σ/1,07² IC fim", rd["fim"], lab[rd["fim"]])
    add("Σ/1,07² P(τ ≥ 2022T1)", rd["p"])
    rz = json.loads((AUD / "r8_quebra_resumo.json").read_text(encoding="utf-8"))[SERIE]
    rng = np.random.default_rng(SEM_PRINC + 1)
    w_obs = Q.sup_wald(y[:, None])[0][0]
    X0 = np.column_stack([np.ones(T), t]); b0 = np.linalg.lstsq(X0, y, rcond=None)[0]
    w0 = Q.sup_wald((X0 @ b0)[:, None] + ruido(Sd, rng, B_T3))[0]
    p_t1 = max(float((w0 >= w_obs).mean()), float(rz["data"]["patamar"]["p_conservador"]))
    add("Σ/1,07² T1 p usado", p_t1)
    tau = int(Q.sup_wald(y[:, None])[1][0])
    Xv = Q._x_patamar(T, tau); bv = np.linalg.lstsq(Xv, y, rcond=None)[0]
    D0 = formas_mat((Xv @ bv)[:, None] + ruido(Sd, rng, B_T3), ano, tri)["D"]
    d_obs = float(formas_mat(y[:, None], ano, tri)["D"][0])
    lim = max(2.0, float(np.quantile(D0, 0.95)))
    add("Σ/1,07² T3 limiar", lim); add("Σ/1,07² T3 p", float((D0 >= d_obs).mean()))
    add("Σ/1,07² T3 rampa identificada", float(d_obs >= lim)); add("D observado", d_obs)
    # 4. B3: correlação média de Σ por defasagem
    dp = np.sqrt(np.diag(S)); R = S / np.outer(dp, dp)
    for k in (1, 4, 8, 20):
        add(f"correlação média de Σ, defasagem {k}", float(np.mean(np.diag(R, k))))
    out = pd.DataFrame(L)
    out.to_csv(SAIDA, index=False, float_format="%.8g")
    return out


def br(x: float, c: int = 1) -> str:
    s = f"{abs(x):.{c}f}".replace(".", ","); return ("−" + s) if round(x, c) < 0 else s


def relatorio() -> str:
    r = pd.read_csv(SAIDA).set_index("item")
    v = lambda k: float(r.loc[k, "valor"])  # noqa: E731
    rot = lambda k: r.loc[k, "rotulo"]  # noqa: E731
    classe = rot("H6 classe")
    margem = v("principal P(τ ≥ 2022T1)") + 1.96 * v("principal EP Monte Carlo")
    leitura = {"fora": f"2022T1 fica fora do IC e H6 segue refutada, mas perto do corte (p + 1,96·EP = {br(margem, 4)} "
                       f"contra {br(CORTE, 3)}), e o IC básico, só de sensibilidade, contém 2022T1.",
               "borda": "2022T1 fica na borda do IC: H6 não é refutada com folga (nem reaberta).",
               "dentro": "2022T1 entra no IC: H6 reabre."}[classe]
    L = [
        "# Desvio 80 — IC da data da queda com erro de Monte Carlo (achados B1–B3 da R2.3)",
        "",
        "Gerado por `python -m src.auditoria.faseR2_d80_data --relatorio` a partir de `faseR2_d80.csv`. Desenho e regra",
        "fixados antes em `faseR2_d80_desenho.md`. Mesma estatística, modelo e Σ_desenho da R2.1 (`faseR2_r21.md`).",
        "",
        "| Cálculo | IC 95% da data | P(τ̂* ≥ 2022T1) |", "|---|---|---|",
        f"| Principal (B = {B_PRINC:,}".replace(",", ".") + f") | {rot('principal IC início')} a {rot('principal IC fim')} | "
        f"{br(v('principal P(τ ≥ 2022T1)'), 4)} (EP Monte Carlo {br(v('principal EP Monte Carlo'), 4)}) |",
        f"| Envelope de {len(SEMENTES)} sementes (B = {B_SEM} cada) | {rot('envelope IC início (menor)')} a "
        f"{rot('envelope IC fim (maior)')} | {br(v('envelope P mínimo'), 4)} a {br(v('envelope P máximo'), 4)} |",
        f"| Sensibilidade: Σ / {br(DEFLACAO, 3)}² | {rot('Σ/1,07² IC início')} a {rot('Σ/1,07² IC fim')} | "
        f"{br(v('Σ/1,07² P(τ ≥ 2022T1)'), 4)} |",
        f"| Sensibilidade: IC básico (2τ̂ − q) | {rot('básico IC início')} a {rot('básico IC fim')} | — |",
        "",
        f"Data mais provável: 2021T2 ({br(100 * v('principal fração no τ̂ observado'), 0)}% das réplicas). "
        f"Sementes do envelope com fim do IC em 2022T1 ou depois: {int(v('envelope sementes com fim ≥ 2022T1'))} de "
        f"{len(SEMENTES)}.",
        "",
        f"**Regra (corte {br(CORTE, 3)}): classe \"{classe}\".** {leitura}",
        "",
        f"Sensibilidade a Σ (achado B2): com Σ deflacionado, T1 p = {br(v('Σ/1,07² T1 p usado'), 3)}; T3 limiar "
        f"{br(v('Σ/1,07² T3 limiar'))} × D observado {br(v('D observado'))} (p = {br(v('Σ/1,07² T3 p'), 3)}) → "
        + ("rampa identificada" if v("Σ/1,07² T3 rampa identificada") else "forma segue não identificada") + ".",
        "",
        "Persistência do erro amostral (achado B3): correlação média entre trimestres em Σ_desenho de "
        + ", ".join(f"{br(v(f'correlação média de Σ, defasagem {k}'), 2)} ({k} tri.)" for k in (1, 4, 8, 20))
        + ". Ela dura mais que as 5 visitas de um domicílio: vem das mesmas áreas de amostra (UPAs), que ficam na pesquisa"
        " por anos.",
        "",
    ]
    texto = "\n".join(L) + "\n"
    RELATORIO.write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    if "--relatorio" in sys.argv:
        print(relatorio())
    else:
        print(main().to_string())
