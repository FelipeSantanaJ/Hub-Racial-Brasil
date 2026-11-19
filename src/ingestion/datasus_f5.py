"""Fase 5 (Rumo ao 8; EF5, Desvio 39): baixa SIM (DOBR) e SINASC (DNBR) 2015–2024 e converte para parquet.

Roda no venv SEPARADO (fora do repositório; decisão do Felipe no Desvio 39, "Venv separado"):
    ~/.venvs/r8_datasus  (pyreaddbc, numpy, pandas, pyarrow)
Uso, da raiz do repositório e sem -m (o venv não tem o pacote `src`):
    ~/.venvs/r8_datasus/Scripts/python.exe -I -X utf8 src/ingestion/datasus_f5.py <raiz_do_repo>

Arquivos nacionais por ano (`DOBR<ano>.dbc`, `DNBR<ano>.dbc`; óbitos/nascidos de residentes, todas as UFs) do FTP
`ftp.datasus.gov.br/dissemin/publicos/`. Registro (regra 14): URL, bytes, SHA-256 do .dbc em
`data/raw/externos/datasus/_downloads.csv`. O .dbc fica guardado (pequeno); o parquet é derivado.
Só colunas usadas no EF5 (e a qualidade do campo raça); todas como texto, sem recodificar.
"""
import csv
import hashlib
import sys
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from pyreaddbc import dbc2dbf

FTP = "ftp://ftp.datasus.gov.br/dissemin/publicos/"
FONTES = {
    "sim": ("SIM/CID10/DORES/DOBR{ano}.dbc",
            ["DTOBITO", "IDADE", "SEXO", "RACACOR", "CAUSABAS", "CODMUNRES", "ESC", "ESTCIV", "LOCOCOR", "TIPOBITO"]),
    "sinasc": ("SINASC/1996_/Dados/DNRES/DNBR{ano}.dbc",
               ["DTNASC", "IDADEMAE", "RACACORMAE", "RACACOR", "ESCMAE", "ESCMAE2010", "CODMUNRES", "SEXO",
                "QTDFILVIVO", "QTDFILMORT", "QTDGESTANT", "PARIDADE"]),
}
ANOS = range(2015, 2025)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def ler_dbf(caminho: Path, colunas: list[str]) -> tuple[pd.DataFrame, list[str]]:
    """Leitor mínimo de DBF (registros de largura fixa): lê o cabeçalho e fatia só as colunas pedidas, como texto
    sem espaços nas pontas. Registros marcados como apagados ('*') saem."""
    with open(caminho, "rb") as f:
        cab = f.read(32)
        nrec = int.from_bytes(cab[4:8], "little")
        tam_cab = int.from_bytes(cab[8:10], "little")
        tam_reg = int.from_bytes(cab[10:12], "little")
        desc = f.read(tam_cab - 32)
    campos, pos = {}, 1  # byte 0 do registro = marca de apagado
    for i in range(0, len(desc) - 1, 32):
        if desc[i] == 0x0D:
            break
        nome = desc[i:i + 11].split(bytes(1))[0].decode("latin-1")
        larg = desc[i + 16]
        campos[nome] = (pos, larg)
        pos += larg
    assert pos == tam_reg, (pos, tam_reg)
    m = np.memmap(caminho, dtype=np.uint8, mode="r", offset=tam_cab, shape=(nrec, tam_reg))
    vivos = m[:, 0] != ord("*")
    presentes = [c for c in colunas if c in campos]
    dados = {}
    for c in presentes:
        ini, larg = campos[c]
        bruto = np.ascontiguousarray(m[vivos, ini:ini + larg]).view(f"S{larg}").ravel()
        dados[c] = pd.array(np.char.strip(np.char.decode(bruto, "latin-1")), dtype="string")
    return pd.DataFrame(dados), [c for c in colunas if c not in campos]


def main(raiz: Path) -> None:
    base = raiz / "data" / "raw" / "externos" / "datasus"
    reg = base / "_downloads.csv"
    for fonte, (modelo, colunas) in FONTES.items():
        (base / fonte / "dbc").mkdir(parents=True, exist_ok=True)
        (base / fonte / "parquet").mkdir(parents=True, exist_ok=True)
        for ano in ANOS:
            url = FTP + modelo.format(ano=ano)
            dbc = base / fonte / "dbc" / url.rsplit("/", 1)[1]
            saida = base / fonte / "parquet" / f"{fonte}_{ano}.parquet"
            if saida.exists():
                print(f"{fonte} {ano}: já processado", flush=True)
                continue
            if not dbc.exists():
                tmp = dbc.with_suffix(".part")
                urllib.request.urlretrieve(url, tmp)
                tmp.rename(dbc)
            dbf = dbc.with_suffix(".dbf")
            dbc2dbf(str(dbc), str(dbf))
            df, ausentes = ler_dbf(dbf, colunas)
            df.to_parquet(saida, index=False)
            dbf.unlink()
            novo = not reg.exists()
            with open(reg, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if novo:
                    w.writerow(["fonte", "ano", "arquivo", "url", "bytes", "sha256", "linhas", "colunas_ausentes",
                                "data_local"])
                w.writerow([fonte, ano, dbc.name, url, dbc.stat().st_size, sha256(dbc), len(df), " ".join(ausentes),
                            date.today().isoformat()])
            print(f"{fonte} {ano}: ok ({len(df)} linhas; ausentes: {ausentes})", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
