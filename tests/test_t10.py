"""T10 (revisão de 17/12, achado 21): estratos de UPA única, que ficam fixos no Rao–Wu, pesam pouco."""
from __future__ import annotations

import pandas as pd

from src.auditoria import t10_estratos_upa_unica as t10


def test_estratos_de_upa_unica_pesam_pouco():
    d = pd.read_csv(t10.SAIDA)
    assert len(d) == 58
    assert (d.upas_1upa == d.estratos_1upa).all()
    # convenção declarada em bloco_a.multiplicadores_rao_wu: no máximo 6 estratos e 0,12% do peso de P1
    assert d.estratos_1upa.max() <= 6
    assert d.pct_peso_p1.max() < 0.2 and d.pct_peso_pessoas.max() < 0.2
