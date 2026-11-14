"""Rumo ao 8, Fase 3: verificação independente (regra 3) de R8.3.1 e R8.3.2.

- E0 PPML × ln(M_B/M_N) em SQL direto no microdado (2026T2, 2012T1); 1e-9.
- β de Negra em PPML (E0, E4, E8; 2026T2) por `statsmodels` GLM Poisson (Newton, outro motor); 1e-9.
- EP de E8 PPML (2026T2): ψ por `score_obs` e `hessian` do statsmodels; variância por Estrato/UPA em SQL; 1e-6 relativo.
- PT1 log-OLS por `statsmodels` WLS; δ de Oster à mão a partir dos R² e β do WLS; RV por t²/(t² + gl); 1e-9.

Uso:
    python -m src.auditoria.r8_f3_verif
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.auditoria.r8_f3_ppml import SAIDA, micro_f3
from src.auditoria.r8_f3_pretrat import coorte, montar
from src.processing.agregacoes_pnadc import DEFLATOR_PATH, PARQUET_GLOB
from src.processing.bloco_d import BLOCOS, JANELAS, _amostra_p1, montar_x
from src.auditoria.r8_f3_ppml import p1_manchete
from src.utils import populacao as pop

LINHAS: list[dict] = []


def registra(item: str, publicado: float, independente: float, tol: float, relativa: bool = False) -> None:
    dif = abs(publicado - independente) / (abs(publicado) if relativa else 1.0)
    LINHAS.append({"item": item, "publicado": publicado, "independente": independente, "diferenca": dif,
                   "tolerancia": tol, "tipo": "relativa" if relativa else "absoluta", "passa": dif <= tol})
    print(f"  {item}: {publicado:.12g} × {independente:.12g} (dif {dif:.2e}) {'ok' if dif <= tol else 'FALHA'}",
          flush=True)


def ln_razao_sql(con, ano: int, tri: int) -> float:
    return float(con.execute(f"""
        WITH p AS (
          SELECT CASE WHEN m.V2010 = '1' THEN 'B' ELSE 'N' END AS g, m.V1028 AS w, m.VD4016 * d.deflator_habitual AS y
          FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
          JOIN read_parquet('{DEFLATOR_PATH}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
          WHERE m.ano = {ano} AND m.trimestre = {tri} AND m.V2009 >= {pop.IDADE_MINIMA_REFERENCIA}
            AND m.V2010 IN ('1','2','4') AND m.V2007 IN ('1','2') AND {pop.REFERENCIA.sql('m')} AND m.VD4016 > 0)
        SELECT LN((SUM(w * y) FILTER (WHERE g = 'B') / SUM(w) FILTER (WHERE g = 'B'))
                / (SUM(w * y) FILTER (WHERE g = 'N') / SUM(w) FILTER (WHERE g = 'N'))) FROM p""").fetchone()[0])


def var_sql(con, psi: np.ndarray, upa, est) -> float:
    """Variância do total de ψ por Estrato/UPA (n_h/(n_h − 1) Σ (z_hu − z̄_h)²; estrato de UPA única centrado na
    média geral das UPAs), escrita em SQL."""
    con.register("psi", pd.DataFrame({"z": psi, "upa": pd.Series(upa).astype(str), "est": pd.Series(est).astype(str)}))
    return float(con.execute("""
        WITH u AS (SELECT est, upa, SUM(z) AS t FROM psi GROUP BY est, upa),
             h AS (SELECT est, COUNT(*) AS nh, AVG(t) AS mh FROM u GROUP BY est),
             g AS (SELECT AVG(t) AS mg FROM u)
        SELECT SUM(CASE WHEN h.nh > 1 THEN h.nh / (h.nh - 1.0) * (u.t - h.mh) ^ 2 ELSE (u.t - g.mg) ^ 2 END)
        FROM u JOIN h USING (est), g""").fetchone()[0])


def verif_31(con) -> None:
    fech = pd.read_csv(SAIDA / "r8_f3_d1_fechamento.csv").set_index("amostra")
    esc = pd.read_csv(SAIDA / "r8_f3_d1_escalas.csv")
    for nome, (a, t) in (("2026T2", (2026, 2)), ("2012T1", (2012, 1))):
        registra(f"R8.3.1 E0 PPML = ln(M_B/M_N) {nome} (SQL)", fech.loc[nome, "e0_ppml"], ln_razao_sql(con, a, t), 1e-9)
    m = micro_f3(con, [(2026, 2)])
    u = _amostra_p1(m)
    X, idx = montar_x(u, BLOCOS)
    y = u["renda"].to_numpy(float)
    y = y / np.average(y, weights=u["peso"].to_numpy(float))
    w = u["peso"].to_numpy(float)
    sel = esc[(esc["amostra"] == "2026T2") & (esc["raca"] == "Negra") & (esc["escala"] == "PPML")].set_index("especificacao")
    for k in (0, 4, 8):
        cols = np.concatenate([idx["base"], *[idx[b] for b in BLOCOS[:k]]])
        mod = sm.GLM(y, X[:, cols], family=sm.families.Poisson(), freq_weights=w)
        r = mod.fit(method="newton", maxiter=200, tol=1e-13, disp=False)
        esp = sel.index[k]
        registra(f"R8.3.1 β Negra PPML {esp} 2026T2 (statsmodels)", sel.loc[esp, "hiato_lp"], -float(r.params[1]), 1e-9)
        if k == 8:
            H = mod.hessian(r.params)
            a = np.linalg.solve(-H, np.eye(len(cols))[1])
            psi = mod.score_obs(r.params) @ a
            ep = np.sqrt(var_sql(con, psi, u["upa"].to_numpy(), u["estrato"].to_numpy()))
            registra("R8.3.1 EP Negra PPML E8 2026T2 (score/hessian statsmodels + SQL)", sel.loc[esp, "ep"], ep, 1e-6,
                     relativa=True)
    d1 = pd.read_parquet(SAIDA.parents[1] / "data" / "processed" / "d1_aninhada.parquet")
    pub = d1[(d1["periodo"] == "2026T2") & (d1["raca"] == "Negra")].set_index("especificacao")
    ols = esc[(esc["amostra"] == "2026T2") & (esc["raca"] == "Negra") & (esc["escala"] == "log-OLS")].set_index("especificacao")
    for esp in ("E0", "E8 + atividade"):
        registra(f"R8.3.1 log-OLS {esp} 2026T2 = d1_aninhada publicado", ols.loc[esp, "hiato_lp"],
                 pub.loc[esp, "hiato_condicional_lp"], 1e-9)


def verif_32(con) -> None:
    coef = pd.read_csv(SAIDA / "r8_f3_pt_coeficientes.csv")
    sens = pd.read_csv(SAIDA / "r8_f3_pt_sensibilidade.csv")
    for janela, tris in JANELAS.items():
        u = p1_manchete(micro_f3(con, tris))
        u = u[u["raca"].isin(["Branca", "Negra"])].reset_index(drop=True)
        X, idx = montar(u, ["idade", "sexo"], {"coorte": coorte(u)})
        y, w = np.log(u["renda"].to_numpy(float)), u["peso"].to_numpy(float)
        c = coef[(coef["janela"] == janela) & (coef["amostra"] == "P1") & (coef["escala"] == "log-OLS")].set_index("modelo")
        r0 = sm.WLS(y, X[:, idx["base"]], weights=w).fit()
        r1 = sm.WLS(y, X, weights=w).fit()
        registra(f"R8.3.2 β Negra PT1 log-OLS {janela} (statsmodels WLS)", c.loc["PT1", "hiato_lp"], -float(r1.params[1]), 1e-9)
        s = sens[(sens["janela"] == janela) & (sens["amostra"] == "P1")]
        # δ de Oster à mão: δ = β̃ / [(β̊ − β̃)(Rmax − R̃)/(R̃ − R̊)]
        b0, b1, R0, R1 = r0.params[1], r1.params[1], r0.rsquared, r1.rsquared
        rmax = min(1.3 * R1, 1.0)
        delta = b1 / ((b0 - b1) * (rmax - R1) / (R1 - R0))
        pub = s[(s["metodo"] == "Oster") & s["parametro"].str.startswith("R²max = min")]["delta_para_zero"].iloc[0]
        registra(f"R8.3.2 δ Oster (1,3·R̃) {janela} (à mão, R² do WLS)", pub, delta, 1e-9, relativa=True)
        t = r1.tvalues[1]
        r2p = t * t / (t * t + r1.df_resid)
        f = np.sqrt(r2p / (1 - r2p))
        rv = 0.5 * (np.sqrt(f ** 4 + 4 * f ** 2) - f ** 2)
        pub_rv = s[s["parametro"] == "RV (q = 1)"]["rv_q1"].iloc[0]
        registra(f"R8.3.2 RV (q = 1) {janela} (t²/(t² + gl))", pub_rv, rv, 1e-9)


def main() -> None:
    con = duckdb.connect()
    verif_31(con)
    verif_32(con)
    df = pd.DataFrame(LINHAS)
    df.to_csv(SAIDA / "r8_f3_verif.csv", index=False)
    print(f"{int(df['passa'].sum())} de {len(df)} passam", flush=True)


if __name__ == "__main__":
    main()
