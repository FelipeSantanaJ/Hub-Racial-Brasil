"""Fase 5 (Rumo ao 8; EF3): baixa do INEP o Censo Escolar 2019–2023 (só para a qualidade do campo cor/raça) e os
indicadores educacionais de 2024 por escola (taxas de rendimento e TDI), com registro (regra 14).

Destino: `data/raw/externos/inep/`. Registro: `data/raw/externos/inep/_downloads_f5.csv` (URL, bytes, SHA-256,
Last-Modified), copiado para o MANIFEST. Arquivos já baixados são pulados (não recalcula nada).

Uso: python -m src.ingestion.inep_f5
"""
import csv
import hashlib
import subprocess
import time
from datetime import date
from pathlib import Path

from src.ingestion.extrator_pnadc_visita_anual import HEADERS

REPO_ROOT = Path(__file__).resolve().parents[2]
DESTINO = REPO_ROOT / "data" / "raw" / "externos" / "inep"
REGISTRO = DESTINO / "_downloads_f5.csv"
IND = "https://download.inep.gov.br/informacoes_estatisticas/indicadores_educacionais/2024/"
URLS = [f"https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_{a}.zip" for a in range(2019, 2024)] + [
    IND + "tx_rend_escolas_2024.zip",
    IND + "TDI_2024_ESCOLAS.zip",
]


def baixar(url: str, destino: Path, tentativas: int = 5) -> str | None:
    """Baixa com o curl do sistema (schannel no Windows): o `requests` falha na cadeia de certificados do INEP
    (CERTIFICATE_VERIFY_FAILED, 19/11/2026). Devolve o Last-Modified lido dos cabeçalhos."""
    tmp = destino.with_suffix(".part")
    cab = destino.with_suffix(".hdr")
    for i in range(tentativas):
        r = subprocess.run(["curl", "-sS", "-f", "-L", "-C", "-", "-A", HEADERS["User-Agent"], "-D", str(cab),
                            "-o", str(tmp), url])
        if r.returncode == 0:
            tmp.replace(destino)
            lm = [l.split(":", 1)[1].strip() for l in cab.read_text(errors="replace").splitlines()
                  if l.lower().startswith("last-modified:")]
            cab.unlink()
            return lm[-1] if lm else None
        print(f"  tentativa {i + 1} falhou (curl {r.returncode})", flush=True)
        time.sleep(10)
    raise RuntimeError(f"falhou: {url}")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    for url in URLS:
        destino = DESTINO / url.rsplit("/", 1)[1]
        if destino.exists():
            print(f"{destino.name}: já existe", flush=True)
            continue
        lm = baixar(url, destino)
        novo = not REGISTRO.exists()
        with open(REGISTRO, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if novo:
                w.writerow(["arquivo", "url", "bytes", "last_modified", "sha256", "data_local"])
            w.writerow([destino.name, url, destino.stat().st_size, lm, sha256(destino), date.today().isoformat()])
        print(f"{destino.name}: ok ({destino.stat().st_size} bytes)", flush=True)


if __name__ == "__main__":
    main()
