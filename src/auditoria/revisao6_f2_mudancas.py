"""Revisão 6, correções, Fase 2 (M1): IC da mudança nas tendências citadas fora da manchete.

O README citava a mudança do hiato de renda domiciliar per capita (T1, 2012 → 2025) só como dois pontos. Aqui ela
ganha IC pelo mesmo caminho da mudança da E1 (`bloco_eh.mudanca`): a variável linearizada do hiato de cada ano entra
com sinal (− no inicial, + no final) num só total, e a variância sai por estrato e UPA sobre os dois anos juntos. A
mesma UPA nos dois anos (amostra mestra) conta como um só conglomerado, o que inclui a covariância entre os anos.

Hiato = 100 · (média Branca ÷ média Negra − 1), com o mesmo extrato, população e variável do `bloco_t.t1`
(`VD5008`, pessoas de todas as idades, fora pensionistas e empregados domésticos). O ponto de cada ano tem de bater
com `t1_renda_domiciliar_per_capita.parquet`; o script para se não bater.

As mudanças da E1 (frequência aos 18–24, médio aos 19, superior aos 25–29) já estão em
`e1_escolarizacao_idade.parquet` (período "mudança (recente − 2012)") e não são recalculadas aqui.

Saída: `docs/auditoria/revisao6_f2_mudancas.csv`.

Uso: python -m src.auditoria.revisao6_f2_mudancas
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.inference import variancia
from src.processing.bloco_t import carregar_ano
from src.processing.sensibilidade_populacao import ANUAL_GLOB, Z95

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "revisao6_f2_mudancas.csv"
T1 = RAIZ / "data" / "processed" / "t1_renda_domiciliar_per_capita.parquet"
ANO0, ANO1, VISITA = 2012, 2025, 1


def z_hiato(m: pd.DataFrame) -> tuple[float, np.ndarray]:
    """Hiato % Branca × Negra e a sua variável linearizada (em %), por observação."""
    y, w, g = m["renda_pc"].to_numpy(float), m["peso"].to_numpy(float), m["raca"].to_numpy(object)
    za, ma = variancia.influencia_media(y, w, g == "Branca")
    zb, mb = variancia.influencia_media(y, w, g == "Negra")
    return 100 * (ma / mb - 1), 100 * (za - (ma / mb) * zb) / mb


def calcular() -> list[dict]:
    con = duckdb.connect()
    con.execute("PRAGMA disable_progress_bar")
    t1 = pd.read_parquet(T1)
    t1 = t1[(t1.recorte == "raca_pessoa") & (t1.grupo == "Negra")].set_index("ano").hiato_percentual
    h, z, upa, est = {}, {}, {}, {}
    for ano in (ANO0, ANO1):
        m = carregar_ano(con, ANUAL_GLOB[VISITA], ano)
        h[ano], z[ano] = z_hiato(m)
        upa[ano], est[ano] = m["upa"].to_numpy(), m["estrato"].to_numpy()
        if abs(h[ano] - t1[ano]) > 1e-9:
            raise SystemExit(f"hiato {ano} = {h[ano]} ≠ t1 {t1[ano]}")
    ep = {a: float(np.sqrt(variancia.variancia_linearizada(z[a], upa[a], est[a])[0])) for a in (ANO0, ANO1)}
    zz = np.concatenate([-z[ANO0], z[ANO1]])
    uu, ee = np.concatenate([upa[ANO0], upa[ANO1]]), np.concatenate([est[ANO0], est[ANO1]])
    ep_d = float(np.sqrt(variancia.variancia_linearizada(zz, uu, ee)[0]))
    ep_ind = float(np.sqrt(ep[ANO0] ** 2 + ep[ANO1] ** 2))
    comuns = len(np.intersect1d(np.unique(upa[ANO0]), np.unique(upa[ANO1])))
    d = h[ANO1] - h[ANO0]
    out = [{"estatistica": f"T1 hiato Negra {a}", "valor": h[a], "ep": ep[a], "ic_inf": h[a] - Z95 * ep[a],
            "ic_sup": h[a] + Z95 * ep[a], "nota": f"visita {VISITA}"} for a in (ANO0, ANO1)]
    out.append({"estatistica": f"T1 mudança Negra {ANO0}→{ANO1}", "valor": d, "ep": ep_d, "ic_inf": d - Z95 * ep_d,
                "ic_sup": d + Z95 * ep_d, "nota": f"covariância das UPAs comuns ({comuns}); EP supondo anos "
                                                  f"independentes = {ep_ind:.4f}"})
    return out


def main(argv: list[str]) -> int:
    linhas = calcular()
    with open(SAIDA, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)
    for x in linhas:
        print(x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
