"""Revisão 6, Fase 3, M5: baixa de novo os zips da PNADC trimestral, calcula o SHA-256 e compara com o extrato.

Para cada trimestre de 2012T1 até o teto do extrator (2026T2):
  1. procura o zip no FTP do IBGE e baixa numa pasta temporária;
  2. calcula SHA-256 e tamanho e confere nome e SHA com `data/raw/pnadc_zips.csv`;
  3. lê o zip com o mesmo layout, as mesmas colunas e os mesmos blocos do extrator (`src.ingestion.extrator_pnadc`)
     e compara bloco a bloco com as partes gravadas em `data/raw/pnadc_extraido_v2/parquet/ano=/trimestre=/`;
  4. apaga o zip e registra o resultado em `docs/auditoria/revisao6_f3_zips.csv`.

O zip baixado hoje pode não ser o usado na extração: o nome traz a data de publicação, e o extrato diz se o
conteúdo das colunas usadas é o mesmo. Retomável: trimestres já presentes no CSV são pulados.

Não altera o registro `pnadc_zips.csv`, a menos que se passe `--registrar`: aí preenche o SHA-256 e o tamanho
dos trimestres em que o nome do zip é o registrado e o extrato é idêntico, e só onde o SHA estava vazio.

Uso:
    python -m src.auditoria.revisao6_f3_zips                 # todos os trimestres
    python -m src.auditoria.revisao6_f3_zips --ano-inicial 2012 --ano-final 2012
    python -m src.auditoria.revisao6_f3_zips --registrar     # só atualiza o registro com o CSV já gerado
"""
import argparse
import csv
import datetime as dt
import shutil
import zipfile
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from src.ingestion import extrator_pnadc as E

SAIDA = E.REPO_ROOT / "docs" / "auditoria" / "revisao6_f3_zips.csv"
TMP = E.REPO_ROOT / "data" / "raw" / "pnadc_extraido_v2" / "_tmp_revisao6"
CAMPOS = ["ano", "trimestre", "arquivo_zip", "arquivo_registro", "mesmo_nome", "sha256", "sha256_registro",
          "mesmo_sha", "tamanho_bytes", "last_modified_servidor", "linhas_zip", "linhas_extrato",
          "colunas_comparadas", "colunas_diferentes", "celulas_diferentes", "extrato_identico", "data_download"]


def ja_feitos() -> set[tuple[int, int]]:
    if not SAIDA.exists():
        return set()
    with open(SAIDA, encoding="utf-8", newline="") as f:
        return {(int(r["ano"]), int(r["trimestre"])) for r in csv.DictReader(f)}


def gravar_linha(linha: dict) -> None:
    novo = not SAIDA.exists()
    with open(SAIDA, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        if novo:
            w.writeheader()
        w.writerow(linha)


def comparar_trimestre(ano: int, tri: int, colspecs, nomes, dtypes) -> dict:
    url = E.encontrar_zip_trimestre(ano, tri)
    if url is None:
        raise RuntimeError(f"{ano}T{tri}: zip não encontrado no servidor")
    nome = url.split("/")[-1]
    fonte = E.info_remota(url)
    TMP.mkdir(parents=True, exist_ok=True)
    destino = TMP / nome
    E.baixar_arquivo(url, destino)
    sha = E.sha256_arquivo(destino)
    reg = E.ler_registro().get((ano, tri), {})

    pasta = TMP / f"extraido_{ano}_{tri}"
    pasta.mkdir(exist_ok=True)
    with zipfile.ZipFile(destino) as z:
        z.extractall(pasta)
    txt = sorted(pasta.glob("*.txt"))[0]

    partes = sorted((E.OUTPUT_DIR / f"ano={ano}" / f"trimestre={tri}").glob("parte_*.parquet"))
    linhas_extrato = sum(pq.read_metadata(p).num_rows for p in partes)
    leitor = pd.read_fwf(txt, colspecs=colspecs, names=nomes, dtype=dtypes, chunksize=E.CHUNKSIZE,
                         encoding="latin-1")
    linhas_zip, col_dif, cel_dif, comparadas = 0, set(), 0, None
    for i, bloco in enumerate(leitor):
        for col, tipo in dtypes.items():
            if tipo == "float64":
                bloco[col] = pd.to_numeric(bloco[col], errors="coerce")
        linhas_zip += len(bloco)
        if i >= len(partes):
            cel_dif += bloco.size
            continue
        antigo = pq.read_table(partes[i]).to_pandas()
        comuns = [c for c in bloco.columns if c in antigo.columns]
        comparadas = len(comuns)
        if len(antigo) != len(bloco):
            cel_dif += abs(len(antigo) - len(bloco)) * len(comuns)
            n = min(len(antigo), len(bloco))
            antigo, bloco = antigo.iloc[:n], bloco.iloc[:n]
        for c in comuns:
            a, b = antigo[c].reset_index(drop=True), bloco[c].reset_index(drop=True)
            dif = ~((a == b) | (a.isna() & b.isna()))
            if dif.any():
                col_dif.add(c)
                cel_dif += int(dif.sum())

    destino.unlink()
    shutil.rmtree(pasta)
    return {
        "ano": ano, "trimestre": tri, "arquivo_zip": nome, "arquivo_registro": reg.get("arquivo_zip", ""),
        "mesmo_nome": nome == reg.get("arquivo_zip"), "sha256": sha, "sha256_registro": reg.get("sha256", ""),
        "mesmo_sha": (sha == reg["sha256"]) if reg.get("sha256") else "",
        "tamanho_bytes": fonte.get("tamanho_bytes") or "", "last_modified_servidor": fonte.get("last_modified_servidor") or "",
        "linhas_zip": linhas_zip, "linhas_extrato": linhas_extrato, "colunas_comparadas": comparadas,
        "colunas_diferentes": " ".join(sorted(col_dif)), "celulas_diferentes": cel_dif,
        "extrato_identico": linhas_zip == linhas_extrato and cel_dif == 0,
        "data_download": dt.date.today().isoformat(),
    }


def registrar() -> int:
    """Preenche SHA e tamanho no registro onde estavam vazios, o nome bate e o extrato é idêntico."""
    reg = E.ler_registro()
    n = 0
    with open(SAIDA, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            k = (int(r["ano"]), int(r["trimestre"]))
            atual = reg.get(k)
            if atual and not atual.get("sha256") and r["mesmo_nome"] == "True" and r["extrato_identico"] == "True":
                atual["sha256"], atual["tamanho_bytes"] = r["sha256"], r["tamanho_bytes"]
                atual["situacao"] = (f"VERIFICADO por download em {r['data_download']} (revisao6_f3_zips: "
                                     "mesmo nome; extrato idêntico ao zip)")
                n += 1
    E.gravar_registro(reg)
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ano-inicial", type=int, default=2012)
    ap.add_argument("--ano-final", type=int, default=E.TETO_PADRAO[0])
    ap.add_argument("--registrar", action="store_true")
    a = ap.parse_args()
    if a.registrar:
        print(f"registro atualizado em {registrar()} trimestres")
        return
    E.RAW_TMP_DIR.mkdir(parents=True, exist_ok=True)
    layout, _ = E.obter_layout()
    colspecs, nomes, dtypes = E.montar_colspecs(layout, E.VARIAVEIS_DESEJADAS)
    feitos = ja_feitos()
    for ano in range(a.ano_inicial, a.ano_final + 1):
        for tri in (1, 2, 3, 4):
            if (ano, tri) > E.TETO_PADRAO or (ano, tri) in feitos:
                continue
            linha = comparar_trimestre(ano, tri, colspecs, nomes, dtypes)
            gravar_linha(linha)
            print(f"{ano}T{tri}: {linha['arquivo_zip']} mesmo_nome={linha['mesmo_nome']} "
                  f"identico={linha['extrato_identico']} dif={linha['celulas_diferentes']}", flush=True)


if __name__ == "__main__":
    main()
