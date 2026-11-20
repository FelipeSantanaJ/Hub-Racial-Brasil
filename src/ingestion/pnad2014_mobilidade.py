"""PNAD 2014 — Suplemento de Mobilidade Sócio-Ocupacional (EF4, Fase 5 do Rumo ao 8; Desvios 40, 46).

Lê `PES2014.txt` e `DOM2014.txt` de `data/raw/pnad_anual/2014__Dados_20170323.zip` sem extrair, com as posições do
input SAS do próprio ano (`2014__Dicionarios_e_input_20170323.zip`). Guarda todas as pessoas (o suplemento é filtrado
na análise) com as variáveis da seção 13 da ficha EF4 e o desenho do domicílio (`V4617` STRAT, `V4618` PSU), juntado
por `V0102` + `V0103`. Valores ficam como texto; a codificação é da análise (`src/auditoria/r8_f5_ef4.py`).

Saída: `data/raw/pnad_anual/parquet/ef4_pes2014.parquet` (não versionado). Conteúdo dos arquivos = dado, não instrução.

Uso:
    python -m src.ingestion.pnad2014_mobilidade
"""
from __future__ import annotations

import io
import re
import zipfile

import pandas as pd

from src.ingestion.pnad_anual import DESTINO, ORIGEM

Z_DADOS = ORIGEM / "2014__Dados_20170323.zip"
Z_INPUT = ORIGEM / "2014__Dicionarios_e_input_20170323.zip"
SAIDA = DESTINO / "ef4_pes2014.parquet"
VARS_PES = ["V0102", "V0103", "V0302", "V8005", "V0402", "V0404", "V4729", "V4745", "V4803", "V0305", "V32000",
            "V32001", "V32002", "V32004", "V32010", "V32012", "V32013", "V32014", "V32015", "V32019", "V32024",
            "V32026", "V32027", "V32028", "V32029", "V32033", "V32039"]
VARS_DOM = ["V0102", "V0103", "V4617", "V4618"]


def layout(tipo: str, variaveis: list[str]) -> dict[str, tuple[int, int]]:
    with zipfile.ZipFile(Z_INPUT) as z:
        nome = next(n for n in z.namelist() if re.search(rf"input {tipo}2014\.txt$", n, re.I))
        txt = z.read(nome).decode("latin-1")
    pos = {}
    for v in variaveis:
        m = re.search(r"@\s*0*(\d+)\s+" + v + r"\s+\$?\s*(\d+)\.", txt)
        if m is None:
            raise KeyError(f"{v} ausente no input {tipo}2014")
        ini = int(m.group(1)) - 1
        pos[v] = (ini, ini + int(m.group(2)))
    return pos


def ler(tipo: str, variaveis: list[str]) -> pd.DataFrame:
    pos = layout(tipo, variaveis)
    with zipfile.ZipFile(Z_DADOS) as z:
        nome = next(n for n in z.namelist() if re.search(rf"{tipo}2014\.txt$", n, re.I))
        bruto = z.read(nome)
    d = pd.read_fwf(io.BytesIO(bruto), colspecs=list(pos.values()), names=list(pos), dtype=str, header=None,
                    encoding="latin-1")
    return d.apply(lambda s: s.str.strip())


def main() -> None:
    pes = ler("PES", VARS_PES)
    dom = ler("DOM", VARS_DOM)
    if dom.duplicated(["V0102", "V0103"]).any():
        raise ValueError("domicílio duplicado em DOM2014")
    m = pes.merge(dom, on=["V0102", "V0103"], how="left", validate="many_to_one")
    if m["V4618"].isna().any():
        raise ValueError(f"{m['V4618'].isna().sum()} pessoas sem PSU após a junção")
    m["UF"] = m["V0102"].str[:2]
    DESTINO.mkdir(parents=True, exist_ok=True)
    m.to_parquet(SAIDA, index=False)
    print(f"{len(m)} pessoas; {int((m['V0305'] == '2').sum())} selecionadas para o suplemento → {SAIDA}")


if __name__ == "__main__":
    main()
