"""Rumo ao 8, Fase 5, EF5: hipóteses rivais e complementares R1–R6 (docs/studies/EF5/ficha.md, §3, §5 e §13).

    R1(a) fecundidade adolescente: SINASC 2022 (mãe 15–19, `RACACORMAE`) ÷ mulheres 15–19 do Censo 2022 (SIDRA 9606),
          CE e DF fora (Passo 0); razão Negra ÷ Branca, Wald em log.
    R1(b) motivo "gravidez" ou "afazeres/cuidado", mulheres 15–29 fora da escola sem médio (Trimestre 2, série 2019–25;
          2016–18 sensibilidade), Negra − Branca.
    R1(c) afazeres e cuidados de 14–17, Visita 5 2025 (descritivo).
    R2    homicídio 15–29 (SIM 2022, X85–Y09, Y35–Y36) por raça e UF; correlações entre UFs (descritivo).
    R3    transição EF → EM (15–17) e N2 (19), rural × urbano, PNADC 2025T3–2026T2 (2016 sensibilidade).
    R4    τ1–τ3 dentro dos terços nacionais de VD5008 (Visita 5 2025; 2016 sensibilidade); razão W ÷ B.
    FDR   R1(a), R1(b), R3 × 2, R4 × 3 = 7 testes, BH (Desvio 49 (a)).

PNADC: toda estatística é função de totais ponderados; a covariância dos totais vem de uma única linearização
Estrato/UPA (`variancia.variancia_linearizada`) e os EPs saem pelo método delta (gradiente numérico central).

Saídas: docs/auditoria/r8_f5_ef5_*.csv e r8_f5_ef5_decisao.json.
Uso: python -X utf8 -m src.auditoria.r8_f5_ef5
"""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from src.auditoria.r8_f2_base import REPO_ROOT
from src.auditoria.r8_f3_ppml import SAIDA
from src.auditoria.r8_f5_ef2 import (SERIES_MOTIVO, V5_GLOB, linha_dif, micro_t2, publicavel, racas_mask, razoes,
                                     upa_ids)
from src.inference import variancia
from src.processing.agregacoes_pnadc import PARQUET_GLOB

Z95 = 1.959963984540054
FATOR_EMD = 2.80
PREFIXO = "r8_f5_ef5"
EXT = (REPO_ROOT / "data" / "raw" / "externos").as_posix()
SIM = f"{EXT}/datasus/sim/parquet/sim_{{ano}}.parquet"
SINASC = f"{EXT}/datasus/sinasc/parquet/sinasc_{{ano}}.parquet"
SIDRA_9606 = REPO_ROOT / "data" / "raw" / "externos" / "sidra_9606_censo2022_uf_cor_sexo_15a29.json"
RESIDENCIAL = SAIDA / "r8_f5_ef43_residencial.csv"
UF_FORA_SINASC = ["23", "53"]  # Passo 0: > 10% de raça da mãe ignorada (mãe 15–19) em 2022
MIN_EVENTOS = 20
JANELAS = {"2025T3-2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)],
           "2016": [(2016, t) for t in (1, 2, 3, 4)]}
PRINCIPAL_T = "2025T3-2026T2"
ANOS_V5 = (2025, 2016)  # principal, sensibilidade
SIGLA = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI",
         "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG", "32": "ES",
         "33": "RJ", "35": "SP", "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}
RACA_DS = "CASE WHEN {c} = '1' THEN 'Branca' WHEN {c} IN ('2','4') THEN 'Negra' " \
          "WHEN {c} IN ('3','5') THEN 'Outra' ELSE 'Ignorada' END"
HOMICIDIO = "(substr(CAUSABAS,1,3) BETWEEN 'X85' AND 'X99' OR substr(CAUSABAS,1,3) BETWEEN 'Y00' AND 'Y09' " \
            "OR substr(CAUSABAS,1,3) IN ('Y35','Y36'))"
HORAS_V5 = ["V4117C11", "V4117C21", "V4117C31", "V4119A1", "V4120A11", "V4120A21", "V4120A31", "V4120A41",
            "V4120A51", "V4120A61", "V4121C1"]
FEZ_V5 = ["V4117C", "V4119A", "V4120A", "V4121C"]


def out(nome: str):
    return SAIDA / f"{PREFIXO}_{nome}"


def v5(ano: int) -> str:
    """Parquets da Visita 5 de um ano (os anos têm esquemas diferentes; não unir)."""
    return V5_GLOB.replace("*/*.parquet", f"ano={ano}/*.parquet")


# ===================================================================================================== #
# utilidades
# ===================================================================================================== #
def ic_poisson(d: float) -> tuple[float, float]:
    """IC exato (Garwood) de uma contagem de Poisson."""
    lo = 0.0 if d == 0 else stats.chi2.ppf(0.025, 2 * d) / 2
    return float(lo), float(stats.chi2.ppf(0.975, 2 * d + 2) / 2)


def razao_taxas(dn: float, pn: float, db: float, pb: float) -> dict:
    """Razão de taxas Negra ÷ Branca com Wald em log (denominadores fixos)."""
    r = (dn / pn) / (db / pb)
    ep = float(np.sqrt(1 / dn + 1 / db))
    return {"razao": r, "ep_log": ep, "ic_inferior": r * np.exp(-Z95 * ep), "ic_superior": r * np.exp(Z95 * ep),
            "p_valor_vs_1": float(2 * stats.norm.sf(abs(np.log(r) / ep)))}


def censo_9606() -> pd.DataFrame:
    """Pessoas por UF × raça (Branca/Negra) × sexo × faixa (15–19, 20–24, 25–29), Censo 2022."""
    d = json.loads(SIDRA_9606.read_text(encoding="utf-8"))[1:]
    df = pd.DataFrame(d)
    df = df[df["NC"] == "3"].copy()  # UF
    df["raca"] = df["D4N"].map({"Branca": "Branca", "Preta": "Negra", "Parda": "Negra"})
    df = df[df["raca"].notna()]
    df["v"] = pd.to_numeric(df["V"], errors="coerce").fillna(0.0)
    df["sexo"] = df["D5N"].map({"Homens": "1", "Mulheres": "2"})
    return df.groupby(["D1C", "raca", "sexo", "D6N"], as_index=False)["v"].sum().rename(
        columns={"D1C": "uf", "D6N": "faixa"})


def wpearson(x: np.ndarray, y: np.ndarray, w: np.ndarray) -> float:
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    sxy = np.average((x - mx) * (y - my), weights=w)
    return float(sxy / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def correlacao(x, y, w, rotulo: str) -> dict:
    x, y, w = map(lambda a: np.asarray(a, float), (x, y, w))
    r, n = wpearson(x, y, w), len(x)
    z, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    lo, hi = np.tanh(z - Z95 * se), np.tanh(z + Z95 * se)
    return {"correlacao": rotulo, "n_ufs": n, "r_ponderado": r, "ic_inferior": float(lo), "ic_superior": float(hi),
            "r_spearman": float(stats.spearmanr(x, y).statistic),
            "leitura": "co-variam entre UFs" if (lo > 0 or hi < 0) else "co-variação não detectada (IC inclui 0)"}


class Totais:
    """Totais ponderados de várias máscaras e a covariância desses totais (Estrato/UPA)."""

    def __init__(self, w: np.ndarray, mascaras: dict, upa: np.ndarray, estrato: np.ndarray):
        self.chaves = list(mascaras)
        Z = np.column_stack([np.where(mascaras[k], w, 0.0) for k in self.chaves])
        self.T = Z.sum(axis=0)
        self.sw2 = (Z ** 2).sum(axis=0)
        self.V, _ = variancia.variancia_linearizada(Z, upa, estrato)
        self.idx = {k: i for i, k in enumerate(self.chaves)}

    def nk(self, k) -> float:
        return float(self.T[self.idx[k]] ** 2 / self.sw2[self.idx[k]]) if self.sw2[self.idx[k]] > 0 else 0.0

    def delta(self, f) -> tuple[float, float]:
        """f(dict chave → total) → (valor, EP) pelo método delta com gradiente central."""
        base = dict(zip(self.chaves, self.T))
        val = float(f(base))
        g = np.zeros(len(self.T))
        for i, k in enumerate(self.chaves):
            h = max(abs(self.T[i]), 1.0) * 1e-6
            mais, menos = dict(base), dict(base)
            mais[k] += h
            menos[k] -= h
            g[i] = (f(mais) - f(menos)) / (2 * h)
        return val, float(np.sqrt(max(g @ self.V @ g, 0.0)))


def ids(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    return upa_ids(df), df["estrato"].astype(str).to_numpy()


# ===================================================================================================== #
# R1(a) — fecundidade adolescente (SINASC 2022 ÷ Censo 2022)
# ===================================================================================================== #
def sinasc_uf(ano: int = 2022) -> pd.DataFrame:
    return duckdb.sql(f"""
        SELECT substr(CODMUNRES,1,2) AS uf, {RACA_DS.format(c='RACACORMAE')} AS raca, count(*) AS n
        FROM read_parquet('{SINASC.format(ano=ano)}')
        WHERE TRY_CAST(IDADEMAE AS INTEGER) BETWEEN 15 AND 19
        GROUP BY 1, 2""").df()


def r1a() -> tuple[dict, pd.DataFrame]:
    c = censo_9606()
    pop = c[(c["sexo"] == "2") & (c["faixa"] == "15 a 19 anos")].pivot_table(index="uf", columns="raca", values="v",
                                                                            aggfunc="sum")
    s = sinasc_uf().pivot_table(index="uf", columns="raca", values="n", aggfunc="sum").fillna(0.0)
    linhas = []
    for uf in sorted(SIGLA):
        dn, db = float(s.loc[uf, "Negra"]), float(s.loc[uf, "Branca"])
        pn, pb = float(pop.loc[uf, "Negra"]), float(pop.loc[uf, "Branca"])
        tot = float(s.loc[uf].sum())
        lin = {"uf": uf, "sigla": SIGLA[uf], "nasc_negra": dn, "nasc_branca": db, "pop_negra": pn, "pop_branca": pb,
               "pct_raca_mae_ignorada": 100 * float(s.loc[uf].get("Ignorada", 0.0)) / tot,
               "fora_passo0": uf in UF_FORA_SINASC}
        for r, d, p in (("negra", dn, pn), ("branca", db, pb)):
            lo, hi = ic_poisson(d)
            lin.update({f"taxa_{r}_por_mil": 1000 * d / p, f"ic_inf_{r}": 1000 * lo / p, f"ic_sup_{r}": 1000 * hi / p})
        lin["publicavel"] = bool(min(dn, db) >= MIN_EVENTOS and not lin["fora_passo0"])
        if min(dn, db) > 0:
            rz = razao_taxas(dn, pn, db, pb)
            lin.update({"razao": rz["razao"], "razao_ic_inf": rz["ic_inferior"], "razao_ic_sup": rz["ic_superior"]})
        linhas.append(lin)
    uf = pd.DataFrame(linhas)
    ok = uf[~uf["fora_passo0"]]
    dn, db, pn, pb = (float(ok[k].sum()) for k in ("nasc_negra", "nasc_branca", "pop_negra", "pop_branca"))
    nac = {"ufs": int(len(ok)), "nasc_negra": dn, "nasc_branca": db, "pop_negra": pn, "pop_branca": pb,
           "taxa_negra_por_mil": 1000 * dn / pn, "taxa_branca_por_mil": 1000 * db / pb, **razao_taxas(dn, pn, db, pb)}
    nac["passa_a"] = bool(nac["razao"] >= 1.2 and nac["ic_inferior"] > 1)
    # série em contagem (sem denominador anual por raça)
    serie = []
    for a in range(2015, 2025):
        t = sinasc_uf(a).groupby("raca")["n"].sum()
        serie.append({"ano": a, **{f"nasc_{k.lower()}": float(t.get(k, 0)) for k in ("Branca", "Negra", "Outra",
                                                                                      "Ignorada")}})
    pd.DataFrame(serie).to_csv(out("r1a_serie_contagem.csv"), index=False, encoding="utf-8")
    return nac, uf


# ===================================================================================================== #
# R1(b) — motivo gravidez ou afazeres/cuidado (Trimestre 2)
# ===================================================================================================== #
def r1b() -> list[dict]:
    m = micro_t2()
    m = m[(m["idade"] >= 15) & (m["sexo"] == "2") & m["motivo"].notna()].reset_index(drop=True)
    linhas = []
    for serie, anos in SERIES_MOTIVO.items():
        s = m[m["ano"].isin(anos)].reset_index(drop=True)
        w = s["w"].to_numpy(float) / len(anos)
        up, est = ids(s)
        rc = racas_mask(s["raca"].astype(object).to_numpy())
        y = s["motivo"].isin(["gravidez", "afazeres/cuidado"]).to_numpy(float)
        R, V, nk = razoes([y, y], [rc["Branca"], rc["Negra"]], w, up, est)
        ld = linha_dif(R, V, nk, 0, 1)
        ld["publicavel_branca"] = publicavel(ld["branca"], ld["ep_branca"], ld["nk_branca"])
        ld["publicavel_negra"] = publicavel(ld["negra"], ld["ep_negra"], ld["nk_negra"])
        ld["n_branca"], ld["n_negra"] = int(rc["Branca"].sum()), int(rc["Negra"].sum())
        linhas.append({"serie": serie, "papel": "principal" if serie.startswith("2019") else "sensibilidade", **ld})
    return linhas


# ===================================================================================================== #
# R1(c) — afazeres e cuidados 14–17 (Visita 5 2025; descritivo)
# ===================================================================================================== #
def r1c(ano: int = 2025) -> list[dict]:
    horas = " + ".join(f"COALESCE(TRY_CAST(m.{v} AS DOUBLE), 0)" for v in HORAS_V5)
    fez = " OR ".join(f"m.{v} = '1'" for v in FEZ_V5)
    m = duckdb.sql(f"""
        SELECT CASE WHEN m.V2010 = '1' THEN 'Branca' WHEN m.V2010 = '2' THEN 'Preta' WHEN m.V2010 = '4' THEN 'Parda'
               END AS raca, m.V2007 AS sexo, COALESCE({fez}, FALSE) AS fez, {horas} AS horas,
               m.V1032 AS w, m.UPA AS upa, m.Estrato AS estrato
        FROM read_parquet('{v5(ano)}') m
        WHERE m.V2009 BETWEEN 14 AND 17 AND m.V2010 IN ('1','2','4') AND m.V2007 IN ('1','2')
          AND m.V4120A IS NOT NULL""").df()
    up, est = ids(m)
    rc = racas_mask(m["raca"].astype(object).to_numpy())
    sexo = m["sexo"].astype(object).to_numpy()
    w = m["w"].to_numpy(float)
    linhas = []
    for sx in ("Total", "Homem", "Mulher"):
        ms = np.ones(len(m), bool) if sx == "Total" else (sexo == ("1" if sx == "Homem" else "2"))
        for ind, y, esc in (("% fez afazeres/cuidados", m["fez"].to_numpy(float), 100.0),
                            ("horas semanais (todos)", m["horas"].to_numpy(float), 1.0)):
            R, V, nk = razoes([y, y], [ms & rc["Branca"], ms & rc["Negra"]], w, up, est)
            ld = linha_dif(R, V, nk, 0, 1, escala=esc)
            linhas.append({"sexo": sx, "indicador": ind, **ld})
    return linhas


# ===================================================================================================== #
# R2 — homicídio 15–29 (SIM 2022) e correlações entre UFs
# ===================================================================================================== #
def sim_uf(ano: int = 2022) -> pd.DataFrame:
    return duckdb.sql(f"""
        SELECT substr(CODMUNRES,1,2) AS uf, {RACA_DS.format(c='RACACOR')} AS raca, count(*) AS n
        FROM read_parquet('{SIM.format(ano=ano)}')
        WHERE TRY_CAST(IDADE AS INTEGER) BETWEEN 415 AND 429 AND {HOMICIDIO}
        GROUP BY 1, 2""").df()


def micro_trim(tris, imin: int, imax: int) -> pd.DataFrame:
    filtro = " OR ".join(f"(m.ano = {a} AND m.trimestre = {t})" for a, t in tris)
    return duckdb.sql(f"""
        SELECT CAST(m.V2009 AS INTEGER) AS idade, CASE WHEN m.V2010 = '1' THEN 'Branca' ELSE 'Negra' END AS raca,
               TRY_CAST(m.VD3004 AS DOUBLE) AS instr, m.V3002 AS freq, m.V3003A AS curso, m.V1022 AS area,
               m.UF AS uf, m.V1028 AS w, m.UPA AS upa, m.Estrato AS estrato
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        WHERE ({filtro}) AND m.V2009 BETWEEN {imin} AND {imax} AND m.V2010 IN ('1','2','4')
          AND m.V2007 IN ('1','2')""").df()


def n2_por_uf() -> pd.DataFrame:
    m = micro_trim(JANELAS[PRINCIPAL_T], 19, 19)
    instr = m["instr"].to_numpy(float)
    c2 = np.nan_to_num(instr, nan=-1) >= 5
    raca, uf = m["raca"].to_numpy(), m["uf"].astype(str).to_numpy()
    masks = {}
    for u in sorted(SIGLA):
        for r in ("Branca", "Negra"):
            b = (raca == r) & (uf == u)
            masks[(u, r, "c0")], masks[(u, r, "c2")] = b, b & c2
    up, est = ids(m)
    t = Totais(m["w"].to_numpy(float), masks, up, est)
    linhas = []
    for u in sorted(SIGLA):
        lin = {"uf": u, "sigla": SIGLA[u]}
        ok = True
        for r in ("Branca", "Negra"):
            v, ep = t.delta(lambda T, u=u, r=r: T[(u, r, "c2")] / T[(u, r, "c0")])
            nk = t.nk((u, r, "c0"))
            lin.update({f"n2_{r.lower()}": 100 * v, f"ep_{r.lower()}": 100 * ep, f"nk_{r.lower()}": nk})
            ok &= publicavel(v, ep, nk)
        d, ep = t.delta(lambda T, u=u: T[(u, "Branca", "c2")] / T[(u, "Branca", "c0")]
                        - T[(u, "Negra", "c2")] / T[(u, "Negra", "c0")])
        lin.update({"dif_b_n_pp": 100 * d, "ep_dif_pp": 100 * ep, "publicavel": bool(ok)})
        linhas.append(lin)
    return pd.DataFrame(linhas)


def r2() -> tuple[pd.DataFrame, list[dict], dict]:
    c = censo_9606().groupby(["uf", "raca"])["v"].sum().unstack()
    s = sim_uf().pivot_table(index="uf", columns="raca", values="n", aggfunc="sum").fillna(0.0)
    linhas = []
    for uf in sorted(SIGLA):
        dn, db = float(s.loc[uf].get("Negra", 0)), float(s.loc[uf].get("Branca", 0))
        pn, pb = float(c.loc[uf, "Negra"]), float(c.loc[uf, "Branca"])
        tot = float(s.loc[uf].sum())
        lin = {"uf": uf, "sigla": SIGLA[uf], "hom_negra": dn, "hom_branca": db, "hom_total": tot,
               "pct_raca_ignorada_hom": 100 * float(s.loc[uf].get("Ignorada", 0)) / tot if tot else np.nan,
               "pop_negra": pn, "pop_branca": pb}
        for r, d, p in (("negra", dn, pn), ("branca", db, pb)):
            lo, hi = ic_poisson(d)
            lin.update({f"taxa_{r}_100mil": 1e5 * d / p, f"ic_inf_{r}": 1e5 * lo / p, f"ic_sup_{r}": 1e5 * hi / p})
        lin["publicavel"] = bool(min(dn, db) >= MIN_EVENTOS)
        if min(dn, db) > 0:
            rz = razao_taxas(dn, pn, db, pb)
            lin.update({"razao": rz["razao"], "razao_ic_inf": rz["ic_inferior"], "razao_ic_sup": rz["ic_superior"]})
        linhas.append(lin)
    uf = pd.DataFrame(linhas)
    dn, db, pn, pb = (float(uf[k].sum()) for k in ("hom_negra", "hom_branca", "pop_negra", "pop_branca"))
    nac = {"hom_negra": dn, "hom_branca": db, "pop_negra": pn, "pop_branca": pb,
           "taxa_negra_100mil": 1e5 * dn / pn, "taxa_branca_100mil": 1e5 * db / pb,
           "pct_raca_ignorada_hom": 100 * float(s.get("Ignorada", pd.Series(dtype=float)).sum()) / float(s.values.sum()),
           **razao_taxas(dn, pn, db, pb)}
    n2 = n2_por_uf()
    res = pd.read_csv(RESIDENCIAL, dtype={"uf": str})[["uf", "D_res_menos_aleatorio"]]
    uf = uf.merge(n2[["uf", "n2_branca", "n2_negra", "dif_b_n_pp", "ep_dif_pp", "publicavel"]].rename(
        columns={"publicavel": "n2_publicavel"}), on="uf").merge(res, on="uf")
    cors = []
    a = uf[uf["publicavel"] & uf["n2_publicavel"]]
    cors.append(correlacao(a["razao"], a["dif_b_n_pp"], a["pop_negra"], "razão homicídio N÷B × dif. N2 B−N (p.p.)"))
    b = uf[uf["publicavel"]]
    cors.append(correlacao(b["razao"], b["D_res_menos_aleatorio"], b["pop_negra"],
                           "razão homicídio N÷B × segregação residencial (D − aleatório)"))
    return uf, cors, nac


# ===================================================================================================== #
# R3 — rural × urbano (PNADC trimestral)
# ===================================================================================================== #
def r3() -> list[dict]:
    linhas = []
    for jan, tris in JANELAS.items():
        m = micro_trim(tris, 15, 19)
        instr = np.nan_to_num(m["instr"].to_numpy(float), nan=-1)
        idade = m["idade"].to_numpy()
        freq = m["freq"].astype(object).to_numpy() == "1"
        curso = m["curso"].astype(object).to_numpy()
        raca, area = m["raca"].to_numpy(), m["area"].astype(object).to_numpy()
        tr_den = (idade >= 15) & (idade <= 17) & (instr >= 3)
        tr_num = tr_den & ((instr >= 5) | (freq & np.isin(curso, ["06", "07", "08", "09", "10", "11"])))
        n2_den = idade == 19
        n2_num = n2_den & (instr >= 5)
        desf = {"transição EF→EM (15–17)": (tr_num, tr_den), "N2 EM completo aos 19": (n2_num, n2_den)}
        masks = {}
        for dn, (num, den) in desf.items():
            for r in ("Branca", "Negra"):
                for a, ac in (("urbana", "1"), ("rural", "2")):
                    b = (raca == r) & (area == ac)
                    masks[(dn, r, a, "num")], masks[(dn, r, a, "den")] = b & num, b & den
        up, est = ids(m)
        t = Totais(m["w"].to_numpy(float), masks, up, est)
        for dn in desf:
            tau = lambda T, r, a, dn=dn: T[(dn, r, a, "num")] / T[(dn, r, a, "den")]
            lin = {"janela": jan, "papel": "principal" if jan == PRINCIPAL_T else "sensibilidade", "desfecho": dn}
            for a in ("urbana", "rural"):
                for r in ("Branca", "Negra"):
                    v, ep = t.delta(lambda T, r=r, a=a: tau(T, r, a))
                    nk = t.nk((dn, r, a, "den"))
                    lin.update({f"{r.lower()}_{a}": 100 * v, f"ep_{r.lower()}_{a}": 100 * ep,
                                f"nk_{r.lower()}_{a}": nk, f"publ_{r.lower()}_{a}": publicavel(v, ep, nk)})
                g, ep = t.delta(lambda T, a=a: tau(T, "Branca", a) - tau(T, "Negra", a))
                lin.update({f"hiato_{a}": 100 * g, f"ep_hiato_{a}": 100 * ep})
            d, ep = t.delta(lambda T: (tau(T, "Branca", "rural") - tau(T, "Negra", "rural"))
                            - (tau(T, "Branca", "urbana") - tau(T, "Negra", "urbana")))
            D, E = 100 * d, 100 * ep
            lo, hi = D - Z95 * E, D + Z95 * E
            classe = ("relevante" if (D >= 3 and (lo > 0 or hi < 0)) else
                      "não relevante" if (lo >= -3 and hi <= 3) else "indeterminado")
            lin.update({"D_rural_menos_urbano": D, "ep_D": E, "ic_inferior": lo, "ic_superior": hi,
                        "emd": FATOR_EMD * E, "p_valor": float(2 * stats.norm.sf(abs(D / E))), "classe": classe})
            linhas.append(lin)
    return linhas


# ===================================================================================================== #
# R4 — τ1–τ3 dentro dos terços de renda per capita (Visita 5)
# ===================================================================================================== #
ELOS_R4 = [("τ1 EF completo aos 16", 16, 16, "c1", "c0"), ("τ2 EM | EF, aos 19", 19, 19, "c2", "c1"),
           ("τ3 ingresso | EM, 18–24", 18, 24, "c3", "c2")]


def limiares_tercos(ano: int) -> np.ndarray:
    thr = duckdb.sql(f"SELECT m.VD5008 AS x, m.V1032 AS w FROM read_parquet('{v5(ano)}') m "
                     f"WHERE m.VD5008 IS NOT NULL AND m.V2005 NOT IN ('17','18','19')").df()
    o = np.argsort(thr["x"].to_numpy(), kind="stable")
    x, cw = thr["x"].to_numpy()[o], np.cumsum(thr["w"].to_numpy()[o])
    return np.array([x[np.searchsorted(cw, q * cw[-1])] for q in (1 / 3, 2 / 3)])


def micro_r4(ano: int) -> pd.DataFrame:
    cols = duckdb.sql(f"SELECT * FROM read_parquet('{v5(ano)}') LIMIT 0").columns
    v3003 = "m.V3003" if "V3003" in cols else "NULL"
    m = duckdb.sql(f"""
        SELECT CAST(m.V2009 AS INTEGER) AS idade, CASE WHEN m.V2010 = '1' THEN 'Branca' ELSE 'Negra' END AS raca,
               TRY_CAST(m.VD3004 AS DOUBLE) AS instr, m.V3002 AS v3002, m.V3003A AS v3003a, {v3003} AS v3003,
               m.VD5008 AS rpc, m.V1032 AS w, m.UPA AS upa, m.Estrato AS estrato
        FROM read_parquet('{v5(ano)}') m
        WHERE m.V2009 BETWEEN 16 AND 24 AND m.V2010 IN ('1','2','4') AND m.V2007 IN ('1','2')
          AND m.VD5008 IS NOT NULL""").df()
    lim = limiares_tercos(ano)
    m["terco"] = np.searchsorted(lim, m["rpc"].to_numpy(float), side="right") + 1
    return m, lim


def indicadores_c(m: pd.DataFrame) -> dict[str, np.ndarray]:
    """Cadeia c0–c3 do EF1 (VD3004; NaN = não completou)."""
    instr = m["instr"].to_numpy(float)
    tem_a = m["v3003a"].notna().to_numpy()
    a = m["v3003a"].astype(object).fillna("").to_numpy()
    b = m["v3003"].astype(object).fillna("").to_numpy()
    freq = m["v3002"].astype(object).to_numpy() == "1"
    grad = freq & np.where(tem_a, a == "08", b == "07")
    pos = freq & np.where(tem_a, np.isin(a, ["09", "10", "11"]), np.isin(b, ["08", "09"]))
    c1, c2 = instr >= 3, instr >= 5
    return {"c0": np.ones(len(m), bool), "c1": c1, "c2": c2, "c3": c2 & ((instr >= 6) | grad | pos)}


def r4() -> tuple[list[dict], dict]:
    linhas, lims = [], {}
    for ano in ANOS_V5:
        m, lim = micro_r4(ano)
        lims[ano] = lim.tolist()
        ind = indicadores_c(m)
        idade, raca, terco = m["idade"].to_numpy(), m["raca"].to_numpy(), m["terco"].to_numpy()
        masks = {}
        for elo, lo, hi, num, den in ELOS_R4:
            fx = (idade >= lo) & (idade <= hi)
            for r in ("Branca", "Negra"):
                for t in (1, 2, 3):
                    b = fx & (raca == r) & (terco == t)
                    masks[(elo, r, t, "num")], masks[(elo, r, t, "den")] = b & ind[num], b & ind[den]
        up, est = ids(m)
        T = Totais(m["w"].to_numpy(float), masks, up, est)
        for elo, *_ in ELOS_R4:
            def tau_t(X, r, t, elo=elo):
                return X[(elo, r, t, "num")] / X[(elo, r, t, "den")]

            def tau(X, r, elo=elo):
                return sum(X[(elo, r, t, "num")] for t in (1, 2, 3)) / sum(X[(elo, r, t, "den")] for t in (1, 2, 3))

            def pi(X, t, peso, elo=elo):
                rs = ("Branca", "Negra") if peso == "conjunta" else ("Negra",)
                return sum(X[(elo, r, t, "den")] for r in rs) / sum(X[(elo, r, s, "den")] for r in rs for s in (1, 2, 3))

            def bruta(X):
                return tau(X, "Branca") - tau(X, "Negra")

            for peso in ("conjunta", "Negra"):
                def dentro(X, peso=peso):
                    return sum(pi(X, t, peso) * (tau_t(X, "Branca", t) - tau_t(X, "Negra", t)) for t in (1, 2, 3))
                B, epB = T.delta(bruta)
                W, epW = T.delta(dentro)
                q, epq = T.delta(lambda X: dentro(X) / bruta(X))
                lo, hi = q - Z95 * epq, q + Z95 * epq
                classe = "relevante" if hi <= 0.5 else "não suficiente" if lo >= 0.5 else "indeterminado"
                lin = {"ano": ano, "papel": "principal" if (ano == ANOS_V5[0] and peso == "conjunta") else
                       "sensibilidade", "peso_pi": peso, "elo": elo, "bruta_pp": 100 * B, "ep_bruta_pp": 100 * epB,
                       "dentro_pp": 100 * W, "ep_dentro_pp": 100 * epW, "razao_W_B": q, "ep_razao": epq,
                       "ic_inferior": lo, "ic_superior": hi, "p_valor_vs_0_5": float(2 * stats.norm.sf(abs(q - 0.5)
                                                                                                    / epq)),
                       "classe": classe}
                for r in ("Branca", "Negra"):
                    for t in (1, 2, 3):
                        v, ep = T.delta(lambda X, r=r, t=t: tau_t(X, r, t))
                        nk = T.nk((elo, r, t, "den"))
                        lin.update({f"tau_{r.lower()}_t{t}": 100 * v, f"ep_{r.lower()}_t{t}": 100 * ep,
                                    f"nk_{r.lower()}_t{t}": nk, f"publ_{r.lower()}_t{t}": publicavel(v, ep, nk)})
                    for t in (1, 2, 3):
                        lin[f"pi_t{t}"] = pi(dict(zip(T.chaves, T.T)), t, peso)
                linhas.append(lin)
    return linhas, lims


# ===================================================================================================== #
# decisão e FDR
# ===================================================================================================== #
def main() -> None:
    nac1a, uf1a = r1a()
    uf1a.to_csv(out("r1a_uf.csv"), index=False, encoding="utf-8")
    l1b = r1b()
    pd.DataFrame(l1b).to_csv(out("r1b.csv"), index=False, encoding="utf-8")
    pd.DataFrame(r1c()).to_csv(out("r1c.csv"), index=False, encoding="utf-8")
    uf2, cors, nac2 = r2()
    uf2.to_csv(out("r2_uf.csv"), index=False, encoding="utf-8")
    pd.DataFrame(cors).to_csv(out("r2_correlacoes.csv"), index=False, encoding="utf-8")
    l3 = r3()
    pd.DataFrame(l3).to_csv(out("r3.csv"), index=False, encoding="utf-8")
    l4, lims = r4()
    pd.DataFrame(l4).to_csv(out("r4.csv"), index=False, encoding="utf-8")

    # R1
    b = next(x for x in l1b if x["papel"] == "principal")
    passa_b = bool(b["dif_n_b"] > 0 and b["ic_inferior"] > 0)
    b_nao = bool(b["ic_inferior"] >= -2 and b["ic_superior"] <= 2)
    a_ok = nac1a["passa_a"]
    r1 = ("relevante" if (a_ok and passa_b) else "não relevante" if b_nao else
          "parcial" if (a_ok or passa_b) else "indeterminado")
    # FDR (7 testes)
    fam = [("R1(a)", nac1a["p_valor_vs_1"]), ("R1(b)", b["p_valor"])]
    fam += [(f"R3 · {x['desfecho']}", x["p_valor"]) for x in l3 if x["papel"] == "principal"]
    fam += [(f"R4 · {x['elo']}", x["p_valor_vs_0_5"]) for x in l4 if x["papel"] == "principal"]
    rej, q, _, _ = multipletests([p for _, p in fam], alpha=0.05, method="fdr_bh")
    fdr = [{"teste": n, "p": p, "q_bh": float(qq), "rejeita": bool(rr)} for (n, p), qq, rr in zip(fam, q, rej)]
    pd.DataFrame(fdr).to_csv(out("fdr.csv"), index=False, encoding="utf-8")
    decisao = {
        "R1": {"classe": r1, "a": {**nac1a}, "b_principal": {k: b[k] for k in ("branca", "negra", "dif_n_b",
                                                                              "ic_inferior", "ic_superior")},
               "a_passa": a_ok, "b_passa": passa_b, "b_dentro_2pp": b_nao},
        "R2": {"classe": "descritivo", "nacional": nac2, "correlacoes": cors},
        "R3": [{k: x[k] for k in ("janela", "papel", "desfecho", "hiato_urbana", "hiato_rural", "D_rural_menos_urbano",
                                   "ic_inferior", "ic_superior", "classe")} for x in l3],
        "R4": [{k: x[k] for k in ("ano", "papel", "peso_pi", "elo", "bruta_pp", "dentro_pp", "razao_W_B",
                                   "ic_inferior", "ic_superior", "classe")} for x in l4],
        "R4_limiares_tercos": lims,
        "R5": "classificação da R8.3.3 (aprovada na Fase 3); nada novo",
        "R6": "não testável",
        "fdr": fdr,
    }
    out("decisao.json").write_text(json.dumps(decisao, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps({"R1": r1, "R3": [(x["janela"], x["desfecho"], x["classe"]) for x in l3],
                      "R4": [(x["ano"], x["peso_pi"], x["elo"], x["classe"]) for x in l4],
                      "R2": [(c["correlacao"], round(c["r_ponderado"], 3), c["leitura"]) for c in cors]},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
