"""Rumo ao 8, Fase 2: leitura do microdado e estimadores comuns às fichas R8.2.x (docs/studies/R8.2.*)."""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.inference import variancia
from src.processing.agregacoes_pnadc import PARQUET_GLOB

REPO_ROOT = Path(__file__).resolve().parents[2]
SAIDA = REPO_ROOT / "docs" / "auditoria"
DEFLATOR = (REPO_ROOT / "data" / "processed" / "deflator_ibge.parquet").as_posix()
Z95 = 1.959963984540054
RACAS = {"1": "Branca", "2": "Preta", "3": "Amarela", "4": "Parda", "5": "Indígena"}
GRUPOS = {"Branca": ["Branca"], "Negra": ["Preta", "Parda"], "Preta": ["Preta"], "Parda": ["Parda"],
          "Indígena": ["Indígena"], "Amarela": ["Amarela"]}
INSTR4 = {"1": 1, "2": 1, "3": 2, "4": 2, "5": 3, "6": 3, "7": 4}
BORDAS_IDADE = [18, 30, 40, 50, 60]


def micro(ano: int, tri: int, extras: tuple[str, ...] = (), so_18: bool = True) -> pd.DataFrame:
    """Pessoas do trimestre com renda real de referência (`VD4016` × deflator habitual da UF) e as flags das fichas."""
    cols = ["UF", "UPA", "Estrato", "V1008", "V1014", "V1016", "V1027", "V1028", "V2003", "V2007", "V2009", "V2010",
            "VD3004", "VD4002", "VD4009", "V4010", "V4012", "VD4016", *extras]
    sel = ", ".join(f"m.{c}" for c in dict.fromkeys(cols))
    f = "AND m.V2009 >= 18" if so_18 else ""
    con = duckdb.connect()
    d = con.execute(f"""
        SELECT {sel}, d.deflator_habitual AS defl_hab, d.deflator_efetivo AS defl_efe
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        LEFT JOIN read_parquet('{DEFLATOR}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
        WHERE m.ano = {ano} AND m.trimestre = {tri} {f}
        ORDER BY m.UPA, m.V1008, m.V1014, m.V2003""").df()  # ordem fixa: hot-deck e sorteios dependem dela (r25 A1)
    con.close()
    d["raca"] = d["V2010"].map(RACAS)
    d["renda"] = pd.to_numeric(d["VD4016"], errors="coerce").astype(float) * d["defl_hab"].astype(float)
    d["w"] = d["V1028"].astype(float)
    d["ocup"] = (d["VD4002"] == "1").to_numpy(bool)
    d["p1"] = (d["ocup"] & (pd.to_numeric(d["VD4016"], errors="coerce").fillna(0) > 0)).to_numpy(bool)
    v4010 = d["V4010"].astype("string")
    definida = v4010.notna() & ~v4010.fillna("0000").isin(["0000", "0", ""])
    d["elegivel_nr"] = (d["ocup"] & definida.to_numpy(bool) & (d["VD4009"] != "10")).to_numpy(bool)
    d["nr"] = d["elegivel_nr"] & ~d["p1"]
    d["regiao"] = d["UF"].astype(str).str[0]
    d["sexo"] = d["V2007"].astype(str)
    d["instr"] = d["VD3004"].astype(str).map(INSTR4).fillna(0).astype(int)
    d["fx"] = np.searchsorted(BORDAS_IDADE, pd.to_numeric(d["V2009"]).to_numpy(), side="right") - 1
    return d


def dominio(d: pd.DataFrame, grupo: str) -> np.ndarray:
    return d["raca"].isin(GRUPOS[grupo]).to_numpy(bool)


def media_ep(y, w, upa, est, dom) -> tuple[float, float, int, float]:
    """(média, EP de Taylor, n, n de Kish) da média ponderada de y no domínio."""
    z, m = variancia.influencia_media(y, w, dom)
    v, _ = variancia.variancia_linearizada(z, upa, est)
    n = int(dom.sum())
    wd = w[dom]
    kish = float(wd.sum() ** 2 / (wd ** 2).sum()) if n else 0.0
    return m, float(np.sqrt(v)), n, kish


def hiato_ep(y, w, upa, est, dom_b, dom_g) -> tuple[float, float, float, float]:
    """H = 100 × (M_B/M_g − 1), EP por linearização da razão, M_B e M_g. Mesma fórmula do `pnadc_core` (R8.1.6)."""
    zb, mb = variancia.influencia_media(y, w, dom_b)
    zg, mg = variancia.influencia_media(y, w, dom_g)
    r = mb / mg
    v, _ = variancia.variancia_linearizada((zb - r * zg) / mg, upa, est)
    return 100 * (r - 1), 100 * float(np.sqrt(v)), mb, mg


def hiato_p1(d: pd.DataFrame, grupo: str = "Negra", w=None) -> float:
    """H em P1 com o peso dado (padrão V1028)."""
    w = d["w"].to_numpy(float) if w is None else w
    y = d["renda"].to_numpy(float)
    p1 = d["p1"].to_numpy(bool) & np.isfinite(y)
    b, g = dominio(d, "Branca") & p1, dominio(d, grupo) & p1
    return 100 * (np.average(y[b], weights=w[b]) / np.average(y[g], weights=w[g]) - 1)


def pares_trimestres(de=(2012, 1), ate=(2026, 2)) -> list[tuple[int, int]]:
    out, (a, t) = [], de
    while (a, t) <= ate:
        out.append((a, t))
        a, t = (a + 1, 1) if t == 4 else (a, t + 1)
    return out


def nome_q(a: int, t: int) -> str:
    return f"{a}T{t}"
