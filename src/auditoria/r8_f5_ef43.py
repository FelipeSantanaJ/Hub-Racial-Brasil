"""Rumo ao 8 · Fase 5 · EF4.3 — território (ecológico, descritivo, sem regra).

Leituras fixadas antes de rodar na seção 13 da ficha `docs/studies/EF4/ficha.md` (commit 39469c7):
  (i)   segregação residencial por UF (Censo 2022, setores; funções do D4.4);
  (ii)  segregação escolar por UF (Censo Escolar 2024; definição do E7);
  (iii) Δ Branca − Negra por UF na PNADC 2025T3–2026T2, 25–64, médio e superior completo:
        Δ0 e Δ condicional (MQO com idade, sexo, V1022, V1023), EP linearizado Estrato/UPA;
  (iv)  tabela das 27 UFs lado a lado + Spearman só descritivo.

Saídas: `docs/auditoria/r8_f5_ef43_*.csv`.

    python -m src.auditoria.r8_f5_ef43
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria.r8_f3_ppml import SAIDA
from src.auditoria.r8_f5_ef2 import publicavel
from src.auditoria.r8_f5_ef4 import matriz
from src.ingestion.censo_2022 import SETORES
from src.ingestion.externos_educacao import DESTINO as PQ
from src.processing.agregacoes_pnadc import PARQUET_GLOB
from src.processing.bloco_integracao import duncan_dentro, linha_base, renda_bairro, var_conglomerados

PREFIXO = "r8_f5_ef43"
JANELA = [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]
DESFECHOS = {"médio completo": 5, "superior completo": 7}  # médio: VD3004 ≥ 5; superior: = 7
SEMENTE_D44 = 20261020


def out(nome: str):
    return SAIDA / f"{PREFIXO}_{nome}"


# ===================================================================================================== #
# (i) residencial
# ===================================================================================================== #
def residencial() -> pd.DataFrame:
    s = pd.read_parquet(SETORES)
    s["uf"] = s["CD_UF"].astype(int)
    valido = s[["branca", "preta", "parda"]].notna().all(axis=1)
    sup = s.loc[~valido].groupby("uf").agg(setores_suprimidos=("CD_SETOR", "count"), pessoas_suprimidas=("pessoas", "sum"))
    s = s[valido].copy()
    s["negra"] = s["preta"] + s["parda"]
    linhas = []
    for uf, a in s.groupby("uf"):
        b, n = a["branca"].to_numpy(float), a["negra"].to_numpy(float)
        mun = pd.factorize(a["CD_MUN"])[0]
        dd, _, peso = duncan_dentro(b, n, mun)
        _, ald = linha_base(b, n, mun, semente=SEMENTE_D44)
        _, _, _, rzd = renda_bairro(b, n, a["renda_media_resp"].to_numpy(float), mun)
        linhas.append({"uf": uf, "nm_uf": a["NM_UF"].iloc[0], "municipios": int(mun.max()) + 1, "setores": len(a),
                       "pop_branca_negra": float(peso.sum()), "D_res": dd, "D_res_aleatorio": ald,
                       "D_res_menos_aleatorio": dd - ald, "renda_setor_dentro_mun_pct": rzd})
    r = pd.DataFrame(linhas).set_index("uf").join(sup).fillna({"setores_suprimidos": 0, "pessoas_suprimidas": 0})
    return r.reset_index()


# ===================================================================================================== #
# (ii) escolar
# ===================================================================================================== #
def _d_escolar(x: pd.DataFrame) -> tuple[float, float]:
    dm = []
    for _, g in x.groupby("CO_MUNICIPIO"):
        if g["b"].sum() > 0 and g["n"].sum() > 0:
            dm.append((0.5 * np.abs(g["b"] / g["b"].sum() - g["n"] / g["n"].sum()).sum(), g["n"].sum()))
    dm = np.array(dm)
    return float(np.average(dm[:, 0], weights=dm[:, 1])), float(dm[:, 1].sum())


def escolar() -> pd.DataFrame:
    d = pd.read_parquet(PQ / "censo_escolar_2024.parquet")
    d = d[d["TP_SITUACAO_FUNCIONAMENTO"] == "1"].copy()
    for c in ["QT_MAT_BAS", "QT_MAT_BAS_BRANCA", "QT_MAT_BAS_PRETA", "QT_MAT_BAS_PARDA", "QT_MAT_BAS_ND"]:
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    d = d[d["QT_MAT_BAS"] > 0].copy()
    d["b"] = d["QT_MAT_BAS_BRANCA"]
    d["n"] = d["QT_MAT_BAS_PRETA"] + d["QT_MAT_BAS_PARDA"]
    d["pct_nd"] = d["QT_MAT_BAS_ND"] / d["QT_MAT_BAS"]
    d["uf"] = d["CO_MUNICIPIO"].astype(str).str[:2].astype(int)
    linhas = []
    for uf, x in d.groupby("uf"):
        pct_nd = 100 * x["QT_MAT_BAS_ND"].sum() / x["QT_MAT_BAS"].sum()
        x = x[(x["b"] + x["n"]) > 0]
        de, pn = _d_escolar(x)
        xs = x[x["pct_nd"] <= 0.5]
        de_s, _ = _d_escolar(xs)
        linhas.append({"uf": uf, "escolas": len(x), "pct_mat_sem_cor_raca": pct_nd, "D_esc": de,
                       "mat_negras_peso": pn, "D_esc_sens_nd50": de_s})
    return pd.DataFrame(linhas)


# ===================================================================================================== #
# (iii) PNADC por UF
# ===================================================================================================== #
SQL = """
    SELECT CAST(m.UF AS INTEGER) AS uf, m.V2009 AS idade, m.V2010 AS cor, m.V2007 AS sexo, m.V1022 AS situacao,
           m.V1023 AS tipo_area, TRY_CAST(m.VD3004 AS DOUBLE) AS instr, m.V1028 / 4.0 AS w,
           m.UPA AS upa, m.Estrato AS estrato
    FROM read_parquet('{glob}', hive_partitioning = 1) m
    WHERE ({filtro}) AND m.V2009 BETWEEN 25 AND 64 AND m.V2010 IN ('1','2','4')
"""


def micro() -> pd.DataFrame:
    filtro = " OR ".join(f"(m.ano = {a} AND m.trimestre = {t})" for a, t in JANELA)
    m = duckdb.sql(SQL.format(glob=PARQUET_GLOB, filtro=filtro)).df()
    m["branca"] = (m["cor"] == "1").astype(float)
    m["gidade"] = ((m["idade"] - 25) // 5).astype(int).astype(str)
    return m


def _kish(w: np.ndarray) -> float:
    return float(w.sum() ** 2 / np.sum(w ** 2))


def delta_uf(m: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    linhas, guardado = [], {}
    for nome, corte in DESFECHOS.items():
        mm = m[m["instr"].notna()].copy()
        y_all = 100.0 * ((mm["instr"] >= corte) if corte == 5 else (mm["instr"] == corte)).to_numpy(float)
        mm["y"] = y_all
        for uf, a in mm.groupby("uf"):
            a = a.reset_index(drop=True)
            y, w, br = a["y"].to_numpy(float), a["w"].to_numpy(float), a["branca"].to_numpy(float)
            cl, est = a["upa"].to_numpy(), pd.factorize(a["estrato"])[0]
            mb, mn = br == 1, br == 0
            Wb, Wn = w[mb].sum(), w[mn].sum()
            pb, pn = np.sum(w[mb] * y[mb]) / Wb, np.sum(w[mn] * y[mn]) / Wn
            zb = np.where(mb, w * (y - pb) / Wb, 0.0)
            zn = np.where(mn, w * (y - pn) / Wn, 0.0)
            ep_b, ep_n = np.sqrt(var_conglomerados(zb, cl, est)), np.sqrt(var_conglomerados(zn, cl, est))
            d0, ep0 = pb - pn, np.sqrt(var_conglomerados(zb - zn, cl, est))
            # MQO (WLS) com raça + idade, sexo, situação, tipo de área (efeitos principais; posto completo por QR)
            X = np.column_stack([br, matriz(a, ["gidade", "sexo", "situacao", "tipo_area"])])
            sw = np.sqrt(w)
            q, r = np.linalg.qr(X * sw[:, None])
            beta = np.linalg.solve(r, q.T @ (y * sw))
            e = y - X @ beta
            A_inv = np.linalg.inv(X.T @ (X * w[:, None]))
            psi = (X * (w * e)[:, None]) @ A_inv[:, 0]
            epc = np.sqrt(var_conglomerados(psi, cl, est))
            nk_b, nk_n = _kish(w[mb]), _kish(w[mn])
            pub = publicavel(pb, ep_b, nk_b) and publicavel(pn, ep_n, nk_n)
            linhas.append({"desfecho": nome, "uf": uf, "n_branca": int(mb.sum()), "n_negra": int(mn.sum()),
                           "nkish_branca": nk_b, "nkish_negra": nk_n, "nivel_branca": pb, "ep_branca": ep_b,
                           "nivel_negra": pn, "ep_negra": ep_n, "delta0": d0, "ep_delta0": ep0,
                           "delta_cond": float(beta[0]), "ep_delta_cond": epc, "R": float(beta[0] / d0),
                           "publicavel": pub})
            guardado[(nome, uf)] = (X, y, w, float(beta[0]))
    return pd.DataFrame(linhas), guardado


# ===================================================================================================== #
# (iv) lado a lado
# ===================================================================================================== #
def lado_a_lado(res: pd.DataFrame, esc: pd.DataFrame, dlt: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    base = res.merge(esc, on="uf", how="outer")
    larga = base.copy()
    for nome, sufixo in (("médio completo", "medio"), ("superior completo", "superior")):
        x = dlt[dlt["desfecho"] == nome].set_index("uf")[["delta0", "delta_cond", "ep_delta_cond", "publicavel"]]
        larga = larga.join(x.add_suffix(f"_{sufixo}"), on="uf")
    corr = []
    for sufixo in ("medio", "superior"):
        ok = larga[f"publicavel_{sufixo}"].astype(bool)
        for ind in ("D_res_menos_aleatorio", "D_esc"):
            rho = stats.spearmanr(larga.loc[ok, ind], larga.loc[ok, f"delta_cond_{sufixo}"]).statistic
            corr.append({"desfecho": sufixo, "indice": ind, "ufs": int(ok.sum()), "spearman": float(rho)})
    return larga, pd.DataFrame(corr)


def main() -> None:
    res = residencial()
    print("residencial ok", flush=True)
    esc = escolar()
    print("escolar ok", flush=True)
    dlt, _ = delta_uf(micro())
    print("pnadc ok", flush=True)
    larga, corr = lado_a_lado(res, esc, dlt)
    res.to_csv(out("residencial.csv"), index=False, encoding="utf-8")
    esc.to_csv(out("escolar.csv"), index=False, encoding="utf-8")
    dlt.to_csv(out("delta_uf.csv"), index=False, encoding="utf-8")
    larga.to_csv(out("lado_a_lado.csv"), index=False, encoding="utf-8")
    corr.to_csv(out("spearman.csv"), index=False, encoding="utf-8")
    print(corr.to_string(index=False))


if __name__ == "__main__":
    main()
