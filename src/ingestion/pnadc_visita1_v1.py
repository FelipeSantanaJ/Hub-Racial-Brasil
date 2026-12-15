"""Extração v1 da PNAD Contínua anual, Visita 1 (`data/raw/pnadc_anual_visita1/`), derivada da v2 (r25, achado A3).

A v1 (base de `agregacoes_habitacao`, HB0 e HB1) saiu de uma versão antiga do extrator que nenhum script atual gera.
Em 15/12/2026 conferimos que ela é a v2 (`extrator_pnadc_visita_anual`, `data/raw/pnadc_anual_v2/visita1/`) restrita
às 63 colunas abaixo, na ordem da v2, com as mesmas linhas na mesma ordem e as mesmas partes. Gravada pelo mesmo
caminho do extrator (pandas → pyarrow, snappy), cada parte sai com os mesmos bytes da v1 em uso, e o SHA-256 das
partições bate com o MANIFEST.

Uso:
    python -m src.ingestion.pnadc_visita1_v1 [--destino <pasta>]   # padrão: data/raw/pnadc_anual_visita1/parquet
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parents[2]
V2 = RAIZ / "data" / "raw" / "pnadc_anual_v2" / "visita1" / "parquet"
V1 = RAIZ / "data" / "raw" / "pnadc_anual_visita1" / "parquet"
ANOS = [2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025]
COLUNAS_V1 = {
    "UF", "Capital", "RM_RIDE", "UPA", "Estrato", "V1008", "V1014", "V1022", "V1023", "V1032", "V2001", "V2003",
    "V2005", "V2007", "V2009", "V2010", "ano",
    "S01001", "S01002", "S01003", "S01004", "S01005", "S01006", "S01007", "S01007A", "S01008", "S01009", "S01010",
    "S01011", "S01011A", "S01011B", "S01011C", "S01012", "S01012A", "S01013", "S01014", "S010141", "S010142", "S01015",
    "S01016", "S01016A", "S01016A1", "S01016A2", "S01016A3", "S01016A4", "S01016A5", "S01016B", "S01017", "S01018",
    "S01019", "S01020", "S01020A", "S01021", "S01022", "S01023", "S01024", "S01025", "S01026", "S01028", "S01029",
    "S01031", "S010311", "S010312",
}


def derivar(destino: Path = V1, origem: Path = V2) -> None:
    resumo = []
    for ano in ANOS:
        partes = sorted((origem / f"ano={ano}").glob("parte_*.parquet"))
        if not partes:
            raise SystemExit(f"v2 sem o ano {ano}: rode antes `extrator_pnadc_visita_anual`")
        saida = destino / f"ano={ano}"
        saida.mkdir(parents=True, exist_ok=True)
        total = 0
        for p in partes:
            t = pq.read_table(p)
            t = t.select([c for c in t.schema.names if c in COLUNAS_V1])
            df = t.to_pandas()
            pq.write_table(pa.Table.from_pandas(df, preserve_index=False), saida / p.name, compression="snappy")
            total += len(df)
        (saida / "_SUCCESS").write_text(str(total))
        resumo.append(f"{ano},ok ({total:,} linhas)".replace(",", ".").replace(".ok", ",ok", 1))
        print(resumo[-1], flush=True)
    (destino / "_resumo_extracao.csv").write_text("ano,status\n" + "\n".join(resumo) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--destino", type=Path, default=V1)
    derivar(ap.parse_args().destino)
