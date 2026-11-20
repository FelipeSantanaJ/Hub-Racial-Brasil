"""Fase 6 (Rumo ao 8): verificação independente do HB3 (§5 e §13 da ficha).

Caminho distinto do `r8_f6_hb3.py`: leitura dos .txt por fatia de posição do dicionário (sem `read_fwf`), base
montada de novo, médias em DuckDB SQL, PPML pelo statsmodels (GLM Poisson, `var_weights`), OLS por `lstsq`, EP pelo
jacobiano numérico das equações de estimação empilhadas e agregação estrato/UPA em pandas.
(1) razão Branca ÷ Negra da H3.4 (principal, 5% a.a.) × `h34_riqueza_imobiliaria.parquet`, 1e-9;
(2) G PPML e (3) G log por SQL, 1e-9; (4) R PPML por statsmodels, 1e-9; (5) R log por lstsq, 1e-9;
(6) EP de R nas duas escalas por jacobiano numérico, 1e-6.
Saída: docs/auditoria/r8_f6_verif_hb3.csv.

Uso: .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_hb3_verif
"""
from __future__ import annotations

import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.ingestion.externos_educacao import DESTINO as PQ

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"
ZIP = RAIZ / "data" / "raw" / "externos" / "pof_2017_18" / "Dados_20230713.zip"
SAIDA = AUD / "r8_f6_verif_hb3.csv"
# (início 1-based, tamanho) lidos do dicionário da POF
POS_DOM = {"UF": (1, 2), "ESTRATO": (3, 4), "SIT": (7, 1), "UPA": (8, 9), "DOM": (17, 2), "V0202": (20, 1),
           "V0205": (23, 2), "V0206": (25, 1), "V0207": (26, 1), "V02111": (34, 2), "V0212": (38, 1),
           "V0217": (47, 1), "PESO_FINAL": (65, 14)}
POS_ALU = {"UPA": (8, 9), "DOM": (17, 2), "V8000_DEFLA": (57, 10)}


def fatiar(membro: str, pos: dict) -> pd.DataFrame:
    with zipfile.ZipFile(ZIP) as z:
        linhas = z.read(membro).decode("latin-1").splitlines()
    return pd.DataFrame({k: [ln[i - 1:i - 1 + t].strip() for ln in linhas] for k, (i, t) in pos.items()})


def montar() -> tuple[pd.DataFrame, pd.DataFrame]:
    dom = fatiar("DOMICILIO.txt", POS_DOM)
    alu = fatiar("ALUGUEL_ESTIMADO.txt", POS_ALU)
    alu["v"] = pd.to_numeric(alu["V8000_DEFLA"], errors="coerce").fillna(0.0)
    alu = alu.groupby(["UPA", "DOM"], as_index=False)["v"].sum()
    mor = pd.read_parquet(PQ / "pof_morador.parquet", columns=["COD_UPA", "NUM_DOM", "NUM_UC", "V0306", "V0405",
                                                               "PESO_FINAL"])
    mor = mor.rename(columns={"COD_UPA": "UPA", "NUM_DOM": "DOM"})
    for c in ("UPA", "DOM", "NUM_UC", "V0306", "V0405"):
        mor[c] = mor[c].astype(str).str.strip()
    return dom.merge(alu, on=["UPA", "DOM"], how="left"), mor


def h34_razao(dom: pd.DataFrame, mor: pd.DataFrame) -> float:
    m = mor.merge(dom[["UPA", "DOM", "V0217", "v"]], on=["UPA", "DOM"], how="left")
    m["mor"] = m.groupby(["UPA", "DOM"])["UPA"].transform("size")
    m["g"] = m["V0405"].map({"1": "B", "2": "N", "4": "N"})
    m = m[m["g"].notna()]
    prop = (m["V0217"] == "1") & m["v"].notna()
    y = np.where(prop, 12 * m["v"].fillna(0) / m["mor"], 0.0) / 0.05
    w = pd.to_numeric(m["PESO_FINAL"]).to_numpy(float)
    mb = np.sum((w * y)[m["g"] == "B"]) / w[m["g"] == "B"].sum()
    mn = np.sum((w * y)[m["g"] == "N"]) / w[m["g"] == "N"].sum()
    return float(mb / mn)


def populacao(dom: pd.DataFrame, mor: pd.DataFrame) -> pd.DataFrame:
    pr = mor[(pd.to_numeric(mor["NUM_UC"]) == 1) & (pd.to_numeric(mor["V0306"]) == 1)].drop_duplicates(["UPA", "DOM"])
    d = dom.merge(pr[["UPA", "DOM", "V0405"]], on=["UPA", "DOM"], how="inner")
    d["g"] = d["V0405"].map({"1": "B", "2": "N", "4": "N"})
    d = d[(d["V0217"] == "1") & (d["v"] > 0) & d["g"].notna()].copy()
    d["c5"], d["c6"] = pd.to_numeric(d["V0205"]), pd.to_numeric(d["V0206"])
    d = d[d[["c5", "c6"]].notna().all(axis=1)].reset_index(drop=True)
    d["w"] = d["PESO_FINAL"].astype(float)
    d["x1"] = (d["V0207"] == "1").astype(float)
    d["x2"] = (d["V0212"] == "1").astype(float)
    d["x3"] = (pd.to_numeric(d["V02111"]) >= 1).astype(float)
    d["x4"] = (d["V0202"] == "1").astype(float)
    d["cel"] = d["UF"] + "_" + d["SIT"]
    return d


def desenho(d: pd.DataFrame) -> np.ndarray:
    ref = d.loc[d["g"] == "B", "cel"].value_counts().index[0]
    dum = pd.get_dummies(d["cel"], dtype=float).drop(columns=ref)
    return np.column_stack([np.ones(len(d)), d[["x1", "x2", "x3", "x4", "c5", "c6"]].to_numpy(float), dum.to_numpy()])


def ep_pandas(z: np.ndarray, est, upa) -> float:
    t = pd.DataFrame({"h": est, "j": upa, "z": z}).groupby(["h", "j"])["z"].sum().reset_index()
    nh = t.groupby("h")["z"].transform("size")
    mh = t.groupby("h")["z"].transform("mean")
    dev = np.where(nh > 1, t["z"] - mh, t["z"] - t["z"].mean())
    f = np.where(nh > 1, nh / (nh - 1).clip(lower=1), 1.0)
    return float(np.sqrt(np.sum(f * dev ** 2)))


def ep_numerico(X, y, w, dB, dN, escala: str, theta: np.ndarray, est, upa) -> float:
    """θ = (β, a_B, a_N, a_c); ψ_i(θ) empilhado; z_i = −ψ_i·J⁻ᵀ; gradiente de R(θ) numérico."""
    k = X.shape[1]
    yy = y if escala == "PPML" else np.log(y)

    def psi(t):
        b, aB, aN, ac = t[:k], t[k], t[k + 1], t[k + 2]
        f = np.exp(X @ b) if escala == "PPML" else X @ b
        return np.column_stack([np.where(dB, w * (yy - f), 0.0)[:, None] * X,
                                np.where(dB, w * (yy - aB), 0.0), np.where(dN, w * (yy - aN), 0.0),
                                np.where(dN, w * (f - ac), 0.0)])

    def R(t):
        aB, aN, ac = t[k], t[k + 1], t[k + 2]
        return np.log(ac / aN) / np.log(aB / aN) if escala == "PPML" else (ac - aN) / (aB - aN)

    J = np.empty((k + 3, k + 3))
    for j in range(k + 3):
        h = 1e-6 * max(1.0, abs(theta[j]))
        e = np.zeros(k + 3)
        e[j] = h
        J[:, j] = (psi(theta + e).sum(axis=0) - psi(theta - e).sum(axis=0)) / (2 * h)
    grad = np.empty(k + 3)
    for j in range(k + 3):
        h = 1e-6 * max(1.0, abs(theta[j]))
        e = np.zeros(k + 3)
        e[j] = h
        grad[j] = (R(theta + e) - R(theta - e)) / (2 * h)
    Z = -psi(theta) @ np.linalg.inv(J).T
    return ep_pandas(Z @ grad, est, upa)


def main() -> None:
    dom, mor = montar()
    pub = pd.read_csv(AUD / "r8_f6_hb3_resultados.csv")
    pub = pub[pub["especificacao"].str.startswith("principal")].set_index(["escala", "medida"])
    h34 = pd.read_parquet(RAIZ / "data" / "processed" / "h34_riqueza_imobiliaria.parquet")
    h = h34[(h34["especificacao"] == "principal: própria já paga") & (h34["cap_rate"] == "5% a.a.")
            & (h34["raca"] == "Branca ÷ Negra") & (h34["medida"] == "razão das riquezas imobiliárias médias")]
    lin = [{"numero": "H3.4 razão Branca ÷ Negra (principal, 5% a.a.)", "tipo": "pontual",
            "publicado": float(h["estimativa"].iloc[0]), "independente": h34_razao(dom, mor), "tolerancia": 1e-9}]

    d = populacao(dom, mor)
    con = duckdb.connect()
    con.register("d", d[["g", "w", "v"]])
    s = con.execute("""select g, sum(w*v)/sum(w) as ma, sum(w*ln(v))/sum(w) as mg from d group by g""").df()
    s = s.set_index("g")
    G_a, G_g = float(np.log(s.loc["B", "ma"] / s.loc["N", "ma"])), float(s.loc["B", "mg"] - s.loc["N", "mg"])
    RP = "R = parte entre domicílios de X igual ÷ hiato"
    lin += [{"numero": "HB3 G PPML ln(m_B/m_N)", "tipo": "pontual", "publicado": pub.loc[("PPML", "hiato bruto (ln m_B/m_N)"), "estimativa"],
             "independente": G_a, "tolerancia": 1e-9},
            {"numero": "HB3 G log (ȳ_B − ȳ_N)", "tipo": "pontual",
             "publicado": pub.loc[("log-OLS", "hiato bruto (ȳ_B − ȳ_N, log-pontos)"), "estimativa"],
             "independente": G_g, "tolerancia": 1e-9}]

    X = desenho(d)
    y, w = d["v"].to_numpy(float), d["w"].to_numpy(float)
    dB, dN = (d["g"] == "B").to_numpy(), (d["g"] == "N").to_numpy()
    glm = sm.GLM(y[dB], X[dB], family=sm.families.Poisson(), var_weights=w[dB]).fit(tol=1e-14, maxiter=1000)
    mc = float(np.sum(w[dN] * glm.predict(X[dN])) / w[dN].sum())
    mB, mN = s.loc["B", "ma"], s.loc["N", "ma"]
    R_a = float(np.log(mc / mN) / np.log(mB / mN))
    sw = np.sqrt(w[dB])
    bL = np.linalg.lstsq(X[dB] * sw[:, None], np.log(y[dB]) * sw, rcond=None)[0]
    c = float(np.sum(w[dN] * (X[dN] @ bL)) / w[dN].sum())
    yB, yN = s.loc["B", "mg"], s.loc["N", "mg"]
    R_g = float((c - yN) / (yB - yN))
    lin += [{"numero": "HB3 R PPML (statsmodels GLM)", "tipo": "pontual", "publicado": pub.loc[("PPML", RP), "estimativa"],
             "independente": R_a, "tolerancia": 1e-9},
            {"numero": "HB3 R log (lstsq)", "tipo": "pontual", "publicado": pub.loc[("log-OLS", RP), "estimativa"],
             "independente": R_g, "tolerancia": 1e-9}]
    est, upa = d["ESTRATO"].to_numpy(), d["UPA"].to_numpy()
    for esc, beta, a in (("PPML", np.asarray(glm.params), (mB, mN, mc)), ("log-OLS", bL, (yB, yN, c))):
        ep = ep_numerico(X, y, w, dB, dN, esc, np.concatenate([beta, a]), est, upa)
        lin.append({"numero": f"HB3 EP de R {esc} (jacobiano numérico)", "tipo": "EP",
                    "publicado": pub.loc[(esc, RP), "ep"], "independente": ep, "tolerancia": 1e-6})
    out = pd.DataFrame(lin)
    out.insert(0, "ficha", "HB3")
    out["dif"] = (out["publicado"] - out["independente"]).abs()
    out["resultado"] = np.where(out["dif"] <= out["tolerancia"], "ok", "DIVERGE")
    out.to_csv(SAIDA, index=False, encoding="utf-8")
    print(out.to_string(index=False))
    print("n B/N:", int(dB.sum()), int(dN.sum()))


if __name__ == "__main__":
    main()
