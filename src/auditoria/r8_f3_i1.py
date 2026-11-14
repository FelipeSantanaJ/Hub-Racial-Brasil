"""Rumo ao 8, Fase 3, R8.3.4: I1 pelo critério pré-registrado, correlação disatenuada e cortes de renda
(docs/studies/R8.3.4/ficha.md).

- Critério do I1 (inalterado): H1 refutada se |diferença Brasil| > 10 p.p. ou correlação entre UFs < 0,6.
- Correlação (Pearson, Spearman) entre UFs do hiato Branca × Negra (razão − 1, %) do `i1_censo_pnadc` publicado.
- Disatenuada: r* = r / √(λ_C λ_P), λ_f = 1 − média_UF(EP²) / Var_UF(hiato) (variância amostral, gl = 26).
- Cortes, c ∈ {10, 20, 30, 50} mil, Brasil: **exclusão** (só renda ≤ c; é a que reproduz a Passada B, Desvio 29) e
  truncamento (renda > c vira c; a leitura pré-registrada), lado a lado.

Uso:
    python -m src.auditoria.r8_f3_i1
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria.r8_f3_ppml import REPO_ROOT, SAIDA, Z95
from src.inference import multiplicidade
from src.processing.bloco_integracao import _censo_i1, _estatisticas, _pnadc_i1

CORTES = [10_000, 20_000, 30_000, 50_000]
MEDIDA = "Branca × Negra: razão das médias − 1 (%)"
LIMIAR_R, LIMIAR_DIF, LIMIAR_H5 = 0.6, 10.0, 5.0


def correlacoes() -> dict:
    t = pd.read_parquet(REPO_ROOT / "data" / "processed" / "i1_censo_pnadc.parquet")
    x = t[(t["especificacao"] == "principal") & (t["medida"] == MEDIDA)
          & t["fonte"].isin(["Censo 2022", "PNADC 2022T3"])]
    br = x[x["uf"].astype(str) == "Brasil"].set_index("fonte")
    x = x[x["uf"].astype(str) != "Brasil"]
    est = x.pivot_table(index="uf", columns="fonte", values="estimativa")
    ep = x.pivot_table(index="uf", columns="fonte", values="ep")
    c, p = est["Censo 2022"].to_numpy(), est["PNADC 2022T3"].to_numpy()
    r = float(np.corrcoef(c, p)[0, 1])
    lam = {f: float(1 - np.mean(ep[f].to_numpy() ** 2) / np.var(est[f].to_numpy(), ddof=1)) for f in est.columns}
    dif = float(br.loc["Censo 2022", "estimativa"] - br.loc["PNADC 2022T3", "estimativa"])
    ep_dif = float(np.hypot(br.loc["Censo 2022", "ep"], br.loc["PNADC 2022T3", "ep"]))
    est.join(ep, rsuffix="_ep").to_csv(SAIDA / "r8_f3_i1_ufs.csv")
    return {"n_ufs": len(est), "pearson": r, "spearman": float(pd.Series(c).rank().corr(pd.Series(p).rank())),
            "lambda_censo": lam["Censo 2022"], "lambda_pnadc": lam["PNADC 2022T3"],
            "disatenuada": r / np.sqrt(lam["Censo 2022"] * lam["PNADC 2022T3"]),
            "brasil_censo": float(br.loc["Censo 2022", "estimativa"]), "brasil_pnadc": float(br.loc["PNADC 2022T3", "estimativa"]),
            "dif_brasil": dif, "ep_dif_brasil": ep_dif,
            # menor diferença detectável a 5% bilateral com 80% de poder
            "emd_dif_brasil": float((Z95 + stats.norm.ppf(0.80)) * ep_dif)}


def cortes() -> pd.DataFrame:
    linhas = []
    for fonte, df in (("Censo 2022", _censo_i1()), ("PNADC 2022T3", _pnadc_i1())):
        cl = (df["uf"].to_numpy(np.int64) * 10_000_000_000 + df["dom"].to_numpy(np.int64)) if fonte.startswith("Censo") \
            else df["dom"].to_numpy(np.int64)
        est = df["uf"].to_numpy(np.int64) if fonte.startswith("Censo") else df["estrato"].to_numpy(np.int64)
        raca, w = df["raca"].to_numpy(np.int8), df["w"].to_numpy(float)
        renda = np.nan_to_num(df["renda"].to_numpy(float))
        ok = df["ocup_renda"].fillna(False).to_numpy(bool)
        for modo in ("exclusão", "truncamento"):
            for c in [None, *CORTES]:
                if c is None and modo == "truncamento":
                    continue
                y, m = renda, ok
                if c is not None:
                    y, m = (renda, ok & (renda <= c)) if modo == "exclusão" else (np.minimum(renda, c), ok)
                h = next(r for r in _estatisticas(raca, w, y, m, cl, est) if r["medida"] == MEDIDA)
                linhas.append({"fonte": fonte, "modo": "—" if c is None else modo,
                               "corte": "sem corte" if c is None else f"R$ {c // 1000} mil",
                               "hiato": h["estimativa"], "ep": h["ep"]})
        print(f"  cortes {fonte}: ok", flush=True)
        del df
    t = pd.DataFrame(linhas)
    piv = t.pivot(index=["modo", "corte"], columns="fonte", values=["hiato", "ep"])
    out = pd.DataFrame({"censo": piv[("hiato", "Censo 2022")], "pnadc": piv[("hiato", "PNADC 2022T3")],
                        "ep_censo": piv[("ep", "Censo 2022")], "ep_pnadc": piv[("ep", "PNADC 2022T3")]}).reset_index()
    out["dif"] = out["censo"] - out["pnadc"]
    out["ep_dif"] = np.hypot(out["ep_censo"], out["ep_pnadc"])
    out["ic_inferior"], out["ic_superior"] = out["dif"] - Z95 * out["ep_dif"], out["dif"] + Z95 * out["ep_dif"]
    out["p_valor"] = 2 * stats.norm.sf(np.abs(out["dif"] / out["ep_dif"]))
    fam = out["modo"] == "exclusão"
    return pd.concat([multiplicidade.adicionar_fdr(out[fam], None), out[~fam]]).sort_index()


def main() -> None:
    cor = correlacoes()
    print(json.dumps(cor, indent=1), flush=True)
    ct = cortes()
    ct.to_csv(SAIDA / "r8_f3_i1_cortes.csv", index=False)
    print(ct.round(3).to_string(), flush=True)
    dec = {**cor,
           "H1_do_I1": "refutada pelo critério" if (abs(cor["dif_brasil"]) > LIMIAR_DIF or cor["pearson"] < LIMIAR_R)
           else "não refutada pelo critério",
           "motivo": ("correlação < 0,6" if cor["pearson"] < LIMIAR_R else "") +
                     (" e " if cor["pearson"] < LIMIAR_R and abs(cor["dif_brasil"]) > LIMIAR_DIF else "") +
                     ("|diferença Brasil| > 10 p.p." if abs(cor["dif_brasil"]) > LIMIAR_DIF else ""),
           "H5": "refutada" if (ct.loc[ct["modo"] == "exclusão", "dif"].abs() > LIMIAR_H5).any() else "não refutada",
           "H5_truncamento": "refutada" if (ct.loc[ct["modo"] == "truncamento", "dif"].abs() > LIMIAR_H5).any()
           else "não refutada"}
    (SAIDA / "r8_f3_i1_decisao.json").write_text(json.dumps(dec, indent=1, ensure_ascii=False), encoding="utf-8")
    print(dec["H1_do_I1"], dec["motivo"], "| H5:", dec["H5"], flush=True)


if __name__ == "__main__":
    main()
