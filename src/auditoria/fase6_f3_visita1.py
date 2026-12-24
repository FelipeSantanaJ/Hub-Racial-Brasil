"""Fase 6, F3, bloco 3 (PNADC Visita 1): segundo cálculo independente da HB0 (parte PNADC) e da HB1 (esgoto 2025).

Desenho: docs/auditoria/fase6_f3_desenho.md (§2 regras, §5 tolerâncias, §10.5 leituras fixadas antes de rodar).
Rodado como arquivo (`python -I -X utf8`), sem importar nada de `src/`, sem DuckDB e sem statsmodels; numpy e pandas.

Entrada: os 8 zips baixados por `fase6_f3_visita1_baixar.py` (SHA-256 conferido contra
`docs/auditoria/fase6_f3_visita1_downloads.csv`) e o `input_*.txt` do IBGE de cada ano (SHA-256 contra
`data/raw/MANIFEST.md`). Saída: docs/auditoria/fase6_f3_visita1_calculo.csv (bloco, chave, valor), sem ler nenhuma
tabela de resultado do Hub.

Uso: .venv/Scripts/python -I -X utf8 src/auditoria/fase6_f3_visita1.py [raiz]
"""
import csv
import hashlib
import io
import math
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ANOS = [2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025]
BASE = ["UF", "UPA", "ESTRATO", "V1008", "V2005", "V2010", "V1032"]
ESGOTO = ["S01012A", "S01011A", "S01011B", "S01011C"]
TEXTO = {"UPA", "ESTRATO", "V1008"}
INPUTS = ["data/raw/pnadc_anual_visita1/_tmp", "data/raw/pnadc_anual_v2/visita1/_tmp", "data/raw/fase6_f3/visita1"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def layout(txt: str) -> dict[str, tuple[int, int, bool, int]]:
    out = {}
    for pos, nome, tx, w, d in re.findall(r"@\s*0*(\d+)\s+(\w+)\s+(\$?)\s*(\d+)\.(\d*)", txt):
        out[nome.upper()] = (int(pos) - 1, int(w), tx == "$", int(d) if d else 0)
    return out


def ler_ano(zp: Path, lay: dict, vs: list[str]) -> pd.DataFrame:
    falta = [v for v in vs if v not in lay]
    assert not falta, (zp.name, falta)
    with zipfile.ZipFile(zp) as z:
        nomes = [n for n in z.namelist() if n.lower().endswith(".txt")]
        assert len(nomes) == 1, z.namelist()
        with z.open(nomes[0]) as f:
            df = pd.read_fwf(io.TextIOWrapper(f, encoding="latin-1"), colspecs=[(lay[v][0], lay[v][0] + lay[v][1]) for v in vs],
                             names=vs, header=None, dtype=str, keep_default_na=False)
    out = pd.DataFrame(index=df.index)
    for v in vs:
        s = df[v].str.strip()
        if v in TEXTO:
            out[v] = s
            continue
        x = pd.to_numeric(s.str.replace(",", ".", regex=False), errors="coerce").astype(float)
        d = lay[v][3]
        if d:
            x = x.where(s.str.contains(".", regex=False), x / 10 ** d)
        out[v] = x.where(s != "")
    return out


def variancia(z: np.ndarray, estrato: np.ndarray, upa: np.ndarray) -> tuple[float, int]:
    t = pd.DataFrame({"h": estrato, "u": upa, "z": z}).groupby(["h", "u"])["z"].sum().reset_index()
    g = t.groupby("h")["z"]
    n = g.transform("size")
    unica = int((t.groupby("h").size() == 1).sum())
    dev = (t["z"] - g.transform("mean")) ** 2 * n / (n - 1).where(n > 1)
    return float(dev.fillna(0).sum()), unica          # estrato de UPA única: contribuição zero (leitura 6)


def calcular(raiz: Path) -> list[tuple[str, str, object]]:
    out: list[tuple[str, str, object]] = []
    put = lambda b, k, v: out.append((b, k, v))
    reg = list(csv.DictReader(open(raiz / "docs/auditoria/fase6_f3_visita1_downloads.csv", encoding="utf-8")))
    man = (raiz / "data/raw/MANIFEST.md").read_text(encoding="utf-8")
    resumo = {int(r["ano"]): int(re.sub(r"\D", "", r["status"])) for r in
              csv.DictReader(open(raiz / "data/raw/pnadc_anual_visita1/parquet/_resumo_extracao.csv", encoding="utf-8"))}
    pasta = raiz / "data/raw/fase6_f3/visita1"
    hb0 = {}
    for ano in ANOS:
        z = [r for r in reg if r["ano"] == str(ano) and r["arquivo"].endswith(".zip")]
        assert len(z) == 1, (ano, z)
        zp = pasta / z[0]["arquivo"]
        assert sha256(zp) == z[0]["sha256"], zp
        # o input do ano no FTP (item 8 da §10.5), registrado pelo baixador com o SHA-256 do arquivo usado
        ri = [r for r in reg if r["ano"] == str(ano) and r["arquivo"].startswith("input_")]
        assert len(ri) == 1, (ano, ri)
        cand = [raiz / d / ri[0]["arquivo"] for d in INPUTS if (raiz / d / ri[0]["arquivo"]).exists()]
        assert cand, (ano, ri[0]["arquivo"])
        ip = cand[0]
        sha_in = sha256(ip)
        ok_in = sha_in == ri[0]["sha256"] and (f"`{sha_in}`" in man or "fase6_f3" in str(ip))
        assert ok_in, (ip, "input sem SHA registrado")
        put("info", f"visita1 {ano} zip / input", f"{zp.name} / {ip.name}")
        lay = layout(ip.read_text(encoding="latin-1"))
        vs = BASE + (ESGOTO if ano == 2025 else [])
        df = ler_ano(zp, lay, vs)
        put("info", f"visita1 {ano} linhas", len(df))
        put("info", f"visita1 {ano} linhas = _resumo_extracao do Hub", int(len(df) == resumo.get(ano, -1)))
        w = df["V1032"].to_numpy()
        assert np.isfinite(w).all()
        ign = ~df["V2010"].isin([1, 2, 3, 4, 5]).to_numpy()
        hb0[ano] = 100 * w[ign].sum() / w.sum()
        put("ponto", f"HB0 pnadc {ano} pct cor ignorada BR", hb0[ano])
        uf = pd.DataFrame({"uf": df["UF"], "w": w, "i": ign}).groupby("uf").apply(
            lambda t: 100 * t.loc[t["i"], "w"].sum() / t["w"].sum(), include_groups=False)
        put("info", f"HB0 pnadc {ano} maximo por UF (uf)", f"{uf.max()!r} ({int(uf.idxmax())})")
        if ano == 2025:
            e = df["S01012A"]
            sem_banh = (df["S01011A"] == 0) & (df["S01011B"].isna() | (df["S01011B"] == 0)) & (df["S01011C"] != 1)
            y = pd.Series(np.nan, index=df.index)
            y[e.isin([1, 2])] = 1.0
            y[e.isin([3, 4, 5, 6, 7])] = 0.0
            y[e.isna() & sem_banh] = 0.0
            put("info", "HB1 2025 esgoto fora (vazio com banheiro ou sanitario)", int((e.isna() & ~sem_banh).sum()))
            put("info", "HB1 2025 esgoto codigo fora de 1-7", int((e.notna() & ~e.isin(range(1, 8))).sum()))
            g = np.select([df["V2010"] == 1, df["V2010"].isin([2, 4])], ["B", "N"], "outro")
            m = (g != "outro") & y.notna().to_numpy()
            yy, ww, gg = y.to_numpy()[m], w[m], g[m]
            h, u = df["ESTRATO"].to_numpy()[m], df["UPA"].to_numpy()[m]
            p, zg = {}, {}
            for k in ("N", "B"):
                s = gg == k
                p[k] = (ww * yy)[s].sum() / ww[s].sum()
                z = np.zeros(len(yy))
                z[s] = ww[s] * (yy[s] - p[k]) / ww[s].sum()
                zg[k] = z
            vN, un = variancia(zg["N"], h, u)
            vB, _ = variancia(zg["B"], h, u)
            vD, _ = variancia(zg["N"] - zg["B"], h, u)
            put("info", "HB1 2025 estratos de UPA unica (contribuicao zero)", un)
            put("info", "HB1 2025 pessoas N / B no universo", f"{int((gg == 'N').sum())} / {int((gg == 'B').sum())}")
            put("ponto", "HB1 2025 esgoto adequado p_N", 100 * p["N"])
            put("ponto", "HB1 2025 esgoto adequado p_B", 100 * p["B"])
            put("ponto", "HB1 2025 esgoto adequado hiato N-B", 100 * (p["N"] - p["B"]))
            put("analitico", "HB1 2025 EP p_N", 100 * math.sqrt(vN))
            put("analitico", "HB1 2025 EP p_B", 100 * math.sqrt(vB))
            put("analitico", "HB1 2025 EP hiato", 100 * math.sqrt(vD))
    mx = max(hb0, key=hb0.get)
    put("ponto", "HB0 pnadc maximo nacional 8 anos", hb0[mx])
    put("info", "HB0 pnadc ano do maximo nacional", mx)
    return out


def main(argv: list[str]) -> int:
    raiz = Path(argv[0]) if argv else Path(__file__).resolve().parents[2]
    out = calcular(raiz)
    saida = raiz / "docs/auditoria/fase6_f3_visita1_calculo.csv"
    with open(saida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bloco", "chave", "valor"])
        for b, k, v in out:
            w.writerow([b, k, repr(float(v)) if isinstance(v, (float, np.floating)) else v])
    print(f"{saida.name}: {len(out)} linhas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
