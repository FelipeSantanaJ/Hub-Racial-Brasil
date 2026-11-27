"""Fase R, roteiro F1 (c), pergunta 8: a queda do hiato muda com o deflator nacional no lugar do deflator por UF?

Um deflator nacional é um escalar por trimestre e cancela na razão M_B/M_N: H_t(nacional) = H_t(nominal). Confere-se
isso no número (deflator nacional = média dos deflatores das UFs ponderada pela população de P1 do trimestre) e
compara-se D_nac com D_UF, com EP da diferença pareada por Taylor conjunto (`faseR_f1_tendencia`) e, nas pontas, pelas
réplicas do IBGE. Critério fixado em `faseR_f1_desenho.md` (c).

Uso: python -m src.auditoria.faseR_f1_deflator   → docs/auditoria/faseR_f1_deflator.csv
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

from src.auditoria.faseR_f1_tendencia import (AUD, DEFLATOR, EXTRATO, REPLICADOS, h_de, painel, totais, var_taylor)

SAIDA = AUD / "faseR_f1_deflator.csv"
R = 200
CONTRASTES = {"ponta a ponta 2012T1→2026T2": [(2012, 1), (2026, 2)], "queda de 2021 (2020T3→2021T4)": [(2020, 3), (2021, 4)]}


def h_nacional(ano: int, tri: int) -> float:
    """H com y = VD4016 × deflator nacional (média dos deflatores das UFs ponderada por V1028 de P1)."""
    return duckdb.sql(f"""
        WITH p AS (SELECT p.*, d.deflator_habitual df
                   FROM read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') p
                   JOIN read_parquet('{DEFLATOR.as_posix()}') d ON d.ano = {ano} AND d.trimestre = {tri} AND d.UF = p.UF
                   WHERE p.VD4002 = '1' AND p.V2009 >= 18 AND p.VD4016 > 0 AND p.V2010 IN ('1','2','4')),
             n AS (SELECT sum(V1028 * df) / sum(V1028) dn FROM p)
        SELECT 100 * ((sum(CASE WHEN V2010 = '1' THEN V1028 * VD4016 * dn END) / sum(CASE WHEN V2010 = '1' THEN V1028 END))
                    / (sum(CASE WHEN V2010 <> '1' THEN V1028 * VD4016 * dn END) / sum(CASE WHEN V2010 <> '1' THEN V1028 END)) - 1)
        FROM p, n""").fetchone()[0]


def h_replicas(ano: int, tri: int) -> tuple[np.ndarray, np.ndarray]:
    """(H_UF, H_nom) nas colunas [principal, réplicas 1..200]."""
    rep = ", ".join(f"r.V1028{i:03d}" for i in range(1, R + 1))
    d = duckdb.sql(f"""
        SELECT p.V2010 = '1' b, p.VD4016 y, p.VD4016 * d.deflator_habitual yd, p.V1028, {rep}
        FROM read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') p
        JOIN read_parquet('{REPLICADOS.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') r USING (UPA, V1008, V1014, V2003)
        JOIN read_parquet('{DEFLATOR.as_posix()}') d ON d.ano = {ano} AND d.trimestre = {tri} AND d.UF = p.UF
        WHERE p.VD4002 = '1' AND p.V2009 >= 18 AND p.VD4016 > 0 AND p.V2010 IN ('1','2','4')""").df()
    W = d.drop(columns=["b", "y", "yd"]).to_numpy(float); b = d.b.to_numpy(bool)

    def H(y):
        return 100 * ((y[b] @ W[b] / W[b].sum(0)) / (y[~b] @ W[~b] / W[~b].sum(0)) - 1)
    return H(d.yd.to_numpy(float)), H(d.y.to_numpy(float))


def main() -> pd.DataFrame:
    linhas = []
    for nome, qs in CONTRASTES.items():
        c = [1.0, -1.0]
        d_uf = sum(ci * h_de(totais(a, t)) for (a, t), ci in zip(qs, c))
        d_nom = sum(ci * h_de(totais(a, t, False)) for (a, t), ci in zip(qs, c))
        d_nac = sum(ci * h_nacional(a, t) for (a, t), ci in zip(qs, c))
        p = pd.concat([painel(qs, c, False), painel(qs, [-x for x in c], True)], ignore_index=True)
        linha = dict(contraste=nome, D_UF=d_uf, D_nacional=d_nac, D_nominal=d_nom, diferenca=d_nac - d_uf,
                     ep_dif_taylor=np.sqrt(var_taylor(p)), dif_nacional_nominal=abs(d_nac - d_nom))
        if qs == [(2012, 1), (2026, 2)]:
            (u1, n1), (u2, n2) = h_replicas(2012, 1), h_replicas(2026, 2)
            th = (n1 - n2) - (u1 - u2)
            linha["ep_dif_replicas"] = float(np.sqrt(np.sum((th[1:] - th[0]) ** 2) / (R - 1)))
        linhas.append(linha)
    out = pd.DataFrame(linhas)
    ep = out[["ep_dif_taylor", "ep_dif_replicas"]].max(axis=1)
    out["z"] = out.diferenca / ep
    out["muda"] = (out.diferenca.abs() >= 1) | (out.z.abs() >= 1.959963984540054)
    out.to_csv(SAIDA, index=False, float_format="%.10g")
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(main().to_string())
