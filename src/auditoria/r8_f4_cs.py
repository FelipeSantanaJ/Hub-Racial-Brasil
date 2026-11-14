"""Rumo ao 8, Fase 4, R8.4.4: G1 escalonado (Callaway–Sant'Anna) como co-principal (docs/studies/R8.4.4/ficha.md).

- Coorte = primeiro ano com reserva étnica ≥ 5% (`painel_g1`), 157 públicas do painel balanceado.
- ATT(g, t) com base média pré-adoção (g−3 a g−1 disponíveis; co-principal) e g−1 (publicada); controles "ainda não"
  (co-principal) e "nunca"; desfechos Y1, Y1b, Y1c, Y3; bootstrap por instituição (999, semente do G1), mesmas
  reamostragens para os quatro desfechos.
- Regra C3 no agregado pós (t ≥ g, até 2019) co-principal; H1 = mesma saída que a R8.4.1.
- Pré-tendência: e ∈ {−4, −3, −2} (base g−1), Wald conjunto com a covariância bootstrap.
- H3 (efeito transitório): máximo do ATT por e em e ∈ {1, 2, 3} e IC do agregado e ≥ 6 contendo 0.

Uso:
    python -m src.auditoria.r8_f4_cs
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria.r8_f3_ppml import SAIDA, Z95
from src.auditoria.r8_f4_g1 import saida_c3
from src.inference import multiplicidade
from src.processing import bloco_g as G

YS = ["Y1", "Y1b", "Y1c", "Y3"]
POS = "pós (t ≥ g, até 2019)"
TARDE = "e ≥ 6 (média)"
CO_PRINCIPAL = ("ainda_nao", "média pré-adoção")
E_PRE = [-4, -3, -2]


def coortes(g: pd.DataFrame) -> pd.DataFrame:
    u = g.groupby("CO_IES")[["coorte", "grupo", "categoria"]].first()
    u["faixa"] = np.select([u["coorte"] == 0, u["coorte"] <= 2012, u["coorte"] <= 2015],
                           ["nunca até 2023", "até 2012", u["coorte"].astype(str)], "2016–2023")
    return u.groupby(["grupo", "faixa"]).size().rename("n").reset_index()


def main() -> None:
    g = G.painel_g1()
    coortes(g).to_csv(SAIDA / "r8_f4_cs_coortes.csv", index=False)
    linhas, dists = [], {}
    for controle in ("ainda_nao", "nunca"):
        for base, n_base in G.BASES_CS.items():
            for y, (est, dist) in G.cs_bootstrap(g, YS, controle, n_base).items():
                dists[(controle, base, y)] = dist
                for k, v in est.items():
                    ep = float(np.nanstd(dist[k], ddof=1))
                    linhas.append({"controle": controle, "base": base, "desfecho": y, "agregado": k, "estimativa": v,
                                   "ep": ep, "ic_inferior": v - Z95 * ep, "ic_superior": v + Z95 * ep,
                                   "p_valor": float(2 * stats.norm.sf(abs(v / ep))) if ep > 0 else np.nan,
                                   "n_boot_validos": int(np.isfinite(dist[k]).sum())})
            print(f"CS {controle} {base}: ok", flush=True)
    df = pd.DataFrame(linhas)
    fam = ((df["controle"] == CO_PRINCIPAL[0]) & (df["base"] == CO_PRINCIPAL[1]) & (df["agregado"] == POS)
           & df["desfecho"].isin(["Y1", "Y1b", "Y1c"]))
    df["familia_fdr"] = np.where(fam, "R8.4.4 co-principal", None)
    df["p_valor_sem_fdr"] = df["p_valor"].where(~fam)
    df.loc[~fam, "p_valor"] = np.nan
    df = multiplicidade.adicionar_fdr(df, ["familia_fdr"])
    df.to_csv(SAIDA / "r8_f4_cs_agregados.csv", index=False)

    def lin(y: str, k: str = POS, controle: str = CO_PRINCIPAL[0], base: str = CO_PRINCIPAL[1]) -> pd.Series:
        return df[(df["controle"] == controle) & (df["base"] == base) & (df["desfecho"] == y) & (df["agregado"] == k)].iloc[0]

    saidas = {}
    for controle in ("ainda_nao", "nunca"):
        for base in G.BASES_CS:
            b, c = lin("Y1b", controle=controle, base=base), lin("Y1c", controle=controle, base=base)
            saidas[f"{controle} | {base}"] = {"li_Y1b": float(b["ic_inferior"]), "ls_Y1c": float(c["ic_superior"]),
                                              "saida": saida_c3(b["ic_inferior"], c["ic_superior"])}
    r841 = json.loads((SAIDA / "r8_f4_g1_decisao.json").read_text(encoding="utf-8"))["principal"]["saida"]
    co = saidas[f"{CO_PRINCIPAL[0]} | {CO_PRINCIPAL[1]}"]["saida"]

    pre = []
    for controle in ("ainda_nao", "nunca"):
        for y in ["Y1", "Y1b", "Y1c"]:
            dist = dists[(controle, "g−1", y)]
            ks = [f"e={e}" for e in E_PRE]
            m = np.column_stack([dist[k] for k in ks])
            m = m[np.isfinite(m).all(axis=1)]
            d = np.array([lin(y, k, controle, "g−1")["estimativa"] for k in ks])
            w = float(d @ np.linalg.pinv(np.cov(m, rowvar=False)) @ d)
            pre.append({"controle": controle, "desfecho": y, **{k: float(v) for k, v in zip(ks, d)},
                        "wald": w, "p_valor": float(stats.chi2.sf(w, len(ks))), "n_boot": len(m)})
    pd.DataFrame(pre).to_csv(SAIDA / "r8_f4_cs_pretendencia.csv", index=False)

    h3 = {}
    for y in ["Y1", "Y1b", "Y1c"]:
        por_e = {e: float(lin(y, f"e={e}")["estimativa"]) for e in range(0, 7)}
        pico = max(por_e, key=lambda e: por_e[e])
        t = lin(y, TARDE)
        exclui = (t["ic_inferior"] > 0) or (t["ic_superior"] < 0)
        mesmo_sinal = np.sign(t["estimativa"]) == np.sign(por_e[pico])
        h3[y] = {"att_por_e": por_e, "e_pico": pico, "pico_em_1_3": pico in (1, 2, 3), "tarde": float(t["estimativa"]),
                 "tarde_ic": [float(t["ic_inferior"]), float(t["ic_superior"])],
                 "H3_refutada": bool(exclui and mesmo_sinal),
                 "H3_prevista": bool(pico in (1, 2, 3) and not exclui)}
    ident = (df.pivot_table(index=["controle", "base", "agregado"], columns="desfecho", values="estimativa")
             .eval("Y1b - Y1c - Y3").abs().max())
    att = pd.concat([G.cs_att(g, y, CO_PRINCIPAL[0], n_base=G.BASES_CS[CO_PRINCIPAL[1]]).assign(desfecho=y) for y in YS])
    att.to_csv(SAIDA / "r8_f4_cs_att.csv", index=False)
    dec = {"saidas": saidas, "co_principal": co, "r841": r841, "H1_mesma_saida": co == r841,
           "manchete": co if co == r841 else "C", "H3": h3, "identidade_max": float(ident),
           "co_principal_valores": {y: lin(y)[["estimativa", "ep", "ic_inferior", "ic_superior"]].astype(float).to_dict()
                                    for y in ["Y1", "Y1b", "Y1c", "Y3"]}}
    (SAIDA / "r8_f4_cs_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: dec[k] for k in ("co_principal", "r841", "manchete")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
