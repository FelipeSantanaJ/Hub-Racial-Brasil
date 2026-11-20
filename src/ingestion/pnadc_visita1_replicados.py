"""Pesos replicados da PNAD Contínua anual, Visita 1 (V1032001–V1032200), para validar o EP do HB1.

Rumo ao 8, Fase 6, ficha HB1 §13 (item 4): a extração v1 (`data/raw/pnadc_anual_visita1/`, base de
`agregacoes_habitacao.py`) não tem os replicados. Este script baixa o zip do ano no FTP do IBGE, lê só
as chaves de ligação, `V1032` e os 200 replicados com o input SAS do próprio ano e grava
`data/raw/pnadc_anual_visita1_rep/ano=AAAA/replicados.parquet`. O zip é apagado depois; tamanho e
SHA-256 ficam em `_downloads.csv` (para o MANIFEST). Não toca nas extrações v1 e v2.

Uso:
    python -m src.ingestion.pnadc_visita1_replicados --anos 2019 2024
"""
import argparse
import hashlib
import zipfile
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.ingestion.extrator_pnadc_visita_anual import (
    CHAVES_LIGACAO, PESOS_REPLICADOS, baixar_arquivo, encontrar_arquivo_ano, listar_diretorio,
    montar_colspecs, obter_layout_ano, urls_visita,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SAIDA = REPO_ROOT / "data" / "raw" / "pnadc_anual_visita1_rep"
TMP = SAIDA / "_tmp"
COLUNAS = CHAVES_LIGACAO + ["V1032"] + PESOS_REPLICADOS


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def processar(ano: int) -> dict:
    dados_url, doc_url = urls_visita(1)
    TMP.mkdir(parents=True, exist_ok=True)
    layout = obter_layout_ano(ano, 1, doc_url, TMP)
    colspecs, nomes, dtypes = montar_colspecs(layout, COLUNAS, ano)
    faltam = [c for c in COLUNAS if c not in nomes]
    if faltam:
        raise RuntimeError(f"{ano}: colunas ausentes no layout: {faltam[:5]}...")
    url_zip = encontrar_arquivo_ano(dados_url, listar_diretorio(dados_url), "PNADC_", ano, "zip", 1)
    destino = TMP / url_zip.split("/")[-1]
    baixar_arquivo(url_zip, destino)
    info = {"ano": ano, "url": url_zip, "bytes": destino.stat().st_size, "sha256": sha256(destino)}

    with zipfile.ZipFile(destino) as z:
        txt = [n for n in z.namelist() if n.lower().endswith(".txt")][0]
        z.extract(txt, TMP)
    caminho_txt = TMP / txt
    partes = []
    for bloco in pd.read_fwf(caminho_txt, colspecs=colspecs, names=nomes, dtype=dtypes,
                             chunksize=200_000, encoding="latin-1"):
        for c in ["V1032"] + PESOS_REPLICADOS:
            bloco[c] = pd.to_numeric(bloco[c], errors="coerce")
        partes.append(bloco[COLUNAS])
    df = pd.concat(partes, ignore_index=True)
    pasta = SAIDA / f"ano={ano}"
    pasta.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), pasta / "replicados.parquet",
                   compression="zstd")
    info["linhas"] = len(df)
    caminho_txt.unlink()
    destino.unlink()
    return info


def main(anos: list[int]) -> None:
    registros = [processar(a) for a in anos]
    novo = pd.DataFrame(registros)
    caminho = SAIDA / "_downloads.csv"
    if caminho.exists():
        antigo = pd.read_csv(caminho)
        novo = pd.concat([antigo[~antigo["ano"].isin(anos)], novo], ignore_index=True)
    novo.sort_values("ano").to_csv(caminho, index=False)
    print(novo.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--anos", type=int, nargs="+", required=True)
    main(p.parse_args().anos)
