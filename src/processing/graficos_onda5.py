"""Gráfico da Onda 5 (Bloco G), no estilo do Hub (`graficos_fase1`): event study do G1 (ficha `docs/studies/G1`).

Uso:
    python -m src.processing.graficos_onda5
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.processing import graficos_fase1 as g

P = g.REPO_ROOT / "data" / "processed"
RODAPE = ("Fonte: INEP, Censo da Educação Superior 2009–2023. 73 federais sem reserva própria × 40 estaduais/municipais. "
          "Elaboração própria.")


def _estilo(ax) -> None:
    ax.set_facecolor(g.SUPERFICIE)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(g.EIXO)
    ax.tick_params(axis="both", colors=g.TINTA_MUTED, labelsize=9.5, length=0)


def _paineis(n: int, figsize):
    fig, axs = plt.subplots(1, n, figsize=figsize, dpi=150)
    fig.patch.set_facecolor(g.SUPERFICIE)
    return fig, axs


def _titulo_fig(fig, titulo: str, subtitulo: str) -> None:
    fig.text(0.01, 0.965, titulo, fontsize=14, fontweight="bold", color=g.TINTA_PRIMARIA, ha="left", va="top")
    fig.text(0.01, 0.905, subtitulo, fontsize=9.5, color=g.TINTA_SECUNDARIA, ha="left", va="top")


def grafico_g1_limites() -> None:
    """G1 (Fase 8, 8.2 iv; adendo 10c aprovado, Desvio 70 a): contrastes contra a MÉDIA de 2009–2011 por janela,
    com os dois limites (Y1b, Y1c) sempre juntos e a faixa do conjunto identificado com a incerteza. Números de
    docs/auditoria/r8_f4_g1_contrastes.csv (R8.4.1; verificados na Fase 4, verificacoes_fase4.md)."""
    c = pd.read_csv(g.REPO_ROOT / "docs" / "auditoria" / "r8_f4_g1_contrastes.csv")
    c = c[c["base"] == "média 2009–2011"]
    janelas = ["2013–2015", "2016–2019", "2020–2023"]
    v = lambda y: c[c["desfecho"] == y].set_index("janela").loc[janelas]  # noqa: E731
    fig, axs = _paineis(2, (11, 5.2))
    x = range(len(janelas))
    ax = axs[0]
    _estilo(ax)
    b, cc = v("Y1b"), v("Y1c")
    for i in x:  # conjunto identificado com IC: do IC inferior de Y1b ao IC superior de Y1c
        ax.fill_between([i - 0.3, i + 0.3], b["ic_inferior"].iloc[i], cc["ic_superior"].iloc[i], color=g.GRADE,
                        alpha=0.8, lw=0, label="conjunto identificado com IC 95%" if i == 0 else None)
    for d, desl, mk, cor, rot in ((b, -0.08, "o", g.TINTA_MUTED, "sem cor contados como negros (Y1b)"),
                                  (cc, 0.08, "^", g.COR_NEGRA, "sem cor contados como não negros (Y1c)")):
        xx = [i + desl for i in x]
        ax.errorbar(xx, d["estimativa"], yerr=[d["estimativa"] - d["ic_inferior"], d["ic_superior"] - d["estimativa"]],
                    fmt=mk, color=cor, ms=6, elinewidth=1.2, capsize=0, label=rot)
    ax.axhline(0, color=g.EIXO, lw=1)
    ax.set_title("% de negros entre ingressantes: os dois limites", fontsize=11, color=g.TINTA_PRIMARIA, loc="left")
    ax3 = axs[1]
    _estilo(ax3)
    y3 = v("Y3")
    ax3.errorbar(list(x), y3["estimativa"], yerr=[y3["estimativa"] - y3["ic_inferior"], y3["ic_superior"] - y3["estimativa"]],
                 fmt="s", color="#2f6f9f", ms=6, elinewidth=1.2, capsize=0)
    ax3.axhline(0, color=g.EIXO, lw=1)
    ax3.set_title("% sem cor/raça declarada", fontsize=11, color=g.TINTA_PRIMARIA, loc="left")
    for a in axs:
        a.set_xticks(list(x))
        a.set_xticklabels(janelas)
        a.set_xlim(-0.6, len(janelas) - 0.4)
        a.grid(axis="y", color=g.GRADE, lw=0.8)
        a.yaxis.set_major_formatter(lambda val, _: f"{val:+.0f}".replace("-", "−"))
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.035), ncol=3, frameon=False, fontsize=8.5)
    _titulo_fig(fig, "Cotas nas federais: não dá para afirmar aumento nem ausência de aumento",
                "Federais tratadas menos controles, em p.p., contra a média de 2009–2011 · IC 95% (CR1 por instituição) · "
                "a lei mudou o registro de cor junto com as vagas")
    g._rodape(fig, RODAPE)
    fig.tight_layout(rect=(0, 0.08, 1, 0.87))
    g._salvar(fig, "onda5_g1_limites.png")


def main() -> None:
    grafico_g1_limites()


if __name__ == "__main__":
    main()
