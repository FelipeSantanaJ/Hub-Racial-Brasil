"""IR1, F2 — renda anual da PNADC (5ª visita), validação (iii) da ficha e EMD, sem nenhuma correção pelo IRPF.

Renda anual (ficha IR1, §3, como no relatório da SPE/MF de 2025):
  trabalho  = VD4019 (habitual, todos os trabalhos) × 13⅓ se o trabalho principal é formal (VD4009 ∈ 1, 3, 5, 7:
              carteira assinada, doméstico com carteira, público com carteira, militar/estatutário), × 12 se não;
  outras    = V5004A2 (aposentadoria e pensão) × 13 + V5005A2 (seguro-desemprego/defeso) × 5
              + (V5001A2, V5002A2, V5003A2, V5006A2, V5007A2, V5008A2) × 12.
M1 = trabalho + outras, moradores de 18+ anos (inclui renda zero). M2 = trabalho, ocupados de 18+ com VD4019 > 0.
Preços: valores nominais do AC. Cada entrevista é levada ao preço médio do ano com o deflator trimestral do hub
(habitual para trabalho, efetivo para as outras fontes): x × defl(trimestre, UF) ÷ média dos 4 trimestres do ano
na UF. 2020 e 2021 (extrato sem trimestre) ficam sem esse ajuste e entram só como sensibilidade (ficha §3).
AC 2018 fora (Desvio IR1-2). Peso V1032; EP por bootstrap Rao–Wu (500 réplicas, estrato/UPA).

Saídas (docs/auditoria): ir1_f2_validacao_iii.csv (participações de 2023 × Tabela 1 da SPE),
ir1_f2_hiato_sem_correcao.csv (hiato M1/M2 por ano, EP), ir1_f2_emd.json, ir1_f2_consistencia.csv.
`carregar(ano)` é usado pela F3.
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.auditoria.r8_f6_hb3 import multiplicadores_rao_wu

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"
ANOS = (2017, 2019, 2022, 2023, 2024)
ANOS_SENS = (2020, 2021)
B_REP, SEMENTE, FATOR_EMD = 500, 20261211, 2.80
OUTRAS_12 = ("V5001A2", "V5002A2", "V5003A2", "V5006A2", "V5007A2", "V5008A2")
FONTES = OUTRAS_12 + ("V5004A2", "V5005A2")
# Tabela 1 do relatório da SPE/MF (dez/2025), linha PNADC, AC 2023 — participação na renda total (%)
SPE_PNADC_2023 = {"c1-c50": 13.6, "c75-c100": 65.9, "c90-c100": 43.8, "c95-c100": 31.2,
                  "c99-c100": 12.6, "c99,5-c100": 8.2, "c99,9-c100": 2.9}
TOL_III = 1.0      # p.p.; a ficha fixa 1 p.p. para a validação (ii); a (iii) usa o mesmo (registrado no relatório)


def _glob(ano: int) -> list[str]:
    g = sorted(glob.glob(str(RAIZ / f"data/raw/pnadc_f5/visita5/parquet/ano={ano}/*.parquet")))
    return g or sorted(glob.glob(str(RAIZ / f"data/raw/pnadc_anual_v2/visita5/parquet/ano={ano}/*.parquet")))


def carregar(ano: int) -> pd.DataFrame:
    arqs = _glob(ano)
    if not arqs:
        raise FileNotFoundError(f"5ª visita de {ano} ausente")
    cols = duckdb.sql(f"SELECT * FROM read_parquet({arqs}) LIMIT 0").columns
    tri = "CAST(Trimestre AS INTEGER)" if "Trimestre" in cols else "NULL"
    fontes = ", ".join(f"COALESCE(TRY_CAST({c} AS DOUBLE), 0) AS {c}" for c in FONTES)
    d = duckdb.sql(f"""SELECT {tri} AS trimestre, CAST(UF AS VARCHAR) AS uf, CAST(Estrato AS VARCHAR) AS estrato,
            CAST(UPA AS VARCHAR) AS upa, TRY_CAST(V1032 AS DOUBLE) AS w, TRY_CAST(V2009 AS INTEGER) AS idade,
            CASE CAST(V2010 AS VARCHAR) WHEN '1' THEN 'Branca' WHEN '2' THEN 'Negra' WHEN '4' THEN 'Negra'
                 ELSE 'Outra' END AS raca,
            TRY_CAST(VD4009 AS INTEGER) AS pos, COALESCE(TRY_CAST(VD4019 AS DOUBLE), 0) AS vd4019,
            TRY_CAST(VD4052 AS DOUBLE) AS vd4052, {fontes}
        FROM read_parquet({arqs})""").df()
    if d.trimestre.notna().all():
        df = pd.read_parquet(RAIZ / "data/processed/deflator_ibge.parquet")
        df = df[df.ano == ano].copy()
        for k in ("habitual", "efetivo"):
            df[f"f_{k}"] = df[f"deflator_{k}"] / df.groupby("UF")[f"deflator_{k}"].transform("mean")
        d = d.merge(df[["trimestre", "UF", "f_habitual", "f_efetivo"]].rename(columns={"UF": "uf"}),
                    on=["trimestre", "uf"], how="left", validate="many_to_one")
        if d.f_habitual.isna().any():
            raise ValueError(f"{ano}: {int(d.f_habitual.isna().sum())} pessoas sem deflator")
    else:
        d["f_habitual"] = d["f_efetivo"] = 1.0
    formal = d.pos.isin([1, 3, 5, 7])
    d["y_trab"] = d.vd4019 * np.where(formal, 13 + 1 / 3, 12) * d.f_habitual
    d["y_outras"] = (13 * d.V5004A2 + 5 * d.V5005A2 + 12 * d[list(OUTRAS_12)].sum(axis=1)) * d.f_efetivo
    d["y_m1"] = d.y_trab + d.y_outras
    d["adulto"] = d.idade >= 18
    d["p1"] = d.adulto & (d.vd4019 > 0)
    d["ano"] = ano
    return d


def participacoes(y: np.ndarray, w: np.ndarray) -> dict[str, float]:
    o = np.argsort(y, kind="stable")
    y, w = y[o], w[o]
    F = np.cumsum(w) / w.sum()
    Y = np.cumsum(y * w) / (y * w).sum()
    acima = lambda p: 100 * (1 - np.interp(p, F, Y))
    return {"c1-c50": 100 * np.interp(0.5, F, Y), "c75-c100": acima(0.75), "c90-c100": acima(0.90),
            "c95-c100": acima(0.95), "c99-c100": acima(0.99), "c99,5-c100": acima(0.995), "c99,9-c100": acima(0.999)}


def hiato_rep(d: pd.DataFrame, col: str, univ: str) -> np.ndarray:
    """Hiato % (média Branca ÷ média Negra − 1) × 100; posição 0 = estimativa, 1..B = réplicas Rao–Wu."""
    u = d[d[univ]]
    A, cod = multiplicadores_rao_wu(u.upa.to_numpy(), u.estrato.to_numpy(), B_REP, SEMENTE + int(u.ano.iloc[0]))
    J = A.shape[1]
    tot = {}
    for r in ("Branca", "Negra"):
        m = (u.raca == r).to_numpy()
        tot[r] = [np.bincount(cod[m], (u.w * v).to_numpy()[m], J) for v in (u[col], np.ones(len(u)))]
    est = lambda Y, N: Y.sum() / N.sum()
    rep = lambda Y, N: (A @ Y) / (A @ N)
    h0 = (est(*tot["Branca"]) / est(*tot["Negra"]) - 1) * 100
    hb = (rep(*tot["Branca"]) / rep(*tot["Negra"]) - 1) * 100
    return np.concatenate([[h0], hb])


def main() -> int:
    AUD.mkdir(exist_ok=True)
    reps, linhas, cons = {}, [], []
    for ano in ANOS + ANOS_SENS:
        d = carregar(ano)
        soma = d.vd4019 + d[list(FONTES)].sum(axis=1)
        tem = d.vd4052.notna()
        cons.append({"ano": ano, "pessoas": len(d), "com_VD4052": int(tem.sum()),
                     "pct_VD4052_igual_soma": 100 * float(np.isclose(d.vd4052[tem], soma[tem], atol=1).mean()),
                     "sem_ajuste_de_preco": bool((d.f_habitual == 1).all())})
        for med, col, univ in (("M1", "y_m1", "adulto"), ("M2", "y_trab", "p1")):
            r = hiato_rep(d, col, univ)
            reps[(med, ano)] = r
            linhas.append({"medida": med, "ano": ano, "principal": ano in ANOS, "hiato": r[0],
                           "ep": float(np.std(r[1:], ddof=1)), "n": int(d[univ].sum())})
        if ano == 2023:
            a = d[d.adulto]
            sh = participacoes(a.y_m1.to_numpy(), a.w.to_numpy())
            val = pd.DataFrame({"estrato": list(sh), "ir1_m1": list(sh.values()),
                                "spe_pnadc": [SPE_PNADC_2023[k] for k in sh]})
            val["dif_pp"] = val.ir1_m1 - val.spe_pnadc
            val["ok"] = val.dif_pp.abs() <= TOL_III
        print(f"{ano}: {len(d)} pessoas", flush=True)
    h = pd.DataFrame(linhas)
    emd = {}
    for med in ("M1", "M2"):
        v = reps[(med, 2017)] - reps[(med, 2024)]
        ep_var = float(np.std(v[1:], ddof=1))
        ep_niv = float(h[(h.medida == med) & h.principal].ep.max())
        emd[med] = {"ep_variacao_2017_2024": ep_var, "emd_variacao": FATOR_EMD * ep_var,
                    "ep_nivel_max": ep_niv, "emd_nivel": FATOR_EMD * ep_niv,
                    "limiar_variacao": 1.0, "limiar_nivel": 2.0,
                    "nota": "EMD do hiato sem correção (5%, poder 80%); o Δ pareado da F3 tende a ter EP menor"}
    val.to_csv(AUD / "ir1_f2_validacao_iii.csv", index=False, float_format="%.3f")
    h.to_csv(AUD / "ir1_f2_hiato_sem_correcao.csv", index=False, float_format="%.3f")
    pd.DataFrame(cons).to_csv(AUD / "ir1_f2_consistencia.csv", index=False, float_format="%.2f")
    (AUD / "ir1_f2_emd.json").write_text(json.dumps(emd, ensure_ascii=False, indent=1), encoding="utf-8")
    print(val.to_string(index=False)); print(h.to_string(index=False)); print(json.dumps(emd, indent=1))
    print(pd.DataFrame(cons).to_string(index=False))
    return 0 if val[val.estrato == "c99-c100"].ok.all() else 1


if __name__ == "__main__":
    sys.exit(main())
