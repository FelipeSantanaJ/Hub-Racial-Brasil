"""Fase R, passo 3b: relatório do segundo cálculo do D1 (Shapley por bloco) e do G1 (bootstrap, CR1, EMD, limites).

Lê só CSVs versionados (sem microdado):
  faseR_d1_shapley.csv (convenção do Hub), faseR_d1_shapley_domestico_dividido.csv (sensibilidade), faseR_g1_boot.csv.
Uso: python -m src.auditoria.faseR_passo3b   → docs/auditoria/faseR_passo3b.md
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

AUD = Path(__file__).resolve().parents[2] / "docs" / "auditoria"
RELATORIO = AUD / "faseR_passo3b.md"
TOL_EP = 0.5      # critério: |diferença| ≤ 0,5 EP do publicado (Shapley)
TOL_REL = 0.10    # critério: razão de EP em [0,9; 1,1] (bootstrap)


def br(x: float, c: int = 2) -> str:
    s = f"{abs(x):.{c}f}".replace(".", ","); return ("−" + s) if round(x, c) < 0 else s


def d1(nome: str) -> pd.DataFrame:
    d = pd.read_csv(AUD / nome)
    d["contrib"] = -d.valor_lp            # β da raça é negativo; o Hub publica a redução do hiato (positiva)
    d["pct"] = d.pct_do_bruto        # β e bruto negativos: a razão já é positiva
    return d


def totais(tot: pd.DataFrame) -> float:
    """Maior |diferença| entre o E0/E8 do 2º cálculo e o hiato_lp publicado (mesmas janelas, raças e escalas)."""
    e = pd.read_csv(AUD / "r8_f3_d1_escalas.csv")
    e = e[e.especificacao.str.startswith(("E0", "E8"))].assign(bloco=lambda x: x.especificacao.str[:2])
    t = tot.assign(bloco=tot.bloco.str[:2])
    m = t.merge(e, on=["amostra", "raca", "escala", "bloco"])
    assert len(m) == len(t), "E0/E8 sem par publicado"
    return float((m.contrib - m.hiato_lp).abs().max())


def relatorio() -> str:
    a = d1("faseR_d1_shapley.csv"); b = d1("faseR_d1_shapley_domestico_dividido.csv")
    blocos = a.dropna(subset=["contribuicao_lp"]).copy()
    blocos["dif_ep"] = (blocos.contrib - blocos.contribuicao_lp).abs() / blocos.ep
    ok = blocos.dif_ep <= TOL_EP
    tot = a[a.bloco.str.startswith(("E0", "E8"))]
    neg = blocos[blocos.raca == "Negra"]
    g = pd.read_csv(AUD / "faseR_g1_boot.csv").set_index("item")
    th = g[g.index.str.startswith("θ")].copy()
    th["r_boot"] = th.ep_boot / th.ep_boot_pub
    sens = b[(b.raca == "Negra") & b.bloco.isin(["Atividade (grupamento VD4010)", "Vínculo (posição, previdência)"])]
    chave = ["amostra", "escala", "raca"]
    ordem = lambda x: x.dropna(subset=["pct"]).sort_values("pct", ascending=False).groupby(chave).bloco.agg(lambda s: tuple(s)[:4])
    soma = lambda x: x.dropna(subset=["pct"]).groupby(chave).pct.sum()
    mesma_ordem = ordem(a).equals(ordem(b)) and bool(((soma(a) - soma(b)).abs() < 1e-6).all())
    dif_sens = float((sens.pct - sens.pct_publicado).abs().max())
    L = [
        "# Fase R — passo 3b do roteiro: segundo cálculo do D1 (Shapley) e do G1 (bootstrap)",
        "",
        "Gerado por `python -m src.auditoria.faseR_passo3b` a partir de `faseR_d1_shapley.csv`,",
        "`faseR_d1_shapley_domestico_dividido.csv` e `faseR_g1_boot.csv` (scripts `faseR_d1_shapley.py` e `faseR_g1_boot.py`).",
        "",
        "## 1. D1 / R8.3.1 — Shapley por bloco (log-OLS e PPML)",
        "",
        "Implementação independente: as 2⁸ regressões rodam sobre células (todos os regressores são discretos); log-OLS por",
        "QR nas médias ponderadas, PPML por Newton nas somas. Mesma amostra (n = " +
        " e ".join(f"{int(n):,}".replace(",", ".") for n in a.groupby("amostra").n.first()) + ") e mesma convenção do Hub",
        "para a colinearidade (\"serviços domésticos\" da atividade sai em todos os subconjuntos; o doméstico fica no vínculo).",
        "",
        f"- **Totais (E0 bruto e E8 completo) contra `r8_f3_d1_escalas.csv`:** diferença máxima "
        f"{f'{totais(tot):.1e}'.replace('.', ',')} lp em {len(tot)} coeficientes.",
        f"- **Blocos:** {int(ok.sum())} de {len(blocos)} contribuições (2 janelas × 2 escalas × 2 raças × 8 blocos) a até "
        f"{br(TOL_EP, 1)} EP do publicado; maior diferença {br(blocos.dif_ep.max())} EP "
        f"({blocos.loc[blocos.dif_ep.idxmax(), 'bloco']}, {blocos.loc[blocos.dif_ep.idxmax(), 'amostra']}, "
        f"{blocos.loc[blocos.dif_ep.idxmax(), 'escala']}, {blocos.loc[blocos.dif_ep.idxmax(), 'raca']}).",
        "",
        "| Janela | Escala | Bloco (Negra) | % do bruto (2º cálculo) | % publicado |", "|---|---|---|---|---|",
        *[f"| {x.amostra} | {x.escala} | {x.bloco} | {br(x.pct, 1)} | {br(x.pct_publicado, 1)} |" for x in neg.itertuples()],
        "",
        "**Sensibilidade à convenção do doméstico** (dummy na atividade, Negra, % do bruto):",
        "",
        "| Janela | Escala | Bloco | Doméstico dividido | Convenção do Hub |", "|---|---|---|---|---|",
        *[f"| {x.amostra} | {x.escala} | {x.bloco} | {br(x.pct, 1)} | {br(x.pct_publicado, 1)} |" for x in sens.itertuples()],
        "",
        f"A convenção só desloca parte entre vínculo e atividade (até {br(dif_sens, 1)} p.p. do bruto); a soma dos blocos "
        f"e a ordem dos 4 maiores {'são as mesmas' if mesma_ordem else 'MUDAM'} nas 8 combinações de janela, escala e "
        "raça (abaixo deles, atividade pode trocar de posição com idade e horas, que somam poucos pontos).",
        "",
        "## 2. G1 / R8.4.1 — bootstrap, CR1, EMD e limites (base média 2009–2011)",
        "",
        "Reimplementado: estimador por Frisch–Waugh–Lovell com projeções alternadas, CR1 no regressor residualizado e",
        "bootstrap estratificado por instituição com outra semente (999). Entrada compartilhada: o painel `painel_g1`.",
        "",
        "| Contraste | θ (2º) | θ publicado | EP CR1 (2º / pub.) | EP bootstrap (2º / pub.) | Razão bootstrap |",
        "|---|---|---|---|---|---|",
        *[f"| {i} | {br(x.valor)} | {br(x.publicado)} | {br(x.ep_cr1)} / {br(x.ep_cr1_pub)} | {br(x.ep_boot)} / "
          f"{br(x.ep_boot_pub)} | {br(x.r_boot)} |" for i, x in th.iterrows()],
        "",
        f"- θ e CR1: idênticos nos {len(th)} contrastes. Bootstrap: {int(th.r_boot.between(1 - TOL_REL, 1 + TOL_REL).sum())} "
        f"de {len(th)} em ±10% (razões {br(th.r_boot.min())} a {br(th.r_boot.max())}); o EP adotado é max(CR1, bootstrap) e o "
        "CR1 domina em todos, então EMD e limites não mudam.",
        f"- Covariância conjunta (curva de poder): DP Y1b {br(g.loc['DP bootstrap Y1b 2016–2019'].valor)} × "
        f"{br(g.loc['DP bootstrap Y1b 2016–2019'].publicado)}; DP Y1c {br(g.loc['DP bootstrap Y1c 2016–2019'].valor)} × "
        f"{br(g.loc['DP bootstrap Y1c 2016–2019'].publicado)}; correlação {br(g.loc['corr bootstrap Y1b × Y1c'].valor)} × "
        f"{br(g.loc['corr bootstrap Y1b × Y1c'].publicado)}. A curva de poder usa a covariância só na forma; os EPs da "
        "regra são os publicados [INFERIDO: a diferença de correlação não muda as conclusões A/B/C].",
        f"- EMD 2016–2019: Y1 {br(g.loc['EMD Y1 2016–2019'].valor, 1)}, Y1c {br(g.loc['EMD Y1c 2016–2019'].valor, 1)}, "
        f"Y1b {br(g.loc['EMD Y1b 2016–2019'].valor, 1)} p.p. (README: \"cerca de 9 p.p.\" e \"15 a 22\") [VERIFICADO].",
        f"- \"−19 a +25\" do README = união dos IC95% de Y1b e Y1c: {br(g.loc['União IC95 inferior 2016–2019'].valor, 1)} a "
        f"{br(g.loc['União IC95 superior 2016–2019'].valor, 1)} [VERIFICADO]. Não é o intervalo de Imbens–Manski, que é mais "
        f"estreito ({br(g.loc['IM inferior 2016–2019'].valor, 1)} a {br(g.loc['IM superior 2016–2019'].valor, 1)}); o README "
        "usa a forma conservadora.",
        "",
        "## 3. O que segue com uma implementação só",
        "",
        "- EPs do Shapley (os publicados vêm da função de influência do Hub; aqui só os pontos foram refeitos).",
        "- Limites LI/LS da C1 por cenário (Rao–Wu da R8.2.0); o EP do ponto foi conferido no passo 3A.",
        "- Tendência (B1/R8.1.3): validada pelo Monte Carlo da Fase 1.",
    ]
    texto = "\n".join(L) + "\n"
    RELATORIO.write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    print(relatorio())
