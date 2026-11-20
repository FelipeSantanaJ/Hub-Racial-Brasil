"""Fase 6 (Rumo ao 8): ficha HB3 — valor da moradia própria (POF 2017–18) e condição física do domicílio.

Leituras fixadas na §13 da ficha (antes de rodar). Domicílios próprios já pagos (`V0217` = 1) com aluguel estimado
> 0; raça da pessoa de referência da UC 1. Oaxaca–Blinder com coeficientes dos brancos nas duas escalas:
- PPML: R_a = ln(m_c / m_N) ÷ ln(m_B / m_N), m_c = média de exp(x·β_B) nos negros;
- log-OLS: R_g = (x̄_N·β_B − ȳ_N) ÷ (ȳ_B − ȳ_N), y = ln(valor).
EP por linearização de Taylor (influência analítica; estrato/UPA) e, ao lado, bootstrap de Rao–Wu (500 réplicas).
Sensibilidade: `V0217` ∈ {1, 2}. Saídas: docs/auditoria/r8_f6_hb3_*.csv e r8_f6_hb3_decisao.json.

Uso: .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_hb3
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from src.inference import variancia
from src.ingestion.externos_educacao import DESTINO as PQ
from src.processing.bloco_integracao import ALU_N, ALU_W, DOM_N, DOM_W, _fwf

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"
B_REP, SEMENTE = 500, 20261120
Z = 1.959963984540054
FATOR_EMD = 2.80
CHAVE = ["COD_UPA", "NUM_DOM"]
RACA = {"1": "Branca", "2": "Preta", "4": "Parda", "5": "Indígena", "3": "Amarela"}
X_NOMES = ["agua_rede", "esgoto_adequado", "banheiro", "parede_revestida", "comodos", "dormitorios"]
ESPEC = {"principal: própria já paga": ["1"], "sensibilidade: própria, paga ou pagando": ["1", "2"]}


def base() -> tuple[pd.DataFrame, dict]:
    """Uma linha por domicílio: valor, raça da pessoa de referência da UC 1, X, desenho."""
    dom = _fwf("DOMICILIO.txt", DOM_W, DOM_N)
    alu = _fwf("ALUGUEL_ESTIMADO.txt", ALU_W, ALU_N)
    alu["valor"] = pd.to_numeric(alu["V8000_DEFLA"], errors="coerce")
    alu = alu.groupby(CHAVE, as_index=False)["valor"].sum(min_count=1)
    mor = pd.read_parquet(PQ / "pof_morador.parquet", columns=CHAVE + ["NUM_UC", "V0306", "V0405"])
    for c in ("NUM_UC", "V0306", "V0405"):
        mor[c] = mor[c].astype("string").str.strip()
    mor["V0306"] = mor["V0306"].str.zfill(2)                       # parquet guarda sem zero à esquerda
    if not mor["V0306"].isin(["01"]).any():
        raise SystemExit("V0306 sem o código '01' — conferir leitura (desvio)")
    n_uc = mor.groupby(CHAVE)["NUM_UC"].nunique().rename("n_uc").reset_index()
    pr = mor[(mor["NUM_UC"] == "1") & (mor["V0306"] == "01")].drop_duplicates(CHAVE)[CHAVE + ["V0405"]]
    d = dom.merge(alu, on=CHAVE, how="left").merge(pr, on=CHAVE, how="left").merge(n_uc, on=CHAVE, how="left")
    d["raca"] = d["V0405"].map(RACA)
    d["grupo"] = d["raca"].replace({"Preta": "Negra", "Parda": "Negra"})
    d["w"] = pd.to_numeric(d["PESO_FINAL"]).astype(float)
    num = {c: pd.to_numeric(d[c], errors="coerce") for c in ("V0205", "V0206", "V02111")}
    d["agua_rede"] = (d["V0207"] == "1").astype(float)
    d["esgoto_adequado"] = (d["V0212"] == "1").astype(float)          # branco (sem banheiro/sanitário) = 0
    d["banheiro"] = (num["V02111"] >= 1).astype(float)
    d["parede_revestida"] = (d["V0202"] == "1").astype(float)
    d["comodos"], d["dormitorios"] = num["V0205"], num["V0206"]
    d["celula"] = d["UF"].astype(str) + "_" + d["TIPO_SITUACAO_REG"].astype(str)
    cont = {"domicilios": int(len(d)), "domicilios_mais_de_uma_uc": int((d["n_uc"] > 1).sum()),
            "sem_pessoa_referencia_uc1": int(d["V0405"].isna().sum()),
            "amarela_fora": int((d["raca"] == "Amarela").sum()),
            "x_faltante": int(d[["comodos", "dormitorios"]].isna().any(axis=1).sum() + num["V02111"].isna().sum())}
    return d, cont


def populacao(d: pd.DataFrame, codigos: list[str]) -> pd.DataFrame:
    p = d[d["V0217"].isin(codigos) & (d["valor"] > 0) & d["grupo"].isin(["Branca", "Negra", "Indígena"])
          & d[["comodos", "dormitorios"]].notna().all(axis=1)].reset_index(drop=True)
    return p


def matriz(p: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    """[1, X, dummies UF × situação]; referência = célula com mais domicílios brancos; célula sem branco → para."""
    br = p[p["grupo"] == "Branca"]
    sem = sorted(set(p["celula"]) - set(br["celula"]))
    if sem:
        raise SystemExit(f"células UF × situação sem domicílio branco: {sem} — desvio (§13)")
    ref = br["celula"].value_counts().index[0]
    cels = sorted(set(p["celula"]) - {ref})
    D = np.column_stack([(p["celula"] == c).to_numpy(float) for c in cels])
    X = np.column_stack([np.ones(len(p)), p[X_NOMES].to_numpy(float), D])
    return X, ["const"] + X_NOMES + [f"cel_{c}" for c in cels]


def ppml(X: np.ndarray, y: np.ndarray, w: np.ndarray, tol: float = 1e-13) -> np.ndarray:
    b = np.zeros(X.shape[1])
    b[0] = np.log(np.sum(w * y) / np.sum(w))
    for _ in range(500):
        mu = np.exp(X @ b)
        H = (X * (w * mu)[:, None]).T @ X
        passo = np.linalg.solve(H, X.T @ (w * (y - mu)))
        b = b + passo
        if np.max(np.abs(passo)) < tol:
            return b
    raise RuntimeError("PPML não convergiu")


def ols(X: np.ndarray, y: np.ndarray, w: np.ndarray) -> np.ndarray:
    return np.linalg.solve((X * w[:, None]).T @ X, X.T @ (w * y))


def media(y, w, d) -> float:
    return float(np.sum(w[d] * y[d]) / np.sum(w[d]))


def decompor(X, y, w, dB, dN) -> dict:
    """Pontos e variáveis linearizadas (z, com peso) de G e R nas duas escalas."""
    WB, WN = w[dB].sum(), w[dN].sum()
    out = {}
    # PPML (razão das médias aritméticas)
    bP = ppml(X[dB], y[dB], w[dB])
    mu = np.exp(X @ bP)
    mB, mN, mc = media(y, w, dB), media(y, w, dN), media(mu, w, dN)
    H = (X[dB] * (w[dB] * mu[dB])[:, None]).T @ X[dB]
    psi = np.where(dB, w * (y - mu), 0.0)[:, None] * X
    IF = np.linalg.solve(H, psi.T).T
    g = (X[dN] * (w[dN] * mu[dN])[:, None]).sum(axis=0) / WN
    zB = np.where(dB, w * (y - mB) / WB, 0.0)
    zN = np.where(dN, w * (y - mN) / WN, 0.0)
    zc = np.where(dN, w * (mu - mc) / WN, 0.0) + IF @ g
    G = np.log(mB / mN)
    num = np.log(mc / mN)
    R = num / G
    out["PPML"] = {"G": G, "R": R, "m_B": mB, "m_N": mN, "m_c": mc, "beta": bP,
                   "zG": zB / mB - zN / mN,
                   "zR": -num / G ** 2 / mB * zB + zc / (mc * G) - (1 - R) / (G * mN) * zN}
    # log-OLS (média geométrica)
    ly = np.log(y)
    bL = ols(X[dB], ly[dB], w[dB])
    xb = X @ bL
    yB, yN, c = media(ly, w, dB), media(ly, w, dN), media(xb, w, dN)
    A = (X[dB] * w[dB][:, None]).T @ X[dB]
    psi = np.where(dB, w * (ly - xb), 0.0)[:, None] * X
    IF = np.linalg.solve(A, psi.T).T
    xbarN = (X[dN] * w[dN][:, None]).sum(axis=0) / WN
    zB = np.where(dB, w * (ly - yB) / WB, 0.0)
    zN = np.where(dN, w * (ly - yN) / WN, 0.0)
    zc = np.where(dN, w * (xb - c) / WN, 0.0) + IF @ xbarN
    G = yB - yN
    num = c - yN
    R = num / G
    out["log-OLS"] = {"G": G, "R": R, "m_B": yB, "m_N": yN, "m_c": c, "beta": bL,
                      "zG": zB - zN, "zR": -num / G ** 2 * zB + zc / G - (1 - R) / G * zN}
    return out


def multiplicadores_rao_wu(upa, est, n_boot: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Fatores por UPA (n_boot × J) e o código da UPA de cada linha. Estratos com 1 UPA ficam fixos."""
    upa_cod, est_da_upa, n_est = variancia._codigos_upa_estrato(upa, est)
    J = len(est_da_upa)
    n_h = np.bincount(est_da_upa, minlength=n_est)
    ordem = np.argsort(est_da_upa, kind="stable")
    inicio = np.concatenate([[0], np.cumsum(n_h)[:-1]])
    sorteio = np.repeat(np.arange(n_est), np.maximum(n_h - 1, 0))
    fator = np.where(n_h > 1, n_h / np.maximum(n_h - 1, 1), 1.0)[est_da_upa]
    fixas = n_h[est_da_upa] == 1
    rng = np.random.default_rng(seed)
    A = np.empty((n_boot, J))
    for b in range(n_boot):
        pos = inicio[sorteio] + np.floor(rng.random(len(sorteio)) * n_h[sorteio]).astype(int)
        mult = np.bincount(ordem[pos], minlength=J).astype(float)
        A[b] = np.where(fixas, 1.0, mult * fator)
    return A, upa_cod


def n_kish(w) -> float:
    return float(w.sum() ** 2 / np.sum(w ** 2))


def rodar_espec(esp: str, p: pd.DataFrame) -> tuple[list[dict], list[dict], dict]:
    X, nomes = matriz(p)
    y, w = p["valor"].to_numpy(float), p["w"].to_numpy(float)
    upa, est = p["COD_UPA"].to_numpy(), p["ESTRATO_POF"].to_numpy()
    dB, dN = (p["grupo"] == "Branca").to_numpy(), (p["grupo"] == "Negra").to_numpy()
    dec = decompor(X, y, w, dB, dN)
    A, ucod = multiplicadores_rao_wu(upa, est, B_REP, SEMENTE)
    reps = {e: {"G": np.full(B_REP, np.nan), "R": np.full(B_REP, np.nan)} for e in dec}
    cel_b = pd.factorize(p["celula"])[0]
    descartadas = 0
    for b in range(B_REP):
        wr = w * A[b][ucod]
        ok = wr > 0
        if np.any(np.bincount(cel_b[ok & dB], minlength=cel_b.max() + 1) == 0):
            descartadas += 1          # célula sem branco na réplica: β da célula não identificado
            continue
        db = decompor(X[ok], y[ok], wr[ok], dB[ok], dN[ok])
        for e in dec:
            reps[e]["G"][b], reps[e]["R"][b] = db[e]["G"], db[e]["R"]
    linhas = []
    for e, v in dec.items():
        for med in ("G", "R"):
            ep = float(np.sqrt(max(variancia.variancia_linearizada(v["z" + med], upa, est)[0], 0.0)))
            linhas.append({"especificacao": esp, "escala": e,
                           "medida": "hiato bruto (ln m_B/m_N)" if (med == "G" and e == "PPML") else
                           ("hiato bruto (ȳ_B − ȳ_N, log-pontos)" if med == "G" else
                            "R = parte entre domicílios de X igual ÷ hiato"),
                           "estimativa": float(v[med]), "ep": ep, "ic_inferior": float(v[med]) - Z * ep,
                           "ic_superior": float(v[med]) + Z * ep, "ep_rao_wu": float(np.nanstd(reps[e][med], ddof=1)),
                           "emd": FATOR_EMD * ep if med == "R" else np.nan,
                           "p_vs_meio": float(2 * norm.sf(abs((v[med] - 0.5) / ep))) if med == "R" else np.nan,
                           "m_B": v["m_B"], "m_N": v["m_N"], "m_c": v["m_c"]})
    coef = [{"especificacao": esp, "escala": e, "variavel": n, "beta_branco": float(b)}
            for e, v in dec.items() for n, b in zip(nomes, v["beta"])]
    info = {"n_B": int(dB.sum()), "n_N": int(dN.sum()), "n_kish_B": n_kish(w[dB]), "n_kish_N": n_kish(w[dN]),
            "k": int(X.shape[1]), "rao_wu_descartadas": descartadas}
    return linhas, coef, info


def descritivo(esp: str, p: pd.DataFrame) -> list[dict]:
    out = []
    y, w = p["valor"].to_numpy(float), p["w"].to_numpy(float)
    upa, est = p["COD_UPA"].to_numpy(), p["ESTRATO_POF"].to_numpy()
    for g, d in (("Branca", p["grupo"] == "Branca"), ("Negra", p["grupo"] == "Negra"), ("Preta", p["raca"] == "Preta"),
                 ("Parda", p["raca"] == "Parda"), ("Indígena", p["grupo"] == "Indígena")):
        d = d.to_numpy()
        nk = n_kish(w[d]) if d.any() else 0.0
        for nome, v in [("valor médio (aluguel estimado, R$ jan/2018)", y), ("média de ln(valor)", np.log(y))] + \
                [(x, p[x].to_numpy(float)) for x in X_NOMES]:
            z, mm = variancia.influencia_media(v, w, d)
            ep = float(np.sqrt(max(variancia.variancia_linearizada(z, upa, est)[0], 0.0)))
            out.append({"especificacao": esp, "grupo": g, "medida": nome, "estimativa": mm, "ep": ep,
                        "n": int(d.sum()), "n_kish": nk, "publicavel": nk >= 30})
    return out


def main() -> None:
    d, cont = base()
    linhas, coefs, desc, infos = [], [], [], {}
    for esp, cod in ESPEC.items():
        p = populacao(d, cod)
        lin, coef, info = rodar_espec(esp, p)
        linhas += lin
        coefs += coef
        desc += descritivo(esp, p)
        infos[esp] = info
        print(esp, info, flush=True)
    res = pd.DataFrame(linhas)
    fam = res["especificacao"].str.startswith("principal") & res["medida"].str.startswith("R =")
    p = res.loc[fam, "p_vs_meio"].to_numpy()
    ordem = np.argsort(p)
    adj = np.minimum.accumulate((p[ordem] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    pbh = np.empty_like(p)
    pbh[ordem] = np.minimum(adj, 1.0)
    res["p_bh"] = np.nan
    res.loc[fam, "p_bh"] = pbh

    def classe(r) -> str:
        if r["ic_superior"] < 0.5 and (np.isnan(r["p_bh"]) or r["p_bh"] <= 0.05):
            return "a maior parte acompanha as condições e a localização"
        if r["ic_inferior"] > 0.5 and (np.isnan(r["p_bh"]) or r["p_bh"] <= 0.05):
            return "a maior parte fica entre domicílios de condições iguais"
        return "indeterminado"

    res["classe"] = [classe(r) if r["medida"].startswith("R =") else "" for _, r in res.iterrows()]
    res.to_csv(AUD / "r8_f6_hb3_resultados.csv", index=False)
    pd.DataFrame(coefs).to_csv(AUD / "r8_f6_hb3_coeficientes.csv", index=False)
    pd.DataFrame(desc).to_csv(AUD / "r8_f6_hb3_descritivo.csv", index=False)
    pr = res[fam].set_index("escala")
    hip = {"H1": "não refutada" if all(pr["ic_superior"] < 0.5) else ("refutada" if any(pr["ic_inferior"] > 0.5) else "indeterminada"),
           "H2": "não refutada" if all(pr["ic_inferior"] > 0.5) else ("refutada" if any(pr["ic_superior"] < 0.5) else "indeterminada")}
    dec = {"contagens": cont, "amostras": infos, "classe": pr["classe"].to_dict(), "hipoteses": hip,
           "R": pr["estimativa"].to_dict(), "concordam": bool(pr["classe"].nunique() == 1)}
    (AUD / "r8_f6_hb3_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(dec, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
