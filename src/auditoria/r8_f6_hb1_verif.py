"""Fase 6 (Rumo ao 8): verificação independente do HB1 (regra 3 do mestre; ficha HB1 §5).

Recalcula do microdado da Visita 1 (extração v1), em DuckDB SQL escrito à parte (indicadores refeitos em CASE, sem
importar `agregacoes_habitacao`), 2025, pessoas pela própria raça: esgoto adequado (definição do Desvio 62 b) e água de
rede, Negra e Branca, e o hiato Negra − Branca de adensamento excessivo; mais o esgoto Negra por domicílio (raça do
responsável). Tolerância 1e-9 contra as tabelas regeneradas. EP desses números por segunda implementação da
linearização (totais por UPA com pandas `groupby`, variância entre UPAs no estrato; UPA única centrada na média geral;
1e-6). Saída: docs/auditoria/r8_f6_verif_hb1.csv.

Uso (raiz do repo): .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_hb1_verif
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "raw" / "pnadc_anual_visita1" / "parquet" / "ano=2025"
PROC = RAIZ / "data" / "processed"
SAIDA = RAIZ / "docs" / "auditoria" / "r8_f6_verif_hb1.csv"

SQL = f"""
WITH b AS (
  SELECT UPA, Estrato, CAST(V1032 AS DOUBLE) AS w, TRY_CAST(V2005 AS INTEGER) AS cond,
         CASE WHEN V2010 IN ('2','4') THEN 'Negra' WHEN V2010 = '1' THEN 'Branca'
              WHEN V2010 = '5' THEN 'Indígena' END AS raca,
         CASE WHEN S01012A IN ('1','2') THEN 1.0
              WHEN S01012A IS NOT NULL THEN 0.0
              WHEN TRY_CAST(S01011A AS INTEGER) = 0 AND COALESCE(TRY_CAST(S01011B AS INTEGER), 0) = 0
                   AND COALESCE(S01011C, '') <> '1' THEN 0.0 END AS esgoto,
         CASE WHEN S01007 IS NULL THEN NULL WHEN S01007 = '1' THEN 1.0 ELSE 0.0 END AS agua,
         CASE WHEN TRY_CAST(S01006 AS DOUBLE) IS NULL OR TRY_CAST(S01006 AS DOUBLE) = 0 THEN NULL
              WHEN TRY_CAST(V2001 AS DOUBLE) / TRY_CAST(S01006 AS DOUBLE) > 2 THEN 1.0 ELSE 0.0 END AS adens
  FROM read_parquet('{RAW.as_posix()}/*.parquet')
)
SELECT * FROM b WHERE raca IS NOT NULL AND w IS NOT NULL
"""


def media_sql(con, col: str, raca: str, dom: bool = False) -> float:
    filtro = "AND cond = 1" if dom else ""
    return con.execute(f"SELECT SUM(w*{col})/SUM(w) FROM micro WHERE {col} IS NOT NULL AND raca = ? {filtro}",
                       [raca]).fetchone()[0]


def ep_groupby(m: pd.DataFrame, col: str, a: str, b: str | None = None) -> float:
    """EP da média de `col` no domínio a (ou de a − b) por totais de z por UPA, reescrito do zero."""
    s = m[m[col].notna()].copy()
    z = np.zeros(len(s))
    for raca, sinal in [(a, 1.0)] + ([(b, -1.0)] if b else []):
        d = (s["raca"] == raca).to_numpy()
        wd = s["w"].to_numpy() * d
        p = (wd * s[col].to_numpy()).sum() / wd.sum()
        z += sinal * wd * (s[col].to_numpy() - p) / wd.sum()
    s["z"] = z
    t = s.groupby(["Estrato", "UPA"], sort=False)["z"].sum().reset_index()
    nh = t.groupby("Estrato")["z"].transform("size")
    mh = t.groupby("Estrato")["z"].transform("mean")
    dev = np.where(nh == 1, t["z"] - t["z"].mean(), t["z"] - mh)
    fat = np.where(nh == 1, 1.0, nh / (nh - 1).clip(lower=1))
    return float(np.sqrt((fat * dev ** 2).sum()))


def main() -> None:
    con = duckdb.connect()
    con.execute(f"CREATE TABLE micro AS {SQL}")
    m = con.execute("SELECT * FROM micro").df()
    pes = pd.read_parquet(PROC / "habitacao_hiato_racial.parquet")
    dom = pd.read_parquet(PROC / "habitacao_hiato_racial_domicilio.parquet")

    def pub(t, ind, raca, campo="media"):
        r = t[(t["ano"].astype(int) == 2025) & (t["indicador"] == ind) & (t["raca_cor"] == raca)]
        return float(r[campo].iloc[0])

    linhas = []
    for ind, col in [("esgoto_adequado", "esgoto"), ("agua_rede_geral", "agua")]:
        for raca in ["Negra", "Branca"]:
            linhas.append({"numero": f"{ind} {raca} 2025 (pessoas)", "tipo": "pontual",
                           "publicado": pub(pes, ind, raca), "independente": media_sql(con, col, raca),
                           "tolerancia": 1e-9})
            linhas.append({"numero": f"EP {ind} {raca} 2025 (pessoas)", "tipo": "EP",
                           "publicado": pub(pes, ind, raca, "ep_media") if raca == "Negra"
                           else pub(pes, ind, "Branca", "ep_media"),
                           "independente": ep_groupby(m, col, raca), "tolerancia": 1e-6})
    hi = media_sql(con, "adens", "Negra") - media_sql(con, "adens", "Branca")
    linhas.append({"numero": "hiato adensamento_excessivo Negra-Branca 2025 (pessoas)", "tipo": "pontual",
                   "publicado": pub(pes, "adensamento_excessivo", "Negra", "hiato_media"), "independente": hi,
                   "tolerancia": 1e-9})
    linhas.append({"numero": "EP hiato adensamento_excessivo 2025 (pessoas)", "tipo": "EP",
                   "publicado": pub(pes, "adensamento_excessivo", "Negra", "ep_hiato"),
                   "independente": ep_groupby(m, "adens", "Negra", "Branca"), "tolerancia": 1e-6})
    linhas.append({"numero": "esgoto_adequado Negra 2025 (domicílio, raça do responsável)", "tipo": "pontual",
                   "publicado": pub(dom, "esgoto_adequado", "Negra"),
                   "independente": media_sql(con, "esgoto", "Negra", dom=True), "tolerancia": 1e-9})
    out = pd.DataFrame(linhas)
    out.insert(0, "ficha", "HB1")
    out["dif"] = (out["publicado"] - out["independente"]).abs()
    out["resultado"] = np.where(out["dif"] <= out["tolerancia"], "ok", "DIVERGE")
    out.to_csv(SAIDA, index=False, encoding="utf-8")
    print(out.to_string(index=False))
    print(f"{(out['resultado'] == 'ok').sum()}/{len(out)} ok")


if __name__ == "__main__":
    main()
