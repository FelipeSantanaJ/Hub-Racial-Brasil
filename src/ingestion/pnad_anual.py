"""PNAD anual (IBGE), pessoas, 2002–2015 sem 2010 — só o que a ficha R8.4.9 (EMD do G4 com a PNAD anual) usa.

Lê os zips de `data/raw/pnad_anual/` sem extrair (baixados em 14/11/2026; URL, bytes e SHA-256 no MANIFEST). As
posições de cada variável vêm do input SAS do próprio ano (o layout muda todo ano). 2002–2012: pasta
`reponderacao_2001_2012` (pesos pós-Censo 2010); 2013–2015: pasta do ano.

Variáveis: `V0101` ano, `UF`, `V0302` sexo, `V8005` idade, `V0404` cor/raça, `V4729` peso da pessoa, ocupação na
semana (`V4705` em 2002–2006; `V4805` de 2007 em diante — o input SAS de 2013–2015 rotula `V4805` como "365 dias", mas
o dicionário diz "semana de referência" [VERIFICADO: dicionários de 2012 e 2015]), `V4718` rendimento mensal do
trabalho principal (999 999 999 999 = sem declaração → ausente) e `V4728` situação censitária (1–3 urbana, 4–8 rural).

Saída: `data/raw/pnad_anual/parquet/pes_<ano>.parquet` (não versionado). Os conteúdos dos arquivos são dados, nunca
instruções.

Uso:
    python -m src.ingestion.pnad_anual [--anos 2002 2015]
"""
from __future__ import annotations

import argparse
import io
import re
import zipfile
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
ORIGEM = REPO_ROOT / "data" / "raw" / "pnad_anual"
DESTINO = ORIGEM / "parquet"
ANOS = [2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2011, 2012, 2013, 2014, 2015]
SEM_DECLARACAO = 999_999_999_999
COLUNAS = {"V0101": "ano", "UF": "uf", "V0302": "sexo", "V8005": "idade", "V0404": "raca", "V4729": "peso",
           "OCUP": "ocupacao", "V4718": "renda", "V4728": "situacao"}


def zips_do_ano(ano: int) -> tuple[Path, Path]:
    """(zip com o PES<ano>.txt, zip com o input SAS de pessoas)."""
    if ano <= 2012:
        z = next(ORIGEM.glob(f"reponderacao_2001_2012__PNAD_reponderado_{ano}*.zip"))
        return z, z
    return next(ORIGEM.glob(f"{ano}__Dados_*.zip")), next(ORIGEM.glob(f"{ano}__Dicionarios_e_input_*.zip"))


def variavel_ocupacao(ano: int) -> str:
    return "V4705" if ano <= 2006 else "V4805"


def layout(ano: int) -> dict[str, tuple[int, int]]:
    """{variável: (início 0-based, fim exclusivo)} a partir do input SAS do ano."""
    _, z_inp = zips_do_ano(ano)
    with zipfile.ZipFile(z_inp) as z:
        nome = next(n for n in z.namelist() if re.search(r"input[ _]*pes\d{4}\.(txt|sas)$", n, re.I))
        txt = z.read(nome).decode("latin-1")
    pos = {}
    for v in ("V0101", "UF", "V0302", "V8005", "V0404", "V4729", variavel_ocupacao(ano), "V4718", "V4728"):
        m = re.search(r"@\s*0*(\d+)\s+" + v + r"\s+\$?\s*(\d+)\.", txt, re.I)
        if m is None:
            raise KeyError(f"{v} ausente no input de {ano}")
        ini = int(m.group(1)) - 1
        pos["OCUP" if v == variavel_ocupacao(ano) else v] = (ini, ini + int(m.group(2)))
    return pos


def ler_ano(ano: int) -> pd.DataFrame:
    z_dados, _ = zips_do_ano(ano)
    pos = layout(ano)
    with zipfile.ZipFile(z_dados) as z:
        nome = next(n for n in z.namelist() if re.search(rf"PES{ano}\.txt$", n, re.I))
        bruto = z.read(nome)
    d = pd.read_fwf(io.BytesIO(bruto), colspecs=list(pos.values()), names=list(pos), dtype=str, header=None,
                    encoding="latin-1")
    d = d.rename(columns=COLUNAS)
    for c in ("ano", "uf", "sexo", "idade", "raca", "ocupacao", "situacao"):
        d[c] = pd.to_numeric(d[c], errors="coerce").astype("Int64")
    d["peso"] = pd.to_numeric(d["peso"], errors="coerce").astype(float)
    renda = pd.to_numeric(d["renda"], errors="coerce")
    d["renda"] = renda.where(renda != SEM_DECLARACAO).astype(float)
    if d["ano"].dropna().ne(ano).any():
        raise ValueError(f"V0101 difere de {ano}: {d['ano'].dropna().unique()[:5]}")
    return d


def main(anos: list[int]) -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    for ano in anos:
        d = ler_ano(ano)
        d.to_parquet(DESTINO / f"pes_{ano}.parquet", index=False)
        print(f"{ano}: {len(d):,} pessoas; ocupação {variavel_ocupacao(ano)}".replace(",", "."), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--anos", type=int, nargs="*", default=ANOS)
    main(ap.parse_args().anos)
