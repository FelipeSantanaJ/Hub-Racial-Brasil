"""Insumos externos sem downloader próprio (r25, achados A3 e A4): Censo 2022, POF 2017–2018, PNS 2013 e 2019 (FTP do
IBGE), microdados do INEP (Censo da Educação Superior, Censo Escolar 2024, SAEB 2023) e três consultas à API do SIDRA.

O registro versionado `data/raw/insumos_externos.csv` traz, para cada arquivo, o caminho em `data/raw`, a URL, o meio
de download, o tamanho e o SHA-256 da cópia em uso. As URLs foram achadas em 15/12/2026: no FTP do IBGE e no INEP, pelo
nome e pelo tamanho; no SIDRA, reconstruindo a consulta das dimensões do JSON. Os SHA-256 foram conferidos por download.
O INEP vai pelo `curl` do sistema (o `requests` falha na cadeia de certificados do INEP; ver `inep_f5`).

Arquivo baixado com SHA-256 diferente do registro (a fonte republicou) → erro, e o arquivo não é gravado.
Item sem URL (fonte não achada) → listado como pendente: só existe na cópia em uso.

Uso:
    python -m src.ingestion.insumos_externos baixar [--so <prefixo>] [--destino <pasta>]   # só o que falta
    python -m src.ingestion.insumos_externos verificar [--so <prefixo>]                     # SHA-256 do que existe
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
import sys
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "raw"
REGISTRO = RAW / "insumos_externos.csv"
UA = "Mozilla/5.0 (datahub-racial-brasil; reproducao)"


def ler_registro(caminho: Path = REGISTRO) -> list[dict]:
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def sha_arquivo(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _baixar(url: str, via: str, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    if via == "curl":
        for i in range(4):  # o handshake TLS do INEP falha às vezes (curl 35), e o --retry do curl não cobre isso
            r = subprocess.run(["curl", "-sS", "-f", "-L", "--retry", "3", "-A", UA, "-o", str(destino), url])
            if r.returncode == 0:
                return
            print(f"  tentativa {i + 1} falhou (curl {r.returncode})", flush=True)
        raise ConnectionError(f"curl {r.returncode}: {url}")
    with requests.get(url, stream=True, timeout=300, headers={"User-Agent": UA}) as r:
        r.raise_for_status()
        with open(destino, "wb") as f:
            for b in r.iter_content(1 << 20):
                f.write(b)


def baixar(so: str = "", raw: Path = RAW) -> int:
    erros, pendentes = 0, []
    for it in ler_registro():
        if not it["caminho"].startswith(so):
            continue
        alvo = raw / it["caminho"]
        if alvo.exists() and sha_arquivo(alvo) == it["sha256"]:
            print(f"ok (já confere)  {it['caminho']}", flush=True)
            continue
        if not it["url"]:
            pendentes.append(it["caminho"])
            continue
        parcial = alvo.with_name(alvo.name + ".parcial")
        try:
            _baixar(it["url"], it["via"], parcial)
        except Exception as e:  # rede, HTTP, curl
            print(f"ERRO download   {it['caminho']}: {e}", flush=True)
            parcial.unlink(missing_ok=True)
            erros += 1
            continue
        sha = sha_arquivo(parcial)
        if sha != it["sha256"]:
            print(f"ERRO SHA-256    {it['caminho']}: {sha} (registro {it['sha256']}); a fonte republicou?", flush=True)
            parcial.unlink()
            erros += 1
            continue
        parcial.replace(alvo)
        print(f"ok (baixado)    {it['caminho']}", flush=True)
    for c in pendentes:
        print(f"PENDENTE        {c}: sem URL no registro; só existe na cópia em uso", flush=True)
    return 1 if erros else 0


def verificar(so: str = "", raw: Path = RAW) -> int:
    dif = 0
    for it in ler_registro():
        if not it["caminho"].startswith(so):
            continue
        p = raw / it["caminho"]
        if not p.exists():
            print(f"ausente  {it['caminho']}")
        elif sha_arquivo(p) != it["sha256"]:
            print(f"DIVERGE  {it['caminho']}")
            dif += 1
    print(f"{dif} divergência(s)")
    return 1 if dif else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("acao", choices=["baixar", "verificar"])
    ap.add_argument("--so", default="", help="prefixo do caminho em data/raw (ex.: externos/inep/)")
    ap.add_argument("--destino", type=Path, default=RAW, help="raiz no lugar de data/raw (teste em pasta vazia)")
    a = ap.parse_args()
    sys.exit(baixar(a.so, a.destino) if a.acao == "baixar" else verificar(a.so, a.destino))
