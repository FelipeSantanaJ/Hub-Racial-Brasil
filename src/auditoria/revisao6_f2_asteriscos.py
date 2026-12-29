"""Revisão 6, correções, Fase 2 (m1): asteriscos dos gráficos de hiato com p nominal × p ajustado (FDR).

Os gráficos da árvore (`graficos_arvore`) e os 22 gráficos de hiato por combinação de dimensões
(`graficos_fase1.graficos_hiatos_multidimensionais`) marcavam ***/**/*/n.s. pelo `p_valor` nominal. Desde a revisão 6
usam `p_valor_bh` (`graficos_fase1.P_GRAFICO`). Este script monta as mesmas figuras duas vezes, uma com cada coluna,
sem gravar imagem (o `_salvar` é trocado por um que só fecha a figura), e conta, por imagem, as marcas que mudam.

Saída: `docs/auditoria/revisao6_f2_asteriscos.json`. Uso: python -m src.auditoria.revisao6_f2_asteriscos
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from src.processing import graficos_arvore as A  # noqa: E402
from src.processing import graficos_fase1 as g  # noqa: E402
from src.processing import precisao_graficos as pg  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "revisao6_f2_asteriscos.json"


def _hiatos_multi() -> dict[str, pd.DataFrame]:
    """Mesmo dicionário que `graficos_fase1.main` monta para `graficos_hiatos_multidimensionais`."""
    return {arq.stem: pd.read_parquet(arq)
            for dims in g.DIMENSOES_HIATO_MULTIDIMENSIONAL for sufixo in ("todas", "pretaparda")
            for arq in [RAIZ / "data" / "processed" / (
                "hiato_" + "_".join(g.METADADOS_DIM_HIATO[d]["apelido"] for d in dims) + f"_{sufixo}.parquet")]}


def rodar(coluna: str) -> dict[str, list[str]]:
    g.P_GRAFICO = coluna
    marcas: dict[str, list[str]] = collections.defaultdict(list)
    orig_marca, orig_sa, orig_sg = g._marca_significancia, A._salvar, g._salvar

    def marca(p):
        m = orig_marca(p)
        marcas["_pendente"].append(m)
        return m

    def salvar(prefixo):
        def f(fig, nome):
            marcas[prefixo + nome] = marcas.pop("_pendente", [])
            plt.close(fig)
            return Path(nome)
        return f

    g._marca_significancia, A._salvar, g._salvar = marca, salvar("arvore/"), salvar("fase1/")
    try:
        pg.definir_modo("aplicar")
        A.construir(set(range(1, 12)), A._carregar())
        g.graficos_hiatos_multidimensionais(_hiatos_multi())
    finally:
        g._marca_significancia, A._salvar, g._salvar = orig_marca, orig_sa, orig_sg
        g.P_GRAFICO = "p_valor_bh"
    marcas.pop("_pendente", None)
    return marcas


def main(argv: list[str]) -> int:
    nom, bh = rodar("p_valor"), rodar("p_valor_bh")
    imgs = [k for k in nom if nom[k]]
    assert all(len(nom[k]) == len(bh[k]) for k in imgs)
    mud = {k: sum(a != b for a, b in zip(nom[k], bh[k])) for k in imgs}
    perde = {k: sum(a not in ("n.s.", "") and b == "n.s." for a, b in zip(nom[k], bh[k])) for k in imgs}
    res = {"imagens_com_marca": len(imgs), "marcas": sum(len(nom[k]) for k in imgs),
           "marcas_que_mudam": sum(mud.values()), "imagens_que_mudam": sum(v > 0 for v in mud.values()),
           "marcas_que_perdem_significancia": sum(perde.values()),
           "imagens_com_perda": sum(v > 0 for v in perde.values()),
           "por_imagem": {k: {"mudam": mud[k], "perdem": perde[k], "marcas": len(nom[k])} for k in imgs if mud[k]}}
    SAIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in res.items() if k != "por_imagem"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
