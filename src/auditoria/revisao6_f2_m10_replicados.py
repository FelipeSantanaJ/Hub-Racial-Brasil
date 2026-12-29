"""Revisão 6, correções, Fase 2 (m10): o EP das regressões da D1 conferido contra os 200 pesos replicados do IBGE.

O EP dos coeficientes da D1 vem da função de influência do WLS linearizada por Estrato/UPA (`bloco_d.Sistema`,
`bloco_d.ep_de`). Até aqui só médias, razões e quantis tinham sido conferidos por réplicas (`faseR_replicados`);
o README dizia "Não vale para regressões".

Conferência feita aqui, num só trimestre com réplicas extraídas (2026T2): a mesma amostra P1 da D1 (`micro_d` +
`_amostra_p1`), o mesmo X (`montar_x`, 8 blocos, colunas colineares removidas com o peso principal e mantidas fixas
nas réplicas) e o mesmo y (ln da renda deflacionada). Para cada réplica r, o WLS é refeito com o peso V1028r e o
coeficiente de raça (Negra − Branca) é guardado; EP = √(Σ(θ_r − θ̂)² / (R − 1)), a convenção de `faseR_replicados`.

Estatísticas: hiato bruto (E0) e condicional (E8), Branca − Negra, em log-pontos. Não confere Gelbach nem Shapley
(as parcelas por bloco), nem o PPML, nem a janela de quatro trimestres que a D1 publica: é uma checagem do método
de EP num trimestre, não um recálculo dos números publicados.

Saída: `docs/auditoria/revisao6_f2_m10_replicados.csv`.

Uso: python -m src.auditoria.revisao6_f2_m10_replicados
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import duckdb
import numpy as np

from src.auditoria.faseR_replicados import CHAVES, EXTRATO, R, REPLICADOS, ep
from src.processing import bloco_d as D
from src.utils import populacao as pop

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "revisao6_f2_m10_replicados.csv"
ANO, TRI = 2026, 2


def pesos_replicados(con, n_esperado: int, peso: np.ndarray) -> np.ndarray:
    """Réplicas das mesmas pessoas e na mesma ordem de `micro_d` (filtro e ORDER BY iguais)."""
    rep = ", ".join(f"r.V1028{i:03d}" for i in range(1, R + 1))
    q = f"""
        SELECT m.V1028 AS w0, {rep}
        FROM read_parquet('{EXTRATO.as_posix()}/ano={ANO}/trimestre={TRI}/*.parquet') m
        JOIN read_parquet('{REPLICADOS.as_posix()}/ano={ANO}/trimestre={TRI}/*.parquet') r USING ({", ".join(CHAVES)})
        WHERE m.V2009 >= {pop.IDADE_MINIMA_REFERENCIA} AND m.V2010 IN ('1','2','4','5') AND m.V2007 IN ('1','2')
        ORDER BY m.UPA, m.V1008, m.V1014, m.V2003"""
    W = con.execute(q).df().to_numpy(float)
    if len(W) != n_esperado:
        raise SystemExit(f"réplicas: {len(W)} linhas, micro_d: {n_esperado}")
    if not np.allclose(W[:, 0], peso):
        raise SystemExit("V1028 das réplicas ≠ peso de micro_d (ordem ou amostra diferentes)")
    return W[:, 1:]


def main(argv: list[str]) -> int:
    con = duckdb.connect()
    con.execute("PRAGMA disable_progress_bar")
    m0 = D.micro_d(con, [(ANO, TRI)])
    W = pesos_replicados(con, len(m0), m0["peso"].to_numpy(float))
    ok = (m0["em_p1"] & m0["renda"].notna() & (m0["renda"] > 0) & m0["horas"].notna() & (m0["horas"] > 0)).to_numpy()
    m = D._amostra_p1(m0)
    W = W[ok]
    assert len(m) == len(W)
    X, idx = D.montar_x(m, D.BLOCOS)
    y = np.log(m["renda"].to_numpy(float))
    w = m["peso"].to_numpy(float)
    upa, est = m["upa"].to_numpy(), m["estrato"].to_numpy()
    j = 1 + D.RACAS_D.index("Negra")
    s = D.Sistema(X, y, w)
    seq = D.aninhadas(s, idx, D.BLOCOS, j)
    alvo = {"E0 (bruto)": 0, "E8 (completo)": len(D.BLOCOS)}
    cols = {"E0 (bruto)": idx["base"], "E8 (completo)": np.concatenate([idx["base"]] + [idx[b] for b in D.BLOCOS])}
    linhas = []
    for nome, k in alvo.items():
        _, coef, psi = seq[k]
        th = [-coef]
        for r in range(R):
            sr = D.Sistema(X, y, W[:, r])
            th.append(-float(sr.beta(cols[nome])[j]))
            if (r + 1) % 50 == 0:
                print(f"  {nome}: réplica {r + 1}/{R}", flush=True)
        th = np.array(th)
        ep_lin, ep_rep = D.ep_de(psi, upa, est), ep(th)
        linhas.append({"trimestre": f"{ANO}T{TRI}", "estatistica": f"hiato Branca − Negra {nome}, log-pontos",
                       "valor": th[0], "ep_linearizado": ep_lin, "ep_replicados": ep_rep,
                       "razao_rep_lin": ep_rep / ep_lin, "n": len(m)})
    with open(SAIDA, "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(linhas[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(linhas)
    for x in linhas:
        print(x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
