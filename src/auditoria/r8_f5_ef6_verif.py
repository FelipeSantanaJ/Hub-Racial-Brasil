"""Rumo ao 8, Fase 5, EF6: verificação independente (regra 3; ficha EF6 §5 e §13 L12).

(i)   D 2014 e 2023 (todas as modalidades e só presencial) em DuckDB SQL direto do CSV do INEP (extraído do zip para um
      diretório temporário), somando as linhas brutas por célula, sem a soma por curso do script principal. 1e-9.
(ii)  R_N, R_B e R_N ÷ R_B (central, N+, B+) de t = 2014 e do agregado t = 2014–2017, k principal, em SQL. 1e-9.
(iii) Ingressantes Brancos e Negros 2014 e 2023 (Total, federal, privada) iguais ao `e6_superior_composicao` publicado.
      1e-9.
(iv)  % dos ingressantes de cada raça nos três cursos (E6) em 2023, em SQL. 1e-9.
(v)   s3 da PNADC por totais SQL (`r8_f5_ef1_verif.soma_sql`), 1e-9; EP por linearização reescrita linha a linha, 1e-6
      relativa; nas duas janelas.

Uso:
    python -m src.auditoria.r8_f5_ef6_verif
"""
from __future__ import annotations

import shutil
import tempfile
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.auditoria import r8_f5_ef1 as EF
from src.auditoria import r8_f5_ef1_verif as V1
from src.auditoria import r8_f5_ef6 as EF6
from src.auditoria.r8_f3_ppml import SAIDA
from src.processing.agregacoes_pnadc import OUTPUT_DIR

LINHAS: list[dict] = []
TOL_P, TOL_EP = 1e-9, 1e-6
ANOS_SQL = list(range(2014, 2024))


def registrar(item: str, pub: float, ind: float, tol: float, tipo: str = "absoluta") -> None:
    dif = abs(pub - ind) if tipo == "absoluta" else abs(pub - ind) / max(abs(ind), 1e-300)
    LINHAS.append({"item": item, "publicado": float(pub), "independente": float(ind), "diferenca": dif,
                   "tolerancia": tol, "tipo": tipo, "passa": bool(dif <= tol)})


# ===================================================================================================== #
# Censo Superior em SQL
# ===================================================================================================== #
def extrair(tmp: Path) -> None:
    for a in ANOS_SQL:
        z = zipfile.ZipFile(EF6.INEP / f"microdados_censo_da_educacao_superior_{a}.zip")
        nome = [n for n in z.namelist() if "CADASTRO_CURSOS" in n.upper() and n.upper().endswith(".CSV")][0]
        with z.open(nome) as src, open(tmp / f"cursos_{a}.csv", "wb") as dst:
            shutil.copyfileobj(src, dst)


def carregar(con: duckdb.DuckDBPyConnection, tmp: Path) -> None:
    sel = []
    for a in ANOS_SQL:
        sel.append(f"""SELECT {a} AS ano, CAST(CO_CURSO AS VARCHAR) AS curso,
                CAST(TP_CATEGORIA_ADMINISTRATIVA AS VARCHAR) AS cat, CAST(TP_MODALIDADE_ENSINO AS VARCHAR) AS modal,
                CAST(TP_GRAU_ACADEMICO AS VARCHAR) AS grau, CAST(CO_CINE_AREA_GERAL AS VARCHAR) AS cine,
                CAST(CO_CINE_AREA_DETALHADA AS VARCHAR) AS cine_det, upper(CAST(NO_CURSO AS VARCHAR)) AS nome,
                COALESCE(TRY_CAST(QT_ING_BRANCA AS DOUBLE), 0) AS ib,
                COALESCE(TRY_CAST(QT_ING_PRETA AS DOUBLE), 0) + COALESCE(TRY_CAST(QT_ING_PARDA AS DOUBLE), 0) AS inn,
                COALESCE(TRY_CAST(QT_ING_CORND AS DOUBLE), 0) AS ind,
                COALESCE(TRY_CAST(QT_CONC_BRANCA AS DOUBLE), 0) AS cb,
                COALESCE(TRY_CAST(QT_CONC_PRETA AS DOUBLE), 0) + COALESCE(TRY_CAST(QT_CONC_PARDA AS DOUBLE), 0) AS cn,
                COALESCE(TRY_CAST(QT_CONC_CORND AS DOUBLE), 0) AS cd
            FROM read_csv('{(tmp / f"cursos_{a}.csv").as_posix()}', delim = ';', header = true, encoding = 'latin-1',
                          all_varchar = true)
            WHERE TP_NIVEL_ACADEMICO = '1'""")
    con.execute("CREATE TABLE linhas AS " + " UNION ALL ".join(sel))
    con.execute("""CREATE TABLE cel AS SELECT *,
        CASE WHEN cat = '1' THEN 'federal' WHEN cat IN ('2','3') THEN 'estadual/municipal' ELSE 'privada' END AS rede
        FROM linhas""")


def verif_d(con, seg: pd.DataFrame) -> None:
    for a in (2014, 2023):
        for rot, filtro in (("todas as modalidades", "TRUE"), ("só presencial", "modal = '1'")):
            d = con.execute(f"""
                WITH c AS (SELECT rede, modal, COALESCE(cine, 'NA') AS cine, SUM(inn) AS n, SUM(ib) AS b
                           FROM cel WHERE ano = {a} AND {filtro} AND modal IN ('1','2') GROUP BY ALL)
                SELECT 0.5 * SUM(ABS(n / (SELECT SUM(n) FROM c) - b / (SELECT SUM(b) FROM c))) FROM c""").fetchone()[0]
            pub = float(seg[(seg["ano"] == a) & (seg["recorte"] == rot)]["D"].iloc[0])
            registrar(f"EF6 D {a} {rot}", pub, d, TOL_P)


def verif_pseudo(con, pc: pd.DataFrame) -> None:
    con.execute("""CREATE TABLE curso AS SELECT ano, curso, any_value(grau) AS grau, any_value(cine_det) AS cine_det,
                   SUM(ib) ib, SUM(inn) inn, SUM(ind) ind, SUM(cb) cb, SUM(cn) cn, SUM(cd) cd FROM cel GROUP BY ano, curso""")
    base = """
        WITH i AS (SELECT ano AS t, curso, ib, inn, ind,
                     CASE WHEN grau IN ('1','4') AND cine_det = '0912' THEN 6 WHEN grau IN ('1','4') THEN 5
                          WHEN grau = '2' AND cine_det = '0912' THEN 6 WHEN grau = '2' THEN 4
                          WHEN grau = '3' AND cine_det = '0912' THEN 6 WHEN grau = '3' THEN 3 END AS k
                   FROM curso WHERE ano BETWEEN 2014 AND 2017 AND ib >= 30 AND inn >= 30),
             p AS (SELECT i.*, c.cb, c.cn, c.cd FROM i JOIN curso c ON c.curso = i.curso AND c.ano = i.t + i.k
                   WHERE i.k IS NOT NULL AND i.t + i.k <= 2023 AND {filtro})
        SELECT SUM(ib), SUM(inn), SUM(ind), SUM(cb), SUM(cn), SUM(cd) FROM p"""
    for rot, filtro, var, grupo, rec in (("t 2014", "i.t = 2014", "principal (k da §13)", "2014", "por t"),
                                         ("agregado", "TRUE", "principal (k da §13)", "Total (t 2014–2017)", "agregado")):
        ib, inn, ind, cb, cn, cd = con.execute(base.format(filtro=filtro)).fetchone()
        lim = {"central": (cn / inn, cb / ib), "N+": ((cn + cd) / (inn + ind), cb / ib), "B+": (cn / inn, (cb + cd) / (ib + ind))}
        linha = pc[(pc["variante"] == var) & (pc["recorte"] == rec) & (pc["grupo"] == grupo)].iloc[0]
        for nome, (rn, rb) in lim.items():
            registrar(f"EF6 pseudo-coorte {rot} R_N {nome}", linha[f"R_N {nome}"], rn, TOL_P)
            registrar(f"EF6 pseudo-coorte {rot} R_B {nome}", linha[f"R_B {nome}"], rb, TOL_P)
            registrar(f"EF6 pseudo-coorte {rot} R_N/R_B {nome}", linha[f"R_N/R_B {nome}"], rn / rb, TOL_P)


def verif_e6() -> None:
    e6 = pd.read_parquet(OUTPUT_DIR / "e6_superior_composicao.parquet")
    e6 = e6[e6["recorte"] == "razão concluintes ÷ ingressantes"]
    meu = pd.read_csv(SAIDA / "r8_f5_ef6_totais_e6.csv")
    for _, r in meu.iterrows():
        pub = e6[(e6["ano"] == r["ano"]) & (e6["grupo"] == r["grupo"]) & (e6["fluxo"] == r["raca"])]["total"]
        registrar(f"EF6 ingressantes {r['raca']} {r['ano']} {r['grupo']} = E6 publicado", r["ingressantes"],
                  float(pub.iloc[0]), TOL_P)


def verif_alto(con, ar: pd.DataFrame) -> None:
    r = con.execute("""
        SELECT SUM(CASE WHEN sel THEN inn END) / SUM(inn), SUM(CASE WHEN sel THEN ib END) / SUM(ib) FROM (
          SELECT inn, ib, ((nome LIKE '%MEDICINA%' AND nome NOT LIKE '%VETERIN%') OR nome LIKE '%DIREITO%'
                           OR nome LIKE '%ENGENHARIA%') AS sel FROM cel WHERE ano = 2023)""").fetchone()
    linha = ar[(ar["ano"] == 2023) & (ar["grupo"] == "Três cursos (E6)")].iloc[0]
    registrar("EF6 alto retorno 2023 % dos ingressantes negros", linha["pct_dos_ing_negros"], 100 * r[0], TOL_P)
    registrar("EF6 alto retorno 2023 % dos ingressantes brancos", linha["pct_dos_ing_brancos"], 100 * r[1], TOL_P)
    r = con.execute("""
        SELECT SUM(CASE WHEN sel THEN inn END) / SUM(inn), SUM(CASE WHEN sel THEN ib END) / SUM(ib) FROM (
          SELECT inn, ib, (cine_det = '0912' OR nome LIKE '%DIREITO%' OR nome LIKE '%ENGENHARIA%') AS sel
          FROM cel WHERE ano = 2023)""").fetchone()
    linha = ar[(ar["ano"] == 2023) & (ar["grupo"] == "Três cursos (Medicina pela CINE)")].iloc[0]
    registrar("EF6 alto retorno (Medicina pela CINE) 2023 % dos ingressantes negros", linha["pct_dos_ing_negros"],
              100 * r[0], TOL_P)
    registrar("EF6 alto retorno (Medicina pela CINE) 2023 % dos ingressantes brancos", linha["pct_dos_ing_brancos"],
              100 * r[1], TOL_P)


# ===================================================================================================== #
# PNADC
# ===================================================================================================== #
def z_lnrazao(m: pd.DataFrame, cn: str, cd: str) -> np.ndarray:
    w = m["V1028"].to_numpy(float)
    a = (m["V2009"] >= 25).to_numpy() & (m["V2009"] <= 29).to_numpy()
    z = np.zeros(len(m))
    for g, sinal in (("Branca", 1.0), ("Negra", -1.0)):
        dg = a & (m["g"] == g).to_numpy()
        for c, s2 in ((cn, 1.0), (cd, -1.0)):
            mk = dg & m[c].to_numpy(bool)
            z += sinal * s2 * np.where(mk, w, 0.0) / w[mk].sum()
    return z


def ep_de_z(m: pd.DataFrame, z: np.ndarray) -> float:
    t = pd.DataFrame({"h": m["Estrato"].astype(str), "j": m["UPA"].astype(str), "z": z}).groupby(["h", "j"])["z"].sum()
    t = t.reset_index()
    nh = t.groupby("h")["z"].transform("size")
    mh = t.groupby("h")["z"].transform("mean")
    dev = np.where(nh > 1, t["z"] - mh, t["z"] - t["z"].mean())
    f = np.where(nh > 1, nh / (nh - 1).clip(lower=1), 1.0)
    return float(np.sqrt(np.sum(f * dev ** 2)))


def verif_pnadc(pn: pd.DataFrame) -> None:
    for jan in EF.CONFIRMATORIAS:
        tris = EF.JANELAS[jan]
        s = {c: V1.soma_sql(tris, 25, 29, V1.COND[c]) for c in ("c2", "c3", "c4")}
        L3 = np.log(s["c3"]["Branca"] / s["c2"]["Branca"]) - np.log(s["c3"]["Negra"] / s["c2"]["Negra"])
        L4 = np.log(s["c4"]["Branca"] / s["c3"]["Branca"]) - np.log(s["c4"]["Negra"] / s["c3"]["Negra"])
        p = pn[pn["janela"] == jan].iloc[0]
        registrar(f"EF6 {jan} L3 (SQL)", p["L3"], L3, TOL_P)
        registrar(f"EF6 {jan} L4 (SQL)", p["L4"], L4, TOL_P)
        registrar(f"EF6 {jan} s3 (SQL)", p["s3_parcela_acesso"], L3 / (L3 + L4), TOL_P)
        m = V1.micro_sql(tris, 6, 34)
        z3, z4 = z_lnrazao(m, "c3", "c2"), z_lnrazao(m, "c4", "c3")
        S = L3 + L4
        s3 = L3 / S
        registrar(f"EF6 {jan} EP s3 (Taylor reescrito)", p["ep_s3"], ep_de_z(m, (z3 - s3 * (z3 + z4)) / S), TOL_EP,
                  "relativa")
        registrar(f"EF6 {jan} EP L3 + L4 (Taylor reescrito)", p["ep_L3_mais_L4"], ep_de_z(m, z3 + z4), TOL_EP,
                  "relativa")
        del m


def main() -> None:
    seg = pd.read_csv(SAIDA / "r8_f5_ef6_segmentacao.csv")
    pc = pd.read_csv(SAIDA / "r8_f5_ef6_pseudocoorte.csv")
    ar = pd.read_csv(SAIDA / "r8_f5_ef6_alto_retorno.csv")
    pn = pd.read_csv(SAIDA / "r8_f5_ef6_pnadc.csv")
    verif_pnadc(pn)
    verif_e6()
    tmp = Path(tempfile.mkdtemp(prefix="r8_ef6_"))
    try:
        extrair(tmp)
        con = duckdb.connect()
        carregar(con, tmp)
        verif_d(con, seg)
        verif_alto(con, ar)
        verif_pseudo(con, pc)
        con.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    v = pd.DataFrame(LINHAS)
    v.to_csv(SAIDA / "r8_f5_ef6_verif.csv", index=False)
    print(f"verificações: {int(v['passa'].sum())} de {len(v)}; máx. dif. pontual "
          f"{v[v['tolerancia'] == TOL_P]['diferenca'].max():.2e}; máx. dif. EP (rel.) "
          f"{v[v['tolerancia'] == TOL_EP]['diferenca'].max():.2e}")
    print(v[~v["passa"]].to_string())


if __name__ == "__main__":
    main()
