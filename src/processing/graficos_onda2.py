"""Gráficos dos estudos da Onda 2 (Blocos B e C), no estilo do Hub (`graficos_fase1`). Cada gráfico
corresponde a uma afirmação permitida nas fichas `docs/studies/{B1…B6,C1…C5}`.

Uso:
    python -m src.processing.graficos_onda2
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MultipleLocator
import pandas as pd

from src.inference import tendencia
from src.processing import c5_graficos as c5
from src.processing import graficos_fase1 as g
from src.processing import precisao_graficos as pg

P = g.REPO_ROOT / "data" / "processed"
COR_P4 = "#8f8271"
CORES_CEL = {"HB": g.COR_BRANCA, "MB": "#5fb3ab", "HN": g.COR_NEGRA, "MN": "#e39a74", "HI": g.COR_INDIGENA, "MI": "#b97a98"}
ROT_CEL = {"HB": "Homens brancos", "MB": "Mulheres brancas", "HN": "Homens negros", "MN": "Mulheres negras",
           "HI": "Homens indígenas", "MI": "Mulheres indígenas"}


def _data(df):
    return pd.to_datetime(df["ano"].astype(str) + "-" + ((df["trimestre"] - 1) * 3 + 1).astype(str) + "-01")


def _limpar(ax):
    ax.set_facecolor(g.SUPERFICIE)
    ax.grid(axis="y", color=g.GRADE, lw=0.8)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)


def _joinpoint_r813(serie: str) -> tuple[pd.DataFrame, list[str]]:
    """Série e ajuste joinpoint da R8.1.3 (forma escolhida: rampa; Fase 1). Nós lidos de
    docs/auditoria/r8_quebra_formas.csv (modelo iv); ajuste refeito por mínimos quadrados e conferido
    contra a SSR gravada pelo r8_quebra (diferença relativa ≤ 1e-9, senão erro)."""
    import re

    from src.auditoria import r8_quebra as rq

    s = rq.series()[serie]
    f = pd.read_csv(g.REPO_ROOT / "docs" / "auditoria" / "r8_quebra_formas.csv")
    lin = f[(f["serie"] == serie) & (f["modelo"] == "iv")].iloc[0]
    nos = re.findall(r"\d{4}T\d", lin["descricao"])
    rot = [rq.rotulo(a, b) for a, b in zip(s["ano"], s["trimestre"])]
    t = np.arange(len(s), dtype=float)
    X = np.column_stack([np.ones_like(t), t] + [np.maximum(t - rot.index(k), 0) for k in nos])
    y = s["valor"].to_numpy(float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    ajuste = X @ beta
    ssr = float(((y - ajuste) ** 2).sum())
    if abs(ssr - lin["ssr"]) / lin["ssr"] > 1e-9:
        raise ValueError(f"ajuste joinpoint de {serie} não bate com r8_quebra_formas.csv: {ssr} × {lin['ssr']}")
    return s.assign(ajuste=ajuste), nos


def grafico_b1_rampa() -> None:
    """B1 (leitura da R8.1.3, Fase 8 8.2 iii): hiato P1 e P4 (Branca × Negra) com o ajuste joinpoint — a queda
    é uma rampa ao longo de 2021, não um degrau em 2022."""
    fig, ax = g._novo_eixo(figsize=(11, 5.6))
    g.marcar_quebras(ax)
    for serie, cor, rot in (("P1 · Branca × Negra · hiato_pct", g.COR_BRANCA, "Ocupados com renda (P1)"),
                            ("P4 · Branca × Negra · hiato_pct", COR_P4, "Todos os adultos (P4)")):
        s, nos = _joinpoint_r813(serie)
        d = _data(s)
        ax.plot(d, s["valor"], color=cor, lw=1.4, alpha=0.75, label=rot)
        ax.plot(d, s["ajuste"], color=cor, lw=2.4, ls="--")
        for k in nos:
            i = [f"{a}T{b}" for a, b in zip(s["ano"], s["trimestre"])].index(k)
            ax.plot(d.iloc[i], s["ajuste"].iloc[i], "o", color=cor, ms=5, zorder=4)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.legend(loc="lower left", frameon=False, fontsize=9.5)
    g._titulo(ax, "O hiato caiu cerca de 10 p.p. ao longo de 2021, numa queda gradual de cerca de um ano",
              "Hiato % Branca × Negra, 18+ · tracejado = ajuste por segmentos, nós (●) estimados · "
              "P1: estável em 2012–2020; depois de 2021, sem tendência detectada")
    g._rodape(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    g._salvar(fig, "onda2_b1_rampa_hiato.png")


def grafico_b3_quantis() -> None:
    j = pd.read_parquet(P / "b3_quantis_janelas.parquet")
    fig, ax = g._novo_eixo(figsize=(10, 5.5))
    x = np.arange(len(j))
    for i, (col, cor, rot) in enumerate([("log_pontos_2012", "#8f8271", "2012"),
                                         ("log_pontos_2025T3-2026T2", g.COR_NEGRA, "2025T3–2026T2")]):
        ax.bar(x + (i - 0.5) * 0.36, j[col], 0.36, color=cor, label=rot, zorder=3)
    for k, r in j.iterrows():
        dif = 0.0 if abs(r["diferenca"]) < 0.005 else r["diferenca"]
        ax.text(k + 0.18, r["log_pontos_2025T3-2026T2"] + 0.02, f"{dif:+.2f}".replace(".", ",").replace("+0,00", "0,00"),
                ha="center", fontsize=8.5, color=g.TINTA_SECUNDARIA)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
    ax.set_xticks(x)
    ax.set_xticklabels(j["quantil"])
    ax.legend(loc="upper center", frameon=False, fontsize=9.5)
    _limpar(ax)
    g._titulo(ax, "Hiato Branca × Negra em cada ponto da distribuição: a base se afastou, o topo parou",
              "Log-pontos (ln quantil Branca − ln quantil Negra) · número = mudança · P25 ≈ salário mínimo (valores redondos)")
    g._rodape(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    g._salvar(fig, "onda2_b3_hiato_quantis_janelas.png")


def grafico_b4_coortes() -> None:
    a = pd.read_parquet(P / "b4_apc.parquet")
    a = a[a["termo"].str.startswith("coorte")]
    fig, ax = g._novo_eixo(figsize=(10, 5.5))
    for mod, cor in (("APC (Deaton-Paxson)", g.COR_NEGRA), ("AC (sem período)", "#8f8271")):
        x = a[a["modelo"] == mod]
        anos = x["termo"].str[-4:].astype(int) + 2
        ax.errorbar(anos + (0.6 if mod.startswith("AC") else 0), x["estimativa"],
                    yerr=[x["estimativa"] - x["ic_inferior"], x["ic_superior"] - x["estimativa"]],
                    fmt="o-", color=cor, ms=4, lw=1.6, capsize=2, label=mod)
    ax.axhline(0, color=g.EIXO, lw=1)
    ax.legend(loc="lower left", frameon=False, fontsize=9)
    _limpar(ax)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ",").replace("-", "−"))
    ax.set_xlabel("Coorte de nascimento (meio do grupo de 5 anos)", color=g.TINTA_SECUNDARIA)
    g._titulo(ax, "Coortes mais novas têm hiato menor na mesma idade (sob restrição declarada)",
              "Efeito de coorte em log-pontos vs. nascidos em 1950–54 · Deaton-Paxson: período sem tendência · IC 95%")
    g._rodape(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    g._salvar(fig, "onda2_b4_efeitos_coorte.png")


def grafico_b6_projecao() -> None:
    s = pd.read_parquet(P / "hiato_racial.parquet").sort_values(["ano", "trimestre"])
    b6 = pd.read_parquet(P / "b6_projecao_condicional.parquet")
    b6 = b6[b6["serie"] == "P1 · Branca × Negra"].set_index("premissa")
    fig, ax = g._novo_eixo(figsize=(11, 5.6))
    t = tendencia.tempo_anos(s["ano"], s["trimestre"])
    ax.plot(t, s["hiato_percentual"], color=g.COR_BRANCA, lw=2, label="Observado (P1)")
    t0, h0 = t[-1], s["hiato_percentual"].iloc[-1]
    fut = np.linspace(t0, 2125, 200)
    pa = b6.loc["P-a ritmo linear de todo o período"]
    for rit, ls in ((pa["ritmo_pp_ano"], "-"), (pa["ritmo_ic_inferior"], ":"), (pa["ritmo_ic_superior"], ":")):
        ax.plot(fut, np.maximum(h0 + rit * (fut - t0), 0), color=g.COR_NEGRA, ls=ls, lw=1.4)
    pb = b6.loc["P-b ritmo linear desde 2022"]
    # o ritmo pós-2022 não é distinguível de zero: desenhado plano, com o número no rótulo
    ax.plot(fut, np.full_like(fut, h0), color="#8f8271", lw=1.4)
    f1 = lambda v: f"{v:+.1f}".replace(".", ",")  # noqa: E731
    ax.text(2040, h0 + 2, f"ritmo desde 2022: {f1(pb['ritmo_pp_ano'])} p.p./ano (IC {f1(pb['ritmo_ic_inferior'])} a "
            f"{f1(pb['ritmo_ic_superior'])}) — não cai", fontsize=8.5, color=g.TINTA_SECUNDARIA)
    ax.text(2080, max(h0 + pa["ritmo_pp_ano"] * (2080 - t0), 0) + 2, f"se continuar o ritmo de 2012–26 ({f1(pa['ritmo_pp_ano']).replace('-', '−')} p.p./ano)",
            fontsize=8.5, color=g.COR_NEGRA)
    ax.set_ylim(0, 110)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    _limpar(ax)
    g._titulo(ax, "Projeção condicional: se o ritmo for X, o hiato zera quando? (não é previsão)",
              "Hiato % Branca × Negra, P1 · pontilhado = IC 95% do ritmo (EWC) · sem modelo de choques nem de composição")
    g._rodape(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    g._salvar(fig, "onda2_b6_projecao_condicional.png")


def grafico_c1_celulas() -> None:
    c = pd.read_parquet(P / "c123_racaxsexo_celulas.parquet")
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), dpi=150, sharey=True)
    fig.patch.set_facecolor(g.SUPERFICIE)
    for ax, conc, tit in zip(axes, ["P1", "P4 (todos os adultos, fora de P1 = 0)"],
                             ["Ocupados com renda (P1)", "Todos os adultos (P4)"]):
        x = c[(c["conceito"] == conc) & c["metrica"].str.startswith("C1 log HB/")]
        for sig in ["MB", "HN", "MN"]:
            y = pg.mascarar_linhas(x[x["metrica"] == f"C1 log HB/{sig}"].sort_values(["ano", "trimestre"]),
                                   ["estimativa"])
            ax.plot(_data(y), 100 * np.exp(-y["estimativa"]), color=CORES_CEL[sig], lw=2, label=ROT_CEL[sig])
        g.marcar_quebras(ax)
        ax.set_title(tit, loc="left", fontsize=11, color=g.TINTA_PRIMARIA)
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
        _limpar(ax)
    axes[0].legend(loc="lower left", frameon=False, fontsize=9)
    fig.suptitle("Quanto cada grupo ganha, em % da renda média dos homens brancos", x=0.01, ha="left", fontsize=14,
                 fontweight="bold", color=g.TINTA_PRIMARIA)
    fig.text(0.01, 0.905, "Renda do trabalho principal · pessoas de 18+ · P4: quem está fora de P1 entra com zero",
             fontsize=9.5, color=g.TINTA_SECUNDARIA)
    g._rodape(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 0.9))
    g._salvar(fig, "onda2_c1_celulas_pct_homem_branco.png")


def grafico_c3_shapley() -> None:
    c = pd.read_parquet(P / "c123_racaxsexo_celulas.parquet")
    u = c[(c["ano"] == c["ano"].max())]
    u = u[(u["trimestre"] == u["trimestre"].max()) & (u["escala"] == "log-pontos")]
    u = pg.mascarar_linhas(u[u["metrica"].str.startswith("C3 Shapley")], ["estimativa"])
    an = pd.read_parquet(P / "c123_racaxsexo_domiciliar_anual.parquet")
    an = an[(an["ano"] == an["ano"].max()) & (an["escala"] == "log-pontos")]
    fig, ax = g._novo_eixo(figsize=(10, 5.2))
    linhas = [("P1", u[u["conceito"] == "P1"]), ("P4 (todos os adultos)", u[u["conceito"].str.startswith("P4")]),
              ("Renda domiciliar per capita", an)]
    for i, (rot, x) in enumerate(linhas):
        v = x.set_index("metrica")["estimativa"]
        r_, gn = v["C3 Shapley raça·Negra"], v["C3 Shapley gênero·Negra"]
        ax.barh(i, r_, color=g.COR_NEGRA, label="raça" if i == 0 else None)
        ax.barh(i, gn, left=r_, color="#d19a12", label="gênero" if i == 0 else None)
        ax.text(r_ + gn + 0.01, i, f"total {r_ + gn:.2f} · raça {100 * r_ / (r_ + gn):.0f}%".replace(".", ","), va="center",
                fontsize=9, color=g.TINTA_SECUNDARIA)
    ax.set_yticks(range(len(linhas)))
    quebra = {"P4 (todos os adultos)": "P4\n(todos os adultos)", "Renda domiciliar per capita": "Renda domiciliar\nper capita"}
    ax.set_yticklabels([quebra.get(r, r) for r, _ in linhas])
    ax.set_xlim(0, 1.45)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
    ax.invert_yaxis()
    ax.legend(loc="lower right", frameon=False, fontsize=9.5)
    ax.grid(axis="x", color=g.GRADE, lw=0.8)
    g._titulo(ax, "Homens brancos × mulheres negras: quanto é raça, quanto é gênero",
              "Log-pontos das médias · repartição de Shapley (independe da ordem; a interação é dividida meio a meio)")
    g._rodape(fig, "Fonte: IBGE, PNAD Contínua Trimestral (P1, P4: último trimestre) e anual (renda domiciliar). "
                   "Elaboração própria.")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    g._salvar(fig, "onda2_c3_shapley_raca_genero.png")


def grafico_c4_maternidade() -> None:
    c = pd.read_parquet(P / "c4_penalidade_maternidade.parquet")
    c = c[(c["faixa_etaria"] == "25–44") & c["definicao"].str.startswith("principal") & (c["desfecho"] == "pr_p1_pp")
          & c["raca"].isin(["Branca", "Negra"])]
    fig, ax = g._novo_eixo(figsize=(10, 5.2))
    rotulos, i = [], 0
    for jan in ["2012", "2025T3-2026T2"]:
        for sexo in ["Mulher", "Homem"]:
            for raca, cor in (("Branca", g.COR_BRANCA), ("Negra", g.COR_NEGRA)):
                r = c[(c["janela"] == jan) & (c["sexo"] == sexo) & (c["raca"] == raca)]
                if r.empty:
                    continue
                r = r.iloc[0]
                ax.barh(i, r["estimativa"], color=cor, zorder=3)
                ax.errorbar(r["estimativa"], i, xerr=[[r["estimativa"] - r["ic_inferior"]], [r["ic_superior"] - r["estimativa"]]],
                            fmt="none", ecolor=g.TINTA_SECUNDARIA, capsize=2, zorder=4)
                adj = {"Branca": "brancas", "Negra": "negras"}[raca] if sexo == "Mulher" else {"Branca": "brancos", "Negra": "negros"}[raca]
                rotulos.append(f"{jan.replace('T3-', 'T3–')} · {'mulheres' if sexo == 'Mulher' else 'homens'} {adj}")
                i += 1
    ax.set_yticks(range(len(rotulos)))
    ax.set_yticklabels(rotulos, fontsize=8.5)
    ax.invert_yaxis()
    ax.axvline(0, color=g.EIXO, lw=1)
    ax.grid(axis="x", color=g.GRADE, lw=0.8)
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
    g._titulo(ax, "Filho de 0 a 5 anos e ocupação com renda (25–44 anos)",
              "Diferença em p.p. de Pr(P1) com mesma idade, instrução e região · responsáveis e cônjuges · IC 95%")
    g._rodape(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    g._salvar(fig, "onda2_c4_penalidade_maternidade.png")


def grafico_c5_domestico() -> None:
    c = pd.read_parquet(P / "c5_trabalho_domestico.parquet")
    fig, ax = g._novo_eixo(figsize=(10, 5.5))
    for raca in ["Branca", "Negra"]:
        x = pg.mascarar_linhas(c[(c["indicador"] == "pct_domesticas_entre_ocupadas_p1") & (c["raca"] == raca)]
                               .sort_values(["ano", "trimestre"]), ["estimativa", "ic_inferior", "ic_superior"])
        d = _data(x)
        ax.plot(d, x["estimativa"], color=g.CORES_RACA[raca], lw=2, label=f"Mulheres {raca.lower()}s")
        ax.fill_between(d, x["ic_inferior"], x["ic_superior"], color=g.CORES_RACA[raca], alpha=0.12, lw=0)
    g.marcar_quebras(ax)
    ax.set_ylim(0, None)
    ax.yaxis.set_major_locator(MultipleLocator(4))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.legend(loc="upper right", frameon=False, fontsize=9.5)
    g._titulo(ax, "Trabalho doméstico remunerado entre as mulheres ocupadas com renda",
              "% das ocupadas de 18+ com renda que são trabalhadoras domésticas (VD4009 03/04) · faixa = IC 95%")
    g._rodape(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    g._salvar(fig, "onda2_c5_trabalho_domestico.png")


def main() -> None:
    pg.definir_modo("aplicar")  # só marcas da própria linha (C1, C3, C5); 8.2 i
    for f in (grafico_b1_rampa, grafico_b3_quantis, grafico_b4_coortes, grafico_b6_projecao, grafico_c1_celulas,
              grafico_c3_shapley, grafico_c4_maternidade, grafico_c5_domestico):
        try:
            f()
        except FileNotFoundError as e:
            print(f"pulado {f.__name__}: {e}")


if __name__ == "__main__":
    main()
