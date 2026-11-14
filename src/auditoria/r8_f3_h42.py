"""Rumo ao 8, Fase 3, R8.3.5: H4.2 com doméstico e público (D1–D3) e limites de Manski para o atrito
(docs/studies/R8.3.5/ficha.md).

- Pares regerados com `VD4009` aberto, pela ligação estrita do H4.2 (mesmo SQL de `_parear`), em
  `data/raw/pnadc_pares_r835/`. Cada arquivo guarda TODOS os elegíveis de t (18+, visita ≤ 4) com o estado em t+1
  (nulo = não encontrado); os pares do H4.2 são os encontrados.
- Estado: 'des' (VD4002 = 2), código `VD4009` ('01'–'10'), 'oc' (ocupado sem VD4009), 'fora'.
- Por definição (D1, D2, D3) × transição (T2, T3) × período (2012–2026; sem 2020–2021): taxa por raça, diferença
  bruta e condicional (MPL com idade, sexo, instrução, UF, ano; como no H4.2), EP por Estrato/UPA de t.
- Manski: média sobre os elegíveis da origem de y·achado (inferior) e y·achado + (1 − achado) (superior); diferença
  [L_N − U_B, U_N − L_B] com EP linearizado e IC de Imbens–Manski. Versão limitada (taxa dos não encontrados entre
  ½ e 2× a dos encontrados da mesma raça): pontual, sem EP.

Uso:
    python -m src.auditoria.r8_f3_h42 [--regerar]
"""
from __future__ import annotations

import argparse
import json

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria.r8_f3_ppml import SAIDA, Z95
from src.inference import multiplicidade
from src.processing.bloco_d import ep_de
from src.processing.bloco_integracao import EXT, PARQUET_GLOB, _media_z, _x_h42
from src.processing.bloco_s import c_imbens_manski

PARES_R = EXT.parent / "pnadc_pares_r835"
RACAS = ("Branca", "Negra", "Indígena")
DEFS = {"D1": {"T2": (["02"], ["01"]), "T3": (["01"], ["02", "09", "des"])},
        "D2": {"T2": (["02", "04"], ["01", "03"]), "T3": (["01", "03"], ["02", "04", "09", "des"])},
        "D3": {"T2": (["02", "04"], ["01", "03", "05", "07"]), "T3": (["01", "03"], ["02", "04", "06", "09", "des"])}}
PERIODOS = {"2012–2026": "TRUE", "sem 2020–2021": "ano NOT IN (2020, 2021)"}
ESTADO_ABERTO = """CASE WHEN m.VD4002 = '2' THEN 'des' WHEN m.VD4009 IS NOT NULL THEN m.VD4009
                        WHEN m.VD4002 = '1' THEN 'oc' ELSE 'fora' END"""


def _sql_trimestre(a: int, tr: int) -> str:
    return f"""SELECT UF, Estrato, UPA, V1008, V1014, CAST(V1016 AS INTEGER) AS visita, V2003, V2007, V2008, V20081, V20082,
        V2009 AS idade, CASE V2010 WHEN '1' THEN 'Branca' WHEN '2' THEN 'Negra' WHEN '4' THEN 'Negra' WHEN '5' THEN 'Indígena'
        END AS raca, VD3004, V1028, {ESTADO_ABERTO} AS estado
        FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
        WHERE ano = {a} AND trimestre = {tr} AND V2010 IN ('1','2','4','5')"""


def gerar() -> None:
    con = duckdb.connect()
    con.execute("SET memory_limit = '3GB'")
    tri = con.execute(f"SELECT DISTINCT ano, trimestre FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) "
                      "ORDER BY ano, trimestre").fetchall()
    PARES_R.mkdir(parents=True, exist_ok=True)
    for (a0, t0), (a1, t1) in zip(tri[:-1], tri[1:]):
        con.execute(f"CREATE OR REPLACE TABLE b0 AS {_sql_trimestre(a0, t0)}")
        con.execute(f"CREATE OR REPLACE TABLE b1 AS {_sql_trimestre(a1, t1)}")
        # mesma ligação e mesmo descarte de duplicados de `bloco_integracao._parear`, guardando V1014 para o retorno
        con.execute(f"""CREATE OR REPLACE TABLE pu AS
            SELECT b0.UPA, b0.V1008, b0.V1014, b0.V2003, b1.estado AS estado1
            FROM b0 JOIN b1
              ON b0.UPA = b1.UPA AND b0.V1008 = b1.V1008 AND b0.V1014 = b1.V1014 AND b0.V2003 = b1.V2003
             AND b0.V2007 = b1.V2007 AND b1.visita = b0.visita + 1
             AND ((b0.V20082 <> '9999' AND b0.V2008 = b1.V2008 AND b0.V20081 = b1.V20081 AND b0.V20082 = b1.V20082)
                  OR (b0.V20082 = '9999' AND b1.idade - b0.idade BETWEEN 0 AND 1))
            WHERE b0.idade >= 18
            QUALIFY count(*) OVER (PARTITION BY b0.UPA, b0.V1008, b0.V2003) = 1""")
        con.execute(f"""CREATE OR REPLACE TABLE el AS
            SELECT {a0} AS ano, {t0} AS trimestre, b0.UF AS uf, b0.Estrato AS estrato, b0.UPA AS upa, b0.V1028 AS w,
                   b0.raca, b0.V2007 AS sexo, b0.idade, b0.VD3004 AS instr, b0.estado AS estado0, pu.estado1
            FROM b0 LEFT JOIN pu ON b0.UPA = pu.UPA AND b0.V1008 = pu.V1008 AND b0.V1014 = pu.V1014 AND b0.V2003 = pu.V2003
            WHERE b0.idade >= 18 AND b0.visita <= 4""")
        n_pu, n_ach = con.execute("SELECT (SELECT count(*) FROM pu), (SELECT count(*) FROM el WHERE estado1 IS NOT NULL)"
                                  ).fetchone()
        assert n_pu == n_ach, f"{a0}T{t0}: {n_pu} pares × {n_ach} elegíveis achados"
        con.execute(f"COPY el TO '{(PARES_R / f'{a0}_{t0}.parquet').as_posix()}' (FORMAT parquet)")
        print(f"pares {a0}T{t0}→{a1}T{t1}: {n_pu:,} achados".replace(",", "."), flush=True)


def _carregar(con: duckdb.DuckDBPyConnection, origem: list[str], periodo: str) -> pd.DataFrame:
    lista = ", ".join(f"'{o}'" for o in origem)
    return con.execute(f"""SELECT * FROM read_parquet('{(PARES_R / '[0-9]*.parquet').as_posix()}')
                           WHERE estado0 IN ({lista}) AND {PERIODOS[periodo]}""").df()


def _condicional(d: pd.DataFrame, y: np.ndarray) -> dict[str, tuple[float, float]]:
    """MPL do H4.2 (`bloco_integracao.h42`): X'WX acumulado por ano, EP por Estrato/UPA × √((n−1)/(n−k))."""
    anos = sorted(d["ano"].unique())
    ufs = sorted(d["uf"].astype(str).unique())
    w = d["w"].to_numpy(float)
    G, g = None, None
    for a in anos:
        m = (d["ano"] == a).to_numpy()
        X = _x_h42(d[m], anos, ufs)
        Xw = X * w[m][:, None]
        G = Xw.T @ X if G is None else G + Xw.T @ X
        g = Xw.T @ y[m] if g is None else g + Xw.T @ y[m]
    Ginv = np.linalg.pinv(G)
    b = Ginv @ g
    f_nk = np.sqrt((len(d) - 1) / (len(d) - np.linalg.matrix_rank(G)))
    upa, est = d["upa"].astype(str).to_numpy(), d["estrato"].astype(str).to_numpy()
    out = {}
    for j, r in ((1, "Negra"), (2, "Indígena")):
        c = np.zeros(len(b))
        c[j] = 1
        a_vec = Ginv @ c
        psi = np.empty(len(d))
        for a in anos:
            m = (d["ano"] == a).to_numpy()
            X = _x_h42(d[m], anos, ufs)
            psi[m] = (X @ a_vec) * w[m] * (y[m] - X @ b)
        out[r] = (float(b[j]), ep_de(psi, upa, est) * f_nk)
    return out


def estimar(con: duckdb.DuckDBPyConnection) -> tuple[pd.DataFrame, pd.DataFrame]:
    linhas, manski = [], []
    for dfn, trans in DEFS.items():
        for tr, (origem, destinos) in trans.items():
            for periodo in PERIODOS:
                e = _carregar(con, origem, periodo)
                achado = e["estado1"].notna().to_numpy()
                yd = 100 * e["estado1"].isin(destinos).to_numpy(float)
                w = e["w"].to_numpy(float)
                raca = e["raca"].to_numpy(object)
                upa, est = e["upa"].astype(str).to_numpy(), e["estrato"].astype(str).to_numpy()
                base = {"definicao": dfn, "transicao": tr, "periodo": periodo}
                # taxas e diferença bruta entre os encontrados (= H4.2)
                d = e[achado].reset_index(drop=True)
                y = yd[achado]
                zs, ms = {}, {}
                for r in RACAS:
                    dm = (raca[achado] == r)
                    zs[r], ms[r] = _media_z(y, w[achado], dm)
                    linhas.append({**base, "raca": r, "medida": "% que transita", "estimativa": ms[r],
                                   "ep": ep_de(zs[r], upa[achado], est[achado]), "n": int(dm.sum())})
                for r in ("Negra", "Indígena"):
                    linhas.append({**base, "raca": f"{r} − Branca", "medida": "diferença bruta (p.p.)",
                                   "estimativa": ms[r] - ms["Branca"],
                                   "ep": ep_de(zs[r] - zs["Branca"], upa[achado], est[achado])})
                for r, (b, ep) in _condicional(d, y).items():
                    linhas.append({**base, "raca": f"{r} − Branca",
                                   "medida": "diferença com idade, sexo, instrução, UF e ano (p.p.)",
                                   "estimativa": b, "ep": ep})
                # Manski sobre os elegíveis da origem
                y_lo = np.where(achado, yd, 0.0)
                y_hi = np.where(achado, yd, 100.0)
                lim, f = {}, {}
                for r in RACAS:
                    dm = raca == r
                    f[r] = float(w[dm & achado].sum() / w[dm].sum())
                    (zl, lo), (zh, hi) = _media_z(y_lo, w, dm), _media_z(y_hi, w, dm)
                    lim[r] = (zl, lo, zh, hi)
                    p = ms[r]
                    manski.append({**base, "raca": r, "f_encontrados": f[r], "taxa_encontrados": p,
                                   "inferior": lo, "superior": hi, "ep_inferior": ep_de(zl, upa, est),
                                   "ep_superior": ep_de(zh, upa, est),
                                   "inferior_limitada": f[r] * p + (1 - f[r]) * p / 2,
                                   "superior_limitada": f[r] * p + (1 - f[r]) * min(2 * p, 100.0),
                                   "n_elegiveis": int(dm.sum())})
                for r in ("Negra", "Indígena"):
                    zl_r, lo_r, zh_r, hi_r = lim[r]
                    zl_b, lo_b, zh_b, hi_b = lim["Branca"]
                    lo, hi = lo_r - hi_b, hi_r - lo_b
                    ep_lo, ep_hi = ep_de(zl_r - zh_b, upa, est), ep_de(zh_r - zl_b, upa, est)
                    c = c_imbens_manski(hi - lo, max(ep_lo, ep_hi))
                    mr = next(m for m in manski[::-1] if m["raca"] == r and all(m[k] == v for k, v in base.items()))
                    mb = next(m for m in manski[::-1] if m["raca"] == "Branca" and all(m[k] == v for k, v in base.items()))
                    manski.append({**base, "raca": f"{r} − Branca", "inferior": lo, "superior": hi,
                                   "ep_inferior": ep_lo, "ep_superior": ep_hi, "c_im": c,
                                   "ic_inferior": lo - c * ep_lo, "ic_superior": hi + c * ep_hi,
                                   "inferior_limitada": mr["inferior_limitada"] - mb["superior_limitada"],
                                   "superior_limitada": mr["superior_limitada"] - mb["inferior_limitada"]})
                print(f"{dfn} {tr} {periodo}: {achado.sum():,} pares, {len(e):,} elegíveis".replace(",", "."), flush=True)
    df = pd.DataFrame(linhas)
    df["ic_inferior"], df["ic_superior"] = df["estimativa"] - Z95 * df["ep"], df["estimativa"] + Z95 * df["ep"]
    df["p_valor"] = 2 * stats.norm.sf(np.abs(df["estimativa"] / df["ep"]))
    fam = (df["periodo"] == "2012–2026") & df["raca"].str.contains("−")
    df.loc[~df["raca"].str.contains("−"), "p_valor"] = np.nan
    df = pd.concat([multiplicidade.adicionar_fdr(df[fam], None), df[~fam]]).sort_index()
    return df, pd.DataFrame(manski)


def decidir(df: pd.DataFrame, mk: pd.DataFrame) -> dict:
    sel = (df["periodo"] == "2012–2026") & (df["raca"] == "Negra − Branca")
    bruta = df[sel & (df["medida"] == "diferença bruta (p.p.)")].set_index(["transicao", "definicao"])["estimativa"]
    cond = df[sel & df["medida"].str.startswith("diferença com")].set_index(["transicao", "definicao"])["estimativa"]
    t2 = bruta.loc["T2"]
    if (t2[["D2", "D3"]] < t2["D1"] - 0.5).any():
        h12 = "H1 (a definição estreita esconde parte da desvantagem)"
    elif (t2[["D2", "D3"]] > t2["D1"] + 0.5).any():
        h12 = "nenhuma (a definição estreita exagera)"
    elif t2.max() - t2.min() <= 0.5:
        h12 = "H2 (a definição não importa)"
    else:
        h12 = "nenhuma (D2 × D3 diferem > 0,5 p.p. sem que nenhuma se afaste de D1 > 0,5)"
    mm = mk[(mk["periodo"] == "2012–2026") & (mk["raca"] == "Negra − Branca") & (mk["transicao"] == "T2")].set_index("definicao")
    h34 = {}
    for dfn, r in mm.iterrows():
        # regra da ficha: limites pontuais (pior caso); o IC de Imbens–Manski vai ao lado
        exclui = r["superior"] < 0 or r["inferior"] > 0
        lim = r["superior_limitada"] < 0 or r["inferior_limitada"] > 0
        h34[dfn] = {"leitura": "H3 (sinal identificado sem supor atrito aleatório)" if exclui else
                    "H4 (só com suposição)" if lim else "sinal não identificado sem suposições fortes sobre o atrito",
                    "ic_im_exclui_zero": bool(r["ic_superior"] < 0 or r["ic_inferior"] > 0)}
    c_t2 = cond.loc["T2"]
    return {"T2_bruta": t2.to_dict(), "T3_bruta": bruta.loc["T3"].to_dict(), "T2_condicional": c_t2.to_dict(),
            "T3_condicional": cond.loc["T3"].to_dict(), "H1_H2": h12, "H3_H4_por_definicao": h34,
            "leitura_condicional_H42_mantida": bool((c_t2[["D2", "D3"]].abs() <= 1).all())}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regerar", action="store_true", help="regera os pares (lento)")
    if parser.parse_args().regerar or not any(PARES_R.glob("[0-9]*.parquet")):
        gerar()
    con = duckdb.connect()
    con.execute("SET memory_limit = '4GB'")
    df, mk = estimar(con)
    df.to_csv(SAIDA / "r8_f3_h42_transicoes.csv", index=False)
    mk.to_csv(SAIDA / "r8_f3_h42_manski.csv", index=False)
    dec = decidir(df, mk)
    (SAIDA / "r8_f3_h42_decisao.json").write_text(json.dumps(dec, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(dec, indent=1, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
