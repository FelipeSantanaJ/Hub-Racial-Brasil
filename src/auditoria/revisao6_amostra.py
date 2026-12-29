"""Revisão 6, Fase B: sorteio dos 15 números do README a verificar.

Não importa nada de `src/`. Lê só `docs/proveniencia/numeros_readme.csv` e `README.md`.

Moldura: cada número da coluna `numeros` (separados por " | "), na ordem, com o id da linha e a posição.
Sorteio: permutação de toda a moldura com `random.Random(SEMENTE).shuffle`. A permutação é percorrida em ordem;
cada número é aceito ou recusado pelo critério de inclusão escrito em `docs/auditoria/revisao6_verificacao.md`
(seção 1) ANTES de olhar a permutação. A classificação é manual e fica registrada no mesmo documento, com o motivo
de cada recusa. Param-se nos 15 primeiros aceitos.

Uso: .venv/Scripts/python.exe -I -X utf8 src/auditoria/revisao6_amostra.py [n_mostrar]
"""
from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

SEMENTE = 20261224
RAIZ = Path(__file__).resolve().parents[2]


def moldura() -> list[dict]:
    with open(RAIZ / "docs/proveniencia/numeros_readme.csv", encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f))
    readme = (RAIZ / "README.md").read_text(encoding="utf-8").splitlines()
    out = []
    for r in linhas:
        # linha do README onde o trecho aparece (para localizar a seção)
        trecho = r["trecho"].strip()
        n_linha = next((i + 1 for i, t in enumerate(readme) if trecho[:60] in t), None)
        for pos, num in enumerate(r["numeros"].split(" | ")):
            out.append({"id": r["id"], "pos": pos, "numero": num, "linha_readme": n_linha,
                        "ficha": r["ficha"], "trecho": trecho})
    return out


def main(argv: list[str]) -> int:
    n = int(argv[1]) if len(argv) > 1 else 60
    m = moldura()
    ordem = list(range(len(m)))
    random.Random(SEMENTE).shuffle(ordem)
    print(f"moldura: {len(m)} números; semente {SEMENTE}")
    for k, i in enumerate(ordem[:n], 1):
        x = m[i]
        print(f"{k:3d} | {x['id']}#{x['pos']} | {x['numero']} | README:{x['linha_readme']} | {x['ficha'] or '-'} | "
              f"{x['trecho'][:150]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
