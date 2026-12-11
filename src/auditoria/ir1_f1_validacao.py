"""IR1, F1 — consistência das tabelas de centis do IRPF e validação (i) da ficha (Grandes Números).

Lê `data/raw/externos/parquet/irpf_centis.parquet` e `irpf_gn_totais.parquet` (gerados por
`python -m src.ingestion.receita_irpf --parquet`) e confere, por AC e tabela (ordenação):
  C1 décimos do centil 100 somam o centil 100 (quantidade e soma da renda de ordenação);
  C2 décimos do último décimo somam o último décimo;
  C3 limites superiores não decrescentes (centis 1–100, décimos, décimos do décimo);
  C4 média = soma ÷ quantidade (erro relativo ≤ 0,1%);
  C5 acumulada do centil 100 = soma dos 100 centis (≤ 0,1%);
  C6 centis 1–100 com a mesma quantidade (desvio ≤ 1% da média);
  V1 validação (i) da ficha: quantidade e renda tributável da Tabela I × Tabela 1 dos Grandes Números (≤ 0,5%);
     pelo Desvio IR1-1 vale só para AC ≥ 2021 (antes, centis e GN são extrações de datas diferentes: informativo).
Nenhuma conta envolve raça nem a PNADC. Saída: `docs/auditoria/ir1_f1_validacao.csv`; código ≠ 0 se algo falhar.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PQ = RAIZ / "data" / "raw" / "externos" / "parquet"
SAIDA = RAIZ / "docs" / "auditoria" / "ir1_f1_validacao.csv"
TOL_GN, TOL_ARIT, TOL_TAM = 0.005, 0.001, 0.01
AC_V1, AC_FORA = 2021, (2018,)    # Desvios IR1-1 e IR1-2 (aprovados pelo Felipe em 11/12/2026)


def colunas(c: pd.DataFrame) -> dict[str, str]:
    """Nomes das colunas de ordenação de uma tabela (mudam com a renda que ordena: RTB, RB1, …)."""
    nomes = c.coluna.unique()
    achar = lambda rx: next(n for n in nomes if pd.Series([n]).str.contains(rx, regex=True)[0])
    return {"qtd": achar(r"^Quantidade de Contribu"), "lim": achar(r"\| Limite superior"),
            "soma": achar(r"\| Soma d"), "acum": achar(r"Acumulad"), "media": achar(r"\| Media")}


def main() -> int:
    c = pd.read_parquet(PQ / "irpf_centis.parquet")
    gn = pd.read_parquet(PQ / "irpf_gn_totais.parquet").set_index("ac")
    res = []

    def reg(ac, tab, teste, ok, valor, detalhe=""):
        res.append({"ac": ac, "tabela": tab, "teste": teste, "ok": bool(ok), "valor": valor, "detalhe": detalhe})

    for (ac, tab), g in c.groupby(["ac", "tabela"]):
        k = colunas(g)
        w = g[g.coluna.isin(k.values())].pivot_table(index=["nivel", "ordem"], columns="coluna", values="valor")
        w = w.rename(columns={v: n for n, v in k.items()})
        cc, m, dm = w.loc["c"].sort_index(), w.loc["m"].sort_index(), w.loc["dm"].sort_index()
        for nome, parte, todo in (("C1", m, cc.loc[100]), ("C2", dm, m.loc[10])):
            for v in ("qtd", "soma"):
                e = abs(parte[v].sum() / todo[v] - 1)
                reg(ac, tab, f"{nome} {v}", e <= TOL_ARIT, e)
        for nome, s in (("c", cc.lim), ("m", m.lim), ("dm", dm.lim)):
            quedas = int((np.diff(s.values) < 0).sum())
            reg(ac, tab, f"C3 limites {nome}", quedas == 0, quedas, "nº de quedas")
        todas = pd.concat([cc, m, dm])
        todas = todas[todas.qtd > 0]
        e = (todas.media - todas.soma / todas.qtd).abs() / todas.media.abs().clip(lower=1)
        reg(ac, tab, "C4 media", e.max() <= TOL_ARIT, float(e.max()))
        e = abs(cc.acum.loc[100] / cc.soma.sum() - 1)
        reg(ac, tab, "C5 acumulada", e <= TOL_ARIT, e)
        e = (cc.qtd / cc.qtd.mean() - 1).abs().max()
        reg(ac, tab, "C6 tamanho", e <= TOL_TAM, float(e))
        if tab == "I":
            for v, col in (("qtd", "qtde"), ("soma", "rend_tributavel")):
                e = cc[v].sum() / gn.loc[ac, col] - 1
                # Desvio IR1-1 (aprovado 11/12/2026): V1 só vale para AC ≥ 2021 (mesma extração); antes, informativo.
                # Desvio IR1-2: AC 2018 fora do estudo (topo corrompido na fonte); C1–C6 seguem conferidos.
                aplica = ac >= AC_V1 and ac not in AC_FORA
                reg(ac, tab, f"V1 {v} × GN" + ("" if aplica else " (informativo)"),
                    abs(e) <= TOL_GN or not aplica, float(e), f"centis {cc[v].sum():.6g}; GN {gn.loc[ac, col]:.6g}")
    r = pd.DataFrame(res)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    r.to_csv(SAIDA, index=False, float_format="%.6g")
    falhas = r[~r.ok]
    print(r.groupby("teste").ok.agg(["sum", "size"]).to_string())
    print(r[r.teste.str.startswith("V1")].to_string(index=False))
    if len(falhas):
        print("FALHAS:\n" + falhas.to_string(index=False))
    return 1 if len(falhas) else 0


if __name__ == "__main__":
    sys.exit(main())
