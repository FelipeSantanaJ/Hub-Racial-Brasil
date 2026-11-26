"""Fase R (roteiro, passos 1 e 2): números e contagens que o README cita, gerados das tabelas versionadas.

Uso: python -m src.auditoria.faseR_numeros_readme   (imprime cada número no formato do README)
O teste tests/test_readme_faseR.py confere que o README traz exatamente estes valores.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"


def br(x: float, casas: int = 1) -> str:
    """Número com vírgula decimal e sinal de menos tipográfico (como no README)."""
    s = f"{abs(x):.{casas}f}".replace(".", ",")
    return ("−" + s) if round(x, casas) < 0 else s


def _linhas(nome: str) -> list[dict]:
    with open(AUD / nome, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _pp(estatistica: str) -> float:
    for r in _linhas("r8_f2_preta_parda.csv"):
        if r["estatistica"] == estatistica:
            return float(r["valor"])
    raise KeyError(estatistica)


def numeros() -> dict[str, str]:
    c1 = {r["cenario"]: r for r in _linhas("r8_f2_c1.csv")}
    regra = next(r for k, r in c1.items() if k.startswith("REGRA"))
    manski = next(r for k, r in c1.items() if k.startswith("(c) Manski"))
    origem_t3 = next(r for k, r in c1.items() if k.startswith("(e)") and "t = 3" in k)
    # Manski é pontual (sem IC): o rótulo está em degrau_sem_IC
    assert origem_t3["degrau_com_IC"] == "não afirmável" and manski["degrau_sem_IC"] == "não afirmável"

    img = RAIZ / "docs" / "img"
    pngs = [p.name for p in img.glob("*.png")]
    galeria = set(re.findall(r"img/([\w.-]+\.png)", (RAIZ / "docs" / "ANALISE_FASE1.md").read_text(encoding="utf-8")))
    n_slides = None
    try:
        from pptx import Presentation
        n_slides = len(Presentation(str(RAIZ / "docs" / "Datahub_Racial_Brasil_Fase1.pptx")).slides)
    except Exception:  # sem python-pptx ou sem o arquivo: o teste trata como pulado
        pass

    return {
        # manchete (C1): faixa da regra e cenários adversos
        "faixa_L": br(float(regra["D_L"])),
        "faixa_U": br(float(regra["D_U"])),
        "adverso_min": br(float(manski["D_L"])),
        "adverso_max": br(float(origem_t3["D_L"])),
        # Preta x Parda (R8.2.10): ponta a ponta e janela da queda de 2021
        "d_preta_pontas": br(_pp("D_Preta 2012T1→2026T2")),
        "d_parda_pontas": br(_pp("D_Parda 2012T1→2026T2")),
        "d_preta_2021": br(_pp("D_Preta 2020T3→2021T4")),
        "d_parda_2021": br(_pp("D_Parda 2020T3→2021T4")),
        "h_fim_2021": br(_pp("H_Negra 2021T4"), 0),
        # contagens do README
        "n_img": str(len(pngs)),
        "n_img_arvore": str(sum(n.startswith("arv_") for n in pngs)),
        "n_img_galeria": str(len(galeria)),
        "n_slides_fase1": "" if n_slides is None else str(n_slides),
    }


if __name__ == "__main__":
    for k, v in numeros().items():
        print(f"{k}: {v}")
