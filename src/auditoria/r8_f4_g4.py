"""Rumo ao 8, Fase 4, R8.4.9: a PNAD anual 2002–2015 dá poder ao G4? Só o EMD, sem β (docs/studies/R8.4.9/ficha.md).

- Painel UF × ano, 2002–2015 sem 2010; hiato = média de ln(V4718) Branca − Negra, ocupados na semana 18+ com renda
  do trabalho principal > 0, peso da pessoa; UF × ano só com ≥ 100 de cada grupo (`bloco_g.MIN_N_UF`).
- Exposição E_u = s_Negra − s_Branca (% com renda ≤ 1,05 SM) em 2002; sensibilidade com 2002–2003.
- Regressor E_u × ln(SM real); SM nominal vigente em setembro deflacionado pelo INPC de setembro (SIDRA 1736,
  número-índice; `data/raw/externos/sidra_1736_inpc_setembro_2002_2015.json`).
- EMD = `bloco_g.emd_g4` (o método da G6, inalterado): resíduos de EF de UF e ano, AR(1) por UF, grade de ρ {0; 0,5;
  0,8} ∪ ρ̂, pior caso, DP conferido por simulação; peso = população de P1 (Branca + Negra) da UF no ano da exposição.
- Área: principal sem a área rural de RO, AC, AM, RR, PA e AP em todos os anos (comparável com 2002–2003);
  sensibilidade com todas as áreas de 2004 em diante (exposição de 2004, primeiro ano com a área toda).
- Regra (ficha §5): EMD pior caso ≤ 1 → H1 (dá poder; ficha G4-PNAD numa fase futura); > 1 → H2, G4 segue
  "Bloqueado (por poder)".

Uso:
    python -m src.auditoria.r8_f4_g4
"""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd

from src.auditoria.r8_f3_ppml import REPO_ROOT, SAIDA
from src.processing import bloco_g as G

PARQUET = REPO_ROOT / "data" / "raw" / "pnad_anual" / "parquet" / "pes_*.parquet"
INPC = REPO_ROOT / "data" / "raw" / "externos" / "sidra_1736_inpc_setembro_2002_2015.json"
# SM nominal vigente na semana de referência (setembro): conferido na série mensal do DIEESE (salarioMinimo.html,
# 19/12/2026; os atos legais não foram lidos) e pela massa de V4718 no valor exato do SM em `verif_sm`
SM_SETEMBRO = {2002: 200, 2003: 240, 2004: 260, 2005: 300, 2006: 350, 2007: 380, 2008: 415, 2009: 465, 2011: 545,
               2012: 622, 2013: 678, 2014: 724, 2015: 788}
UF_NORTE_RURAL_FORA = (11, 12, 13, 14, 15, 16)
REGRA_EMD = G.EMD_G4_LIMITE  # 1,0


def ln_sm_real() -> dict[int, float]:
    d = json.load(open(INPC, encoding="utf-8-sig"))
    assert "INPC" in d[1]["D2N"] and "índice" in d[1]["D2N"], d[1]["D2N"]
    inpc = {int(r["D3C"][:4]): float(r["V"]) for r in d[1:]}
    return {a: float(np.log(SM_SETEMBRO[a] / inpc[a])) for a in SM_SETEMBRO}


def _sql_base(area: str) -> str:
    fora = f"NOT (uf IN {UF_NORTE_RURAL_FORA} AND situacao >= 4)" if area == "comparável" else "ano >= 2004"
    sm = "CASE ano " + " ".join(f"WHEN {a} THEN {v}" for a, v in SM_SETEMBRO.items()) + " END"
    return f"""
        SELECT ano, uf, CASE WHEN raca = 2 THEN 'Branca' ELSE 'Negra' END AS raca, peso, renda, {sm} AS sm
        FROM read_parquet('{PARQUET.as_posix()}')
        WHERE ocupacao = 1 AND idade BETWEEN 18 AND 120 AND raca IN (2, 4, 8) AND renda > 0 AND peso > 0 AND {fora}"""


def painel(area: str = "comparável") -> pd.DataFrame:
    """UF × ano: mlog e n por raça, hiato, ln SM real; sem a exposição."""
    agg = duckdb.sql(f"""
        SELECT ano, uf, raca, SUM(peso) AS pop, COUNT(*) AS n, SUM(peso * LN(renda)) / SUM(peso) AS mlog
        FROM ({_sql_base(area)}) GROUP BY ALL""").df()
    p = agg.pivot_table(index=["ano", "uf"], columns="raca", values=["mlog", "n", "pop"]).reset_index()
    p.columns = ["_".join(c).strip("_") for c in p.columns]
    p["hiato"] = p["mlog_Branca"] - p["mlog_Negra"]
    lsm = ln_sm_real()
    p["ln_sm_real"] = p["ano"].map(lsm)
    p["t"] = p["ano"] - 2002
    p["amostra_ok"] = (p["n_Branca"] >= G.MIN_N_UF) & (p["n_Negra"] >= G.MIN_N_UF)
    return p


def exposicao(area: str, anos: list[int]) -> pd.DataFrame:
    """E_u = s_Negra − s_Branca (% com renda ≤ 1,05 SM do ano) nos anos dados (pessoas empilhadas); pop média."""
    e = duckdb.sql(f"""
        SELECT uf, raca, SUM(peso * (renda <= 1.05 * sm)::INT) / SUM(peso) AS s105, SUM(peso) / {len(anos)} AS pop
        FROM ({_sql_base(area)}) WHERE ano IN ({', '.join(map(str, anos))}) GROUP BY ALL""").df()
    w = e.pivot(index="uf", columns="raca", values=["s105", "pop"])
    return pd.DataFrame({"E": w[("s105", "Negra")] - w[("s105", "Branca")],
                         "pop2012": w[("pop", "Negra")] + w[("pop", "Branca")]}).reset_index()


def rodar() -> tuple[pd.DataFrame, pd.DataFrame]:
    especs = {"principal (área comparável; E 2002)": ("comparável", [2002]),
              "E 2002–2003 (área comparável)": ("comparável", [2002, 2003]),
              "todas as áreas, 2004–2015 (E 2004)": ("toda", [2004])}
    linhas, paineis = [], []
    for nome, (area, anos_e) in especs.items():
        p = painel(area).merge(exposicao(area, anos_e), on="uf")
        for li in G.emd_g4(p, expo="E"):
            li.update({"especificacao": nome, "fonte": "PNAD anual 2002–2015 sem 2010",
                       "n_ufano": int(p["amostra_ok"].sum()), "n_ufano_total": len(p)})
            linhas.append(li)
        paineis.append(p.assign(especificacao=nome))
    df = pd.DataFrame(linhas)
    df["emd_pior_caso"] = df.groupby("especificacao")["emd"].transform("max")
    df["razao_dp_sim"] = df["dp_simulado"] / df["dp"]
    df["decisao"] = np.where(df["emd_pior_caso"] <= REGRA_EMD, "H1: dá poder (EMD ≤ 1)",
                             "H2: não dá poder; G4 segue Bloqueado (por poder)")
    g6 = pd.read_parquet(REPO_ROOT / "data" / "processed" / "g6_emd.parquet")
    g6 = g6[g6["desenho"] == "G4"].assign(especificacao="PNADC 2012–2026 (G6, publicado)",
                                          fonte="PNAD Contínua trimestral")
    g6["razao_dp_sim"] = g6["dp_simulado"] / g6["dp"]
    df = pd.concat([df, g6[[c for c in df.columns if c in g6.columns]]], ignore_index=True)
    return df, pd.concat(paineis, ignore_index=True)


def main() -> None:
    df, p = rodar()
    df.to_csv(SAIDA / "r8_f4_g4_emd.csv", index=False)
    p.to_csv(SAIDA / "r8_f4_g4_painel.csv", index=False)
    cols = ["especificacao", "rho", "rho_estimado", "dp", "dp_simulado", "emd", "emd_pior_caso", "dp_exposicao"]
    print(df[cols].to_string(), flush=True)
    print(df.groupby("especificacao")[["emd_pior_caso", "decisao"]].first().to_string(), flush=True)


if __name__ == "__main__":
    main()
