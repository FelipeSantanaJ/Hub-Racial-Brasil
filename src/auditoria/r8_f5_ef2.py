"""Rumo ao 8, Fase 5, EF2: trabalho precoce e a escolha estudar × trabalhar, 14–19 anos (docs/studies/EF2/ficha.md).

Partes (§3 da ficha; Desvios 42 e 43):
    EF2.1  situação 14–19 (só estuda / estuda e trabalha / só trabalha / nem-nem), horas e renda real do trabalho,
           PNADC trimestral, janelas 2016 e 2025T3–2026T2 + série dos 2º trimestres.
    EF2.2  diferença Negra − Branca em Pr(trabalha), bruta e condicional (DFL e MQO), Visita 5 de 2016 e 2025
           (Desvio 42 (a)): renda domiciliar per capita SEM a renda do próprio jovem, em décimos nacionais do VD5008.
    EF2.3  ordem temporal no painel (pares de entrevistas consecutivas), 2016T1–2019T4 e 2022T2–2026T2.
    EF2.4  motivo de não frequentar (Trimestre 2), duas séries: V3034 2016–18 e V3034C 2019–25 (Desvio 43).
    EF2.5  trabalho infantil (SD06004, Nota técnica 01/2020), Visita 5, 5–17.

Proporções e médias são razões de totais; EP por linearização Estrato/UPA (`variancia.variancia_linearizada`) com a
covariância conjunta B/N, de onde saem as diferenças. DFL com EP por Rao–Wu (200 réplicas, logit reestimado em cada).

Uso:
    python -m src.auditoria.r8_f5_ef2 [ef21|ef22|pares|ef23|ef24|ef25|decisao|tudo]
"""
from __future__ import annotations

import json
import sys

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

from src.auditoria.r8_f2_base import DEFLATOR, REPO_ROOT
from src.auditoria.r8_f3_ppml import SAIDA
from src.inference import variancia
from src.processing.agregacoes_pnadc import PARQUET_GLOB

Z95 = 1.959963984540054
FATOR_EMD = 2.80
B_RAO_WU = 200
SEMENTE = 20261119
F5 = (REPO_ROOT / "data" / "raw" / "pnadc_f5").as_posix()
V5_GLOB = f"{F5}/visita5/parquet/*/*.parquet"
T2_GLOB = f"{F5}/trimestre2/parquet/*/*.parquet"
PARES = REPO_ROOT / "data" / "raw" / "pnadc_pares_ef2"
PREFIXO = "r8_f5_ef2"

JANELAS_T = {"2016": [(2016, t) for t in (1, 2, 3, 4)],
             "2025T3-2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]}
ANOS_V5 = {"2016": 2016, "2025": 2025}  # Desvio 42 (a)
CATS = ["só estuda", "estuda e trabalha", "só trabalha", "nem estuda nem trabalha"]
FAIXAS_IDADE = {"14–17": (14, 17), "18–19": (18, 19), "14–19": (14, 19), **{str(i): (i, i) for i in range(14, 20)}}
RACAS_SQL = "CASE WHEN m.V2010 = '1' THEN 'Branca' WHEN m.V2010 = '2' THEN 'Preta' WHEN m.V2010 = '4' THEN 'Parda' " \
            "WHEN m.V2010 = '5' THEN 'Indígena' END"
SECUNDARIAS = ["Preta", "Parda", "Indígena"]
# pares: janelas pelo trimestre de origem t (o par é t → t+1)
JANELA_PAR = {"pré-2020 (2016T1–2019T4)": ((2016, 1), (2019, 3)), "pós-2022 (2022T2–2026T2)": ((2022, 2), (2026, 1))}
# Desvio 43: motivo harmonizado (código V3034 2016–18 / V3034C 2019–25)
MOTIVO_A = {"01": "trabalho", "05": "gravidez", "06": "afazeres/cuidado", "07": "afazeres/cuidado", "12": "sem interesse"}
MOTIVO_C = {"01": "trabalho", "06": "gravidez", "07": "afazeres/cuidado", "11": "sem interesse"}
MOTIVO_B = {"01": "trabalho", "05": "gravidez", "06": "afazeres/cuidado", "11": "sem interesse"}  # V3034B (exploratória)
MOTIVOS = ["trabalho", "afazeres/cuidado", "gravidez", "sem interesse", "outros"]
SERIES_MOTIVO = {"2016–18 (V3034)": [2016, 2017, 2018], "2019–25 (V3034C)": [2019, 2022, 2023, 2024, 2025]}


def out(nome: str):
    return SAIDA / f"{PREFIXO}_{nome}"


# ===================================================================================================== #
# ferramentas de estimação (razão de totais, linearização Estrato/UPA)
# ===================================================================================================== #
def upa_ids(df: pd.DataFrame) -> np.ndarray:
    return pd.factorize(df["estrato"].astype(str) + "|" + df["upa"].astype(str), sort=True)[0]


def razoes(y_cols: list[np.ndarray], d_cols: list[np.ndarray], w: np.ndarray, upa, estrato):
    """Razões R_k = Σ w y_k d_k / Σ w d_k com a covariância conjunta (Taylor, Estrato/UPA)."""
    Z, R, nk = [], [], []
    for y, d in zip(y_cols, d_cols):
        wd = np.where(d, w, 0.0)
        T = wd.sum()
        if T <= 0:
            R.append(np.nan); nk.append(0.0); Z.append(np.zeros(len(w))); continue
        yy = np.where(d, y, 0.0)
        r = float(np.sum(wd * yy) / T)
        R.append(r)
        nk.append(float(T ** 2 / np.sum(wd ** 2)))
        Z.append(wd * (yy - r) / T)
    V, _ = variancia.variancia_linearizada(np.column_stack(Z), upa, estrato)
    return np.array(R), np.atleast_2d(V), np.array(nk)


def linha_dif(R, V, nk, i_b: int, i_n: int, escala: float = 100.0) -> dict:
    """Linha com Branca, Negra e diferença Negra − Branca (i_b, i_n: posições em R)."""
    c = np.zeros(len(R)); c[i_n], c[i_b] = 1.0, -1.0
    dif = float(R[i_n] - R[i_b])
    ep = float(np.sqrt(max(c @ V @ c, 0.0)))
    return {"branca": escala * R[i_b], "ep_branca": escala * np.sqrt(V[i_b, i_b]), "nk_branca": nk[i_b],
            "negra": escala * R[i_n], "ep_negra": escala * np.sqrt(V[i_n, i_n]), "nk_negra": nk[i_n],
            "dif_n_b": escala * dif, "ep_dif": escala * ep, "ic_inferior": escala * (dif - Z95 * ep),
            "ic_superior": escala * (dif + Z95 * ep), "emd": escala * FATOR_EMD * ep,
            "p_valor": float(2 * stats.norm.sf(abs(dif / ep))) if ep > 0 else np.nan}


def publicavel(est: float, ep: float, nk: float) -> bool:
    """R8.3.8: n_kish ≥ 30 e CV ≤ 30%."""
    return bool(nk >= 30 and est != 0 and np.isfinite(ep) and abs(ep / est) <= 0.30)


def racas_mask(raca: np.ndarray) -> dict[str, np.ndarray]:
    return {"Branca": raca == "Branca", "Negra": np.isin(raca, ["Preta", "Parda"]), "Preta": raca == "Preta",
            "Parda": raca == "Parda", "Indígena": raca == "Indígena"}


# ===================================================================================================== #
# EF2.1 — situação 14–19 (PNADC trimestral)
# ===================================================================================================== #
def micro_trimestral(tris: list[tuple[int, int]], imin: int = 14, imax: int = 19) -> pd.DataFrame:
    filtro = " OR ".join(f"(m.ano = {a} AND m.trimestre = {t})" for a, t in tris)
    return duckdb.sql(f"""
        SELECT m.ano, m.trimestre, {RACAS_SQL} AS raca, m.V2007 AS sexo, CAST(m.V2009 AS INTEGER) AS idade,
               m.V3002 = '1' AS freq, COALESCE(m.VD4002 = '1', FALSE) AS trab, TRY_CAST(m.V4039 AS DOUBLE) AS horas,
               m.VD4019 * d.deflator_habitual AS renda, m.V1028 AS w, m.UPA AS upa, m.Estrato AS estrato
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        LEFT JOIN read_parquet('{DEFLATOR}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
        WHERE ({filtro}) AND m.V2009 BETWEEN {imin} AND {imax} AND m.V2010 IN ('1','2','4','5')
          AND m.V2007 IN ('1','2') AND m.V3002 IN ('1','2')
        ORDER BY m.ano, m.trimestre, m.UPA, m.V1008, m.V1014, m.V2003""").df()  # ordem fixa (r25 A1)


def categorias(m: pd.DataFrame) -> dict[str, np.ndarray]:
    f, t = m["freq"].to_numpy(bool), m["trab"].to_numpy(bool)
    return {"só estuda": f & ~t, "estuda e trabalha": f & t, "só trabalha": ~f & t, "nem estuda nem trabalha": ~f & ~t}


def tabela_situacao(m: pd.DataFrame, janela: str, faixas: dict, sexos=("Total", "Homem", "Mulher"),
                    com_secundarias: bool = True) -> list[dict]:
    w, up, est = m["w"].to_numpy(float), upa_ids(m), m["estrato"].astype(str).to_numpy()
    rc = racas_mask(m["raca"].astype(object).to_numpy())
    idade, sexo = m["idade"].to_numpy(), m["sexo"].astype(object).to_numpy()
    cats = categorias(m)
    trab = m["trab"].to_numpy(bool)
    horas, renda = m["horas"].to_numpy(float), m["renda"].to_numpy(float)
    linhas = []
    for sx in sexos:
        ms = np.ones(len(m), bool) if sx == "Total" else (sexo == ("1" if sx == "Homem" else "2"))
        for fx, (lo, hi) in faixas.items():
            dom = ms & (idade >= lo) & (idade <= hi)
            medidas = [(c, "%", cats[c].astype(float), dom) for c in CATS] + \
                      [("horas habituais (trabalho principal), quem trabalha", "horas", np.nan_to_num(horas),
                        dom & trab & np.isfinite(horas)),
                       ("renda real do trabalho (VD4019), quem trabalha", "R$", np.nan_to_num(renda),
                        dom & trab & np.isfinite(renda))]
            for nome, esc, y, d in medidas:
                grupos = ["Branca", "Negra"] + (SECUNDARIAS if com_secundarias and sx == "Total" else [])
                R, V, nk = razoes([y] * len(grupos), [d & rc[g] for g in grupos], w, up, est)
                fat = 100.0 if esc == "%" else 1.0
                base = {"janela": janela, "sexo": sx, "idade": fx, "medida": nome, "escala": esc}
                ld = linha_dif(R, V, nk, 0, 1, fat)
                ld["publicavel_branca"] = publicavel(ld["branca"], ld["ep_branca"], ld["nk_branca"])
                ld["publicavel_negra"] = publicavel(ld["negra"], ld["ep_negra"], ld["nk_negra"])
                linhas.append({**base, **ld})
                for j, g in enumerate(grupos[2:], start=2):
                    e, ep = fat * R[j], fat * np.sqrt(V[j, j])
                    linhas.append({**base, "secundaria": g, "estimativa": e, "ep": ep, "n_kish": nk[j],
                                   "publicavel": publicavel(e, ep, nk[j])})
    return linhas


def ef21() -> None:
    linhas = []
    for jan, tris in JANELAS_T.items():
        linhas += tabela_situacao(micro_trimestral(tris), jan, FAIXAS_IDADE)
        print("EF2.1", jan, flush=True)
    pd.DataFrame(linhas).to_csv(out("situacao.csv"), index=False, encoding="utf-8")
    serie = []
    for ano in range(2016, 2027):
        m = micro_trimestral([(ano, 2)])
        serie += tabela_situacao(m, f"{ano}T2", {k: FAIXAS_IDADE[k] for k in ("14–17", "18–19", "14–19")},
                                 sexos=("Total",), com_secundarias=False)
    s = pd.DataFrame(serie)
    s["regime_2020_21"] = s["janela"].isin(["2020T2", "2021T2"])  # Desvio 23: leitura com cautela
    s.to_csv(out("serie_t2.csv"), index=False, encoding="utf-8")


# ===================================================================================================== #
# EF2.2 — diferença condicional (Visita 5; DFL e MQO)
# ===================================================================================================== #
def micro_v5(ano: int) -> tuple[pd.DataFrame, np.ndarray]:
    """Jovens 14–19 da Visita 5 com renda per capita sem o próprio jovem, escolaridade dos pais e limiares T4."""
    dom = "PARTITION BY m.UPA, m.V1008, m.V1014"
    pais = "m.V2005 IN ('01','02','03')"
    proprio = " + ".join(f"COALESCE(m.V500{k}A2, 0)" for k in range(1, 9))
    base = f"read_parquet('{V5_GLOB}', hive_partitioning = 1) m WHERE m.ano = {ano}"
    thr = duckdb.sql(f"SELECT m.VD5008 AS x, m.V1032 AS w FROM {base} AND m.VD5008 IS NOT NULL "
                     f"AND m.V2005 NOT IN ('17','18','19')").df()
    o = np.argsort(thr["x"].to_numpy())
    x, cw = thr["x"].to_numpy()[o], np.cumsum(thr["w"].to_numpy()[o])
    limiares = np.array([x[np.searchsorted(cw, q * cw[-1])] for q in np.arange(1, 10) / 10])
    m = duckdb.sql(f"""
        WITH t AS (
          SELECT m.*, MAX(CASE WHEN {pais} THEN TRY_CAST(m.VD3004 AS INTEGER) END) OVER ({dom}) AS educ_pais,
                 SUM(CASE WHEN m.V2005 NOT IN ('17','18','19') THEN 1 ELSE 0 END) OVER ({dom}) AS n_dom
          FROM {base})
        SELECT {RACAS_SQL} AS raca, m.V2007 AS sexo, CAST(m.V2009 AS INTEGER) AS idade, m.V2005 AS condicao,
               COALESCE(m.VD4002 = '1', FALSE) AS trab, m.UF AS uf, m.V1022 AS urbano, m.V1023 AS area,
               m.VD5007 AS renda_dom, m.VD5008 AS rpc, m.n_dom,
               COALESCE(m.VD4019, 0) + {proprio} AS renda_propria,
               m.V2005 IN ('04','05','06') AND m.educ_pais IS NOT NULL AS corresidente,
               CASE WHEN m.V2005 IN ('04','05','06') THEN m.educ_pais END AS educ_pais,
               m.V1032 AS w, m.UPA AS upa, m.Estrato AS estrato
        FROM t m
        WHERE m.V2009 BETWEEN 14 AND 19 AND m.V2010 IN ('1','2','4') AND m.V2007 IN ('1','2')
          AND m.VD5008 IS NOT NULL""").df()
    m["rpc_sem"] = np.maximum(m["renda_dom"] - m["renda_propria"], 0.0) / m["n_dom"]
    m["decil"] = np.clip(np.searchsorted(limiares, m["rpc_sem"].to_numpy(), side="right") + 1, 1, 10)
    m["origem"] = pd.cut(m["educ_pais"], [0, 2, 4, 6, 7], labels=["G1", "G2", "G3", "G4"]).astype(object)
    m["negra"] = m["raca"].isin(["Preta", "Parda"]).astype(float)
    return m, limiares


def desenho(m: pd.DataFrame, spec: str) -> np.ndarray:
    """Matriz de covariáveis (sem raça) com intercepto; categorias de referência omitidas."""
    blocos = [np.ones((len(m), 1))]

    def dum(col):
        d = pd.get_dummies(m[col].astype(str), drop_first=True, dtype=float)
        return d.to_numpy()
    if spec in ("i", "iii"):
        blocos.append(dum("decil"))
    if spec in ("ii", "iii"):
        blocos.append(dum("origem"))
    if spec == "iii":
        for c in ("uf", "urbano", "area", "idade", "sexo"):
            if m[c].nunique() > 1:
                blocos.append(dum(c))
    X = np.column_stack(blocos)
    return X


def logit_irls(X: np.ndarray, y: np.ndarray, w: np.ndarray, beta0=None, tol: float = 1e-13, it: int = 100):
    """Logit ponderado por Newton–Raphson (implementação própria, segunda via contra o statsmodels)."""
    beta = np.zeros(X.shape[1]) if beta0 is None else beta0.copy()
    for _ in range(it):
        eta = np.clip(X @ beta, -35, 35)
        p = 1 / (1 + np.exp(-eta))
        g = X.T @ (w * (y - p))
        H = (X * (w * p * (1 - p))[:, None]).T @ X
        passo = np.linalg.solve(H, g)
        beta += passo
        if np.max(np.abs(passo)) < tol:
            break
    return beta


def dfl(X: np.ndarray, branca: np.ndarray, y: np.ndarray, w: np.ndarray, impl: str = "statsmodels", beta0=None):
    """Diferença Negra(reponderada para as covariáveis das brancas) − Branca. Devolve (cond, bruta, beta)."""
    wn = w / w.mean()
    yb = branca.astype(float)
    if impl == "statsmodels":
        fit = sm.GLM(yb, X, family=sm.families.Binomial(), freq_weights=wn).fit(tol=1e-13, maxiter=200)
        beta = np.asarray(fit.params)
    else:
        beta = logit_irls(X, yb, wn, beta0)
    pB = 1 / (1 + np.exp(-np.clip(X @ beta, -35, 35)))
    n = ~branca
    PB = wn[branca].sum() / wn.sum()
    psi = (pB / (1 - pB)) * ((1 - PB) / PB)
    mb = float(np.sum(wn[branca] * y[branca]) / wn[branca].sum())
    mn = float(np.sum(wn[n] * y[n]) / wn[n].sum())
    mn_rw = float(np.sum(wn[n] * psi[n] * y[n]) / np.sum(wn[n] * psi[n]))
    return mn_rw - mb, mn - mb, beta


class RaoWu:
    """Multiplicadores de Rao–Wu por linha (n_h − 1 UPAs com reposição dentro do estrato; estratos de UPA única
    juntos num pseudoestrato), sorteio vetorizado."""

    def __init__(self, estrato: np.ndarray, upa: np.ndarray):
        self.cod_upa = pd.factorize(pd.Series(estrato).astype(str) + "|" + pd.Series(upa).astype(str), sort=True)[0]
        est_da_upa = pd.Series(estrato).astype(str).groupby(self.cod_upa).first().sort_index()
        est = pd.factorize(est_da_upa, sort=True)[0]
        nh = np.bincount(est)
        est = np.where(nh[est] == 1, est.max() + 1, est)
        est = pd.factorize(est, sort=True)[0]
        ordem = np.argsort(est, kind="stable")  # UPAs agrupadas por estrato
        self.ordem, self.est_ord = ordem, est[ordem]
        self.nh = np.bincount(est)
        self.ini = np.concatenate([[0], np.cumsum(self.nh)[:-1]])
        ativo = self.nh >= 2
        self.h_draw = np.repeat(np.flatnonzero(ativo), self.nh[ativo] - 1)  # estrato de cada sorteio
        self.fator = np.where(self.nh >= 2, self.nh / np.maximum(self.nh - 1, 1), 1.0)
        self.J = len(est)

    def mult(self, rng) -> np.ndarray:
        h = self.h_draw
        pos = self.ini[h] + np.floor(rng.random(len(h)) * self.nh[h]).astype(int)
        cont = np.bincount(pos, minlength=self.J).astype(float)
        m_ord = cont * self.fator[self.est_ord]
        m_ord[self.nh[self.est_ord] < 2] = 1.0
        m = np.empty(self.J)
        m[self.ordem] = m_ord
        return m[self.cod_upa]


def mqo(X: np.ndarray, negra: np.ndarray, y: np.ndarray, w: np.ndarray, upa) -> tuple[float, float]:
    fit = sm.WLS(y, np.column_stack([X, negra]), weights=w).fit(cov_type="cluster", cov_kwds={"groups": upa})
    return float(fit.params[-1]), float(fit.bse[-1])


def ef22() -> None:
    linhas, corres, reps_out = [], [], []
    rng = np.random.default_rng(SEMENTE)
    for jan, ano in ANOS_V5.items():
        m0, lim = micro_v5(ano)
        print("EF2.2", ano, len(m0), "limiares T4:", np.round(lim, 1), flush=True)
        for fx, (lo, hi) in (("14–17", (14, 17)), ("18–19", (18, 19))):
            m = m0[(m0["idade"] >= lo) & (m0["idade"] <= hi)].reset_index(drop=True)
            w, y = m["w"].to_numpy(float), m["trab"].to_numpy(float)
            branca = (m["raca"] == "Branca").to_numpy()
            cor = m["corresidente"].fillna(False).to_numpy(bool)
            up, est = upa_ids(m), m["estrato"].astype(str).to_numpy()
            # viés de corresidência: % corresidente e Pr(trabalha) entre corresidentes × não, por raça
            for r, mk in (("Branca", branca), ("Negra", ~branca)):
                R, V, nk = razoes([cor.astype(float), y, y], [mk, mk & cor, mk & ~cor], w, up, est)
                c = np.array([0, 1, -1.0])
                corres.append({"janela": jan, "idade": fx, "raca": r, "pct_corresidente": 100 * R[0],
                               "ep_pct_corresidente": 100 * np.sqrt(V[0, 0]),
                               "trabalha_corresidente": 100 * R[1], "trabalha_nao_corresidente": 100 * R[2],
                               "dif_cor_menos_nao": 100 * (R[1] - R[2]), "ep_dif": 100 * np.sqrt(c @ V @ c),
                               "nk_nao_corresidente": nk[2]})
            # bruta no universo todo (linearização)
            R, V, nk = razoes([y, y], [branca, ~branca], w, up, est)
            linhas.append({"janela": jan, "idade": fx, "universo": "todos", "especificacao": "bruta",
                           "estimador": "razão de totais", "n": len(m), **linha_dif(R, V, nk, 0, 1)})
            for spec, univ in (("i", np.ones(len(m), bool)), ("ii", cor), ("iii", cor)):
                s = m[univ].reset_index(drop=True)
                X = desenho(s, spec)
                ws, ys, bs = s["w"].to_numpy(float), s["trab"].to_numpy(float), (s["raca"] == "Branca").to_numpy()
                ups, ests = upa_ids(s), s["estrato"].astype(str).to_numpy()
                cond, bruta, beta = dfl(X, bs, ys, ws)
                cond_np, _, _ = dfl(X, bs, ys, ws, impl="numpy")
                Rb, Vb, nkb = razoes([ys, ys], [bs, ~bs], ws, ups, ests)
                lb = linha_dif(Rb, Vb, nkb, 0, 1)
                reps = np.empty((B_RAO_WU, 2))
                rw = RaoWu(ests, s["upa"].to_numpy())
                for b in range(B_RAO_WU):
                    mult = rw.mult(rng)
                    c_b, br_b, _ = dfl(X, bs, ys, ws * mult, impl="numpy", beta0=beta)
                    reps[b] = (c_b, br_b)
                ep_c = float(np.sqrt(np.mean((reps[:, 0] - cond) ** 2)))
                ep_b_rw = float(np.sqrt(np.mean((reps[:, 1] - bruta) ** 2)))
                reps_out.append(pd.DataFrame({"janela": jan, "idade": fx, "spec": spec, "rep": range(B_RAO_WU),
                                              "cond": reps[:, 0], "bruta": reps[:, 1]}))
                b_mqo, ep_mqo = mqo(X, 1 - bs.astype(float), ys, ws, ups)
                univ_nome = "todos" if spec == "i" else "corresidentes"
                if spec == "ii":  # bruta no universo dos corresidentes (denominador de R para ii e iii)
                    linhas.append({"janela": jan, "idade": fx, "universo": univ_nome, "especificacao": "bruta",
                                   "estimador": "razão de totais", "n": len(s), **lb,
                                   "ep_dif_rao_wu": 100 * ep_b_rw})
                linhas.append({"janela": jan, "idade": fx, "universo": univ_nome, "especificacao": f"({spec})",
                               "estimador": "DFL", "n": len(s), "dif_n_b": 100 * cond, "ep_dif": 100 * ep_c,
                               "ic_inferior": 100 * (cond - Z95 * ep_c), "ic_superior": 100 * (cond + Z95 * ep_c),
                               "emd": 100 * FATOR_EMD * ep_c,
                               "p_valor": float(2 * stats.norm.sf(abs(cond / ep_c))) if ep_c > 0 else np.nan,
                               "bruta_mesmo_universo": 100 * bruta, "R": cond / bruta if bruta else np.nan,
                               "dfl_numpy": 100 * cond_np, "dif_impl": abs(cond - cond_np),
                               "mqo_coef": 100 * b_mqo, "mqo_ep": 100 * ep_mqo, "k_covariaveis": X.shape[1] - 1})
                print("  ", jan, fx, spec, f"cond={100*cond:.2f} ep={100*ep_c:.2f} bruta={100*bruta:.2f}", flush=True)
    pd.DataFrame(linhas).to_csv(out("condicional.csv"), index=False, encoding="utf-8")
    pd.DataFrame(corres).to_csv(out("corresidencia.csv"), index=False, encoding="utf-8")
    pd.concat(reps_out).to_csv(out("condicional_replicas.csv.gz"), index=False, encoding="utf-8")


# ===================================================================================================== #
# EF2.3 — pares de entrevistas consecutivas (painel)
# ===================================================================================================== #
def trimestres_par() -> list[tuple[int, int]]:
    tri = []
    for (a0, t0), (a1, t1) in JANELA_PAR.values():
        a, t = a0, t0
        while (a, t) <= (a1, t1):
            tri.append((a, t))
            a, t = (a, t + 1) if t < 4 else (a + 1, 1)
    return tri


def _q(a: int, t: int, origem: bool) -> str:
    idade = "AND m.V2009 BETWEEN 14 AND 17 AND CAST(m.V1016 AS INTEGER) <= 4" if origem else ""
    return f"""SELECT m.Estrato, m.UPA, m.V1008, m.V1014, CAST(m.V1016 AS INTEGER) AS visita, m.V2003, m.V2007,
        m.V2008, m.V20081, m.V20082, CAST(m.V2009 AS INTEGER) AS idade, m.V2010, m.V1028,
        m.V3002 = '1' AS freq, COALESCE(m.VD4002 = '1', FALSE) AS trab
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        WHERE m.ano = {a} AND m.trimestre = {t} AND m.V3002 IN ('1','2') {idade}"""


def gerar_pares() -> None:
    PARES.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("SET memory_limit = '4GB'")
    atrito = []
    for a0, t0 in trimestres_par():
        a1, t1 = (a0, t0 + 1) if t0 < 4 else (a0 + 1, 1)
        con.execute(f"CREATE OR REPLACE TABLE b0 AS {_q(a0, t0, True)}")
        con.execute(f"CREATE OR REPLACE TABLE b1 AS {_q(a1, t1, False)}")
        con.execute(f"""CREATE OR REPLACE TABLE p AS
            SELECT {a0} AS ano, {t0} AS trimestre, b0.Estrato AS estrato, b0.UPA AS upa, b0.V1028 AS w, b0.idade,
                   b0.V2007 AS sexo, b0.V2010 AS cor, b0.freq AS freq0, b0.trab AS trab0, b1.freq AS freq1,
                   b1.trab AS trab1, b0.V1008, b0.V1014, b0.V2003
            FROM b0 JOIN b1
              ON b0.UPA = b1.UPA AND b0.V1008 = b1.V1008 AND b0.V1014 = b1.V1014 AND b0.V2003 = b1.V2003
             AND b0.V2007 = b1.V2007 AND b1.visita = b0.visita + 1
             AND ((b0.V20082 <> '9999' AND b0.V2008 = b1.V2008 AND b0.V20081 = b1.V20081 AND b0.V20082 = b1.V20082)
                  OR (b0.V20082 = '9999' AND b1.idade - b0.idade BETWEEN 0 AND 1))""")
        con.execute(f"""COPY (SELECT * EXCLUDE (V1008, V1014, V2003) FROM p
                        QUALIFY count(*) OVER (PARTITION BY upa, V1008, V1014, V2003) = 1)
                        TO '{(PARES / f'{a0}_{t0}.parquet').as_posix()}' (FORMAT parquet)""")
        a = con.execute("""SELECT b0.V2010 AS cor, count(*) AS n0, sum(b0.V1028) AS w0 FROM b0 GROUP BY 1""").df()
        pp = con.execute("""SELECT cor, count(*) AS n1, sum(w) AS w1 FROM (
                              SELECT cor, w FROM p
                              QUALIFY count(*) OVER (PARTITION BY upa, V1008, V1014, V2003) = 1) GROUP BY 1""").df()
        a = a.merge(pp, on="cor", how="left").assign(ano=a0, trimestre=t0)
        atrito.append(a)
        print(f"pares {a0}T{t0}", flush=True)
    pd.concat(atrito).to_csv(PARES / "_atrito.csv", index=False)


def carrega_pares() -> pd.DataFrame:
    d = duckdb.sql(f"SELECT * FROM read_parquet('{(PARES / '*.parquet').as_posix()}') "
                   f"WHERE cor IN ('1','2','4')").df()
    q = list(zip(d["ano"], d["trimestre"]))
    d["janela"] = None
    for nome, (ini, fim) in JANELA_PAR.items():
        d.loc[[ini <= x <= fim for x in q], "janela"] = nome
    d["raca"] = np.where(d["cor"] == "1", "Branca", "Negra")
    return d


def ef23() -> None:
    d = carrega_pares()
    linhas, contrastes = [], []
    for jan in JANELA_PAR:
        s = d[d["janela"] == jan].reset_index(drop=True)
        w, up, est = s["w"].to_numpy(float), upa_ids(s), s["estrato"].astype(str).to_numpy()
        f0, t0, f1, t1 = (s[c].to_numpy(bool) for c in ("freq0", "trab0", "freq1", "trab1"))
        for r in ("Branca", "Negra"):
            mk = (s["raca"] == r).to_numpy()
            ys = [t1.astype(float), (~f1).astype(float), (~f1).astype(float), t1.astype(float)]
            ds = [mk & f0 & ~t0, mk & f0 & t0, mk & f0 & ~t0, mk & ~f0 & ~t0]
            R, V, nk = razoes(ys, ds, w, up, est)
            for nome, k in (("a: começa a trabalhar | frequenta e não trabalha", 0),
                            ("b1: sai da escola | frequenta e trabalha", 1),
                            ("b0: sai da escola | frequenta e não trabalha", 2),
                            ("c: começa a trabalhar | não frequenta e não trabalha", 3)):
                e, ep = 100 * R[k], 100 * np.sqrt(V[k, k])
                linhas.append({"janela": jan, "raca": r, "medida": nome, "estimativa": e, "ep": ep,
                               "n": int(ds[k].sum()), "n_kish": nk[k], "publicavel": publicavel(e, ep, nk[k])})
            for nome, c in (("b1 − b0", np.array([0, 1, -1, 0.0])), ("c − a", np.array([-1, 0, 0, 1.0]))):
                v, ep = float(c @ R), float(np.sqrt(c @ V @ c))
                contrastes.append({"janela": jan, "raca": r, "contraste": nome, "estimativa": 100 * v,
                                   "ep": 100 * ep, "ic_inferior": 100 * (v - Z95 * ep),
                                   "ic_superior": 100 * (v + Z95 * ep), "emd": 100 * FATOR_EMD * ep,
                                   "p_valor": float(2 * stats.norm.sf(abs(v / ep)))})
    pd.DataFrame(linhas).to_csv(out("painel.csv"), index=False, encoding="utf-8")
    pd.DataFrame(contrastes).to_csv(out("painel_contrastes.csv"), index=False, encoding="utf-8")
    a = pd.read_csv(PARES / "_atrito.csv", dtype={"cor": str})
    a = a[a["cor"].isin(["1", "2", "4"])].assign(raca=lambda x: np.where(x["cor"] == "1", "Branca", "Negra"))
    q = list(zip(a["ano"], a["trimestre"]))
    a["janela"] = None
    for nome, (ini, fim) in JANELA_PAR.items():
        a.loc[[ini <= x <= fim for x in q], "janela"] = nome
    at = a.groupby(["janela", "raca"], as_index=False)[["n0", "w0", "n1", "w1"]].sum()
    at["pareados_pct_n"] = 100 * at["n1"] / at["n0"]
    at["pareados_pct_ponderado"] = 100 * at["w1"] / at["w0"]
    at.to_csv(out("painel_atrito.csv"), index=False, encoding="utf-8")


# ===================================================================================================== #
# EF2.4 — motivo de não frequentar (Trimestre 2; Desvio 43)
# ===================================================================================================== #
def micro_t2() -> pd.DataFrame:
    m = duckdb.sql(f"""
        SELECT CAST(m.ano AS INTEGER) AS ano, {RACAS_SQL} AS raca, m.V2007 AS sexo, CAST(m.V2009 AS INTEGER) AS idade,
               m.V3034 AS v3034, m.V3034C AS v3034c, m.V3034B AS v3034b,
               m.V1028 AS w, m.UPA AS upa, m.Estrato AS estrato
        FROM read_parquet('{T2_GLOB}', hive_partitioning = 1) m
        WHERE m.V2009 BETWEEN 14 AND 29 AND m.V3002 = '2' AND COALESCE(TRY_CAST(m.VD3004 AS INTEGER), 0) < 5
          AND m.V2010 IN ('1','2','4','5') AND m.V2007 IN ('1','2')""").df()
    m["motivo"] = np.where(m["ano"] <= 2018, m["v3034"].map(MOTIVO_A), m["v3034c"].map(MOTIVO_C))
    tem = np.where(m["ano"] <= 2018, m["v3034"].notna(), m["v3034c"].notna())
    m["motivo"] = np.where(tem, pd.Series(m["motivo"]).fillna("outros"), None)
    m["motivo_b"] = np.where(m["v3034b"].notna(), m["v3034b"].map(MOTIVO_B).fillna("outros"), None)
    return m


def tabela_motivo(m: pd.DataFrame, rotulo: str, col: str, n_anos: int) -> list[dict]:
    m = m[m[col].notna()].reset_index(drop=True)
    w = m["w"].to_numpy(float) / n_anos
    up, est = upa_ids(m), m["estrato"].astype(str).to_numpy()
    rc = racas_mask(m["raca"].astype(object).to_numpy())
    sexo = m["sexo"].astype(object).to_numpy()
    linhas = []
    for sx in ("Total", "Homem", "Mulher"):
        ms = np.ones(len(m), bool) if sx == "Total" else (sexo == ("1" if sx == "Homem" else "2"))
        for mot in MOTIVOS:
            y = (m[col] == mot).to_numpy(float)
            grupos = ["Branca", "Negra"] + (SECUNDARIAS if sx == "Total" else [])
            R, V, nk = razoes([y] * len(grupos), [ms & rc[g] for g in grupos], w, up, est)
            ld = linha_dif(R, V, nk, 0, 1)
            ld["publicavel_branca"] = publicavel(ld["branca"], ld["ep_branca"], ld["nk_branca"])
            ld["publicavel_negra"] = publicavel(ld["negra"], ld["ep_negra"], ld["nk_negra"])
            base = {"serie": rotulo, "sexo": sx, "motivo": mot}
            linhas.append({**base, **ld})
            for j, g in enumerate(grupos[2:], start=2):
                e, ep = 100 * R[j], 100 * np.sqrt(V[j, j])
                linhas.append({**base, "secundaria": g, "estimativa": e, "ep": ep, "n_kish": nk[j],
                               "publicavel": publicavel(e, ep, nk[j])})
    return linhas


def ef24() -> None:
    m = micro_t2()
    cob = m.assign(tem=m["motivo"].notna()).groupby("ano")["tem"].agg(["size", "mean"]).reset_index()
    cob.to_csv(out("motivo_cobertura.csv"), index=False, encoding="utf-8")
    linhas = []
    for serie, anos in SERIES_MOTIVO.items():
        linhas += tabela_motivo(m[m["ano"].isin(anos)], serie, "motivo", len(anos))
        for a in anos:
            linhas += [dict(l, serie=f"{serie} · {a}") for l in tabela_motivo(m[m["ano"] == a], serie, "motivo", 1)
                       if l["sexo"] == "Total" and "secundaria" not in l]
    pd.DataFrame(linhas).to_csv(out("motivo.csv"), index=False, encoding="utf-8")
    anos_b = SERIES_MOTIVO["2019–25 (V3034C)"]
    b = tabela_motivo(m[m["ano"].isin(anos_b)], "2019–25 (V3034B, exploratória)", "motivo_b", len(anos_b))
    pd.DataFrame(b).to_csv(out("motivo_v3034b_exploratoria.csv"), index=False, encoding="utf-8")


# ===================================================================================================== #
# EF2.5 — trabalho infantil (Visita 5)
# ===================================================================================================== #
def ef25() -> None:
    m = duckdb.sql(f"""
        SELECT CAST(m.ano AS INTEGER) AS ano, {RACAS_SQL} AS raca, CAST(m.V2009 AS INTEGER) AS idade, m.SD06004 = '1' AS ti,
               m.V1032 AS w, m.UPA AS upa, m.Estrato AS estrato
        FROM read_parquet('{V5_GLOB}', hive_partitioning = 1) m
        WHERE m.V2009 BETWEEN 5 AND 17 AND m.V2010 IN ('1','2','4','5') AND m.SD06004 IS NOT NULL""").df()
    linhas = []
    for ano, s in m.groupby("ano"):
        s = s.reset_index(drop=True)
        w, up, est = s["w"].to_numpy(float), upa_ids(s), s["estrato"].astype(str).to_numpy()
        rc = racas_mask(s["raca"].astype(object).to_numpy())
        idade, y = s["idade"].to_numpy(), s["ti"].to_numpy(float)
        for fx, (lo, hi) in (("5–13", (5, 13)), ("14–15", (14, 15)), ("16–17", (16, 17)), ("5–17", (5, 17))):
            dom = (idade >= lo) & (idade <= hi)
            grupos = ["Branca", "Negra"] + SECUNDARIAS
            R, V, nk = razoes([y] * 5, [dom & rc[g] for g in grupos], w, up, est)
            ld = linha_dif(R, V, nk, 0, 1)
            ld["publicavel_branca"] = publicavel(ld["branca"], ld["ep_branca"], ld["nk_branca"])
            ld["publicavel_negra"] = publicavel(ld["negra"], ld["ep_negra"], ld["nk_negra"])
            linhas.append({"ano": int(ano), "idade": fx, **ld})
            for j, g in enumerate(grupos[2:], start=2):
                e, ep = 100 * R[j], 100 * np.sqrt(V[j, j])
                linhas.append({"ano": int(ano), "idade": fx, "secundaria": g, "estimativa": e, "ep": ep,
                               "n_kish": nk[j], "publicavel": publicavel(e, ep, nk[j])})
    pd.DataFrame(linhas).to_csv(out("trabalho_infantil.csv"), index=False, encoding="utf-8")


# ===================================================================================================== #
# regras (§5) e família FDR
# ===================================================================================================== #
def decisao() -> None:
    c = pd.read_csv(out("condicional.csv"))
    p = pd.read_csv(out("painel_contrastes.csv"))
    mo = pd.read_csv(out("motivo.csv"))
    fam = []
    regra22 = []
    for (jan, fx), g in c.groupby(["janela", "idade"], sort=False):
        br = g[(g["universo"] == "corresidentes") & (g["especificacao"] == "bruta")].iloc[0]
        cd = g[g["especificacao"] == "(iii)"].iloc[0]
        fam += [{"teste": f"EF2.2 bruta {fx} {jan}", "p": br["p_valor"]},
                {"teste": f"EF2.2 condicional (iii) {fx} {jan}", "p": cd["p_valor"]}]
        bruta_ok = br["ic_inferior"] > 0 or br["ic_superior"] < 0
        inclui0 = cd["ic_inferior"] <= 0 <= cd["ic_superior"]
        R = cd["R"]
        if not bruta_ok:
            cl = "sem diferença bruta detectada"
        elif inclui0 and R <= 0.25:
            cl = "some com renda e origem"
        elif (not inclui0) and R >= 0.5:
            cl = "persiste"
        else:
            cl = "parcial"
        regra22.append({"janela": jan, "idade": fx, "bruta": br["dif_n_b"], "ic_bruta": [br["ic_inferior"], br["ic_superior"]],
                        "condicional_iii": cd["dif_n_b"], "ic_cond": [cd["ic_inferior"], cd["ic_superior"]], "R": R,
                        "classe": cl})
    regra23 = []
    for jan, g in p.groupby("janela", sort=False):
        b = g[g["contraste"] == "b1 − b0"]
        ca = g[g["contraste"] == "c − a"]
        for _, l in g.iterrows():
            fam.append({"teste": f"EF2.3 {l['contraste']} {l['raca']} {jan}", "p": l["p_valor"]})
        precede = bool((b["ic_inferior"] > 0).all())
        sem_ordem = {l.raca: bool(l.ic_inferior <= 0 <= l.ic_superior) for l in b.itertuples()}
        reverso = {l.raca: bool(l.ic_inferior > 0) for l in ca.itertuples()}
        regra23.append({"janela": jan, "trabalho_precede_saida": precede, "sem_ordem_detectada_por_raca": sem_ordem,
                        "c_maior_que_a_por_raca": reverso})
    f = pd.DataFrame(fam)
    f["q_bh"] = multipletests(f["p"], method="fdr_bh")[1]
    f.to_csv(out("fdr.csv"), index=False, encoding="utf-8")
    h5 = []
    for serie in SERIES_MOTIVO:
        l = mo[(mo["serie"] == serie) & (mo["sexo"] == "Total") & (mo["motivo"] == "trabalho") &
               mo["secundaria"].isna()].iloc[0]
        h5.append({"serie": serie, "dif_n_b": l["dif_n_b"], "ic": [l["ic_inferior"], l["ic_superior"]],
                   "H5": "não refutada" if l["ic_inferior"] > 0 else "refutada"})
    # hipóteses (§7–§8)
    # §8 avaliado célula a célula (janela × idade); o resumo só lista as células, sem agregar por "qualquer"
    por_cel = "; ".join(f"{r['janela']} {r['idade']}: {r['classe']}" for r in regra22)
    q = f.set_index("teste")["q_bh"]
    persiste = [r for r in regra22 if r["classe"] == "persiste"]
    some = [r for r in regra22 if r["classe"] == "some com renda e origem"]
    h1 = ("refutada em " + ", ".join(f"{r['janela']} {r['idade']}" for r in persiste) if persiste
          else "não refutada em nenhuma célula") + f" (células: {por_cel})"
    h2 = ("refutada em " + ", ".join(f"{r['janela']} {r['idade']}" for r in some) if some
          else "não refutada em nenhuma célula")
    nota_bh = "; ".join(f"q BH da bruta {r['idade']} {r['janela']} = {q[f'EF2.2 bruta {r['idade']} {r['janela']}']:.3f}"
                        for r in persiste)
    precede = [r["trabalho_precede_saida"] for r in regra23]
    inclui0 = [v for r in regra23 for v in r["sem_ordem_detectada_por_raca"].values()]
    c_maior = [v for r in regra23 for v in r["c_maior_que_a_por_raca"].values()]
    h = {"H1 (pobreza do domicílio)": h1,
         "H2 (além de renda e origem)": h2,
         "nota_H1_H2": "regra §5 sobre (iii) e a bruta dos corresidentes; " + (nota_bh or "—"),
         "H3 (trabalho precede saída)": "refutada" if all(inclui0) else
         (f"não refutada: b1 − b0 > 0 (IC excluindo 0) nas duas raças em {sum(precede)} de {len(precede)} janelas"),
         "H4 (saída precede trabalho)": "refutada" if not any(c_maior) else
         (f"c > a (IC excluindo 0) em {sum(c_maior)} de {len(c_maior)} raça × janela; a outra parte da previsão "
          f"(b1 − b0 com IC incluindo 0) {'ocorre' if any(inclui0) else 'não ocorre'}: as duas ordens coexistem")}
    json.dump({"regra_EF2.2": regra22, "regra_EF2.3": regra23, "H5": h5, "hipoteses": h},
              open(out("decisao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    print(json.dumps(h, ensure_ascii=False, indent=1))


def main() -> None:
    passo = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    etapas = {"ef21": ef21, "ef22": ef22, "pares": gerar_pares, "ef23": ef23, "ef24": ef24, "ef25": ef25,
              "decisao": decisao}
    if passo == "tudo":
        for f in etapas.values():
            f()
    else:
        etapas[passo]()


if __name__ == "__main__":
    main()
