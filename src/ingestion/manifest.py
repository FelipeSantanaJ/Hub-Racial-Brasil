"""Conferência e manutenção de `data/raw/MANIFEST.md` (Desvio 83; achados C5 e C6 da R2.3).

O inventário de 01/11/2026 foi gerado por um script que não foi versionado. Este módulo não o recria; ele:
  verificar   recalcula o SHA-256 de cada item do MANIFEST que existe em `data/raw` (arquivo; partição parquet pela
              fórmula de `sha_particao`, calibrada na Fase R F2) e compara.
              Código de saída ≠ 0 se algum item presente diverge. Itens ausentes (apagados ou em outra máquina) são
              listados, não falham.
  rais        (re)escreve a seção da RAIS (Fase R, F3) a partir de `data/raw/externos/rais/<ano>/_fonte.json`
              (URL, bytes, SHA-256 e MDTM gravados no download), entre os marcadores `<!-- rais:inicio/fim -->`.

Uso:
    python -m src.ingestion.manifest verificar [--so <prefixo>]
    python -m src.ingestion.manifest rais
    python -m src.ingestion.manifest receita   # seção do IRPF (IR1), dos _fonte.json de receita_irpf
    python -m src.ingestion.manifest pnadc     # seção dos zips da PNADC (revisão 6, M5), do registro e da comparação
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "raw"
MANIFEST = RAW / "MANIFEST.md"
INICIO, FIM = "<!-- rais:inicio -->", "<!-- rais:fim -->"
LINHA = re.compile(r"^\| (?P<item>[^|]+?) \| (?P<tipo>arquivo|partição parquet) \|.*?`(?P<sha>[0-9a-f]{64})`")


def sha_arquivo(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_particao(d: Path, raw: Path = RAW, excluir=("_fonte.json",)) -> str:
    """Fórmula do MANIFEST (a mesma de `faseR_f2_reproducao.hash_particao`): linhas `relativo-a-data/raw<TAB>sha256\\n`
    de cada arquivo, em ordem; o `_fonte.json` (gravado pelo extrator só desde 13/10/2026) fica fora."""
    fs = sorted(f for f in d.rglob("*") if f.is_file() and f.name not in excluir)
    return hashlib.sha256("".join(f"{f.relative_to(raw).as_posix()}\t{sha_arquivo(f)}\n" for f in fs).encode()).hexdigest()


def itens(texto: str) -> list[dict]:
    """Linhas do inventário no formato de 8 colunas (Item | Tipo | Arquivos | Bytes | Data | Versão | SHA-256 | URL).
    Linhas com outro número de colunas (ex.: `rendimento_compl`, cujo SHA-256 é o do zip de origem) ficam de fora."""
    out = []
    for linha in texto.splitlines():
        m = LINHA.match(linha)
        if m and linha.count("|") == 9:
            out.append(m.groupdict() | {"item": m["item"].strip()})
    return out


def verificar(prefixo: str = "") -> int:
    res = {"igual": [], "igual (com _fonte.json)": [], "diferente": [], "ausente": []}
    for it in itens(MANIFEST.read_text(encoding="utf-8")):
        if not it["item"].startswith(prefixo):
            continue
        alvo = RAW / it["item"]
        if not alvo.exists():
            res["ausente"].append(it["item"]); continue
        if it["tipo"] != "partição parquet":
            res["igual" if sha_arquivo(alvo) == it["sha"] else "diferente"].append(it["item"]); continue
        # partições registradas depois que o extrator passou a gravar _fonte.json entraram no hash com ele
        if sha_particao(alvo) == it["sha"]:
            res["igual"].append(it["item"])
        elif sha_particao(alvo, excluir=()) == it["sha"]:
            res["igual (com _fonte.json)"].append(it["item"])
        else:
            res["diferente"].append(it["item"])
    for k, v in res.items():
        print(f"{k}: {len(v)}")
    for i in res["diferente"]:
        print(f"  DIFERENTE: {i}")
    return 1 if res["diferente"] else 0


def secao_rais() -> str:
    L = [INICIO, "## RAIS, vínculos (PDET/MTE, FTP) — Fase R, F3 (gerado por `python -m src.ingestion.manifest rais`)", "",
         "Hashes gravados no download por `faseR_f3_rais baixar`; os .7z ficam em `externos/rais/<ano>/`.", "",
         "| Arquivo | URL | Bytes | SHA-256 | MDTM (servidor) |", "|---|---|---|---|---|"]
    for f in sorted(RAW.glob("externos/rais/*/_fonte.json")):
        ano = f.parent.name
        for nome, x in sorted(json.loads(f.read_text(encoding="utf-8")).items()):
            L.append(f"| externos/rais/{ano}/{nome} | {x['url']} | {x['bytes']} | `{x['sha256']}` | {x.get('mdtm', '')} |")
    return "\n".join(L + [FIM])


INI_RF, FIM_RF = "<!-- receita:inicio -->", "<!-- receita:fim -->"


def secao_receita() -> str:
    L = [INI_RF, "## Receita Federal, IRPF — estudo IR1 (gerado por `python -m src.ingestion.manifest receita`)", "",
         "Hashes gravados no download por `python -m src.ingestion.receita_irpf`; arquivos em "
         "`externos/receita_irpf/<série>/<AC>/`.", "",
         "| Arquivo | URL | Bytes | SHA-256 | Acesso |", "|---|---|---|---|---|"]
    for f in sorted(RAW.glob("externos/receita_irpf/*/*/_fonte.json")):
        pasta = f.parent.relative_to(RAW).as_posix()
        for nome, x in sorted(json.loads(f.read_text(encoding="utf-8")).items()):
            L.append(f"| {pasta}/{nome} | {x['url']} | {x['bytes']} | `{x['sha256']}` | {x['acesso']} |")
    return "\n".join(L + [FIM_RF])


def receita() -> None:
    t = MANIFEST.read_text(encoding="utf-8")
    nova = secao_receita()
    t = (t.split(INI_RF)[0] + nova + t.split(FIM_RF)[1]) if INI_RF in t else (t.rstrip("\n") + "\n\n" + nova + "\n")
    MANIFEST.write_text(t, encoding="utf-8")


def rais() -> None:
    t = MANIFEST.read_text(encoding="utf-8")
    nova = secao_rais()
    t = (t.split(INICIO)[0] + nova + t.split(FIM)[1]) if INICIO in t else (t.rstrip("\n") + "\n\n" + nova + "\n")
    MANIFEST.write_text(t, encoding="utf-8")


INI_PN, FIM_PN = "<!-- pnadc_zips:inicio -->", "<!-- pnadc_zips:fim -->"
COMPARACAO_ZIPS = RAIZ / "docs" / "auditoria" / "revisao6_f3_zips.csv"


def secao_pnadc() -> str:
    """Zips da PNADC trimestral (revisão 6, M5): nome, bytes e SHA-256 do registro `data/raw/pnadc_zips.csv` e o
    resultado da comparação do zip baixado de novo com o extrato (`src.auditoria.revisao6_f3_zips`)."""
    import csv
    with open(RAW / "pnadc_zips.csv", encoding="utf-8", newline="") as f:
        reg = list(csv.DictReader(f))
    cmp_ = {}
    if COMPARACAO_ZIPS.exists():
        with open(COMPARACAO_ZIPS, encoding="utf-8", newline="") as f:
            cmp_ = {(r["ano"], r["trimestre"]): r for r in csv.DictReader(f)}
    L = [INI_PN, "## Zips da PNAD Contínua trimestral (gerado por `python -m src.ingestion.manifest pnadc`)", "",
         "Registro: `data/raw/pnadc_zips.csv`. Comparação: `docs/auditoria/revisao6_f3_zips.csv` "
         "(`python -m src.auditoria.revisao6_f3_zips`): o zip baixado de novo é lido com o layout e as colunas do "
         "extrator e comparado, bloco a bloco, com o extrato em `pnadc_extraido_v2/parquet`. O hash prova o zip "
         "publicado na data do download; que ele é o mesmo da extração se apoia no nome (data de publicação) e no "
         "extrato idêntico.", "",
         "| Trimestre | Zip | Bytes | SHA-256 | Download | Extrato igual ao zip |", "|---|---|---|---|---|---|"]
    for r in reg:
        c = cmp_.get((r["ano"], r["trimestre"]), {})
        igual = {"True": "sim", "False": f"NÃO ({c.get('celulas_diferentes')} células)"}.get(c.get("extrato_identico"), "não comparado")
        sha = f"`{r['sha256']}`" if r["sha256"] else "—"
        L.append(f"| {r['ano']}T{r['trimestre']} | {r['arquivo_zip']} | {r['tamanho_bytes'] or '—'} | {sha} | "
                 f"{c.get('data_download', '—')} | {igual} |")
    return "\n".join(L + [FIM_PN])


def pnadc() -> None:
    t = MANIFEST.read_text(encoding="utf-8")
    nova = secao_pnadc()
    t = (t.split(INI_PN)[0] + nova + t.split(FIM_PN)[1]) if INI_PN in t else (t.rstrip("\n") + "\n\n" + nova + "\n")
    MANIFEST.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:2] == ["verificar"]:
        so = sys.argv[sys.argv.index("--so") + 1] if "--so" in sys.argv else ""
        raise SystemExit(verificar(so))
    if sys.argv[1:2] == ["receita"]:
        receita(); print(secao_receita())
        raise SystemExit(0)
    if sys.argv[1:2] == ["rais"]:
        rais(); print(secao_rais())
        raise SystemExit(0)
    if sys.argv[1:2] == ["pnadc"]:
        pnadc(); print(secao_pnadc())
        raise SystemExit(0)
    print(__doc__); raise SystemExit(2)
