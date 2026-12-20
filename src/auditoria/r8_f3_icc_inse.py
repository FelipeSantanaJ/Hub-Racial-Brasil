"""Rumo ao 8, R8.3.3: ICC do INSE do aluno entre escolas, SAEB 2023 (recálculo do 0,46 citado pela Passada B).

Amostra igual à do R8.3.3 (`r8_f3_saeb.ler`): proficiência válida na disciplina, peso > 0, INSE válido,
Branca/Preta/Parda/Indígena. Dois estimadores, por série × disciplina:
- `parcela_entre_ponderada`: parte da variância ponderada (peso da disciplina) do INSE que está entre as médias das
  escolas, Σw(x̄_e − x̄)² / Σw(x − x̄)². É o que o texto da ficha quer dizer com "ICC entre escolas".
- `icc1_anova`: ICC(1) da ANOVA de um fator sem peso, (MSB − MSW) / (MSB + (n0 − 1)·MSW). Conferência.
Saída: docs/auditoria/r8_f3_icc_inse.json (a ficha cita o valor a partir dele; teste em tests/test_r8_f3_icc_inse.py).
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src.auditoria.r8_f3_ppml import SAIDA
from src.auditoria.r8_f3_saeb import ler
from src.processing.bloco_eh_externos import SERIES

RACAS = ("Branca", "Preta", "Parda", "Indígena")
ARQ = SAIDA / "r8_f3_icc_inse.json"


def icc(x: np.ndarray, w: np.ndarray, g: np.ndarray) -> dict[str, float]:
    """Parcela ponderada entre escolas e ICC(1) da ANOVA sem peso; g são códigos 0..G−1."""
    G = int(g.max()) + 1
    sw = np.bincount(g, weights=w, minlength=G)
    me = np.bincount(g, weights=w * x, minlength=G) / np.where(sw > 0, sw, 1)
    mg = np.sum(w * x) / np.sum(w)
    entre = float(np.sum(sw * (me - mg) ** 2) / np.sum(w * (x - mg) ** 2))
    n = np.bincount(g, minlength=G).astype(float)
    N = n.sum()
    mu = np.bincount(g, weights=x, minlength=G) / np.where(n > 0, n, 1)
    ssb = float(np.sum(n * (mu - x.mean()) ** 2))
    ssw = float(np.sum((x - mu[g]) ** 2))
    msb, msw = ssb / (G - 1), ssw / (N - G)
    n0 = (N - np.sum(n ** 2) / N) / (G - 1)
    return {"parcela_entre_ponderada": entre, "icc1_anova": float((msb - msw) / (msb + (n0 - 1) * msw)),
            "n_alunos": int(N), "n_escolas": G}


def rodar(serie: str, disc: str) -> dict:
    m = ler(serie, disc)
    m = m[m["raca"].isin(RACAS) & np.isfinite(m["inse"].to_numpy(float))].reset_index(drop=True)
    g = pd.factorize(m["escola"])[0]
    return {"serie": serie, "disciplina": disc,
            **icc(m["inse"].to_numpy(float), m["peso"].to_numpy(float), g)}


def main() -> None:
    linhas = [rodar(s, d) for s in SERIES for d in ("LP", "MT")]
    ARQ.write_text(json.dumps({"linhas": linhas}, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    for r in linhas:
        print(f"{r['serie']} {r['disciplina']}: entre {r['parcela_entre_ponderada']:.3f}; "
              f"ICC(1) {r['icc1_anova']:.3f}; {r['n_alunos']} alunos, {r['n_escolas']} escolas")


if __name__ == "__main__":
    main()
