"""IR1, S3 — F1: confere o painel "Perfil do Beneficiário" do IRPF contra os centis e calcula a composição S3.

Lê a coleta mais recente de `data/raw/externos/receita_irpf/painel_perfil/` (gerada por
`python -m src.ingestion.receita_painel_irpf`) e os centis do IR1 (`irpf_centis.parquet`).

Conferências (descritivas: os critérios não foram fixados antes de ver os números; ver `ir1_s3_f1.md`):
 a) exercício 2025 (AC 2024) do painel × centis AC 2024 (Tabela I): declarantes e rendimento total
    (RTB + tributação exclusiva + isentos);
 b) faixa "Superior a R$ 1,2 mi" do exercício 2025 × pessoas e renda acima de R$ 1,2 mi na Tabela V (RB4) dos
    centis AC 2024, com interpolação linear no milésimo que contém R$ 1,2 mi.
Composição S3 (ficha IR1, §5): por faixa de rendimento total do exercício 2026 (AC 2025, o único com raça/cor),
em 3 grupos (branca, negra = preta + parda, outra = amarela + indígena), com "Não Informado" todo branco (S3a)
ou todo negro (S3b), mais a composição só entre quem informou (descritiva).

Saídas: `docs/auditoria/ir1_s3_f1_conferencia.csv` e `docs/auditoria/ir1_s3_f1_composicao.csv`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"
PAINEL = RAIZ / "data" / "raw" / "externos" / "receita_irpf" / "painel_perfil"
PQ = RAIZ / "data" / "raw" / "externos" / "parquet"
TOPO = "Superior a R$ 1,2 mi"
FAIXAS = ["0 a R$ 200 mil", "R$ 200 mil a R$ 600 mil", "R$ 600 mil a R$ 1,2 mi", TOPO]
GRUPO = {"Branca": "branca", "Preta": "negra", "Parda": "negra", "Amarela": "outra", "Indígena": "outra",
         "Não Informado": "nao_informado"}


def painel() -> tuple[pd.DataFrame, str]:
    pasta = sorted(p for p in PAINEL.iterdir() if (p / "_fonte.json").exists())[-1]
    d = pd.read_csv(pasta / "painel_perfil.csv", dtype={"an_exercicio": int})
    d.columns = ["exercicio", "raca_cor", "faixa", "n", "rend_total", "rend_trib"]
    return d, pasta.name


def centis(ac: int, tabela: str) -> pd.DataFrame:
    c = pd.read_parquet(PQ / "irpf_centis.parquet")
    return c[(c.ac == ac) & (c.tabela == tabela)]


def acima(ac: int, corte: float) -> tuple[float, float]:
    """Pessoas e RB4 acima de `corte` na Tabela V: c1–c99, m1–m9, dm1–dm10 (a ordem do IR1)."""
    c = centis(ac, "V")
    p = c.pivot_table(index=["nivel", "ordem"], columns="coluna", values="valor")
    p = p.rename(columns={"Quantidade de Contribu intes": "n", "RB4 | Limite superior de RB4 do Centil": "lim",
                          "RB4 | Soma de RB4 do Centil": "soma"})[["n", "lim", "soma"]]
    u = pd.concat([p.loc["c"].loc[1:99], p.loc["m"].loc[1:9], p.loc["dm"]]).reset_index(drop=True)
    u["ini"] = u.lim.shift(1).fillna(0.0)
    n = s = 0.0
    for _, r in u.iterrows():
        if r.ini >= corte:
            n, s = n + r.n, s + r.soma
        elif r.lim > corte:                      # unidade que contém o corte: fração linear
            f = (r.lim - corte) / (r.lim - r.ini)
            n, s = n + f * r.n, s + f * r.n * (corte + r.lim) / 2
    return n, s


def main() -> int:
    d, data = painel()
    conf = []
    e25 = d[d.exercicio == 2025]
    c1 = centis(2024, "I").query("nivel == 'c'").groupby("coluna").valor.sum()
    n_c = c1[c1.index.str.startswith("Quantidade de Contribu")].sum()
    r_c = (c1["RTB (Renda Tributavel Bruta) | Soma da RTB do Centil"]
           + c1[c1.index.str.startswith(("Rendimentos Sujeitos", "Rendimentos Isentos"))].sum())
    conf += [{"conferencia": "a) declarantes", "painel": e25.n.sum(), "centis": n_c},
             {"conferencia": "a) rendimento total", "painel": e25.rend_total.sum(), "centis": r_c}]
    t = e25[e25.faixa == TOPO]
    n_t, s_t = acima(2024, 1_200_000)
    conf += [{"conferencia": "b) pessoas acima de R$ 1,2 mi (RB4)", "painel": t.n.sum(), "centis": n_t},
             {"conferencia": "b) renda acima de R$ 1,2 mi (RB4)", "painel": t.rend_total.sum(), "centis": s_t}]
    conf = pd.DataFrame(conf)
    conf["dif_pct"] = 100 * (conf.painel / conf.centis - 1)

    e26 = d[d.exercicio == 2026].assign(grupo=lambda x: x.raca_cor.map(GRUPO))
    if e26.grupo.isna().any():
        raise SystemExit(f"raça/cor sem grupo: {sorted(e26[e26.grupo.isna()].raca_cor.unique())}")
    if set(d[d.exercicio == 2025].raca_cor) != {"Não Informado"}:
        print("aviso: o exercício 2025 passou a ter raça/cor informada; rever a ficha")
    comp = []
    for faixa in FAIXAS + ["todas"]:
        g = (e26 if faixa == "todas" else e26[e26.faixa == faixa]).groupby("grupo").n.sum()
        tot, ni = g.sum(), g.get("nao_informado", 0)
        inf = tot - ni
        for S, b, n_ in (("S3a", g.branca + ni, g.negra), ("S3b", g.branca, g.negra + ni),
                         ("so_informados", g.branca * tot / inf, g.negra * tot / inf)):
            o = tot - b - n_
            comp.append({"exercicio": 2026, "ac": 2025, "faixa": faixa, "S": S, "declarantes": tot,
                         "pct_nao_informado": 100 * ni / tot, "branca": b / tot, "negra": n_ / tot, "outra": o / tot})
    comp = pd.DataFrame(comp)
    conf.to_csv(AUD / "ir1_s3_f1_conferencia.csv", index=False, float_format="%.4f")
    comp.to_csv(AUD / "ir1_s3_f1_composicao.csv", index=False, float_format="%.6f")
    pd.set_option("display.width", 200)
    print(f"painel atualizado em {data}")
    print(conf.to_string(index=False))
    print(comp.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
