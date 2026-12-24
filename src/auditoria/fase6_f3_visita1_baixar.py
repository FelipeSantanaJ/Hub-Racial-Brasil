"""Fase 6, F3, bloco 3: baixa de novo os 8 zips anuais da PNADC Visita 1 (2016–2019, 2022–2025) do FTP do IBGE.

Desenho: docs/auditoria/fase6_f3_desenho.md, §10.5, leituras 1–3. Lista a pasta `Dados` (HTTPS), escolhe o único
`PNADC_<ano>_visita1_<versão>.zip` de cada ano e o único `input_PNADC_<ano>_visita1_<data>.txt` do ano na pasta
`Documentacao` (baixado se não estiver no disco). Grava em data/raw/fase6_f3/visita1/ (fora do git) e registra nome,
tamanho e SHA-256 em docs/auditoria/fase6_f3_visita1_downloads.csv. Sem `src`.

Uso: python -I -X utf8 src/auditoria/fase6_f3_visita1_baixar.py [raiz] [--listar]
(com o proxy da rede: SSL_CERT_FILE apontando para o bundle de certificados)
"""
import csv
import hashlib
import re
import sys
import urllib.request
from pathlib import Path

BASE = ("https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Anual/"
        "Microdados/Visita/Visita_1/")
ANOS = [2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025]
INPUTS = ["data/raw/pnadc_anual_visita1/_tmp", "data/raw/pnadc_anual_v2/visita1/_tmp"]


def listar(pasta: str) -> list[str]:
    with urllib.request.urlopen(BASE + pasta + "/", timeout=60) as r:
        html = r.read().decode("latin-1")
    return sorted(set(re.findall(r'href="([^"/?]+)"', html)))


def tamanho(url: str) -> int:
    req = urllib.request.Request(url, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers.get("Content-Length", -1))


def baixar(url: str, destino: Path) -> None:
    tmp = destino.with_suffix(destino.suffix + ".parcial")
    with urllib.request.urlopen(url, timeout=600) as r, open(tmp, "wb") as f:
        for b in iter(lambda: r.read(1 << 20), b""):
            f.write(b)
    tmp.replace(destino)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(argv: list[str]) -> int:
    so_listar = "--listar" in argv
    args = [a for a in argv if not a.startswith("--")]
    raiz = Path(args[0]) if args else Path(__file__).resolve().parents[2]
    dados = listar("Dados")
    docs = listar("Documentacao")
    plano = []
    for ano in ANOS:
        z = [n for n in dados if re.fullmatch(rf"PNADC_{ano}_visita1_\d{{8}}\.zip", n)]
        assert len(z) == 1, (ano, z)
        # leitura 3, corrigida antes de ler dados: o IBGE regrava os zips com outra data e mantém um input por ano
        ins = [n for n in docs if re.fullmatch(rf"input_PNADC_{ano}_visita1_\d{{8}}\.txt", n)]
        assert len(ins) == 1, (ano, ins)
        nome_in = ins[0]
        local = [raiz / p / nome_in for p in INPUTS if (raiz / p / nome_in).exists()]
        plano.append((ano, z[0], tamanho(BASE + "Dados/" + z[0]), nome_in, local[0] if local else None))
        if not local:
            assert nome_in in docs, (ano, nome_in, "input da mesma versão não está no FTP")
    for ano, z, t, nome_in, local in plano:
        print(f"{ano}: {z} ({t / 2**20:.1f} MiB); layout {nome_in} {'no disco' if local else 'a baixar'}")
    print(f"total: {sum(t for _, _, t, _, _ in plano) / 2**20:.1f} MiB")
    if so_listar:
        return 0
    dest = raiz / "data/raw/fase6_f3/visita1"
    dest.mkdir(parents=True, exist_ok=True)
    linhas = []
    for ano, z, t, nome_in, local in plano:
        alvo = dest / z
        if not (alvo.exists() and alvo.stat().st_size == t):
            baixar(BASE + "Dados/" + z, alvo)
        assert alvo.stat().st_size == t, (z, alvo.stat().st_size, t)
        linhas.append({"ano": ano, "arquivo": z, "bytes": t, "sha256": sha256(alvo), "url": BASE + "Dados/" + z})
        if local is None:
            baixar(BASE + "Documentacao/" + nome_in, dest / nome_in)
            local = dest / nome_in
            linhas.append({"ano": ano, "arquivo": nome_in, "bytes": local.stat().st_size, "sha256": sha256(local),
                           "url": BASE + "Documentacao/" + nome_in})
        print(f"{ano}: ok")
    with open(raiz / "docs/auditoria/fase6_f3_visita1_downloads.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ano", "arquivo", "bytes", "sha256", "url"], lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
