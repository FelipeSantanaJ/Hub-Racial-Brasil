"""Rumo ao 8, Fase 3, R8.3.1: D1 na escala da manchete (PPML) ao lado do log-OLS (docs/studies/R8.3.1/ficha.md).

- PPML ponderado por `V1028` (Newton/IRLS próprio, |Δβ|∞ < 1e-12); com só as dummies de raça, −β_Negra = ln(M_B/M_N).
- Mesmas covariáveis e sequência E0–E8 do D1 (`bloco_d.montar_x`), na mesma amostra (P1 sem horas faltantes).
- Shapley-Shorrocks dos 8 blocos nas duas escalas (PPML: 256 ajustes, um modelo com as duas raças).
- EP: função de influência do M-estimador de Poisson, ψ_i = x_i'A⁻¹c · w_i (y_i − μ_i), A = Σ w μ x x', linearizada por
  Estrato/UPA (`bloco_d.ep_de`, sem (n−1)/(n−k); Desvio 8).
- Aceite da fase: |E0_PPML − ln(M_B/M_N)| ≤ 1e-6 em 2026T2 e 2012T1, universo da manchete (P1 sem excluir horas).

Uso:
    python -m src.auditoria.r8_f3_ppml [--sem-shapley]
"""
from __future__ import annotations

import argparse
import json
from itertools import combinations
from math import factorial
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.processing.agregacoes_pnadc import DEFLATOR_PATH, PARQUET_GLOB
from src.processing.bloco_d import (BLOCOS, JANELAS, RACA_SQL, RACAS_D, ROTULO, Sistema, _amostra_p1, aninhadas,
                                    ep_de, montar_x, shapley)
from src.utils import populacao as pop

REPO_ROOT = Path(__file__).resolve().parents[2]
SAIDA = REPO_ROOT / "docs" / "auditoria"
Z95 = 1.959963984540054
AMOSTRAS = {**JANELAS, "2012T1": [(2012, 1)], "2026T2": [(2026, 2)]}
COM_SHAPLEY = ("2012", "2025T3-2026T2")
TOL = 1e-12
BLOCO_LINHAS = 200_000


# ----------------------------------------------------------------------------------------- #
# dados
# ----------------------------------------------------------------------------------------- #
def micro_f3(con, tris: list[tuple[int, int]]) -> pd.DataFrame:
    """As colunas de `bloco_d.micro_d` (18+, Branca/Negra/Indígena, sexo informado) mais ano de nascimento
    (`V20082`), condição no domicílio (`V2005`) e a escolaridade dos pais do domicílio (ligação do H1, `bloco_eh`)."""
    filtro = " OR ".join(f"(m.ano = {a} AND m.trimestre = {t})" for a, t in tris)
    dom = "PARTITION BY m.ano, m.trimestre, m.UPA, m.V1008, m.V1014"
    return con.execute(f"""
        WITH t AS (
          SELECT m.*, d.deflator_habitual AS defl,
                 MAX(CASE WHEN m.V2005 IN ('01','02','03') THEN m.VD3004 END) OVER ({dom}) AS educ_dom
          FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
          LEFT JOIN read_parquet('{DEFLATOR_PATH}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
          WHERE ({filtro}))
        SELECT m.ano, m.trimestre, {RACA_SQL} AS raca, m.V2007 AS sexo, m.V2009 AS idade, m.VD3004 AS instrucao,
               CAST(m.UF AS VARCHAR) AS uf, m.V1022 AS urbano, m.V1023 AS area, m.V4039 AS horas,
               m.VD4009 AS posicao, m.VD4012 AS previdencia, m.VD4011 AS ocupacao, m.VD4010 AS atividade,
               m.V1028 AS peso, m.UPA AS upa, m.Estrato AS estrato,
               TRY_CAST(m.V20082 AS INTEGER) AS ano_nasc, m.V2005 AS condicao,
               CASE WHEN m.V2005 IN ('04','05','06') THEN m.educ_dom END AS educ_pais,
               COALESCE({pop.REFERENCIA.sql('m')}, FALSE) AS em_p1,
               CASE WHEN {pop.REFERENCIA.sql('m')} THEN m.VD4016 * m.defl END AS renda
        FROM t m
        WHERE m.V2009 >= {pop.IDADE_MINIMA_REFERENCIA} AND m.V2010 IN ('1','2','4','5') AND m.V2007 IN ('1','2')
    """).df()


def p1_manchete(m: pd.DataFrame) -> pd.DataFrame:
    """Universo da manchete: P1 (em_p1 e renda > 0), sem excluir horas faltantes."""
    ok = m["em_p1"] & m["renda"].notna() & (m["renda"] > 0)
    return m[ok].reset_index(drop=True)


# ----------------------------------------------------------------------------------------- #
# PPML
# ----------------------------------------------------------------------------------------- #
class Poisson:
    """PPML ponderado de y em subconjuntos de colunas de X (Newton com busca em linha na log-verossimilhança).
    y é dividido pela média ponderada só para condicionamento: β (fora a constante) e ψ não mudam."""

    def __init__(self, X: np.ndarray, y: np.ndarray, w: np.ndarray):
        self.X, self.w = X, np.asarray(w, float)
        self.escala = float(np.average(y, weights=self.w))
        self.y = np.asarray(y, float) / self.escala
        self._b: dict[tuple, np.ndarray] = {}

    def _eta(self, cols: np.ndarray, b: np.ndarray) -> np.ndarray:
        return np.concatenate([self.X[i:i + BLOCO_LINHAS][:, cols] @ b for i in range(0, len(self.y), BLOCO_LINHAS)])

    def _ll(self, eta: np.ndarray) -> float:
        return float(np.sum(self.w * (self.y * eta - np.exp(eta))))

    def _hessiano(self, cols: np.ndarray, mu: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        k = len(cols)
        A, g = np.zeros((k, k)), np.zeros(k)
        for i in range(0, len(self.y), BLOCO_LINHAS):
            Xi = self.X[i:i + BLOCO_LINHAS][:, cols]
            wi, mi = self.w[i:i + BLOCO_LINHAS], mu[i:i + BLOCO_LINHAS]
            A += (Xi * (wi * mi)[:, None]).T @ Xi
            g += Xi.T @ (wi * (self.y[i:i + BLOCO_LINHAS] - mi))
        return A, g

    def beta(self, cols: np.ndarray, b0: np.ndarray | None = None, max_iter: int = 200) -> np.ndarray:
        """β em `cols` (vetor do tamanho de `cols`)."""
        chave = tuple(int(c) for c in cols)
        if chave in self._b:
            return self._b[chave]
        b = np.zeros(len(cols)) if b0 is None else b0.astype(float).copy()
        eta = self._eta(cols, b)
        ll = self._ll(eta)
        for _ in range(max_iter):
            A, g = self._hessiano(cols, np.exp(eta))
            d = np.linalg.solve(A, g)
            passo = 1.0
            while True:
                eta_n = self._eta(cols, b + passo * d)
                ll_n = self._ll(eta_n)
                if ll_n >= ll - 1e-12 * abs(ll) or passo < 1e-6:
                    break
                passo /= 2
            b, eta, ll = b + passo * d, eta_n, ll_n
            if np.max(np.abs(passo * d)) < TOL:
                break
        else:
            raise RuntimeError(f"PPML sem convergência em {max_iter} iterações (|Δβ| = {np.max(np.abs(d)):.2e})")
        self._b[chave] = b
        return b

    def influencia(self, cols: np.ndarray, pos: int, b: np.ndarray) -> np.ndarray:
        """ψ do coeficiente na posição `pos` de `cols`."""
        mu = np.exp(self._eta(cols, b))
        A, _ = self._hessiano(cols, mu)
        a = np.linalg.solve(A, np.eye(len(cols))[pos])
        return self._eta(cols, a) * self.w * (self.y - mu)


def _pos(cols: np.ndarray, j: int) -> int:
    return int(np.flatnonzero(cols == j)[0])


def aninhadas_ppml(p: Poisson, idx: dict, blocos: list[str], js: list[int]) -> dict[int, list[tuple[str, float, np.ndarray]]]:
    """{j_raça: [(especificação, coeficiente, ψ)]} de E0 a E_k; cada ajuste parte do anterior."""
    out = {j: [] for j in js}
    cols, b_ant = idx["base"], None
    for k in range(len(blocos) + 1):
        if k:
            novas = idx[blocos[k - 1]]
            b0 = np.concatenate([b_ant, np.zeros(len(novas))])
            cols = np.concatenate([cols, novas])
        else:
            b0 = None
        b = p.beta(cols, b0)
        b_ant = b
        esp = f"E{k}" + ("" if not k else f" + {blocos[k - 1]}")
        for j in js:
            out[j].append((esp, float(b[_pos(cols, j)]), p.influencia(cols, _pos(cols, j), b)))
    return out


def shapley_ppml(p: Poisson, idx: dict, blocos: list[str], js: list[int]) -> dict[int, dict[str, tuple[float, np.ndarray]]]:
    """Shapley-Shorrocks da queda do coeficiente de cada raça em `js`; os 2^n ajustes servem às duas raças."""
    n = len(blocos)
    B = idx["base"]
    omega = [factorial(t) * factorial(n - t - 1) / factorial(n) for t in range(n)]
    phi = {j: {b: 0.0 for b in blocos} for j in js}
    psi = {j: {b: np.zeros(len(p.y)) for b in blocos} for j in js}
    for t in range(n + 1):
        for T in combinations(range(n), t):
            cols = np.concatenate([B, *[idx[blocos[k]] for k in T]]) if T else B
            b0 = None
            if T:  # parte do ajuste sem o último bloco (já calculado na rodada t − 1)
                ant = np.concatenate([B, *[idx[blocos[k]] for k in T[:-1]]]) if t > 1 else B
                b0 = np.concatenate([p.beta(ant), np.zeros(len(idx[blocos[T[-1]]]))])
            b = p.beta(cols, b0)
            for j in js:
                pos = _pos(cols, j)
                ps = p.influencia(cols, pos, b)
                for k in range(n):
                    coef = omega[t] if k not in T else -omega[t - 1]
                    phi[j][blocos[k]] += coef * b[pos]
                    psi[j][blocos[k]] += coef * ps
        print(f"    Shapley PPML: rodada {t}/{n} feita", flush=True)
    return {j: {k: (phi[j][k], psi[j][k]) for k in blocos} for j in js}


# ----------------------------------------------------------------------------------------- #
# execução
# ----------------------------------------------------------------------------------------- #
def kish(w: np.ndarray) -> float:
    return float(w.sum() ** 2 / (w ** 2).sum()) if len(w) else 0.0


def fechamento(m: pd.DataFrame, amostra: str) -> dict:
    """E0 PPML no universo da manchete contra ln(M_B/M_N) calculado direto."""
    u = p1_manchete(m)
    u = u[u["raca"].isin(["Branca", "Negra"])].reset_index(drop=True)
    X, idx = montar_x(u, [], racas=["Negra"])
    y, w = u["renda"].to_numpy(float), u["peso"].to_numpy(float)
    p = Poisson(X, y, w)
    b = p.beta(idx["base"])
    br, ng = (u["raca"] == "Branca").to_numpy(), (u["raca"] == "Negra").to_numpy()
    ln_razao = float(np.log(np.average(y[br], weights=w[br]) / np.average(y[ng], weights=w[ng])))
    return {"amostra": amostra, "universo": "P1 (manchete; sem excluir horas)", "e0_ppml": float(-b[1]),
            "ln_razao_medias": ln_razao, "dif_abs": abs(-b[1] - ln_razao),
            "hiato_pct": 100 * (np.exp(ln_razao) - 1), "n": len(u), "passa_1e-6": abs(-b[1] - ln_razao) <= 1e-6}


def decompor_escalas(m: pd.DataFrame, amostra: str, shap: bool) -> tuple[list[dict], list[dict], list[dict]]:
    """Aninhadas (e Shapley) em log-OLS e PPML na amostra do D1; H1 (diferença da % associada)."""
    u = _amostra_p1(m)
    X, idx = montar_x(u, BLOCOS)
    print(f"  {amostra}: n = {len(u):,}; colunas removidas: {list(idx['_removidas'])}".replace(",", "."), flush=True)
    renda, w = u["renda"].to_numpy(float), u["peso"].to_numpy(float)
    upa, est = u["upa"].to_numpy(), u["estrato"].to_numpy()
    raca = u["raca"].to_numpy(object)
    s = Sistema(X, np.log(renda), w)
    p = Poisson(X, renda, w)
    js = list(range(1, 1 + len(RACAS_D)))
    seq_p = aninhadas_ppml(p, idx, BLOCOS, js)
    an, comp, h1 = [], [], []
    for j, r in zip(js, RACAS_D):
        dom = raca == r
        n_g, k_g = int(dom.sum()), kish(w[dom])
        seqs = {"log-OLS": aninhadas(s, idx, BLOCOS, j), "PPML": seq_p[j]}
        pct = {}
        for escala, seq in seqs.items():
            c0, psi0 = seq[0][1], seq[0][2]
            for esp, c, psi in seq:
                e = ep_de(psi, upa, est)
                an.append({"amostra": amostra, "raca": r, "escala": escala, "especificacao": esp, "hiato_lp": -c,
                           "ep": e, "ic_inferior": -c - Z95 * e, "ic_superior": -c + Z95 * e,
                           "pct_associada": 100 * (1 - c / c0), "hiato_pct_renda": 100 * (np.exp(-c) - 1),
                           "n_grupo": n_g, "n_kish_grupo": k_g, "n_total": len(u)})
            c8, psi8 = seq[-1][1], seq[-1][2]
            # % associada = 100(1 − c8/c0); ψ = −100(ψ8/c0 − c8 ψ0/c0²)
            pct[escala] = (100 * (1 - c8 / c0), -100 * (psi8 / c0 - c8 * psi0 / c0 ** 2))
        d = pct["PPML"][0] - pct["log-OLS"][0]
        e = ep_de(pct["PPML"][1] - pct["log-OLS"][1], upa, est)
        h1.append({"amostra": amostra, "raca": r, "pct_associada_ppml": pct["PPML"][0],
                   "ep_ppml": ep_de(pct["PPML"][1], upa, est), "pct_associada_logols": pct["log-OLS"][0],
                   "ep_logols": ep_de(pct["log-OLS"][1], upa, est), "diferenca_pp": d, "ep_diferenca": e,
                   "ic_inferior": d - Z95 * e, "ic_superior": d + Z95 * e, "n_grupo": n_g, "n_kish_grupo": k_g})
    if shap:
        res_p = shapley_ppml(p, idx, BLOCOS, js)
        for j, r in zip(js, RACAS_D):
            dom = raca == r
            bruto = {"log-OLS": -float(s.beta(idx["base"])[j]), "PPML": -float(p.beta(idx["base"])[j])}
            for escala, res in (("log-OLS", shapley(s, idx, BLOCOS, j)), ("PPML", res_p[j])):
                for blk, (dlt, psi) in res.items():
                    comp.append({"amostra": amostra, "raca": r, "escala": escala, "metodo": "Shapley",
                                 "bloco": ROTULO[blk], "contribuicao_lp": -dlt, "ep": ep_de(psi, upa, est),
                                 "pct_do_bruto": 100 * -dlt / bruto[escala], "n_grupo": int(dom.sum()),
                                 "n_kish_grupo": kish(w[dom])})
    return an, comp, h1


def _publicavel(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Supressão (ficha §5): n de Kish do grupo ≥ 30 e CV ≤ 30%."""
    with np.errstate(divide="ignore", invalid="ignore"):
        df["cv"] = df["ep"] / df[col].abs()
    df["publicavel"] = (df["n_kish_grupo"] >= 30) & (df["cv"] <= 0.30)
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sem-shapley", action="store_true")
    ap.add_argument("--amostras", nargs="*", default=list(AMOSTRAS))
    args = ap.parse_args()
    con = duckdb.connect()
    fech, an, comp, h1 = [], [], [], []
    for nome in args.amostras:
        print(f"{nome}: lendo microdado", flush=True)
        m = micro_f3(con, AMOSTRAS[nome])
        if nome in ("2012T1", "2026T2"):
            fech.append(fechamento(m, nome))
            print(f"  fechamento: {fech[-1]}", flush=True)
        a, c, h = decompor_escalas(m, nome, shap=(nome in COM_SHAPLEY and not args.sem_shapley))
        an += a
        comp += c
        h1 += h
        del m
    sufixo = "" if args.amostras == list(AMOSTRAS) else "_parcial"
    if fech:
        pd.DataFrame(fech).to_csv(SAIDA / f"r8_f3_d1_fechamento{sufixo}.csv", index=False)
    _publicavel(pd.DataFrame(an), "hiato_lp").to_csv(SAIDA / f"r8_f3_d1_escalas{sufixo}.csv", index=False)
    if comp:
        _publicavel(pd.DataFrame(comp), "contribuicao_lp").to_csv(SAIDA / f"r8_f3_d1_shapley{sufixo}.csv", index=False)
    pd.DataFrame(h1).to_csv(SAIDA / f"r8_f3_d1_h1{sufixo}.csv", index=False)
    print(json.dumps(fech, default=str, indent=1), flush=True)


if __name__ == "__main__":
    main()
