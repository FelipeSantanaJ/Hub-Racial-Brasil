"""Revisão 6, correções, Fase 2 (m11 e m12): duas aproximações do EP das tabelas de hiato, medidas num trimestre.

**m11 — gl de Welch com n efetivo × gl do desenho.** `pnadc_core.tabela_hiatos_significancia` usa no t crítico o gl
de Welch–Satterthwaite com n EFETIVO (`variancia.graus_liberdade_welch`; escolha registrada na revisão 5, A9). Em
domínios com poucas UPAs esse gl pode passar dos gl do desenho (UPAs − estratos com observação no domínio; Korn &
Graubard 1990) e estreitar o IC. Aqui, para cada célula Branca × grupo por região e no Brasil em 2026T2 (as células de
`hiato_regional`, `hiato_regional_indigena`, `hiato_racial` e `hiato_branca_indigena`), recalculo a tabela com a
mesma função e comparo o gl usado com o do desenho e a meia-largura do IC com t(min(gl Welch, gl desenho)).
O recálculo tem de bater com o p-valor publicado (o script para se não bater).

**m12 — universo da variância.** A variância de domínio é calculada sobre o DataFrame passado (pessoas com renda
habitual na população de referência): UPAs sem nenhuma dessas pessoas saem do cálculo, e o número de UPAs por estrato
(n_h) cai. Aqui comparo o EP da diferença de médias Branca − Negra (Brasil) com esse universo e com o universo de
todas as pessoas de 14+ do trimestre (a `base`), com z = 0 fora do domínio, em 2012T1 e 2026T2 (os dois pontos da
manchete).

Saída: `docs/auditoria/revisao6_f2_m11_m12.csv`. Uso: python -m src.auditoria.revisao6_f2_m11_m12
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

from src.inference import variancia
from src.processing import agregacoes_pnadc as A
from src.utils import pnadc_core

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "revisao6_f2_m11_m12.csv"
PROC = RAIZ / "data" / "processed"
GLOB_TODOS = "ano=*\\trimestre=*"


def base(con, ano: int, tri: int) -> pd.DataFrame:
    sql = A.CRIAR_BASE.replace(GLOB_TODOS, f"ano={ano}\\trimestre={tri}").replace("ano=*/trimestre=*", f"ano={ano}/trimestre={tri}")
    if sql == A.CRIAR_BASE:
        raise SystemExit("não achei o glob dos trimestres em CRIAR_BASE")
    con.execute("DROP TABLE IF EXISTS base")
    con.execute(sql)
    return con.execute("SELECT raca_cor, regiao, renda_habitual_real, peso, upa, estrato FROM base").df()


def gl_desenho(upa, est, dom) -> int:
    u, e = upa[dom], est[dom]
    return len(pd.unique(pd.Series(list(zip(e, u))))) - len(pd.unique(e))


def m11(b: pd.DataFrame) -> list[dict]:
    pub = {("Negra", None): pd.read_parquet(PROC / "hiato_racial.parquet"),
           ("Indígena", None): pd.read_parquet(PROC / "hiato_branca_indigena.parquet"),
           ("Negra", "regiao"): pd.read_parquet(PROC / "hiato_regional.parquet"),
           ("Indígena", "regiao"): pd.read_parquet(PROC / "hiato_regional_indigena.parquet")}
    out = []
    for (grupo, dim), tab in pub.items():
        tab = tab[(tab.ano == 2026) & (tab.trimestre == 2)]
        locais = [None] if dim is None else sorted(tab[dim].dropna().unique())
        for loc in locais:
            mic = b[b.renda_habitual_real.notna()]
            if loc is not None:
                mic = mic[mic.regiao == loc]
            mic = mic.assign(raca_cor=mic.raca_cor.replace({"Preta": "Negra", "Parda": "Negra"}))
            mic = mic[mic.raca_cor.isin(["Branca", grupo])].reset_index(drop=True)
            t = pnadc_core.tabela_hiatos_significancia(mic, "renda_habitual_real", "raca_cor", grupo_referencia=grupo,
                                                       peso="peso", upa="upa", estrato="estrato")
            lb = t.loc["Branca"]
            p_pub = float((tab if loc is None else tab[tab[dim] == loc]).p_valor.iloc[0])
            if not np.isclose(lb.p_valor, p_pub, rtol=1e-6, atol=1e-300):
                raise SystemExit(f"{grupo} {loc}: p recalculado {lb.p_valor} ≠ publicado {p_pub}")
            upa, est = mic.upa.to_numpy(object), mic.estrato.to_numpy(object)
            g_d = gl_desenho(upa, est, np.ones(len(mic), bool))
            g_w = float(lb.gl_welch)
            meia = (lb.ic_superior - lb.ic_inferior) / 2
            meia_d = meia * stats.t.ppf(0.975, min(g_w, g_d)) / stats.t.ppf(0.975, g_w)
            out.append({"item": "m11", "trimestre": "2026T2", "celula": f"Branca × {grupo} · {loc or 'Brasil'}",
                        "gl_welch": g_w, "gl_desenho": g_d, "welch_maior": g_w > g_d,
                        "aumento_meia_largura_pct": 100 * (meia_d / meia - 1)})
    return out


def m12(con) -> list[dict]:
    out = []
    for ano, tri in ((2012, 1), (2026, 2)):
        b = base(con, ano, tri)
        b = b.assign(negra=b.raca_cor.isin(["Preta", "Parda"]).to_numpy(), branca=(b.raca_cor == "Branca").to_numpy())
        y = b.renda_habitual_real.to_numpy(float)
        tem = ~np.isnan(y)
        for nome, sel in (("só pessoas com renda (como no Hub)", tem), ("todas as pessoas de 14+ (z = 0 fora)", np.ones(len(b), bool))):
            s = b[sel]
            ys = np.nan_to_num(s.renda_habitual_real.to_numpy(float))
            r = variancia.diferenca_medias_design(ys, s.peso.to_numpy(float), s.upa.to_numpy(object), s.estrato.to_numpy(object),
                                                  (s.branca & s.renda_habitual_real.notna()).to_numpy(),
                                                  (s.negra & s.renda_habitual_real.notna()).to_numpy())
            out.append({"item": "m12", "trimestre": f"{ano}T{tri}", "celula": nome, "diferenca": r["diferenca"],
                        "ep_diferenca": r["ep_diferenca"], "n_upas": s.upa.nunique()})
    return out


def main(argv: list[str]) -> int:
    con = duckdb.connect()
    con.execute("PRAGMA disable_progress_bar")
    linhas = m11(base(con, 2026, 2)) + m12(con)
    campos = sorted({k for x in linhas for k in x}, key=lambda k: ["item", "trimestre", "celula"].index(k)
                    if k in ("item", "trimestre", "celula") else 9)
    with open(SAIDA, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)
    for x in linhas:
        print(x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
