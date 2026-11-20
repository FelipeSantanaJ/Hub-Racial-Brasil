"""Rumo ao 8, Fase 5, EF8: verificação independente do mapa (L10). Refaz, em DuckDB SQL direto dos CSV/JSON de
origem (sem importar r8_f5_ef8), as células numéricas e as classes do mapa e a decisão do elo dominante; compara com
r8_f5_ef8_mapa.csv / r8_f5_ef8_decisao.json (números a 1e-9; textos idênticos).

Saída: docs/auditoria/r8_f5_ef8_verif.csv

Uso:
    python -m src.auditoria.r8_f5_ef8_verif
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
TOL = 1e-9


def p(nome: str) -> str:
    return (A / nome).as_posix()


def main() -> None:
    con = duckdb.connect()
    mapa = pd.read_csv(A / "r8_f5_ef8_mapa.csv")
    dec = json.loads((A / "r8_f5_ef8_decisao.json").read_text(encoding="utf-8"))
    li: list[dict] = []

    def cmp(item: str, pub, ind, texto: bool = False) -> None:
        if texto:
            ok = str(pub) == str(ind)
            li.append(dict(item=item, publicado=str(pub), independente=str(ind), tolerancia="idêntico", dif=np.nan,
                           resultado="ok" if ok else "FALHA"))
        else:
            d = abs(float(pub) - float(ind))
            ok = d <= TOL or (np.isnan(float(pub)) and np.isnan(float(ind)))
            li.append(dict(item=item, publicado=float(pub), independente=float(ind), tolerancia=TOL, dif=d,
                           resultado="ok" if ok else "FALHA"))

    # 1) elos do EF1 (SQL no CSV de origem)
    ef1 = con.sql(f"""
        SELECT janela, elo_id AS elo, dif_pp AS dif, dif_pp - 1.959963984540054*ep_dif_pp AS lo,
               dif_pp + 1.959963984540054*ep_dif_pp AS hi, estimativa AS lnr, ic_inferior AS lnlo,
               ic_superior AS lnhi, classe
        FROM read_csv_auto('{p("r8_f5_ef1_niveis_elos.csv")}', all_varchar=false)
        WHERE tipo = 'elo no tempo' AND comparacao = 'Branca / Negra' AND janela IN ('2016','2025T3-2026T2')
    """).df()
    for r in ef1.itertuples():
        m = mapa[(mapa.janela.astype(str) == r.janela) & (mapa.elo == r.elo)].iloc[0]
        for col, v in (("dif", r.dif), ("dif_ic_inf", r.lo), ("dif_ic_sup", r.hi), ("ln_razao", r.lnr),
                       ("ln_ic_inf", r.lnlo), ("ln_ic_sup", r.lnhi)):
            cmp(f"{r.janela}|{r.elo}|{col}", m[col], v)
        cmp(f"{r.janela}|{r.elo}|classe_ef1", m["classe_ef1"], r.classe, texto=True)

    # 2) linha S (EF7): h0 PPML e log do JSON; IC do CSV de caminhos
    for jan in ("2016", "2025T3-2026T2"):
        s = con.sql(f"""
            SELECT json_extract(j, '$."{jan}".decisao.Negra.PPML.h0')::DOUBLE AS hp,
                   json_extract(j, '$."{jan}".decisao.Negra.log.h0')::DOUBLE AS hl,
                   json_extract(j, '$."{jan}".decisao.Negra.PPML.R')::DOUBLE AS rp,
                   json_extract(j, '$."{jan}".decisao.Negra.log.R')::DOUBLE AS rl,
                   json_extract_string(j, '$."{jan}".decisao.Negra.PPML.classe') AS cl
            FROM (SELECT content::JSON AS j FROM read_text('{p("r8_f5_ef7_decisao.json")}'))
        """).df().iloc[0]
        ic = con.sql(f"""SELECT estatistica, ic_inferior, ic_superior FROM read_csv_auto('{p("r8_f5_ef7_caminhos.csv")}')
                         WHERE janela = '{jan}' AND estatistica IN ('Negra|PPML|h|0','Negra|log|h|0')""").df() \
            .set_index("estatistica")
        m = mapa[(mapa.janela.astype(str) == jan) & (mapa.elo == "S")].iloc[0]
        cmp(f"{jan}|S|dif", m["dif"], s.hp)
        cmp(f"{jan}|S|dif_log", m["dif_log"], s.hl)
        cmp(f"{jan}|S|dif_ic_inf", m["dif_ic_inf"], ic.loc["Negra|PPML|h|0", "ic_inferior"])
        cmp(f"{jan}|S|dif_ic_sup", m["dif_ic_sup"], ic.loc["Negra|PPML|h|0", "ic_superior"])
        cmp(f"{jan}|S|dif_log_ic_inf", m["dif_log_ic_inf"], ic.loc["Negra|log|h|0", "ic_inferior"])
        cmp(f"{jan}|S|dif_log_ic_sup", m["dif_log_ic_sup"], ic.loc["Negra|log|h|0", "ic_superior"])
        cmp(f"{jan}|S|R_log", m["R_log"], s.rl)
        cmp(f"{jan}|S|fator_R", m["fator_R"], s.rp)
        cmp(f"{jan}|S|fator_classe", m["fator_classe"], s.cl, texto=True)

    # 3) candidatas reescritas em SQL (EF3 dentro, EF5 R4 conjunta, EF4 A/B) e menor R decidido por janela × elo
    cand = con.sql(f"""
        WITH ef3 AS (
          SELECT u.janela AS janela, CASE u.etapa WHEN 'médio' THEN 'τ2' ELSE 'τ1' END AS elo, 'EF3' AS fonte, u.R AS R, u.classe
          FROM (SELECT unnest(regra_A_dentro) AS u FROM read_json('{p("r8_f5_ef3_decisao.json")}'))),
        ef5 AS (
          SELECT CASE WHEN u.ano = 2025 THEN '2025T3-2026T2' ELSE '2016' END AS janela, split_part(u.elo, ' ', 1) AS elo,
                 'EF5 R4' AS fonte, u.razao_W_B AS R, u.classe
          FROM (SELECT unnest(R4) AS u FROM read_json('{p("r8_f5_ef5_decisao.json")}'))
          WHERE u.peso_pi = 'conjunta'),
        ef4raw AS (SELECT content::JSON AS j FROM read_text('{p("r8_f5_ef4_decisao.json")}')),
        ef4 AS (
          SELECT jan AS janela, elo, 'EF4' AS fonte, R, classe FROM (
            SELECT 'τ2' AS elo, json_extract(j,'$.regra.medio.por_versao.A.R')::DOUBLE AS R,
                   json_extract_string(j,'$.regra.medio.por_versao.A.classe') AS classe FROM ef4raw
            UNION ALL SELECT 'τ2', json_extract(j,'$.regra.medio.por_versao.B.R')::DOUBLE,
                   json_extract_string(j,'$.regra.medio.por_versao.B.classe') FROM ef4raw
            UNION ALL SELECT 'τ4', json_extract(j,'$.regra.superior.por_versao.A.R')::DOUBLE,
                   json_extract_string(j,'$.regra.superior.por_versao.A.classe') FROM ef4raw
            UNION ALL SELECT 'τ4', json_extract(j,'$.regra.superior.por_versao.B.R')::DOUBLE,
                   json_extract_string(j,'$.regra.superior.por_versao.B.classe') FROM ef4raw)
          CROSS JOIN (VALUES ('2016'), ('2025T3-2026T2')) v(jan)),
        todas AS (SELECT * FROM ef3 UNION ALL SELECT * FROM ef5 UNION ALL SELECT * FROM ef4),
        dec AS (SELECT * FROM todas WHERE classe NOT LIKE 'indeterminado%' AND classe NOT LIKE 'não identificado%'
                                      AND classe NOT LIKE 'sem diferença bruta detectada%')
        SELECT t.janela, t.elo, count(*) AS n_cand, min(d.R) AS r_min, arg_min(d.fonte, d.R) AS fonte_min
        FROM todas t LEFT JOIN dec d ON d.janela = t.janela AND d.elo = t.elo
        GROUP BY t.janela, t.elo
    """).df()
    cand = cand.drop(columns=["n_cand"])
    for r in cand.itertuples():
        m = mapa[(mapa.janela.astype(str) == r.janela) & (mapa.elo == r.elo)].iloc[0]
        if pd.isna(r.r_min):
            cmp(f"{r.janela}|{r.elo}|classe_evidencia", m["classe_evidencia"], "não identificada", texto=True)
        else:
            cmp(f"{r.janela}|{r.elo}|fator_R", m["fator_R"], r.r_min)
            cmp(f"{r.janela}|{r.elo}|fator_fonte", m["fator_fonte"], r.fonte_min, texto=True)
            cmp(f"{r.janela}|{r.elo}|classe_evidencia", m["classe_evidencia"], "associacional", texto=True)
    for jan in ("2016", "2025T3-2026T2"):
        for elo in ("T0", "P"):
            m = mapa[(mapa.janela.astype(str) == jan) & (mapa.elo == elo)].iloc[0]
            cmp(f"{jan}|{elo}|classe_evidencia", m["classe_evidencia"], "descritiva", texto=True)

    # 4) elo dominante (EF1 partição principal)
    dom = con.sql(f"""
        SELECT u.janela AS janela, u.dominante AS dominante, u.dif_maior_segunda - 1.959963984540054*u.ep_dif AS lo
        FROM (SELECT unnest(particao_principal) AS u FROM read_json('{p("r8_f5_ef1_decisao.json")}'))
        WHERE u.faixa = '25–29' AND u.def_ingresso = 'c3' AND u.rival = 'Negra'
    """).df()
    for r in dom.itertuples():
        pub = dec["dominante_por_janela"][r.janela]
        cmp(f"{r.janela}|dominante", pub[0], r.dominante, texto=True)
        cmp(f"{r.janela}|dominante_decidido", pub[1], bool(r.lo > 0), texto=True)
    princ = dom[dom.janela == "2025T3-2026T2"].iloc[0]
    cmp("decisao|ic_inf_dominante", dec["ic"][0], princ.lo)

    out = pd.DataFrame(li)
    out.to_csv(A / "r8_f5_ef8_verif.csv", index=False)
    print(f"{(out.resultado == 'ok').sum()} de {len(out)} ok")
    print(out[out.resultado != "ok"].to_string())


if __name__ == "__main__":
    main()
