"""Revisão 6, Fase B: recálculo do N8 (% de intenção indeterminada, SIM 2022) direto do .dbc oficial do DATASUS.

Não importa nada de `src/`. Precisa do venv separado com pyreaddbc (o mesmo requisito do Hub, Desvio 39):
  ~/.venvs/r8_datasus/Scripts/python.exe -I -X utf8 src/auditoria/revisao6_sim.py
Leitura (VI0 §3; VI1 §10): óbitos de 2022 no arquivo nacional DOBR2022; homicídio = CAUSABAS X85–Y09 e Y35–Y36;
indeterminada = Y10–Y34; % = indeterminada ÷ (homicídio + indeterminada), sem recorte de raça.
Também mostra: o mesmo % só com idade e sexo conhecidos, e a % de cor ignorada nos homicídios (com e sem esse filtro),
para comparar 1,4% (VI0) e 1,1% (VI1).
Saída: docs/auditoria/revisao6_sim.json
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

import pandas as pd
from dbfread import DBF
from pyreaddbc import dbc2dbf

RAIZ = Path(__file__).resolve().parents[2]
CAMPOS = ["CAUSABAS", "IDADE", "SEXO", "RACACOR"]


def read_dbc(caminho: str, encoding: str) -> pd.DataFrame:
    """.dbc → .dbf temporário (descompressão do pyreaddbc) → só os campos necessários (dbfread)."""
    tmp = Path(tempfile.mkdtemp()) / "sim.dbf"
    dbc2dbf(caminho, str(tmp))
    try:
        linhas = [{c: r.get(c) for c in CAMPOS} for r in DBF(str(tmp), encoding=encoding, load=False)]
    finally:
        os.remove(tmp)
    return pd.DataFrame(linhas)


def faixa(cid: str, ini: str, fim: str) -> bool:
    c = cid[:3]
    return ini <= c <= fim


def main() -> int:
    d = read_dbc(str(RAIZ / "data/raw/externos/datasus/sim/dbc/DOBR2022.dbc"), encoding="iso-8859-1")
    print(len(d), list(d.columns)[:12], flush=True)
    cid = d["CAUSABAS"].astype(str).str.strip().str.upper()
    hom = cid.str[:3].between("X85", "Y09") | cid.str[:3].isin(["Y35", "Y36"])
    ind = cid.str[:3].between("Y10", "Y34")
    idade = d["IDADE"].astype(str).str.strip()
    sexo = d["SEXO"].astype(str).str.strip()
    conhecido = idade.str.match(r"^[1-5]\d\d$") & ~idade.isin(["999"]) & sexo.isin(["1", "2"])
    raca = d["RACACOR"].astype(str).str.strip()
    ign = ~raca.isin(["1", "2", "3", "4", "5"])
    res = {
        "n_obitos": int(len(d)),
        "homicidios": int(hom.sum()), "indeterminadas": int(ind.sum()),
        "N8_pct_indeterminada": 100 * ind.sum() / (hom.sum() + ind.sum()),
        "pct_indeterminada_idade_sexo_conhecidos": 100 * (ind & conhecido).sum() / ((hom | ind) & conhecido).sum(),
        "pct_cor_ignorada_homicidio_todos": 100 * (hom & ign).sum() / hom.sum(),
        "pct_cor_ignorada_homicidio_idade_sexo_conhecidos": 100 * (hom & ign & conhecido).sum() / (hom & conhecido).sum(),
    }
    for k, v in res.items():
        print(k, v)
    (RAIZ / "docs/auditoria/revisao6_sim.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
