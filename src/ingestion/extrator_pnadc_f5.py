"""Fase 5 (Rumo ao 8): extrai os módulos anuais da PNAD Contínua usados em EF1–EF5.

- Trimestre 2 (tema Educação: motivo de não frequentar, idade ao deixar a escola, curso técnico,
  pré-vestibular; `V3017`–`V3034C`), 2016–2019 e 2022–2025. Um único input SAS vale para todos
  os anos (`input_PNADC_trimestre2_<data>.txt`); peso `V1028`.
- Visita 5 (trabalho de crianças e adolescentes `S06*`/`SD06*`, outras formas de trabalho
  `V4099`–`V4121*`), 2016–2019 e 2022–2025; input por ano; peso `V1032`.

Extrai TODAS as variáveis do layout, menos os pesos replicados (`V1028001`…, `V1032001`…,
`V1036001`…), para não precisar voltar ao FTP. Reaproveita o leitor de layout SAS de
`extrator_pnadc_visita_anual` (sem alterá-lo).

Registro (regra 14): para cada zip, URL, bytes, Last-Modified e SHA-256 em
`data/raw/pnadc_f5/_downloads.csv` (copiado para o MANIFEST). O zip é apagado depois da
conversão, como no extrator anual.

Saída: `data/raw/pnadc_f5/{trimestre2,visita5}/parquet/ano=AAAA/`.

Uso:
    python -m src.ingestion.extrator_pnadc_f5 --modulo trimestre2
    python -m src.ingestion.extrator_pnadc_f5 --modulo visita5 --anos 2016 2024
"""
import argparse
import csv
import hashlib
import re
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.ingestion.extrator_pnadc import gravar_fonte, info_remota
from src.ingestion.extrator_pnadc_visita_anual import baixar_arquivo, listar_diretorio, parse_layout_sas

BASE = ("https://ftp.ibge.gov.br/Trabalho_e_Rendimento/"
        "Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/Microdados")
URLS = {
    "trimestre2": (f"{BASE}/Trimestre/Trimestre_2/Dados/", f"{BASE}/Trimestre/Trimestre_2/Documentacao/"),
    "visita5": (f"{BASE}/Visita/Visita_5/Dados/", f"{BASE}/Visita/Visita_5/Documentacao/"),
}
ANOS = [2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025]

REPO_ROOT = Path(__file__).resolve().parents[2]
RAIZ = REPO_ROOT / "data" / "raw" / "pnadc_f5"
REGISTRO = RAIZ / "_downloads.csv"
CHUNKSIZE = 200_000
REPLICADO = re.compile(r"^V10(28|32|36)\d{3}$")


def _arquivo_do_ano(arquivos: list[str], ano: int, modulo: str, ext: str) -> str | None:
    rot = "trimestre2" if modulo == "trimestre2" else "visita5"
    pad = re.compile(rf"^(input_)?PNADC_{ano}_{rot}(_\d+)?\.{ext}$", re.IGNORECASE)
    c = sorted(a for a in arquivos if pad.match(a))
    return c[-1] if c else None


def _input(modulo: str, ano: int, tmp: Path) -> Path:
    _, doc = URLS[modulo]
    arquivos = listar_diretorio(doc)
    if modulo == "trimestre2":
        nome = sorted(a for a in arquivos if re.match(r"^input_PNADC_trimestre2_\d+\.txt$", a))[-1]
    else:
        nome = _arquivo_do_ano(arquivos, ano, modulo, "txt")
        if nome is None:
            raise RuntimeError(f"input da visita 5 de {ano} não encontrado")
    destino = tmp / nome
    baixar_arquivo(doc + nome, destino)
    return destino


def _sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _registrar(linha: dict) -> None:
    novo = not REGISTRO.exists()
    with open(REGISTRO, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linha))
        if novo:
            w.writeheader()
        w.writerow(linha)


def processar(modulo: str, ano: int) -> str:
    saida = RAIZ / modulo / "parquet" / f"ano={ano}"
    if (saida / "_SUCCESS").exists():
        return "já processado"
    tmp = RAIZ / modulo / "_tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    caminho_input = _input(modulo, ano, tmp)
    layout = parse_layout_sas(caminho_input)
    layout = layout[~layout["nome"].str.match(REPLICADO)].sort_values("inicio")
    colspecs = [(int(r.inicio) - 1, int(r.fim)) for r in layout.itertuples()]
    nomes = list(layout["nome"])
    dtypes = {n: (str if t else "float64") for n, t in zip(layout["nome"], layout["texto"])}

    dados, _ = URLS[modulo]
    nome_zip = _arquivo_do_ano(listar_diretorio(dados), ano, modulo, "zip")
    if nome_zip is None:
        return "indisponível no servidor"
    url = dados + nome_zip
    fonte = info_remota(url)
    destino = tmp / nome_zip
    baixar_arquivo(url, destino)
    sha = _sha256(destino)
    fonte.update({"sha256": sha, "input_sas": caminho_input.name})

    pasta = tmp / f"extraido_{ano}"
    pasta.mkdir(exist_ok=True)
    with zipfile.ZipFile(destino) as z:
        z.extractall(pasta)
    txt = sorted(pasta.glob("*.txt"))
    if len(txt) != 1:
        return f"zip com {len(txt)} .txt"

    saida.mkdir(parents=True, exist_ok=True)
    total = 0
    # tudo lido como texto e convertido depois (variáveis de um só ano vêm em branco ou com "." nos outros)
    leitor = pd.read_fwf(txt[0], colspecs=colspecs, names=nomes, dtype=str,
                         chunksize=CHUNKSIZE, encoding="latin-1")
    for i, bloco in enumerate(leitor):
        for col, tipo in dtypes.items():
            if tipo == "float64":
                bloco[col] = pd.to_numeric(bloco[col], errors="coerce")
        pq.write_table(pa.Table.from_pandas(bloco, preserve_index=False),
                       saida / f"parte_{i:04d}.parquet", compression="zstd")
        total += len(bloco)

    gravar_fonte(saida, fonte)
    _registrar({"modulo": modulo, "ano": ano, "arquivo": nome_zip, "url": url,
                "bytes": destino.stat().st_size, "last_modified": fonte.get("last_modified_servidor"),
                "sha256": sha, "input_sas": caminho_input.name, "linhas": total,
                "colunas": len(nomes), "data_local": date.today().isoformat()})
    (saida / "_SUCCESS").write_text(str(total))

    destino.unlink()
    for f in pasta.iterdir():
        f.unlink()
    pasta.rmdir()
    return f"ok ({total} linhas, {len(nomes)} colunas)"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--modulo", choices=list(URLS), required=True)
    p.add_argument("--anos", type=int, nargs="+", default=ANOS)
    a = p.parse_args()
    for ano in a.anos:
        try:
            st = processar(a.modulo, ano)
        except Exception as e:  # um ano com erro não interrompe os outros
            st = f"ERRO: {e}"
        print(f"{a.modulo} {ano}: {st}", flush=True)
