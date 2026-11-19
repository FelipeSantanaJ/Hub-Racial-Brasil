"""Rumo ao 8, Fase 5, EF1: em que elo a diferença de escolaridade Branca × Negra se forma (docs/studies/EF1/ficha.md).

Cadeia aninhada por pessoa (VD3004; NaN conta como "não completou", como no E1):
    c0 = todos · c1 = EF completo (≥ 3) · c2 = EM completo (≥ 5)
    c3 = ingressou no superior = c2 e (VD3004 ≥ 6 ou frequenta graduação/pós)   [sens.: só graduação]
    c4 = superior completo (= 7)
Como c4 ⊆ c3 ⊆ c2 ⊆ c1 ⊆ c0, N4 = τ1·τ2·τ3·τ4 e ln(N4_B/N4_N) = Σ ln(τk_B/τk_N) exatamente (identidade).

Toda estatística é função de totais ponderados T_key = Σ w·1{key}. A variável linearizada de ln T é w·1{key}/T; as
log-razões, parcelas e contrastes são combinações dessas variáveis, então uma única matriz de covariância (Estrato/UPA,
`variancia.variancia_linearizada` sobre os totais por UPA) dá todos os EPs pelo método delta, com as covariâncias.

Saídas em docs/auditoria/r8_f5_ef1_*.csv e r8_f5_ef1_decisao.json.

Uso:
    python -m src.auditoria.r8_f5_ef1
"""
from __future__ import annotations

import itertools
import json
import math

import duckdb
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from src.auditoria.r8_f3_ppml import SAIDA
from src.inference import precisao, variancia
from src.processing.agregacoes_pnadc import OUTPUT_DIR, PARQUET_GLOB

Z95 = 1.959963984540054
MARGEM = 0.05  # regra §5: "igual" se o IC inteiro estiver em [−0,05; 0,05]; "difere" exige |ponto| ≥ 0,05
FATOR_EMD = 2.80
B_RAO_WU = 200
SEMENTE = 20261119
RACAS = ["Branca", "Negra", "Preta", "Parda", "Indígena"]
SECUNDARIAS = ["Preta", "Parda", "Indígena"]
JANELAS = {"2012": [(2012, t) for t in (1, 2, 3, 4)],
           "2016": [(2016, t) for t in (1, 2, 3, 4)],
           "2025T3-2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]}
CONFIRMATORIAS = ("2016", "2025T3-2026T2")  # família FDR (§5); 2012 só níveis/descritivo
# 2020T2–2021T4 fora da principal por coorte (§9; Desvio 23)
REGIME_2020_21 = {(2020, 2), (2020, 3), (2020, 4), (2021, 1), (2021, 2), (2021, 3), (2021, 4)}
COORTES = [(a, a + 4) for a in range(1960, 2000, 5)]
FAIXAS_COORTE = {"25–29": (25, 29), "30–34": (30, 34), "35–39": (35, 39)}

# idades de cada bloco de totais (janelas)
FAIXAS = {"6–14": (6, 14), "15–17": (15, 17), "16": (16, 16), "19": (19, 19), "18–24": (18, 24),
          "25–29": (25, 29), "30–34": (30, 34)}
INDS_FAIXA = {"6–14": ["c0", "freq"], "15–17": ["p_den", "p_num"], "16": ["c0", "c1"], "19": ["c0", "c1", "c2"],
              "18–24": ["c0", "c2", "c3", "c3s"], "25–29": ["c0", "c1", "c2", "c3", "c3s", "c4"],
              "30–34": ["c0", "c1", "c2", "c3", "c4"]}
# elos "no tempo" (§3, tabela): (rótulo, faixa, numerador, denominador)
ELOS_TEMPO = [("T0 frequenta (6–14)", "6–14", "freq", "c0"), ("τ1 EF completo aos 16", "16", "c1", "c0"),
              ("τ2 EM | EF, aos 19", "19", "c2", "c1"), ("τ3 ingresso | EM, 18–24", "18–24", "c3", "c2"),
              ("τ4 superior | ingresso, 25–29", "25–29", "c4", "c3"),
              ("P frequenta | EF e EM incompleto, 15–17", "15–17", "p_num", "p_den")]
FAMILIA_ELOS = ["τ1", "τ2", "τ3", "τ4", "P"]  # 5 elos × 2 janelas = 10 testes BH (§5)
CADEIA = [("τ1", "c1", "c0"), ("τ2", "c2", "c1"), ("τ3", "c3", "c2"), ("τ4", "c4", "c3")]
NIVEIS = [("N1 EF completo aos 16", "16", "c1"), ("N2 EM completo aos 19", "19", "c2"),
          ("N3 ingressou no superior, 18–24", "18–24", "c3"), ("N4 superior completo aos 25–29", "25–29", "c4"),
          ("N4 superior completo aos 30–34", "30–34", "c4")]

SQL_MICRO = """
    SELECT m.ano, m.trimestre, m.V2009 AS idade, m.V2010 AS cor, TRY_CAST(m.VD3004 AS DOUBLE) AS instr,
           m.V3002 AS v3002, m.V3003A AS v3003a, m.V3003 AS v3003, m.V1028 AS w, m.UPA AS upa, m.Estrato AS estrato
    FROM read_parquet('{glob}', hive_partitioning = 1) m
    WHERE ({filtro}) AND m.V2009 BETWEEN {imin} AND {imax} AND m.V2010 IN ('1','2','4','5') AND m.V2007 IN ('1','2')
"""


# ===================================================================================================== #
# dados e indicadores
# ===================================================================================================== #
def micro(tris: list[tuple[int, int]], imin: int, imax: int) -> pd.DataFrame:
    filtro = " OR ".join(f"(m.ano = {a} AND m.trimestre = {t})" for a, t in tris)
    return duckdb.sql(SQL_MICRO.format(glob=PARQUET_GLOB, filtro=filtro, imin=imin, imax=imax)).df()


def indicadores(m: pd.DataFrame) -> dict[str, np.ndarray]:
    instr = m["instr"].to_numpy(float)
    a, b = m["v3003a"].astype(object).to_numpy(), m["v3003"].astype(object).to_numpy()
    tem_a = pd.notna(a)
    freq = (m["v3002"].astype(object).to_numpy() == "1")
    grad = freq & np.where(tem_a, a == "08", b == "07")
    pos = freq & np.where(tem_a, np.isin(a, ["09", "10", "11"]), np.isin(b, ["08", "09"]))
    c1, c2 = instr >= 3, instr >= 5
    return {"c0": np.ones(len(m), bool), "c1": c1, "c2": c2,
            "c3": c2 & ((instr >= 6) | grad | pos), "c3s": c2 & ((instr >= 6) | grad), "c4": instr == 7,
            "freq": freq, "p_den": np.isin(instr, [3, 4]), "p_num": np.isin(instr, [3, 4]) & freq}


def racas(cor: np.ndarray) -> dict[str, np.ndarray]:
    return {"Branca": cor == "1", "Negra": np.isin(cor, ["2", "4"]), "Preta": cor == "2", "Parda": cor == "4",
            "Indígena": cor == "5"}


# ===================================================================================================== #
# totais por UPA → covariância de ln T
# ===================================================================================================== #
class Totais:
    """Totais por UPA (S, J × K), totais globais T, n_kish por chave e a covariância de ln T (K × K)."""

    def __init__(self, chaves: list[tuple], S: np.ndarray, sw2: np.ndarray, n: np.ndarray,
                 upa_ids: np.ndarray, est_ids: np.ndarray):
        self.chaves, self.idx = chaves, {k: i for i, k in enumerate(chaves)}
        self.S, self.upa, self.est = S, upa_ids, est_ids
        self.T = S.sum(axis=0)
        with np.errstate(divide="ignore", invalid="ignore"):
            self.nk = np.where(sw2 > 0, self.T ** 2 / sw2, 0.0)
            z = np.where(self.T > 0, S / self.T, 0.0)
        self.n = n
        self.V, _ = variancia.variancia_linearizada(z, upa_ids, est_ids)

    def lnT(self, k) -> float:
        return float(np.log(self.T[self.idx[k]])) if self.T[self.idx[k]] > 0 else np.nan

    def vetor(self, pesos: dict) -> np.ndarray:
        c = np.zeros(len(self.chaves))
        for k, v in pesos.items():
            c[self.idx[k]] += v
        return c

    def comb(self, pesos: dict) -> tuple[float, float]:
        """Ponto e EP de Σ a_k ln T_k."""
        c = self.vetor(pesos)
        val = float(sum(v * self.lnT(k) for k, v in pesos.items()))
        return val, float(np.sqrt(max(c @ self.V @ c, 0.0)))


def somas_upa(m: pd.DataFrame, itens, chaves: list[tuple]) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """Σ w por (estrato, UPA) para cada chave; `itens` gera (chave, máscara) sob demanda (não guarda as máscaras)."""
    w = m["w"].to_numpy(float)
    upa_cod, uniq = pd.factorize(pd.MultiIndex.from_arrays([m["estrato"].astype(str), m["upa"].astype(str)]),
                                 sort=True)
    J = len(uniq)
    pos = {k: j for j, k in enumerate(chaves)}
    S = np.zeros((J, len(chaves)))
    sw2 = np.zeros(len(chaves))
    n = np.zeros(len(chaves))
    for k, mk in itens:
        j = pos[k]
        S[:, j] = np.bincount(upa_cod[mk], weights=w[mk], minlength=J)
        sw2[j] = float(np.sum(w[mk] ** 2))
        n[j] = int(mk.sum())
    return pd.DataFrame(S, index=uniq), sw2, n


def totais_de(partes: list[tuple[pd.DataFrame, np.ndarray, np.ndarray]], chaves: list[tuple]) -> Totais:
    S = pd.concat([p[0] for p in partes]).groupby(level=[0, 1]).sum()
    est_cod, _ = pd.factorize(S.index.get_level_values(0), sort=True)
    return Totais(chaves, S.to_numpy(), sum(p[1] for p in partes), sum(p[2] for p in partes),
                  np.arange(len(S)), est_cod)


def totais_janela(m: pd.DataFrame) -> Totais:
    ind, rc = indicadores(m), racas(m["cor"].astype(object).to_numpy())
    idade = m["idade"].to_numpy()
    chaves = [(r, f, i) for r in rc for f in FAIXAS for i in INDS_FAIXA[f]]

    def itens():
        for r, f, i in chaves:
            lo, hi = FAIXAS[f]
            yield (r, f, i), rc[r] & (idade >= lo) & (idade <= hi) & ind[i]
    return totais_de([somas_upa(m, itens(), chaves)], chaves)


# ===================================================================================================== #
# estatísticas
# ===================================================================================================== #
def classifica(ponto: float, lo: float, hi: float) -> str:
    if (lo > 0 or hi < 0) and abs(ponto) >= MARGEM:
        return "difere"
    if lo >= -MARGEM and hi <= MARGEM:
        return "igual"
    return "indeterminado"


def cv_ok(t: Totais, r: str, f: str, num: str, den: str) -> tuple[float, float]:
    """n_kish do denominador e CV de τ = EP(ln τ) (proporção) para a regra R8.3.8."""
    _, ep = t.comb({(r, f, num): 1, (r, f, den): -1})
    return float(t.nk[t.idx[(r, f, den)]]), ep


def tabela_niveis_elos(t: Totais, janela: str) -> list[dict]:
    linhas = []
    itens = [("nível", nome, f, num, "c0") for nome, f, num in NIVEIS] + \
            [("elo no tempo", nome, f, num, den) for nome, f, num, den in ELOS_TEMPO] + \
            [("elo 25–29 (partição)", f"{k} (25–29)", "25–29", num, den) for k, num, den in CADEIA] + \
            [("sensibilidade", "τ3 ingresso | EM, 18–24 (só graduação)", "18–24", "c3s", "c2"),
             ("sensibilidade", "τ4 superior | ingresso (só graduação), 25–29", "25–29", "c4", "c3s"),
             ("sensibilidade", "τ3 ingresso | EM, 30–34", "30–34", "c3", "c2"),
             ("sensibilidade", "τ4 superior | ingresso, 30–34", "30–34", "c4", "c3")]
    for tipo, nome, f, num, den in itens:
        base = {}
        for r in RACAS:
            if (r, f, num) not in t.idx:
                continue
            lv, ep = t.comb({(r, f, num): 1, (r, f, den): -1})
            nk, cv = cv_ok(t, r, f, num, den)
            base[r] = lv
            linhas.append({"janela": janela, "tipo": tipo, "medida": nome, "comparacao": r, "estimativa": 100 * np.exp(lv),
                           "ep": 100 * np.exp(lv) * ep, "escala": "%", "n": int(t.n[t.idx[(r, f, den)]]),
                           "n_kish": nk, "cv": cv})
        for r in ["Negra"] + SECUNDARIAS:
            if r not in base:
                continue
            pesos = {("Branca", f, num): 1, ("Branca", f, den): -1, (r, f, num): -1, (r, f, den): 1}
            lr, ep = t.comb(pesos)
            pb, pr = 100 * np.exp(base["Branca"]), 100 * np.exp(base[r])
            # EP da diferença em p.p. por delta: d(e^a − e^b) = e^a da − e^b db
            ca = t.vetor({("Branca", f, num): pb, ("Branca", f, den): -pb})
            cb = t.vetor({(r, f, num): pr, (r, f, den): -pr})
            ep_pp = float(np.sqrt(max((ca - cb) @ t.V @ (ca - cb), 0.0)))
            nk = min(t.nk[t.idx[("Branca", f, den)]], t.nk[t.idx[(r, f, den)]])
            lo, hi = lr - Z95 * ep, lr + Z95 * ep
            linhas.append({"janela": janela, "tipo": tipo, "medida": nome, "comparacao": f"Branca / {r}",
                           "estimativa": lr, "ep": ep, "escala": "ln-razão", "ic_inferior": lo, "ic_superior": hi,
                           "razao": float(np.exp(lr)), "emd": FATOR_EMD * ep, "n_kish": nk, "cv": ep,
                           "dif_pp": pb - pr, "ep_dif_pp": ep_pp, "classe": classifica(lr, lo, hi),
                           "p_valor": float(2 * stats.norm.sf(abs(lr / ep))) if ep > 0 else np.nan})
    return linhas


def particao(t: Totais, janela: str, rival: str = "Negra", faixa: str = "25–29", c3: str = "c3") -> tuple[list, dict]:
    """ln(N4_B/N4_r) = Σ_k L_k; parcelas p_k = L_k/L com EP delta; Shapley aditivo em p.p."""
    cad = [(k, (c3 if num == "c3" else num), (c3 if den == "c3" else den)) for k, num, den in CADEIA]
    Lk, vk = {}, {}
    for k, num, den in cad:
        p = {("Branca", faixa, num): 1, ("Branca", faixa, den): -1, (rival, faixa, num): -1, (rival, faixa, den): 1}
        Lk[k], vk[k] = t.comb(p)[0], t.vetor(p)
    L = sum(Lk.values())
    vL = sum(vk.values())
    linhas = []
    cvec = {}
    for k in Lk:
        p = Lk[k] / L
        c = (vk[k] - p * vL) / L
        cvec[k] = c
        ep = float(np.sqrt(max(c @ t.V @ c, 0.0)))
        linhas.append({"janela": janela, "faixa": faixa, "def_ingresso": c3, "rival": rival, "elo": k,
                       "ln_razao": Lk[k], "ep_ln_razao": float(np.sqrt(vk[k] @ t.V @ vk[k])), "parcela": p,
                       "ep_parcela": ep, "ic_inferior": p - Z95 * ep, "ic_superior": p + Z95 * ep})
    epL = float(np.sqrt(vL @ t.V @ vL))
    ordem = sorted(Lk, key=lambda k: Lk[k] / L, reverse=True)
    d = cvec[ordem[0]] - cvec[ordem[1]]
    dif = Lk[ordem[0]] / L - Lk[ordem[1]] / L
    ep_dif = float(np.sqrt(max(d @ t.V @ d, 0.0)))
    dominante = ordem[0] if abs(dif) > Z95 * ep_dif else f"empate entre {ordem[0]} e {ordem[1]}"
    somas = {}
    for nome, ks in (("H2 τ1+τ2", ("τ1", "τ2")), ("H3 τ3+τ4", ("τ3", "τ4"))):
        s = sum(Lk[k] for k in ks) / L
        c = sum(cvec[k] for k in ks)
        ep = float(np.sqrt(max(c @ t.V @ c, 0.0)))
        somas[nome] = {"soma": s, "ep": ep, "ic_inferior": s - Z95 * ep, "ic_superior": s + Z95 * ep,
                       "decide": bool(s - Z95 * ep > 0.5)}
    if somas["H2 τ1+τ2"]["decide"]:
        dec = "H2 (elos da educação básica ≥ 50%)"
    elif somas["H3 τ3+τ4"]["decide"]:
        dec = "H3 (elos do superior ≥ 50%)"
    else:
        dec = "não decidido (nenhuma soma ≥ 50% com IC excluindo 50%)"
    # Shapley aditivo em p.p. sobre N4 = Π τ_k (24 ordens), EP por gradiente numérico
    tauB = {k: float(np.exp(t.comb({("Branca", faixa, num): 1, ("Branca", faixa, den): -1})[0])) for k, num, den in cad}
    tauR = {k: float(np.exp(t.comb({(rival, faixa, num): 1, (rival, faixa, den): -1})[0])) for k, num, den in cad}
    ks = list(tauB)

    def shap(tb: dict, tr: dict) -> dict:
        out = {k: 0.0 for k in ks}
        ordens = list(itertools.permutations(ks))
        for o in ordens:
            cur = dict(tr)
            for k in o:
                antes = math.prod(cur.values())
                cur[k] = tb[k]
                out[k] += (math.prod(cur.values()) - antes) / len(ordens)
        return {k: 100 * v for k, v in out.items()}

    sh = shap(tauB, tauR)
    # vetores de ln τ por raça e elo
    vb = {k: t.vetor({("Branca", faixa, num): 1, ("Branca", faixa, den): -1}) for k, num, den in cad}
    vr = {k: t.vetor({(rival, faixa, num): 1, (rival, faixa, den): -1}) for k, num, den in cad}
    h = 1e-6
    for li in linhas:
        k0 = li["elo"]
        g = np.zeros(len(t.chaves))
        for k in ks:
            for lado, tau, vv in (("B", tauB, vb), ("R", tauR, vr)):
                tp = dict(tau)
                tp[k] = tau[k] * np.exp(h)
                tm = dict(tau)
                tm[k] = tau[k] * np.exp(-h)
                a = (shap(tp, tauR) if lado == "B" else shap(tauB, tp))[k0]
                b = (shap(tm, tauR) if lado == "B" else shap(tauB, tm))[k0]
                g += (a - b) / (2 * h) * vv[k]
        li["shapley_pp"] = sh[k0]
        li["ep_shapley_pp"] = float(np.sqrt(max(g @ t.V @ g, 0.0)))
    resumo = {"janela": janela, "faixa": faixa, "def_ingresso": c3, "rival": rival, "L_total": L, "ep_L": epL,
              "N4_Branca_pct": 100 * math.prod(tauB.values()), "N4_rival_pct": 100 * math.prod(tauR.values()),
              "soma_parcelas": float(sum(Lk[k] / L for k in Lk)), "dominante": dominante,
              "dif_maior_segunda": dif, "ep_dif": ep_dif, "somas": somas, "decisao_H2_H3": dec,
              "soma_shapley_pp": float(sum(sh.values()))}
    return linhas, resumo


def rao_wu(t: Totais, janela: str, rival: str = "Negra", faixa: str = "25–29") -> dict[str, float]:
    """Bootstrap de Rao–Wu (n_h − 1 UPAs com reposição; estratos de UPA única num pseudoestrato) das parcelas."""
    rng = np.random.default_rng(SEMENTE)
    est = t.est.copy()
    nh = np.bincount(est)
    unica = nh[est] == 1
    est = np.where(unica, est.max() + 1, est)
    grupos = [np.flatnonzero(est == h) for h in np.unique(est)]
    cols = {k: [t.idx[("Branca", faixa, num)], t.idx[("Branca", faixa, den)], t.idx[(rival, faixa, num)],
                t.idx[(rival, faixa, den)]] for k, num, den in CADEIA}
    usadas = sorted({c for v in cols.values() for c in v})
    S = t.S[:, usadas]
    pos = {c: i for i, c in enumerate(usadas)}
    reps = []
    for _ in range(B_RAO_WU):
        mult = np.zeros(len(est))
        for g in grupos:
            n = len(g)
            if n < 2:
                mult[g] = 1.0
                continue
            cont = np.bincount(rng.integers(0, n, n - 1), minlength=n)
            mult[g] = cont * n / (n - 1)
        T = mult @ S
        L = {k: np.log(T[pos[a]]) - np.log(T[pos[b]]) - np.log(T[pos[c]]) + np.log(T[pos[d]])
             for k, (a, b, c, d) in cols.items()}
        tot = sum(L.values())
        reps.append({k: v / tot for k, v in L.items()})
    r = pd.DataFrame(reps)
    L0 = {k: t.comb({("Branca", faixa, num): 1, ("Branca", faixa, den): -1, (rival, faixa, num): -1,
                     (rival, faixa, den): 1})[0] for k, num, den in CADEIA}
    p0 = {k: v / sum(L0.values()) for k, v in L0.items()}
    return {k: float(np.sqrt(np.mean((r[k] - p0[k]) ** 2))) for k in r.columns}


# ===================================================================================================== #
# coortes (B4)
# ===================================================================================================== #
def totais_coorte(principal: bool) -> Totais:
    tris = [(a, q) for a in range(2012, 2027) for q in (1, 2, 3, 4) if (a, q) <= (2026, 2)]
    if principal:
        tris = [x for x in tris if x not in REGIME_2020_21]
    # combinações coorte × faixa com alguma observação em 2012–2026 (ano − idade)
    combos = [(f"{lc}–{hc}", f) for lc, hc in COORTES for f, (lo, hi) in FAIXAS_COORTE.items()
              if any(lc <= a - i <= hc for a, _ in tris for i in range(lo, hi + 1))]
    chaves = [(r, c, f, i) for c, f in combos for r in RACAS for i in ("c0", "c1", "c2", "c3", "c4")]
    partes, anos_obs = [], {}
    for a in range(2012, 2027):
        ts = [x for x in tris if x[0] == a]
        if not ts:
            continue
        m = micro(ts, 25, 39)
        ind, rc = indicadores(m), racas(m["cor"].astype(object).to_numpy())
        idade = m["idade"].to_numpy()
        nasc = m["ano"].to_numpy() - idade
        cf = {}
        for c, f in combos:
            lc, hc = int(c[:4]), int(c[-4:])
            lo, hi = FAIXAS_COORTE[f]
            cf[(c, f)] = (nasc >= lc) & (nasc <= hc) & (idade >= lo) & (idade <= hi)
            if cf[(c, f)].any():
                anos_obs.setdefault((c, f), set()).add(a)

        def itens():
            for r, c, f, i in chaves:
                yield (r, c, f, i), cf[(c, f)] & rc[r] & ind[i]
        partes.append(somas_upa(m, itens(), chaves))
        del m
    t = totais_de(partes, chaves)
    t.anos_obs = {k: sorted(v) for k, v in anos_obs.items()}
    return t


def tabela_coortes(t: Totais, rotulo: str) -> list[dict]:
    linhas = []
    for (r, c, f, i) in t.chaves:
        if i != "c0" or r != "Branca":
            continue
        for k, num, den in CADEIA + [("N4", "c4", "c0")]:
            for rv in ["Negra"] + SECUNDARIAS:
                p = {("Branca", c, f, num): 1, ("Branca", c, f, den): -1, (rv, c, f, num): -1, (rv, c, f, den): 1}
                if any(t.T[t.idx[x]] <= 0 for x in p):
                    continue
                lr, ep = t.comb(p)
                tb = float(np.exp(t.comb({("Branca", c, f, num): 1, ("Branca", c, f, den): -1})[0]))
                tr = float(np.exp(t.comb({(rv, c, f, num): 1, (rv, c, f, den): -1})[0]))
                nk = min(t.nk[t.idx[("Branca", c, f, den)]], t.nk[t.idx[(rv, c, f, den)]])
                linhas.append({"amostra": rotulo, "coorte": c, "faixa": f, "elo": k, "comparacao": f"Branca / {rv}",
                               "tau_Branca_pct": 100 * tb, "tau_rival_pct": 100 * tr, "ln_razao": lr, "ep": ep,
                               "n_kish": nk, "publicavel": bool(precisao.publicavel(nk, ep)),
                               "anos_observados": ",".join(map(str, t.anos_obs.get((c, f), [])))})
    return linhas


def inclinacoes(t: Totais, rotulo: str, faixa: str = "25–29") -> list[dict]:
    """Contraste OLS (não ponderado) de ln(τ_B/τ_N) no ponto médio da coorte; por 5 anos de nascimento."""
    coortes = [f"{a}–{b}" for a, b in COORTES if ("Branca", f"{a}–{b}", faixa, "c0") in t.idx]
    x = np.array([int(c[:4]) + 2 for c in coortes], float) / 5.0
    a = (x - x.mean()) / np.sum((x - x.mean()) ** 2)
    linhas = []
    for k, num, den in CADEIA + [("N4", "c4", "c0")]:
        pesos, val = {}, 0.0
        for c, aj in zip(coortes, a):
            p = {("Branca", c, faixa, num): aj, ("Branca", c, faixa, den): -aj, ("Negra", c, faixa, num): -aj,
                 ("Negra", c, faixa, den): aj}
            for kk, vv in p.items():
                pesos[kk] = pesos.get(kk, 0.0) + vv
        val, ep = t.comb(pesos)
        lo, hi = val - Z95 * ep, val + Z95 * ep
        linhas.append({"amostra": rotulo, "faixa": faixa, "elo": k, "coortes": ", ".join(coortes),
                       "inclinacao_por_5anos": val, "ep": ep, "ic_inferior": lo, "ic_superior": hi,
                       "converge": bool(hi < 0), "diverge": bool(lo > 0)})
    return linhas


def decisao_h4(incl: list[dict]) -> str:
    d = {li["elo"]: li for li in incl}
    basica = all(d[k]["converge"] for k in ("τ1", "τ2"))
    sup_nao = all(not d[k]["converge"] for k in ("τ3", "τ4"))
    if basica and sup_nao:
        return "H4 não refutada (τ1 e τ2 convergem; τ3 e τ4 não)"
    motivos = []
    if not basica:
        motivos.append("τ1 e/ou τ2 não convergem (IC da inclinação inclui 0 ou é positivo)")
    if not sup_nao:
        motivos.append("τ3 e/ou τ4 também convergem")
    return "H4 refutada: " + "; ".join(motivos)


# ===================================================================================================== #
def reproducao_e1(tabs: pd.DataFrame) -> list[dict]:
    e1 = pd.read_parquet(OUTPUT_DIR / "e1_escolarizacao_idade.parquet")
    e1 = e1[e1["periodo"] == "2025T3-2026T2"]
    out = []
    for ind, idade, medida in (("medio_completo", "19", "N2 EM completo aos 19"),
                               ("superior_completo", "25–29", "N4 superior completo aos 25–29")):
        for r in ("Branca", "Negra"):
            pub = float(e1[(e1["indicador"] == ind) & (e1["idade"] == idade) & (e1["raca"] == r)]["estimativa"].iloc[0])
            meu = float(tabs[(tabs["janela"] == "2025T3-2026T2") & (tabs["medida"] == medida) &
                             (tabs["comparacao"] == r)]["estimativa"].iloc[0])
            out.append({"medida": medida, "raca": r, "e1_publicado": pub, "ef1": meu, "dif_abs": abs(pub - meu),
                        "passa_1e-9": bool(abs(pub - meu) <= 1e-9)})
    return out


def main() -> None:
    tabs, parts, resumos, rw = [], [], [], []
    tot = {}
    for nome, tris in JANELAS.items():
        m = micro(tris, 6, 34)
        t = totais_janela(m)
        tot[nome] = t
        print(f"{nome}: {len(m):,} pessoas, {len(t.upa):,} UPAs".replace(",", "."), flush=True)
        del m
        tabs += tabela_niveis_elos(t, nome)
        for rival in ["Negra"] + SECUNDARIAS:
            for faixa, c3 in (("25–29", "c3"), ("25–29", "c3s"), ("30–34", "c3")):
                if faixa == "30–34" and c3 == "c3s":
                    continue
                li, res = particao(t, nome, rival, faixa, c3)
                parts += li
                resumos.append(res)
        ep_rw = rao_wu(t, nome)
        for li in parts:
            if li["janela"] == nome and li["rival"] == "Negra" and li["faixa"] == "25–29" and li["def_ingresso"] == "c3":
                li["ep_parcela_rao_wu"] = ep_rw[li["elo"]]
                li["razao_rw_delta"] = ep_rw[li["elo"]] / li["ep_parcela"]
    tab = pd.DataFrame(tabs)
    # publicável (R8.3.8): nível → n_kish ≥ 30 e CV ≤ 30%; razão → n_kish ≥ 30 nos dois e EP do log ≤ 0,30
    tab["publicavel"] = precisao.publicavel(tab["n_kish"], tab["cv"])
    # família confirmatória: 5 elos × 2 janelas, Branca / Negra, elos "no tempo"
    tab["elo_id"] = tab["medida"].str.split(" ").str[0]
    conf = (tab["tipo"] == "elo no tempo") & tab["janela"].isin(CONFIRMATORIAS) & \
           (tab["comparacao"] == "Branca / Negra") & tab["elo_id"].isin(FAMILIA_ELOS)
    tab["familia"] = np.where(conf, "EF1 confirmatória (10)", "")
    sec = (tab["escala"] == "ln-razão") & tab["comparacao"].isin([f"Branca / {r}" for r in SECUNDARIAS]) & \
          (tab["tipo"] == "elo no tempo") & tab["janela"].isin(CONFIRMATORIAS) & tab["elo_id"].isin(FAMILIA_ELOS)
    tab.loc[sec, "familia"] = "EF1 secundária: " + tab.loc[sec, "comparacao"]
    tab["p_valor_bh"] = np.nan
    for fam, g in tab[tab["familia"] != ""].groupby("familia"):
        tab.loc[g.index, "p_valor_bh"] = multipletests(g["p_valor"].to_numpy(), method="fdr_bh")[1]
    assert conf.sum() == 10, conf.sum()
    tab.to_csv(SAIDA / "r8_f5_ef1_niveis_elos.csv", index=False)
    part = pd.DataFrame(parts)
    part.to_csv(SAIDA / "r8_f5_ef1_particao.csv", index=False)

    coorte = []
    incl = []
    for principal, rot in ((True, "principal (sem 2020T2–2021T4)"), (False, "sensibilidade (com 2020–21)")):
        tc = totais_coorte(principal)
        coorte += tabela_coortes(tc, rot)
        incl += inclinacoes(tc, rot)
        print(f"coortes {rot}: {len(tc.upa):,} UPAs".replace(",", "."), flush=True)
    pd.DataFrame(coorte).to_csv(SAIDA / "r8_f5_ef1_coortes.csv", index=False)
    pd.DataFrame(incl).to_csv(SAIDA / "r8_f5_ef1_inclinacoes.csv", index=False)

    rep = reproducao_e1(tab)
    pd.DataFrame(rep).to_csv(SAIDA / "r8_f5_ef1_reproducao_e1.csv", index=False)

    c = tab[tab["familia"] == "EF1 confirmatória (10)"]
    h1 = "refutada" if (c["classe"] == "difere").any() else "não refutada"
    principal = [r for r in resumos if r["rival"] == "Negra" and r["faixa"] == "25–29" and r["def_ingresso"] == "c3"]
    dec = {
        "reproducao_e1_passa": all(r["passa_1e-9"] for r in rep),
        "elos_confirmatorios": c[["janela", "elo_id", "estimativa", "ic_inferior", "ic_superior", "emd", "p_valor_bh",
                                  "classe"]].to_dict("records"),
        "H1": f"{h1} ({int((c['classe'] == 'difere').sum())} de 10 elos 'difere')",
        "particao_principal": principal,
        "H4": {rot: decisao_h4([i for i in incl if i["amostra"] == rot])
               for rot in ("principal (sem 2020T2–2021T4)", "sensibilidade (com 2020–21)")},
        "resumos_todos": resumos,
    }
    (SAIDA / "r8_f5_ef1_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=2, default=float),
                                                  encoding="utf-8")
    print(json.dumps({k: dec[k] for k in ("reproducao_e1_passa", "H1", "H4")}, ensure_ascii=False, indent=1))
    for r in principal:
        print(r["janela"], r["dominante"], r["decisao_H2_H3"], {k: round(v["soma"], 3) for k, v in r["somas"].items()})


if __name__ == "__main__":
    main()
