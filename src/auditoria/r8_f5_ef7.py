"""Rumo ao 8, Fase 5, EF7: da escola ao salário (docs/studies/EF7/ficha.md, §3, §5, §13 L1–L11).

EF7.1 (D2 revisto, sem "controle"): hiato bruto por nível de VD3004 em duas escalas (PPML: M_B ÷ M_N − 1; log:
L̄_B − L̄_N), com a reponderação descritiva por faixa × sexo × grande região ao lado; quantis no superior completo e no
médio completo; sobrequalificação de diplomados.
EF7.2 (caminhos descritivos): contrafactuais DFL elo a elo sobre a árvore de VD3004 (L4), sequencial e Shapley.

Tudo é função de totais ponderados por UPA (classe `Motor`): EP linearizado pelo método delta com gradiente numérico
(L7) e réplicas de Rao–Wu sobre os mesmos totais. Saídas em docs/auditoria/r8_f5_ef7_*.csv e r8_f5_ef7_decisao.json.

Uso:
    python -X utf8 -m src.auditoria.r8_f5_ef7
"""
from __future__ import annotations

import itertools
import json
import math

import duckdb
import numpy as np
import pandas as pd
from scipy import sparse, stats
from statsmodels.stats.multitest import multipletests

from src.auditoria.r8_f3_ppml import SAIDA
from src.inference import variancia
from src.processing.agregacoes_pnadc import DEFLATOR_PATH, PARQUET_GLOB
from src.processing.bloco_a import _quantis, multiplicadores_rao_wu
from src.utils import populacao as pop

Z95 = 1.959963984540054
SEMENTE = 20261120
B_RAO_WU = 200
FATOR_EMD = 2.80
SUPRESSAO_N, SUPRESSAO_CV = 30, 0.30
FRAGIL = 0.05  # L6
JANELAS = {"2025T3-2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)],
           "2016": [(2016, t) for t in (1, 2, 3, 4)]}
PRINCIPAL = "2025T3-2026T2"
GRUPOS = ["Branca", "Negra", "Preta", "Parda"]
RIVAIS = ["Negra", "Preta", "Parda"]
NIVEIS = {1: "Sem instrução", 2: "Fundamental incompleto", 3: "Fundamental completo", 4: "Médio incompleto",
          5: "Médio completo", 6: "Superior incompleto", 7: "Superior completo"}
N_FAIXAS, N_NIV = 8, 7  # 25–29 … 60–64
FAIXAS = [f"{25 + 5 * i}–{29 + 5 * i}" for i in range(N_FAIXAS)]
ELOS = ["τ1", "τ2", "τ3", "τ4"]
MASCARAS = list(range(16))  # bit k ligado = elo k+1 com os parâmetros dos brancos
SEQ = [0, 1, 3, 7, 15]  # C0 … C4
ESCALAS = ["PPML", "log"]
SOBREQUAL = {"principal: grupos 04–09": ["04", "05", "06", "07", "08", "09"], "antiga: só grupo 09": ["09"],
             "estrita: grupos 03–09": ["03", "04", "05", "06", "07", "08", "09"]}

SQL = """
    SELECT m.ano, m.trimestre, m.V2010 AS cor, CAST(m.V2007 AS INTEGER) AS sexo, m.V2009 AS idade,
           TRY_CAST(m.VD3004 AS INTEGER) AS instr, CAST(m.UF AS INTEGER) AS uf, CAST(m.VD4011 AS VARCHAR) AS ocup,
           m.V1028 AS peso, m.UPA AS upa, m.Estrato AS estrato, m.VD4016 * d.deflator_habitual AS renda
    FROM read_parquet('{glob}', hive_partitioning = 1) m
    LEFT JOIN read_parquet('{defl}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
    WHERE ({filtro}) AND m.V2009 BETWEEN {imin} AND {imax} AND m.V2010 IN ('1','2','4') AND m.V2007 IN ('1','2')
          AND {ref} AND m.VD4016 * d.deflator_habitual > 0
    ORDER BY m.ano, m.trimestre, m.UPA, m.V1008, m.V1014, m.V2003  -- ordem fixa: o sorteio depende dela (r25 A1)
"""


# ===================================================================================================== #
# dados
# ===================================================================================================== #
def filtro(tris) -> str:
    return " OR ".join(f"(m.ano = {a} AND m.trimestre = {t})" for a, t in tris)


def micro(tris, imin: int = 25, imax: int = 64) -> pd.DataFrame:
    """P1 da manchete (L1): ocupado, idade ≥ 18, VD4016 > 0 e renda deflacionada > 0; Branca, Preta, Parda."""
    m = duckdb.sql(SQL.format(glob=PARQUET_GLOB, defl=DEFLATOR_PATH, filtro=filtro(tris), imin=imin, imax=imax,
                              ref=pop.REFERENCIA.sql("m"))).df()
    m["faixa"] = ((m["idade"] - 25) // 5).clip(0, N_FAIXAS - 1).astype(int)
    m["regiao"] = (m["uf"] // 10).astype(int) - 1  # 0 N … 4 CO
    m["sexo"] = m["sexo"] - 1
    return m


def empilhar_grupos(m: pd.DataFrame) -> pd.DataFrame:
    """Linhas repetidas por grupo: Branca (0), Negra = Preta + Parda (1), Preta (2), Parda (3)."""
    sel = {0: m["cor"] == "1", 1: m["cor"].isin(["2", "4"]), 2: m["cor"] == "2", 3: m["cor"] == "4"}
    return pd.concat([m[s].assign(g=g) for g, s in sel.items()], ignore_index=True)


# ===================================================================================================== #
# motor: totais por UPA, linearização e Rao–Wu
# ===================================================================================================== #
class Motor:
    """Totais ponderados por (UPA, célula, valor). `celula` é um código inteiro em [0, K); `valores` são as colunas
    somadas com peso (a primeira é sempre o peso, W)."""

    def __init__(self, upa: np.ndarray, estrato: np.ndarray, celula: np.ndarray, K: int, w: np.ndarray,
                 valores: list[np.ndarray]):
        cod, uniq = pd.factorize(pd.Series(upa), sort=True)
        self.n_upa = len(uniq)
        est = pd.Series(estrato).groupby(cod).first().to_numpy()
        self.est = pd.factorize(pd.Series(est), sort=True)[0]
        self.V, self.K = 1 + len(valores), K
        cols = [w] + [w * v for v in valores]
        linhas = np.concatenate([cod] * self.V)
        colunas = np.concatenate([celula * self.V + j for j in range(self.V)])
        dados = np.concatenate(cols)
        self.S = sparse.coo_matrix((dados, (linhas, colunas)), shape=(self.n_upa, K * self.V)).tocsr()
        self.T = np.asarray(self.S.sum(axis=0)).ravel()
        sw2 = np.bincount(celula, weights=w ** 2, minlength=K)
        W = self.T[0::self.V]
        with np.errstate(divide="ignore", invalid="ignore"):
            self.n_kish = np.where(sw2 > 0, W ** 2 / sw2, 0.0)
        self.n = np.bincount(celula, minlength=K)

    def gradiente(self, f, m: int, passo: float = 1e-6, bloco: int = 256) -> np.ndarray:
        """∂f/∂T (KV × m) por diferenças centrais com passo relativo; T_k = 0 → gradiente 0."""
        G = np.zeros((len(self.T), m))
        ativos = np.flatnonzero(self.T != 0)
        for i in range(0, len(ativos), bloco):
            ks = ativos[i:i + bloco]
            h = passo * np.abs(self.T[ks])
            mais = np.repeat(self.T[None], len(ks), axis=0)
            menos = mais.copy()
            mais[np.arange(len(ks)), ks] += h
            menos[np.arange(len(ks)), ks] -= h
            G[ks] = (f(mais) - f(menos)) / (2 * h[:, None])
        return G

    def covariancia(self, G: np.ndarray) -> np.ndarray:
        Z = np.asarray(self.S @ G)
        cov, _ = variancia.variancia_linearizada(Z, np.arange(self.n_upa), self.est)
        return np.atleast_2d(cov)

    def rao_wu(self, B: int = B_RAO_WU, semente: int = SEMENTE) -> np.ndarray:
        """Totais replicados (B × KV): n_h − 1 UPAs com reposição; estratos de UPA única num pseudoestrato (EF1)."""
        rng = np.random.default_rng(semente)
        est = self.est.copy()
        nh = np.bincount(est)
        est = np.where(nh[est] == 1, est.max() + 1, est)
        grupos = [np.flatnonzero(est == h) for h in np.unique(est)]
        mult = np.zeros((self.n_upa, B))
        for b in range(B):
            for g in grupos:
                n = len(g)
                if n < 2:
                    mult[g, b] = 1.0
                    continue
                mult[g, b] = np.bincount(rng.integers(0, n, n - 1), minlength=n) * n / (n - 1)
        return np.asarray(self.S.T @ mult).T


# ===================================================================================================== #
# EF7.2 — árvore dos elos e contrafactuais
# ===================================================================================================== #
def _div(a, b):
    return np.divide(a, b, out=np.zeros(np.broadcast(a, b).shape), where=b != 0)


def parametros(p: np.ndarray) -> list[np.ndarray]:
    """p (..., 7) → [q1, s1, q2, s2, q3, q4] (L4)."""
    le2 = p[..., 0] + p[..., 1]
    ge3, ge5, ge6 = p[..., 2:].sum(-1), p[..., 4:].sum(-1), p[..., 5:].sum(-1)
    return [1 - le2, _div(p[..., 0], le2), _div(ge5, ge3), _div(p[..., 2], p[..., 2] + p[..., 3]),
            _div(ge6, ge5), _div(p[..., 6], ge6)]


def distribuicao(q1, s1, q2, s2, q3, q4) -> np.ndarray:
    return np.stack([(1 - q1) * s1, (1 - q1) * (1 - s1), q1 * (1 - q2) * s2, q1 * (1 - q2) * (1 - s2),
                     q1 * q2 * (1 - q3), q1 * q2 * q3 * (1 - q4), q1 * q2 * q3 * q4], axis=-1)


def misturar(pB: list, pR: list, mascara: int, transicoes_so: bool = False) -> np.ndarray:
    """Parâmetros dos brancos nos elos da máscara. Elo 1 = (q1, s1), 2 = (q2, s2), 3 = q3, 4 = q4 (L4).
    `transicoes_so`: s1 e s2 sempre do rival (sensibilidade C4′)."""
    idx_elo = [0, 0, 1, 1, 2, 3]
    out = []
    for j, e in enumerate(idx_elo):
        usaB = bool(mascara >> e & 1) and not (transicoes_so and j in (1, 3))
        out.append(pB[j] if usaB else pR[j])
    return distribuicao(*out)


def nomes_ef72() -> list[str]:
    n = []
    for r in RIVAIS:
        for e in ESCALAS:
            n += [f"{r}|{e}|h|{s}" for s in MASCARAS] + [f"{r}|{e}|h|C4'", f"{r}|{e}|R", f"{r}|{e}|R'"]
            n += [f"{r}|{e}|seq|{k}" for k in ELOS] + [f"{r}|{e}|shap|{k}" for k in ELOS]
            n += [f"{r}|{e}|parc|{k}" for k in ELOS]
    return n


def f_ef72(T: np.ndarray) -> np.ndarray:
    """T (N, 4·8·7·3) → estatísticas na ordem de `nomes_ef72`."""
    T3 = T.reshape(len(T), len(GRUPOS), N_FAIXAS, N_NIV, 3)
    W, Y, L = T3[..., 0], T3[..., 1], T3[..., 2]
    MB = Y[:, 0].sum((1, 2)) / W[:, 0].sum((1, 2))
    LB = L[:, 0].sum((1, 2)) / W[:, 0].sum((1, 2))
    pB = parametros(_div(W[:, 0], W[:, 0].sum(-1, keepdims=True)))
    out = []
    for gi in range(1, 4):
        Wr = W[:, gi]
        pi = Wr.sum(-1) / Wr.sum((1, 2))[:, None]
        pR = parametros(_div(Wr, Wr.sum(-1, keepdims=True)))
        ybar = np.where(Wr > 0, _div(Y[:, gi], Wr), np.nan)
        lbar = np.where(Wr > 0, _div(L[:, gi], Wr), np.nan)

        def medias(p):
            ok = p > 0  # célula sem rival e com massa contrafactual → NaN (L5)
            my = (pi * np.where(ok, p * ybar, 0.0).sum(-1)).sum(-1)
            ml = (pi * np.where(ok, p * lbar, 0.0).sum(-1)).sum(-1)
            return my, ml

        hs = {e: {} for e in ESCALAS}
        for s in MASCARAS + ["C4'"]:
            p = misturar(pB, pR, 15, transicoes_so=True) if s == "C4'" else misturar(pB, pR, s)
            my, ml = medias(p)
            hs["PPML"][s], hs["log"][s] = 100 * (MB / my - 1), LB - ml
        for e in ESCALAS:
            h = hs[e]
            col = [h[s] for s in MASCARAS] + [h["C4'"], (h[0] - h[15]) / h[0], (h[0] - h["C4'"]) / h[0]]
            col += [h[SEQ[k]] - h[SEQ[k + 1]] for k in range(4)]
            shap = []
            for k in range(4):
                acc = 0.0
                for s in MASCARAS:
                    if s >> k & 1:
                        continue
                    t = bin(s).count("1")
                    acc = acc + math.factorial(t) * math.factorial(3 - t) / 24 * (h[s] - h[s | 1 << k])
                shap.append(acc)
            col += shap + [x / (h[0] - h[15]) for x in shap]
            out += col
    return np.column_stack(out)


def celulas_ef72(m: pd.DataFrame) -> tuple[Motor, pd.DataFrame]:
    e = empilhar_grupos(m)
    cel = (e["g"] * N_FAIXAS + e["faixa"]) * N_NIV + (e["instr"] - 1)
    y = e["renda"].to_numpy(float)
    return Motor(e["upa"].to_numpy(), e["estrato"].to_numpy(), cel.to_numpy(), len(GRUPOS) * N_FAIXAS * N_NIV,
                 e["peso"].to_numpy(float), [y, np.log(y)]), e


# ===================================================================================================== #
# EF7.1 — hiato por nível (bruto), médias por célula (supressão)
# ===================================================================================================== #
def nomes_ef71() -> list[str]:
    n = []
    for r in RIVAIS:
        for l in NIVEIS:
            n += [f"{r}|{l}|PPML", f"{r}|{l}|lnrazao", f"{r}|{l}|log"]
    for g in GRUPOS:
        for l in NIVEIS:
            n += [f"{g}|{l}|M", f"{g}|{l}|Lbar"]
    for r in RIVAIS:
        for e in ESCALAS:
            n += [f"{r}|todos|{e}"]
    return n


def f_ef71(T: np.ndarray) -> np.ndarray:
    T3 = T.reshape(len(T), len(GRUPOS), N_FAIXAS, N_NIV, 3).sum(2)  # soma das faixas: (N, G, 7, 3)
    W, Y, L = T3[..., 0], T3[..., 1], T3[..., 2]
    M, Lb = Y / W, L / W
    out = []
    for gi in range(1, 4):
        for li in range(N_NIV):
            out += [100 * (M[:, 0, li] / M[:, gi, li] - 1), np.log(M[:, 0, li] / M[:, gi, li]),
                    Lb[:, 0, li] - Lb[:, gi, li]]
    for gi in range(4):
        for li in range(N_NIV):
            out += [M[:, gi, li], Lb[:, gi, li]]
    Wt, Yt, Lt = W.sum(-1), Y.sum(-1), L.sum(-1)
    for gi in range(1, 4):
        out += [100 * (Yt[:, 0] / Wt[:, 0] / (Yt[:, gi] / Wt[:, gi]) - 1), Lt[:, 0] / Wt[:, 0] - Lt[:, gi] / Wt[:, gi]]
    return np.column_stack(out)


def f_celulas(T: np.ndarray) -> np.ndarray:
    """Médias de renda por célula grupo × faixa × nível (para o CV da supressão, L6)."""
    T3 = T.reshape(len(T), -1, 3)
    return _div(T3[..., 1], T3[..., 0])


# ===================================================================================================== #
# EF7.1 (i) reponderado e (iii) sobrequalificação: faixa × sexo × região dentro do nível
# ===================================================================================================== #
N_CEL_RW = N_FAIXAS * 2 * 5


def celula_rw(e: pd.DataFrame) -> np.ndarray:
    return (e["faixa"] * 2 + e["sexo"]) * 5 + e["regiao"]


def f_rw_nivel(T: np.ndarray, valida: np.ndarray) -> np.ndarray:
    """T (N, 2·7·80·3), grupos Branca/Negra. Por nível: PPML e log reponderados no suporte comum (L10 (i));
    `valida` (7, 80): células com negros na amostra inteira (fixadas no ponto)."""
    T4 = T.reshape(len(T), 2, N_NIV, N_CEL_RW, 3)
    W, Y, L = T4[..., 0], T4[..., 1], T4[..., 2]
    out = []
    for li in range(N_NIV):
        v = valida[li]
        WB = W[:, 0, li] * v
        d = _div(WB, WB.sum(-1, keepdims=True))
        MB = (Y[:, 0, li] * v).sum(-1) / WB.sum(-1)
        LB = (L[:, 0, li] * v).sum(-1) / WB.sum(-1)
        MN = (d * _div(Y[:, 1, li], W[:, 1, li])).sum(-1)
        LN = (d * _div(L[:, 1, li], W[:, 1, li])).sum(-1)
        out += [100 * (MB / MN - 1), LB - LN]
    return np.column_stack(out)


def f_sobreq(T: np.ndarray, valida: np.ndarray) -> np.ndarray:
    """T (N, 2·80·4): W e Σw·1{def} para as 3 definições. Por definição: %B, %N, bruta, reponderada (p.p.)."""
    T3 = T.reshape(len(T), 2, N_CEL_RW, 4)
    W = T3[..., 0]
    out = []
    for j in range(1, 4):
        I = T3[..., j]
        pB, pN = 100 * I[:, 0].sum(-1) / W[:, 0].sum(-1), 100 * I[:, 1].sum(-1) / W[:, 1].sum(-1)
        WB = W[:, 0] * valida
        d = _div(WB, WB.sum(-1, keepdims=True))
        pBv = 100 * (I[:, 0] * valida).sum(-1) / WB.sum(-1)
        pNrw = 100 * (d * _div(I[:, 1], W[:, 1])).sum(-1)
        out += [pB, pN, pN - pB, pNrw - pBv]
    return np.column_stack(out)


# ===================================================================================================== #
# execução por janela
# ===================================================================================================== #
def ep_de_cov(cov: np.ndarray) -> np.ndarray:
    return np.sqrt(np.clip(np.diag(cov), 0, None))


def ef72_janela(jan: str, mot: Motor) -> tuple[pd.DataFrame, dict]:
    nomes = nomes_ef72()
    W = mot.T[0::3].reshape(len(GRUPOS), N_FAIXAS, N_NIV)
    # L5: célula de rival sem peso com brancos presentes → contrafactual indefinido
    buracos = {GRUPOS[g]: [(FAIXAS[a], l + 1) for a in range(N_FAIXAS) for l in range(N_NIV)
                           if W[g, a, l] == 0 and W[0, a, l] > 0] for g in range(1, 4)}
    if buracos["Negra"]:
        raise SystemExit(f"L5: células negras vazias com brancos presentes em {jan}: {buracos['Negra']} — desvio")
    ponto = f_ef72(mot.T[None])[0]
    G = mot.gradiente(f_ef72, len(nomes))
    cov = mot.covariancia(G)
    ep_lin = ep_de_cov(cov)
    reps = f_ef72(mot.rao_wu())
    validas = np.all(np.isfinite(reps), axis=0)
    rep_ok = np.isfinite(reps)
    ep_rw = np.sqrt(np.nanmean((reps - ponto) ** 2, axis=0))
    tab = pd.DataFrame({"janela": jan, "estatistica": nomes, "estimativa": ponto, "ep_linearizado": ep_lin,
                        "ep_rao_wu": ep_rw, "replicas_validas": rep_ok.sum(0)})
    parts = tab["estatistica"].str.split("|", expand=True)
    tab["grupo"], tab["escala"], tab["tipo"], tab["elo"] = parts[0], parts[1], parts[2], parts[3]
    tab["ic_inferior"] = tab["estimativa"] - Z95 * tab["ep_rao_wu"]
    tab["ic_superior"] = tab["estimativa"] + Z95 * tab["ep_rao_wu"]
    ix = {n: i for i, n in enumerate(nomes)}
    # supressão das células (L6) e parcela do peso negro contrafactual (C4) nelas
    medias = f_celulas(mot.T[None])[0]
    Gc = mot.gradiente(f_celulas, mot.K)
    ep_c = ep_de_cov(mot.covariancia(Gc))
    cv = _div(ep_c, medias).reshape(len(GRUPOS), N_FAIXAS, N_NIV)
    nk = mot.n_kish.reshape(len(GRUPOS), N_FAIXAS, N_NIV)
    falha = (nk < SUPRESSAO_N) | (cv > SUPRESSAO_CV)
    pB = W[0] / W[0].sum(-1, keepdims=True)
    sup = {}
    for g in range(1, 4):
        pi = W[g].sum(-1) / W[g].sum()
        massa = float((pi[:, None] * pB * falha[g]).sum())
        sup[GRUPOS[g]] = {"celulas_que_falham": int(falha[g].sum()), "celulas_que_falham_brancas": int(falha[0].sum()),
                          "parcela_peso_C4_nelas": massa, "fragil": bool(massa > FRAGIL),
                          "celulas_vazias_com_brancos": buracos[GRUPOS[g]]}
    # decisões (L8)
    dec = {}
    for r in RIVAIS:
        dec[r] = {}
        for e in ESCALAS:
            i = ix[f"{r}|{e}|R"]
            R, ep = ponto[i], ep_rw[i]
            lo, hi = R - Z95 * ep, R + Z95 * ep
            classe = ("A maior parte acompanha a trilha" if R >= 0.5 and lo > 0.5 else
                      "A maior parte fica dentro do nível" if R <= 0.5 and hi < 0.5 else "comparáveis")
            shp = np.array([ponto[ix[f"{r}|{e}|shap|{k}"]] for k in ELOS])
            ordem = np.argsort(-shp)
            k1, k2 = ordem[0], ordem[1]
            dif = reps[:, ix[f"{r}|{e}|shap|{ELOS[k1]}"]] - reps[:, ix[f"{r}|{e}|shap|{ELOS[k2]}"]]
            d0 = shp[k1] - shp[k2]
            ep_d = float(np.sqrt(np.nanmean((dif - d0) ** 2)))
            c = np.zeros(len(nomes))
            c[ix[f"{r}|{e}|shap|{ELOS[k1]}"]], c[ix[f"{r}|{e}|shap|{ELOS[k2]}"]] = 1, -1
            ident = d0 - Z95 * ep_d > 0
            grp = reps[:, ix[f"{r}|{e}|shap|τ3"]] + reps[:, ix[f"{r}|{e}|shap|τ4"]] \
                - reps[:, ix[f"{r}|{e}|shap|τ1"]] - reps[:, ix[f"{r}|{e}|shap|τ2"]]
            g0 = shp[2] + shp[3] - shp[0] - shp[1]
            ep_g = float(np.sqrt(np.nanmean((grp - g0) ** 2)))
            if ident:
                h3 = "não refutada" if k1 in (2, 3) else "refutada"
            elif g0 - Z95 * ep_g > 0:
                h3 = "não refutada (pelo grupo)"
            elif g0 + Z95 * ep_g < 0:
                h3 = "refutada (pelo grupo)"
            else:
                h3 = "indeterminada"
            dec[r][e] = {"h0": ponto[ix[f"{r}|{e}|h|0"]], "h4": ponto[ix[f"{r}|{e}|h|15"]], "R": R, "ep_R": ep,
                         "ep_R_linearizado": ep_lin[i], "ic_R": [lo, hi], "classe": classe,
                         "p_R_contra_0_5": float(2 * stats.norm.sf(abs(R - 0.5) / ep)),
                         "shapley": dict(zip(ELOS, shp.tolist())), "maior": ELOS[k1], "segundo": ELOS[k2],
                         "dif_maior_segundo": d0, "ep_dif": ep_d, "ep_dif_linearizado": float(np.sqrt(c @ cov @ c)),
                         "elo_identificado": ELOS[k1] if ident else None,
                         "superior_menos_basica": g0, "ep_superior_menos_basica": ep_g, "H3": h3,
                         "R_C4_linha": ponto[ix[f"{r}|{e}|R'"]]}
    info = {"supressao": sup, "replicas_com_nan": int((~validas).sum()), "n_upa": mot.n_upa,
            "decisao": dec}
    return tab, info


def ef71_janela(jan: str, mot: Motor) -> pd.DataFrame:
    nomes = nomes_ef71()
    ponto = f_ef71(mot.T[None])[0]
    ep = ep_de_cov(mot.covariancia(mot.gradiente(f_ef71, len(nomes))))
    return pd.DataFrame({"janela": jan, "estatistica": nomes, "estimativa": ponto, "ep_linearizado": ep})


def n_kish_nivel(e: pd.DataFrame) -> pd.DataFrame:
    g = e.assign(w2=e["peso"] ** 2).groupby(["g", "instr"]).agg(W=("peso", "sum"), w2=("w2", "sum"), n=("peso", "size"))
    g["n_kish"] = g["W"] ** 2 / g["w2"]
    return g.reset_index()


def ef71_rw(jan: str, e: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(i) reponderado por nível e (iii) sobrequalificação — linearização com o suporte fixado no ponto."""
    bn = e[e["g"].isin([0, 1])].reset_index(drop=True)
    cel = (bn["g"] * N_NIV + (bn["instr"] - 1)) * N_CEL_RW + celula_rw(bn)
    y = bn["renda"].to_numpy(float)
    mot = Motor(bn["upa"].to_numpy(), bn["estrato"].to_numpy(), cel.to_numpy(), 2 * N_NIV * N_CEL_RW,
                bn["peso"].to_numpy(float), [y, np.log(y)])
    W = mot.T[0::3].reshape(2, N_NIV, N_CEL_RW)
    valida = W[1] > 0
    f = lambda T: f_rw_nivel(T, valida)
    ponto = f(mot.T[None])[0]
    ep = ep_de_cov(mot.covariancia(mot.gradiente(f, 2 * N_NIV)))
    fora = 1 - (W[0] * valida).sum(-1) / W[0].sum(-1)
    rw = pd.DataFrame([{"janela": jan, "nivel": NIVEIS[l + 1], "codigo": l + 1, "escala": esc,
                        "estimativa": ponto[2 * l + j], "ep_linearizado": ep[2 * l + j],
                        "pct_peso_branco_fora_do_suporte": 100 * fora[l]}
                       for l in range(N_NIV) for j, esc in enumerate(ESCALAS)])
    # (iii) sobrequalificação, superior completo
    d = bn[bn["instr"] == 7].reset_index(drop=True)
    vals = [d["ocup"].isin(v).to_numpy(float) for v in SOBREQUAL.values()]
    mot2 = Motor(d["upa"].to_numpy(), d["estrato"].to_numpy(), (d["g"] * N_CEL_RW + celula_rw(d)).to_numpy(),
                 2 * N_CEL_RW, d["peso"].to_numpy(float), vals)
    W2 = mot2.T[0::4].reshape(2, N_CEL_RW)
    val2 = W2[1] > 0
    f2 = lambda T: f_sobreq(T, val2)
    p2 = f2(mot2.T[None])[0]
    e2 = ep_de_cov(mot2.covariancia(mot2.gradiente(f2, 12)))
    medidas = ["% Branca", "% Negra", "Negra − Branca bruta (p.p.)", "Negra − Branca reponderada (p.p.)"]
    nk = {g: float(d.loc[d["g"] == g, "peso"].sum() ** 2 / (d.loc[d["g"] == g, "peso"] ** 2).sum()) for g in (0, 1)}
    sob = pd.DataFrame([{"janela": jan, "definicao": nome, "medida": med, "estimativa": p2[4 * j + i],
                         "ep_linearizado": e2[4 * j + i], "n_kish_branca": nk[0], "n_kish_negra": nk[1],
                         "pct_peso_branco_fora_do_suporte": 100 * (1 - (W2[0] * val2).sum() / W2[0].sum())}
                        for j, nome in enumerate(SOBREQUAL) for i, med in enumerate(medidas)])
    return rw, sob


def quantis(jan: str, m: pd.DataFrame) -> pd.DataFrame:
    """(ii) P10/P50/P90 da renda no superior completo e no médio completo (só 5), Branca × Negra (L10)."""
    qs = [0.10, 0.50, 0.90]
    out = []
    for cod in (7, 5):
        sel = (m["instr"] == cod).to_numpy() & m["cor"].isin(["1", "2", "4"]).to_numpy()
        mm = m[sel].reset_index(drop=True)
        y, w = mm["renda"].to_numpy(float), mm["peso"].to_numpy(float)
        cod_u, mult = multiplicadores_rao_wu(mm["upa"].to_numpy(), mm["estrato"].to_numpy(), B_RAO_WU, seed=SEMENTE)
        neg = mm["cor"].isin(["2", "4"]).to_numpy()
        est, rep, nk = {}, {}, {}
        for g, s in (("Branca", ~neg), ("Negra", neg)):
            ix = np.flatnonzero(s)
            o = ix[np.argsort(y[ix], kind="stable")]
            est[g] = _quantis(y[o], w[o], qs)
            rep[g] = _quantis(y[o], w[o][:, None] * mult[cod_u[o]], qs)
            nk[g] = float(w[ix].sum() ** 2 / (w[ix] ** 2).sum())
        for i, q in enumerate(qs):
            lnd = np.log(rep["Branca"][i]) - np.log(rep["Negra"][i])
            l0 = float(np.log(est["Branca"][i] / est["Negra"][i]))
            out.append({"janela": jan, "nivel": NIVEIS[cod], "quantil": f"P{int(round(q * 100))}",
                        "Q_branca": float(est["Branca"][i]), "Q_negra": float(est["Negra"][i]),
                        "razao_pct": 100 * (math.exp(l0) - 1), "ln_dif": l0, "ep_ln_rao_wu": float(lnd.std(ddof=1)),
                        "ic_ln_inf": float(np.percentile(lnd, 2.5)), "ic_ln_sup": float(np.percentile(lnd, 97.5)),
                        "ic_pct_inf": 100 * (math.exp(np.percentile(lnd, 2.5)) - 1),
                        "ic_pct_sup": 100 * (math.exp(np.percentile(lnd, 97.5)) - 1),
                        "n_kish_branca": nk["Branca"], "n_kish_negra": nk["Negra"]})
    return pd.DataFrame(out)


def tabela_niveis(jan: str, t71: pd.DataFrame, nkn: pd.DataFrame) -> pd.DataFrame:
    v = dict(zip(t71["estatistica"], zip(t71["estimativa"], t71["ep_linearizado"])))
    linhas = []
    for r in RIVAIS:
        gi = GRUPOS.index(r)
        for l, rot in NIVEIS.items():
            nkB = nkn[(nkn["g"] == 0) & (nkn["instr"] == l)]["n_kish"]
            nkR = nkn[(nkn["g"] == gi) & (nkn["instr"] == l)]["n_kish"]
            nkB = float(nkB.iloc[0]) if len(nkB) else 0.0
            nkR = float(nkR.iloc[0]) if len(nkR) else 0.0
            cvs = [v[f"{g}|{l}|M"][1] / v[f"{g}|{l}|M"][0] for g in ("Branca", r)]
            pub = nkB >= SUPRESSAO_N and nkR >= SUPRESSAO_N and max(cvs) <= SUPRESSAO_CV
            pp, lr, lg = v[f"{r}|{l}|PPML"], v[f"{r}|{l}|lnrazao"], v[f"{r}|{l}|log"]
            for esc, (est, ep), teste in (("PPML", pp, lr), ("log", lg, lg)):
                linhas.append({"janela": jan, "grupo": r, "nivel": rot, "codigo": l, "escala": esc,
                               "estimativa": est, "ep_linearizado": ep,
                               "ic_inferior": est - Z95 * ep, "ic_superior": est + Z95 * ep,
                               "z_teste": teste[0] / teste[1], "p_valor": float(2 * stats.norm.sf(abs(teste[0] / teste[1]))),
                               "emd": FATOR_EMD * ep, "n_kish_branca": nkB, "n_kish_rival": nkR, "cv_max": max(cvs),
                               "publicavel": pub})
        for esc in ESCALAS:
            est, ep = v[f"{r}|todos|{esc}"]
            linhas.append({"janela": jan, "grupo": r, "nivel": "Todos (C0)", "codigo": 0, "escala": esc,
                           "estimativa": est, "ep_linearizado": ep, "ic_inferior": est - Z95 * ep,
                           "ic_superior": est + Z95 * ep, "publicavel": True})
    return pd.DataFrame(linhas)


def main() -> None:
    tab72, tab71, rws, sobs, qts, info = [], [], [], [], [], {}
    for jan, tris in JANELAS.items():
        print(f"[EF7] {jan}: lendo", flush=True)
        m = micro(tris)
        n_sem = int(m["instr"].isna().sum())
        m = m[m["instr"].notna()].reset_index(drop=True)
        m["instr"] = m["instr"].astype(int)
        mot, e = celulas_ef72(m)
        print(f"[EF7] {jan}: n = {len(m)}, UPAs = {mot.n_upa}, sem VD3004 = {n_sem}", flush=True)
        t72, inf = ef72_janela(jan, mot)
        inf["n_linhas"], inf["sem_vd3004"] = len(m), n_sem
        info[jan] = inf
        tab72.append(t72)
        t71 = ef71_janela(jan, mot)
        tab71.append(tabela_niveis(jan, t71, n_kish_nivel(e)))
        rw, sob = ef71_rw(jan, e)
        rws.append(rw)
        sobs.append(sob)
        qts.append(quantis(jan, m))
    t72, t71 = pd.concat(tab72), pd.concat(tab71)
    # FDR (L9): 4 razões + 14 hiatos por nível (Negra, janela principal)
    fam = []
    for jan in JANELAS:
        for e in ESCALAS:
            d = info[jan]["decisao"]["Negra"][e]
            fam.append({"teste": f"razão da trilha · {e} · {jan}", "p": d["p_R_contra_0_5"]})
    niv = t71[(t71["janela"] == PRINCIPAL) & (t71["grupo"] == "Negra") & (t71["codigo"] > 0)]
    for _, r in niv.iterrows():
        fam.append({"teste": f"hiato por nível · {r['nivel']} · {r['escala']} · {PRINCIPAL}", "p": r["p_valor"]})
    fdr = pd.DataFrame(fam)
    rej, q, _, _ = multipletests(fdr["p"], alpha=0.05, method="fdr_bh")
    fdr["q_bh"], fdr["rejeita"] = q, rej
    t72.to_csv(SAIDA / "r8_f5_ef7_caminhos.csv", index=False)
    t71.to_csv(SAIDA / "r8_f5_ef7_niveis.csv", index=False)
    pd.concat(rws).to_csv(SAIDA / "r8_f5_ef7_niveis_reponderado.csv", index=False)
    pd.concat(sobs).to_csv(SAIDA / "r8_f5_ef7_sobrequalificacao.csv", index=False)
    pd.concat(qts).to_csv(SAIDA / "r8_f5_ef7_quantis.csv", index=False)
    fdr.to_csv(SAIDA / "r8_f5_ef7_fdr.csv", index=False)
    # H4 e marcação de classe que depende de teste não rejeitado
    dp = info[PRINCIPAL]["decisao"]["Negra"]
    for jan in JANELAS:
        for e in ESCALAS:
            d = info[jan]["decisao"]["Negra"][e]
            linha = fdr[fdr["teste"] == f"razão da trilha · {e} · {jan}"].iloc[0]
            d["q_bh"] = float(linha["q_bh"])
            d["classe_depende_de_teste_nao_rejeitado"] = d["classe"] != "comparáveis" and not bool(linha["rejeita"])
    info["H4"] = {"classe_PPML": dp["PPML"]["classe"], "classe_log": dp["log"]["classe"],
                  "H4": "não refutada" if dp["PPML"]["classe"] != dp["log"]["classe"] else "refutada"}
    with open(SAIDA / "r8_f5_ef7_decisao.json", "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=1, default=float)
    print(json.dumps({j: {r: {e: {k: info[j]["decisao"][r][e][k] for k in ("R", "ic_R", "classe", "maior", "H3")}
                              for e in ESCALAS} for r in ("Negra",)} for j in JANELAS}, ensure_ascii=False,
                     default=float, indent=1))


if __name__ == "__main__":
    main()
