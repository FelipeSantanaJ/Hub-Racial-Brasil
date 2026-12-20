"""R8.3.3: ICC do INSE entre escolas (src/auditoria/r8_f3_icc_inse.py) e o texto da ficha que o cita."""
import json
from pathlib import Path

import numpy as np

from src.auditoria.r8_f3_icc_inse import ARQ, icc

RAIZ = Path(__file__).resolve().parents[1]
FICHA = RAIZ / "docs" / "studies" / "R8.3.3" / "ficha.md"


def _v(x: float, casas: int = 2) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def test_icc_sem_variancia_entre_escolas_da_zero_e_so_entre_da_um():
    g = np.repeat(np.arange(4), 5)
    x = np.tile(np.array([1.0, 2.0, 3.0, 4.0, 5.0]), 4)  # mesma distribuição em toda escola
    r = icc(x, np.ones_like(x), g)
    assert abs(r["parcela_entre_ponderada"]) < 1e-12
    assert r["icc1_anova"] < 0
    x2 = g.astype(float)  # constante dentro da escola
    r2 = icc(x2, np.ones_like(x2), g)
    assert abs(r2["parcela_entre_ponderada"] - 1) < 1e-12 and abs(r2["icc1_anova"] - 1) < 1e-12


def test_parcela_ponderada_respeita_o_peso():
    g = np.array([0, 0, 1, 1])
    x = np.array([0.0, 2.0, 10.0, 10.0])
    r1 = icc(x, np.ones(4), g)
    r2 = icc(x, np.array([1.0, 1.0, 9.0, 9.0]), g)
    assert r1["parcela_entre_ponderada"] != r2["parcela_entre_ponderada"]


def test_ficha_cita_o_icc_do_json():
    d = {(r["serie"], r["disciplina"]): r for r in json.loads(ARQ.read_text(encoding="utf-8"))["linhas"]}
    txt = FICHA.read_text(encoding="utf-8")
    assert "a confirmar no\nrecálculo" not in txt
    assert f"{_v(d[('9EF', 'LP')]['parcela_entre_ponderada'])} no 9º ano" in txt
    icc1 = [r["icc1_anova"] for r in d.values()]
    assert f"ICC(1) sem peso {_v(min(icc1))} a {_v(max(icc1))}" in txt
