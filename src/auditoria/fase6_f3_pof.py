"""Fase 6, F3, bloco 5 (POF 2017–18): segundo cálculo independente da HB3 (especificação principal).

Desenho: docs/auditoria/fase6_f3_desenho.md (§2 regras, §5 tolerâncias, §10.4 leituras fixadas antes de rodar).
Rodado como arquivo (`python -I -X utf8`), sem importar nada de `src/`, sem DuckDB e sem statsmodels; numpy, pandas e
xlrd (para o dicionário `.xls` do IBGE).

Entrada: `Dados_20230713.zip`, `Documentacao_20230713.zip` e `Programas_de_Leitura_20230713.zip`, com SHA-256 conferido
contra `data/raw/MANIFEST.md`; posições lidas do dicionário do IBGE (não do código do Hub). Saída:
docs/auditoria/fase6_f3_pof_calculo.csv (bloco, chave, valor), sem ler nenhuma tabela de resultado do Hub.

Uso: .venv/Scripts/python -I -X utf8 src/auditoria/fase6_f3_pof.py [raiz]
"""
import csv
import hashlib
import io
import math
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import xlrd

Z = 1.959963984540054
ZIPS = ["Dados_20230713.zip", "Documentacao_20230713.zip", "Programas_de_Leitura_20230713.zip"]
CHAVES = ["COD_UPA", "NUM_DOM"]
ARQ = {
    "DOMICILIO": ("domicilio", CHAVES + ["UF", "ESTRATO_POF", "TIPO_SITUACAO_REG", "PESO_FINAL", "V0217", "V0207",
                                         "V0212", "V02111", "V0202", "V0205", "V0206"]),
    "MORADOR": ("morador", CHAVES + ["NUM_UC", "V0306", "V0405"]),
    "ALUGUEL_ESTIMADO": ("aluguel estimado", CHAVES + ["NUM_UC", "V8000_DEFLA"]),
}
TEXTO = {"COD_UPA", "NUM_DOM", "ESTRATO_POF"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norm(x) -> str:
    s = unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def manifesto(raiz: Path) -> dict[str, str]:
    m = (raiz / "data/raw/MANIFEST.md").read_text(encoding="utf-8")
    return {a: s for a, s in re.findall(r"\| externos/pof_2017_18/(\S+?\.zip) \|.*?`([0-9a-f]{64})`", m)}


def inteiro(c) -> int | None:
    """Célula numérica do dicionário, gravada como número ou como texto ("12", "12.0")."""
    try:
        return int(float(str(c).strip().replace(",", ".")))
    except ValueError:
        return None


def dicionario(xls: bytes) -> dict[str, dict[str, tuple[int, int, int]]]:
    """{arquivo: {variável: (início 0-based, tamanho, decimais)}} das abas do dicionário do IBGE."""
    wb = xlrd.open_workbook(file_contents=xls)
    out = {}
    for arq, (aba, _) in ARQ.items():
        folhas = [s for s in wb.sheets() if norm(s.name) == aba]
        assert len(folhas) == 1, (arq, [s.name for s in wb.sheets()])
        sh = folhas[0]
        cab = None
        for r in range(min(sh.nrows, 30)):
            linha = [norm(c) for c in sh.row_values(r)]
            ip = [i for i, c in enumerate(linha) if "posicao inicial" in c]
            it = [i for i, c in enumerate(linha) if c.startswith("tamanho")]
            ic = [i for i, c in enumerate(linha) if c.startswith("codigo")]
            if ip and it and ic:
                idd = [i for i, c in enumerate(linha) if c.startswith("decima")]
                cab = (r, ip[0], it[0], ic[0], idd[0] if idd else None)
                break
        assert cab, (arq, "cabeçalho do dicionário não achado")
        r0, ip, it, ic, idd = cab
        lay = {}
        for r in range(r0 + 1, sh.nrows):
            v = sh.row_values(r)
            cod = str(v[ic]).strip().upper()
            pi, ta = inteiro(v[ip]), inteiro(v[it])
            if not cod or pi is None or ta is None:
                continue
            dec = (inteiro(v[idd]) or 0) if idd is not None else 0
            lay[cod] = (pi - 1, ta, dec)
        out[arq] = lay
    return out


def conferir_sas(prog: zipfile.ZipFile, lay: dict, put) -> None:
    sas = [n for n in prog.namelist() if n.lower().endswith(".sas")]
    if not sas:
        put("info", "programa SAS no zip de leitura", "nenhum (posições só do dicionário)")
        return
    texto = "\n".join(prog.read(n).decode("latin-1") for n in sas)
    conferidas = 0
    for parte in re.split(r"(?i)\binfile\b", texto)[1:]:
        m = re.search(r"(\w+)\.txt", parte[:300], re.I)
        if not m or m.group(1).upper() not in lay:
            continue
        arq = m.group(1).upper()
        pos = {v.upper(): int(p) - 1 for p, v in re.findall(r"@\s*0*(\d+)\s+(\w+)", parte)}
        for v in ARQ[arq][1]:
            if v in pos:
                assert pos[v] == lay[arq][v][0], (arq, v, pos[v], lay[arq][v][0])
                conferidas += 1
    put("info", "posicoes conferidas com o programa SAS do IBGE", conferidas)


def ler_txt(z: zipfile.ZipFile, arq: str, lay: dict) -> pd.DataFrame:
    nomes = [n for n in z.namelist() if Path(n).name.upper() == f"{arq}.TXT"]
    assert len(nomes) == 1, (arq, z.namelist())
    vs = ARQ[arq][1]
    falta = [v for v in vs if v not in lay]
    assert not falta, (arq, falta)
    cs = [(lay[v][0], lay[v][0] + lay[v][1]) for v in vs]
    bruto = z.read(nomes[0]).decode("latin-1")
    df = pd.read_fwf(io.StringIO(bruto), colspecs=cs, names=vs, header=None, dtype=str, keep_default_na=False)
    out = pd.DataFrame(index=df.index)
    for v in vs:
        s = df[v].str.strip()
        if v in TEXTO:
            out[v] = s
            continue
        x = pd.to_numeric(s.str.replace(",", ".", regex=False), errors="coerce").astype(float)
        d = lay[v][2]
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
    return float(dev.fillna(0).sum()), unica


def ppml(X: np.ndarray, v: np.ndarray, w: np.ndarray) -> tuple[np.ndarray, int]:
    b = np.zeros(X.shape[1])
    b[0] = math.log((w * v).sum() / w.sum())
    for it in range(1, 101):
        mu = np.exp(X @ b)
        H = X.T @ (X * (w * mu)[:, None])
        passo = np.linalg.solve(H, X.T @ (w * (v - mu)))
        b = b + passo
        if np.max(np.abs(passo)) < 1e-13 * max(1.0, np.max(np.abs(b))):
            return b, it
    raise AssertionError("PPML não convergiu a 1e-13 em 100 iterações (leitura 7)")


def calcular(raiz: Path) -> list[tuple[str, str, object]]:
    out: list[tuple[str, str, object]] = []
    put = lambda b, k, v: out.append((b, k, v))
    pasta = raiz / "data/raw/externos/pof_2017_18"
    sha = manifesto(raiz)
    for n in ZIPS:
        ok = sha256(pasta / n) == sha.get(n)
        put("info", f"{n} SHA-256 igual ao MANIFEST", int(ok))
        assert ok, n
    with zipfile.ZipFile(pasta / ZIPS[1]) as z:
        xs = [n for n in z.namelist() if n.lower().endswith(".xls") and "dicion" in norm(Path(n).name)]
        assert len(xs) == 1, z.namelist()
        lay = dicionario(z.read(xs[0]))
    with zipfile.ZipFile(pasta / ZIPS[2]) as z:
        conferir_sas(z, lay, put)
    with zipfile.ZipFile(pasta / ZIPS[0]) as z:
        dom = ler_txt(z, "DOMICILIO", lay["DOMICILIO"])
        mor = ler_txt(z, "MORADOR", lay["MORADOR"])
        alu = ler_txt(z, "ALUGUEL_ESTIMADO", lay["ALUGUEL_ESTIMADO"])
    dom = dom.set_index(CHAVES)
    assert dom.index.is_unique
    put("info", "POF domicilios", len(dom))
    put("info", "POF domicilios com mais de uma UC", int((mor.groupby(CHAVES)["NUM_UC"].max() > 1).sum()))
    ref = mor[(mor["NUM_UC"] == 1) & (mor["V0306"] == 1)]
    assert not ref.duplicated(CHAVES).any()
    raca = ref.set_index(CHAVES)["V0405"].reindex(dom.index)
    put("info", "POF domicilios sem referencia na UC 1", int(raca.isna().sum()))
    put("info", "POF domicilios com referencia Amarela", int((raca == 3).sum()))
    valor = alu.groupby(CHAVES)["V8000_DEFLA"].sum().reindex(dom.index).fillna(0.0)
    pop = (dom["V0217"] == 1) & (valor > 0)
    put("info", "POF propria ja paga com valor > 0", int(pop.sum()))
    g = pd.Series(np.select([raca == 1, raca.isin([2, 4])], ["B", "N"], "outro"), index=dom.index)
    d = dom[pop & g.isin(["B", "N"])].copy()
    d["g"], d["v"] = g[d.index], valor[d.index]
    put("info", "POF populacao B / N", f"{int((d['g'] == 'B').sum())} / {int((d['g'] == 'N').sum())}")
    for c in ("V0207", "V02111", "V0202", "V0205", "V0206", "UF", "TIPO_SITUACAO_REG", "PESO_FINAL"):
        assert d[c].notna().all(), (c, "X faltante (leitura 6: parar)")
    d["cel"] = d["UF"].astype(int).astype(str) + "|" + d["TIPO_SITUACAO_REG"].astype(int).astype(str)
    nb = d[d["g"] == "B"].groupby("cel").size()
    sem_b = sorted(set(d["cel"]) - set(nb.index))
    assert not sem_b, ("célula sem domicílio branco (leitura 6: parar)", sem_b)
    refcel = sorted(nb.items(), key=lambda t: (-t[1], t[0]))[0][0]
    put("info", "POF celula de referencia (UF|situacao) e celulas", f"{refcel} / {nb.size}")
    cels = [c for c in sorted(nb.index) if c != refcel]
    X = np.column_stack([np.ones(len(d)), (d["V0207"] == 1), (d["V0212"] == 1), (d["V02111"] >= 1), (d["V0202"] == 1),
                         d["V0205"], d["V0206"]] + [(d["cel"] == c) for c in cels]).astype(float)
    w, v = d["PESO_FINAL"].to_numpy(), d["v"].to_numpy()
    B, N = (d["g"] == "B").to_numpy(), (d["g"] == "N").to_numpy()
    h, u = d["ESTRATO_POF"].to_numpy(), d.index.get_level_values("COD_UPA").to_numpy()
    WB, WN = w[B].sum(), w[N].sum()

    # --- PPML (média aritmética)
    b, it = ppml(X[B], v[B], w[B])
    put("info", "POF PPML iteracoes", it)
    e = np.exp(X @ b)
    mB, mN, mc = (w * v)[B].sum() / WB, (w * v)[N].sum() / WN, (w * e)[N].sum() / WN
    Ga, Aa = math.log(mB / mN), math.log(mc / mN)
    Ra = Aa / Ga
    H = X[B].T @ (X[B] * (w[B] * e[B])[:, None])
    ifb = np.zeros_like(X)
    ifb[B] = np.linalg.solve(H, (X[B] * (w[B] * (v[B] - e[B]))[:, None]).T).T
    gc = (X[N] * (w[N] * e[N])[:, None]).sum(axis=0) / WN
    zmB, zmN, zmc = np.zeros(len(d)), np.zeros(len(d)), np.zeros(len(d))
    zmB[B] = w[B] * (v[B] - mB) / WB
    zmN[N] = w[N] * (v[N] - mN) / WN
    zmc[N] = w[N] * (e[N] - mc) / WN
    zmc += ifb @ gc
    zG = zmB / mB - zmN / mN
    zA = zmc / mc - zmN / mN
    zRa = (zA - Ra * zG) / Ga
    # --- log-OLS (média geométrica)
    y = np.log(v)
    XtWX = X[B].T @ (X[B] * w[B][:, None])
    bg = np.linalg.solve(XtWX, X[B].T @ (w[B] * y[B]))
    yB, yN = (w * y)[B].sum() / WB, (w * y)[N].sum() / WN
    xN = (X[N] * w[N][:, None]).sum(axis=0) / WN
    C = float(xN @ bg)
    Gg, Ag = yB - yN, C - yN
    Rg = Ag / Gg
    ifg = np.zeros_like(X)
    ifg[B] = np.linalg.solve(XtWX, (X[B] * (w[B] * (y[B] - X[B] @ bg))[:, None]).T).T
    zyB, zyN, zC = np.zeros(len(d)), np.zeros(len(d)), np.zeros(len(d))
    zyB[B] = w[B] * (y[B] - yB) / WB
    zyN[N] = w[N] * (y[N] - yN) / WN
    zC[N] = w[N] * (X[N] @ bg - C) / WN
    zC += ifg @ xN
    zGg = zyB - zyN
    zRg = ((zC - zyN) - Rg * zGg) / Gg

    ep = {}
    for k, z in (("G_a", zG), ("R_a", zRa), ("G_g", zGg), ("R_g", zRg)):
        var, un = variancia(z, h, u)
        n_h = pd.Series(u).groupby(h).nunique()
        assert un == 0, (f"{k}: {un} estrato(s) de UPA única de {len(n_h)} (leitura 9: parar e registrar); "
                         f"domicílios neles: {int(pd.Series(h).isin(n_h.index[n_h == 1]).sum())} de {len(h)}")
        ep[k] = math.sqrt(var)
    put("info", "POF estratos de UPA unica", 0)
    for k, val in (("m_B", mB), ("m_N", mN), ("m_c", mc), ("razao m_B/m_N", mB / mN), ("G_a", Ga), ("R_a", Ra),
                   ("G_g", Gg), ("R_g", Rg)):
        put("ponto", f"HB3 {k}", val)
    for k in ("G_a", "R_a", "G_g", "R_g"):
        put("analitico", f"HB3 EP {k}", ep[k])
    p = {k: math.erfc(abs((R - 0.5) / ep[k]) / math.sqrt(2)) for k, R in (("R_a", Ra), ("R_g", Rg))}
    ordem = sorted(p, key=p.get)
    q, corrente = {}, 1.0
    for j in range(len(ordem) - 1, -1, -1):
        corrente = min(corrente, p[ordem[j]] * len(ordem) / (j + 1))
        q[ordem[j]] = corrente
    for k, R in (("R_a", Ra), ("R_g", Rg)):
        li, ls = R - Z * ep[k], R + Z * ep[k]
        put("analitico", f"HB3 IC {k} inferior", li)
        put("analitico", f"HB3 IC {k} superior", ls)
        put("analitico", f"HB3 EMD {k}", 2.80 * ep[k])
        put("analitico", f"HB3 p_BH {k}", q[k])
        if ls < 0.5 and q[k] <= 0.05:
            saida = "a maior parte acompanha as condições e a localização"
        elif li > 0.5 and q[k] <= 0.05:
            saida = "a maior parte fica entre domicílios de condições iguais"
        else:
            saida = "indeterminado"
        put("decisao", f"HB3 saida {k}", saida)
    return out


def main(argv: list[str]) -> int:
    raiz = Path(argv[0]) if argv else Path(__file__).resolve().parents[2]
    out = calcular(raiz)
    saida = raiz / "docs/auditoria/fase6_f3_pof_calculo.csv"
    with open(saida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bloco", "chave", "valor"])
        for b, k, v in out:
            w.writerow([b, k, repr(float(v)) if isinstance(v, (float, np.floating)) else v])
    print(f"{saida.name}: {len(out)} linhas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
