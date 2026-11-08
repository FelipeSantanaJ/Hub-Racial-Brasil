"""Rumo ao 8, ficha R8.2.1 (H4): motivo do `VD4016` ausente, com as variáveis V4033* em 5 trimestres (fora do extrato).

Baixa o zip do FTP do IBGE, grava só chaves e V4033* em data/raw/pnadc_extraido_v2/rendimento_compl (não versionado), com
SHA-256 em `_fonte.json`, e apaga o zip. Mesmo procedimento de `r8_replicados.extrair`.

Uso: python -m src.auditoria.r8_f2_v4033
Saída: docs/auditoria/r8_f2_nr_motivos.csv
"""
from __future__ import annotations

import json
import zipfile

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.auditoria import r8_f2_base as b
from src.auditoria.r8_replicados import _sha256
from src.ingestion import extrator_pnadc as ext

TRIS = [(2012, 1), (2019, 4), (2020, 3), (2021, 4), (2026, 2)]
COLS = ["V4033", "V40331", "V403311", "V403312", "V40332", "V403321", "V403322", "V40333"]
DESTINO = ext.OUTPUT_DIR.parent / "rendimento_compl"
CHAVES = ext.CHAVES_LIGACAO + ["V1016"]


def extrair(ano: int, tri: int) -> dict:
    alvo = DESTINO / f"ano={ano}" / f"trimestre={tri}"
    if (alvo / "_SUCCESS").exists():
        return json.loads((alvo / "_fonte.json").read_text(encoding="utf-8"))
    ext.RAW_TMP_DIR.mkdir(parents=True, exist_ok=True)
    layout, _ = ext.obter_layout()
    colspecs, nomes, dtypes = ext.montar_colspecs(layout, CHAVES + COLS)
    url = ext.encontrar_zip_trimestre(ano, tri)
    info = ext.info_remota(url)
    zip_local = ext.baixar_arquivo(url, ext.RAW_TMP_DIR / url.split("/")[-1])
    info["sha256_zip"], info["tamanho_bytes_local"] = _sha256(zip_local), zip_local.stat().st_size
    pasta = ext.RAW_TMP_DIR / f"compl_{ano}_{tri}"
    pasta.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_local) as z:
        z.extractall(pasta)
    txt = next(pasta.glob("*.txt"))
    alvo.mkdir(parents=True, exist_ok=True)
    n = 0
    for i, bloco in enumerate(pd.read_fwf(txt, colspecs=colspecs, names=nomes, dtype=dtypes, chunksize=ext.CHUNKSIZE, encoding="latin-1")):
        for c, t in dtypes.items():
            if t == "float64":
                bloco[c] = pd.to_numeric(bloco[c], errors="coerce")
        pq.write_table(pa.Table.from_pandas(bloco[CHAVES + COLS], preserve_index=False), alvo / f"parte_{i:04d}.parquet", compression="zstd")
        n += len(bloco)
    info["linhas"] = n
    (alvo / "_fonte.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    (alvo / "_SUCCESS").write_text(str(n))
    zip_local.unlink()
    for f in pasta.iterdir():
        f.unlink()
    pasta.rmdir()
    return info


def motivos(ano: int, tri: int) -> list[dict]:
    d = b.micro(ano, tri)
    d = d.merge(pd.read_parquet(DESTINO / f"ano={ano}" / f"trimestre={tri}"), on=CHAVES, how="left", validate="1:1", suffixes=("", "_c"))
    txt = lambda c: d[c].astype("string").str.strip()  # noqa: E731
    faixa = txt("V403311").notna() & ~txt("V403311").isin(["", "."])
    valor = pd.to_numeric(d["V403312"], errors="coerce").fillna(0) > 0
    so_beneficio = txt("V40333").notna() & ~txt("V40333").isin(["", "."])
    produto = txt("V40332").notna() & ~txt("V40332").isin(["", "."])
    nr = d["nr"].to_numpy(bool)
    w = d["w"].to_numpy(float)
    cats = {"informou valor em dinheiro, sem VD4016": valor, "só faixa, sem valor": faixa & ~valor, "só produtos": produto & ~valor & ~faixa,
            "só benefícios": so_beneficio & ~valor & ~faixa & ~produto}
    cats["sem informação nas V4033*"] = ~(valor | faixa | produto | so_beneficio)
    linhas = [{"trimestre": b.nome_q(ano, tri), "grupo": "Todos", "motivo": m, "pct_do_ausente": 100 * w[nr & c.to_numpy(bool)].sum() / w[nr].sum(), "n": int((nr & c.to_numpy(bool)).sum())} for m, c in cats.items()]
    p1 = d["p1"].to_numpy(bool)
    so_faixa_ok = faixa.to_numpy(bool) & ~valor.to_numpy(bool) & p1
    linhas.append({"trimestre": b.nome_q(ano, tri), "grupo": "P1", "motivo": "tem VD4016, mas só faixa em V403312 (indício de imputação)", "pct_do_ausente": 100 * w[so_faixa_ok].sum() / w[p1].sum(), "n": int(so_faixa_ok.sum())})
    return linhas


def main() -> None:
    fontes, linhas = {}, []
    for a, t in TRIS:
        fontes[b.nome_q(a, t)] = extrair(a, t)
        linhas += motivos(a, t)
        print(a, t, "ok", flush=True)
    r = pd.DataFrame(linhas)
    r.to_csv(b.SAIDA / "r8_f2_nr_motivos.csv", index=False)
    (b.SAIDA / "r8_f2_nr_motivos_fontes.json").write_text(json.dumps(fontes, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    pd.set_option("display.width", 200, "display.max_rows", 60, "display.max_colwidth", 70)
    print(r.round(3).to_string())
    assert np.isfinite(r["pct_do_ausente"]).all()


if __name__ == "__main__":
    main()
