"""Fase 6, F3, bloco 4 (PNS 2019): segundo cálculo independente da SA3 (A1–A3, 2019).

Desenho: docs/auditoria/fase6_f3_desenho.md (§2 regras, §5 tolerâncias, §10.3 leituras fixadas antes de rodar).
Rodado como arquivo (`python -I -X utf8`), sem importar nada de `src/`, sem DuckDB e sem statsmodels; numpy e pandas.

Entrada: `PNS_2019_20220525.zip` (microdados de largura fixa) e `Dicionario_e_input_20220530.zip` (`input_PNS_2019.sas`),
com SHA-256 conferido contra `data/raw/MANIFEST.md`. Saída: docs/auditoria/fase6_f3_pns_calculo.csv (bloco, chave,
valor), sem ler nenhuma tabela de resultado do Hub.

Uso: .venv/Scripts/python -I -X utf8 src/auditoria/fase6_f3_pns.py [raiz]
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

Z = 1.959963984540054
MICRO, DIC = "PNS_2019_20220525.zip", "Dicionario_e_input_20220530.zip"
VARS = ["V0001", "V0024", "UPA_PNS", "C006", "C008", "C009", "M001", "V00291", "V00281", "N001", "J01101", "I00102"]
CHAVES = {"V0024", "UPA_PNS"}                       # ficam como texto


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def manifesto(raiz: Path) -> dict[str, str]:
    m = (raiz / "data/raw/MANIFEST.md").read_text(encoding="utf-8")
    return {a: s for a, s in re.findall(r"\| externos/pns/2019/(\S+?\.zip) \|.*?`([0-9a-f]{64})`", m)}


def layout(sas: str) -> dict[str, tuple[int, int, bool, int]]:
    """{variável: (início 0-based, largura, é texto, decimais implícitos)} das linhas `@pos VAR [$]w.[d]`."""
    out = {}
    for pos, nome, txt, w, d in re.findall(r"@\s*0*(\d+)\s+(\w+)\s+(\$?)\s*(\d+)\.(\d*)", sas):
        out[nome.upper()] = (int(pos) - 1, int(w), txt == "$", int(d) if d else 0)
    return out


def numero(s: pd.Series, d: int) -> pd.Series:
    s = s.str.strip()
    v = pd.to_numeric(s.str.replace(",", ".", regex=False), errors="coerce").astype(float)
    if d:
        sem_ponto = ~s.str.contains(".", regex=False)
        v = v.where(~sem_ponto, v / 10 ** d)       # informat w.d sem ponto no campo: como o SAS
    return v.where(s != "")


def ler(raiz: Path) -> tuple[pd.DataFrame, list]:
    info = []
    pasta = raiz / "data/raw/externos/pns/2019"
    sha = manifesto(raiz)
    for n in (MICRO, DIC):
        ok = sha256(pasta / n) == sha.get(n)
        info.append(("info", f"{n} SHA-256 igual ao MANIFEST", int(ok)))
        assert ok, n
    with zipfile.ZipFile(pasta / DIC) as z:
        sas = [n for n in z.namelist() if Path(n).name.lower() == "input_pns_2019.sas"]
        assert len(sas) == 1, z.namelist()
        lay = layout(z.read(sas[0]).decode("latin-1"))
    falta = [v for v in VARS if v not in lay]
    assert not falta, falta
    with zipfile.ZipFile(pasta / MICRO) as z:
        dados = [n for n in z.namelist() if n.lower().endswith(".txt")]
        assert len(dados) == 1, z.namelist()
        bruto = z.read(dados[0]).decode("latin-1")
    cs = [(lay[v][0], lay[v][0] + lay[v][1]) for v in VARS]
    df = pd.read_fwf(io.StringIO(bruto), colspecs=cs, names=VARS, header=None, dtype=str, keep_default_na=False)
    info.append(("info", "PNS 2019 linhas no arquivo", len(df)))
    out = pd.DataFrame(index=df.index)
    for v in VARS:
        out[v] = df[v].str.strip() if v in CHAVES else numero(df[v], 0 if lay[v][2] else lay[v][3])
    return out, info


def faixa(idade: pd.Series) -> pd.Series:
    return pd.cut(idade, [18, 30, 40, 50, 60, 70, 200], right=False, labels=False)


def variancia(z: np.ndarray, estrato: np.ndarray, upa: np.ndarray) -> tuple[float, int]:
    t = pd.DataFrame({"h": estrato, "u": upa, "z": z}).groupby(["h", "u"])["z"].sum().reset_index()
    g = t.groupby("h")["z"]
    n = g.transform("size")
    unica = int((t.groupby("h").size() == 1).sum())
    dev = (t["z"] - g.transform("mean")) ** 2 * n / (n - 1).where(n > 1)
    return float(dev.fillna(0).sum()), unica


def quesito(d: pd.DataFrame, nome: str, put) -> dict:
    """d: linhas do universo da A com resposta válida; colunas y, W, g (N/B/outro), s (estrato), h, u."""
    N, B = (d["g"] == "N").to_numpy(), (d["g"] == "B").to_numpy()
    W, y = d["W"].to_numpy(), d["y"].to_numpy()
    s = d["s"].to_numpy()
    pN, pB = (W * y)[N].sum() / W[N].sum(), (W * y)[B].sum() / W[B].sum()
    db = pN - pB
    zb = np.zeros(len(d))
    zb[N] = W[N] * (y[N] - pN) / W[N].sum()
    zb[B] = -W[B] * (y[B] - pB) / W[B].sum()
    cel = d.assign(Wy=W * y).groupby(["s", "g"])[["W", "Wy"]].sum()
    XN = cel.xs("N", level="g")["W"] if "N" in cel.index.get_level_values("g") else pd.Series(dtype=float)
    XB = cel.xs("B", level="g")["W"]
    pNs, pBs = cel.xs("N", level="g")["Wy"] / XN, cel.xs("B", level="g")["Wy"] / XB
    Ws = d.groupby("s")["W"].sum()
    manter = Ws.index[Ws.index.isin(XN.index) & Ws.index.isin(XB.index)]
    put("info", f"SA3 {nome} estratos fora (sem N ou sem B)", int(len(Ws) - len(manter)))
    w = Ws[manter] / Ws[manter].sum()
    dp = float((w * (pNs[manter] - pBs[manter])).sum())
    ws = pd.Series(s).map(w).fillna(0).to_numpy()
    zp = np.zeros(len(d))
    for m, sinal, ps, X in ((N, 1, pNs, XN), (B, -1, pBs, XB)):
        mm = m & (ws > 0)
        sm = pd.Series(s[mm])
        zp[mm] = sinal * ws[mm] * W[mm] * (y[mm] - sm.map(ps).to_numpy()) / sm.map(X).to_numpy()
    R = dp / db
    zr = (zp - R * zb) / db
    h, u = d["h"].to_numpy(), d["u"].to_numpy()
    vb, un = variancia(zb, h, u)
    vp, _ = variancia(zp, h, u)
    vr, _ = variancia(zr, h, u)
    put("info", f"SA3 {nome} estratos de UPA unica", un)
    assert un == 0, f"{nome}: estrato de UPA única (leitura 6: parar e registrar)"
    eb, ep, er = math.sqrt(vb), math.sqrt(vp), math.sqrt(vr)
    r = {"p_N": 100 * pN, "p_B": 100 * pB, "delta_b": 100 * db, "delta_p": 100 * dp, "R": R,
         "ep_delta_b": 100 * eb, "ep_delta_p": 100 * ep, "ep_R": er,
         "delta_b_li": 100 * (db - Z * eb), "delta_b_ls": 100 * (db + Z * eb),
         "delta_p_li": 100 * (dp - Z * ep), "delta_p_ls": 100 * (dp + Z * ep),
         "R_li": R - Z * er, "R_ls": R + Z * er, "emd": 100 * 2.80 * eb,
         "p": math.erfc(abs(dp / ep) / math.sqrt(2))}
    put("info", f"SA3 {nome} linhas validas", int(len(d)))
    return r


def calcular(raiz: Path) -> list[tuple[str, str, object]]:
    out: list[tuple[str, str, object]] = []
    put = lambda b, k, v: out.append((b, k, v))
    df, info = ler(raiz)
    out += info
    adulto = df["C008"] >= 18
    base = pd.DataFrame({"g": np.select([df["C009"] == 1, df["C009"].isin([2, 4])], ["B", "N"], "outro"),
                         "s": (faixa(df["C008"]).astype("Int64").astype(str) + "|" + df["C006"].astype("Int64").astype(str)
                               + "|" + df["V0001"].astype("Int64").astype(str)),
                         "h": df["V0024"], "u": df["UPA_PNS"]})
    defs = {
        "A1": (adulto & (df["M001"] == 1) & df["V00291"].notna(), "V00291", "N001", [1, 2, 3, 4, 5], [4, 5]),
        "A2": (adulto & df["V00281"].notna(), "V00281", "J01101", [1, 2, 3, 4, 5], [1]),
        "A3": (adulto & df["V00281"].notna(), "V00281", "I00102", [1, 2], [1]),
    }
    res = {}
    for a, (uni, peso, q, val, sim) in defs.items():
        ok = uni & df[q].isin(val)
        put("info", f"SA3 {a} fora do universo valido (resposta 9 ou vazia)", int((uni & ~df[q].isin(val)).sum()))
        assert df.loc[ok, "C006"].isin([1, 2]).all() and df.loc[ok, "V0001"].notna().all()
        d = base[ok].assign(W=df.loc[ok, peso].to_numpy(), y=df.loc[ok, q].isin(sim).astype(float).to_numpy())
        res[a] = quesito(d, a, put)
    # BH nos 3 p (A1–A3)
    ps = sorted((r["p"], a) for a, r in res.items())
    m = len(ps)
    q = {}
    corrente = 1.0
    for j in range(m - 1, -1, -1):
        corrente = min(corrente, ps[j][0] * m / (j + 1))
        q[ps[j][1]] = corrente
    for a, r in res.items():
        r["q"] = q[a]
        if r["delta_b_li"] <= 0 <= r["delta_b_ls"]:
            saida = "sem diferença bruta detectada"
        elif not (r["delta_p_li"] <= 0 <= r["delta_p_ls"]) and r["q"] < 0.05 and r["R"] >= 0.5:
            saida = "persiste"
        elif r["R"] < 0.5 and r["R_ls"] < 0.5:
            saida = "acompanha a composição"
        else:
            saida = "indeterminado"
        for k, v in r.items():
            put("analitico" if k.startswith("ep") or k.endswith(("_li", "_ls")) or k in ("emd", "p", "q") else "ponto",
                f"SA3 {a} {k}", v)
        put("decisao", f"SA3 {a} saida", saida)
    return out


def main(argv: list[str]) -> int:
    raiz = Path(argv[0]) if argv else Path(__file__).resolve().parents[2]
    out = calcular(raiz)
    saida = raiz / "docs/auditoria/fase6_f3_pns_calculo.csv"
    with open(saida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bloco", "chave", "valor"])
        for b, k, v in out:
            w.writerow([b, k, repr(float(v)) if isinstance(v, (float, np.floating)) else v])
    print(f"{saida.name}: {len(out)} linhas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
