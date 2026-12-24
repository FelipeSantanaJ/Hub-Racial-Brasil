"""Fase 6, F3, bloco 2 (Censo 2022): segundo cálculo independente de HB0 (parte do Censo), HB2 e VI2 por escolaridade.

Desenho: docs/auditoria/fase6_f3_desenho.md (§2 regras, §5 tolerâncias, §10.2 leituras fixadas antes de rodar).
Rodado como arquivo (`python -I -X utf8`), sem importar nada de `src/`, sem DuckDB e sem statsmodels; numpy e pandas.

Entrada: os 27 zips de microdados do Censo 2022 e o zip "Características do Domicílio – Parte 2" dos agregados por
setor, com SHA-256 conferido contra `data/raw/MANIFEST.md`; e o numerador da VI2 gravado por `fase6_f3_datasus.py`
(`data/raw/fase6_f3/vi2_obitos_15_29.csv`). Saída: docs/auditoria/fase6_f3_censo_calculo.csv (bloco, chave, valor), sem
ler nenhuma tabela de resultado do Hub.

Uso: .venv/Scripts/python -I -X utf8 src/auditoria/fase6_f3_censo.py [raiz]
"""
import csv
import hashlib
import io
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

Z = 1.959963984540054
SEMENTE, REPS = 20261224, 200
AGREG = "Agregados_por_setores_caracteristicas_domicilio2_BR_20250417.zip"
DOM = ["D0100", "D0110", "D0120", "D0130", "D0140", "D0190", "D0240", "D0250"]
PES = ["P0100", "P0110", "P0170", "P0180", "P0210", "MP0210", "P0760"]
GRUPO = {"1": "B", "2": "N", "4": "N", "3": "A", "5": "I"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def manifesto(raiz: Path) -> dict[str, str]:
    m = (raiz / "data/raw/MANIFEST.md").read_text(encoding="utf-8")
    return {Path(a).name: s for a, s in re.findall(r"\| externos/censo_2022/(\S+?\.zip) \|.*?`([0-9a-f]{64})`", m)}


def ler_csv(z: zipfile.ZipFile, prefixo: str, colunas: list[str]) -> pd.DataFrame:
    nomes = [n for n in z.namelist() if Path(n).name.lower().startswith(prefixo.lower()) and n.lower().endswith(".csv")]
    assert len(nomes) == 1, (prefixo, z.namelist())
    with z.open(nomes[0]) as f:
        b = f.read()
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        t = b.decode("latin-1")
    df = pd.read_csv(io.StringIO(t), sep=";", usecols=lambda c: c in colunas, dtype=str, keep_default_na=False)
    assert set(colunas) <= set(df.columns), (prefixo, set(colunas) - set(df.columns))
    return df


def num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.str.strip().str.replace(",", ".", regex=False), errors="coerce").astype(float)


def decompor(t: pd.DataFrame, cel: str) -> dict:
    """t: colunas cel, g (N/B), den, nume (totais pesados). Δ = p_N − p_B; parcelas simétricas; célula de um só grupo:
    p do ausente = p do presente (leitura 4)."""
    a = t.groupby([cel, "g"])[["den", "nume"]].sum().unstack("g").fillna(0.0)
    dN, dB = a[("den", "N")], a[("den", "B")]
    pN = (a[("nume", "N")] / dN).where(dN > 0)
    pB = (a[("nume", "B")] / dB).where(dB > 0)
    pN, pB = pN.fillna(pB), pB.fillna(pN)
    sN, sB = dN / dN.sum(), dB / dB.sum()
    PN, PB = a[("nume", "N")].sum() / dN.sum(), a[("nume", "B")].sum() / dB.sum()
    entre = ((sN - sB) * (pN + pB) / 2).sum()
    dentro = ((sN + sB) / 2 * (pN - pB)).sum()
    return {"pN": PN, "pB": PB, "delta": PN - PB, "entre": entre, "dentro": dentro,
            "celulas": int(len(a)), "celulas_um_grupo": int(((dN > 0) ^ (dB > 0)).sum())}


def calcular(raiz: Path) -> list[tuple[str, str, object]]:
    out: list[tuple[str, str, object]] = []
    put = lambda b, k, v: out.append((b, k, v))
    sha = manifesto(raiz)
    pasta = raiz / "data/raw/externos/censo_2022/microdados"
    zips = sorted(pasta.glob("*.zip"))
    assert len(zips) == 27, len(zips)
    ok = sum(sha256(z) == sha.get(z.name) for z in zips)
    put("info", "censo zips de microdados com SHA-256 igual ao MANIFEST", f"{ok} de {len(zips)}")
    assert ok == 27

    hb2, conc, hb0 = [], [], {"ign": 0.0, "tot": 0.0}
    pop_parts, boot = [], np.zeros((REPS, 2, 4))          # réplicas × (N, B) × (L1, L2, L3, total 15–29)
    rng = np.random.default_rng(SEMENTE)
    cont = {"dom_resp_ign": 0, "p0760_fora": 0, "dom_sem_resp": 0}
    for zp in zips:
        uf = int(zp.name[:2])
        with zipfile.ZipFile(zp) as z:
            d = ler_csv(z, "Domicilios", DOM)
            p = ler_csv(z, "Pessoas", PES)
        d = d[d["D0130"].str.strip().isin(["01", "1"])].copy()
        d["peso"] = num(d["D0110"])
        assert d["peso"].notna().all()
        p["peso"] = num(p["P0110"])
        assert p["peso"].notna().all()
        p["cor"] = p["P0210"].str.strip()
        # --- HB0: moradores de DPPO, cor ignorada ou imputada
        mor = p[p["P0100"].isin(d["D0100"])]
        im = (mor["cor"] == "9") | (mor["MP0210"].str.strip() == "1")
        hb0["ign"] += mor.loc[im, "peso"].sum()
        hb0["tot"] += mor["peso"].sum()
        # --- responsável
        resp = mor[mor["P0170"].str.strip().isin(["01", "1"])].drop_duplicates("P0100").set_index("P0100")["cor"]
        dd = d.set_index("D0100")
        dd["cor_resp"] = resp.reindex(dd.index)
        cont["dom_sem_resp"] += int(dd["cor_resp"].isna().sum())
        cont["dom_resp_ign"] += int((dd["cor_resp"] == "9").sum())
        # concordância (leitura 6)
        dc = dd[dd["cor_resp"].isin(list(GRUPO))]
        gm = mor[mor["cor"].isin(list(GRUPO))].assign(g=lambda x: x["cor"].map(GRUPO))
        gr = dc["cor_resp"].map(GRUPO)
        disc = (gm["g"].to_numpy() != gr.reindex(gm["P0100"]).to_numpy())
        ndisc = pd.Series(disc, index=gm["P0100"].to_numpy()).groupby(level=0).sum()
        conc.append(pd.DataFrame({"peso": dc["peso"], "disc": ndisc.reindex(dc.index).fillna(0) > 0}))
        # --- HB2 amostra (leituras 3 e 4)
        h = dd[dd["cor_resp"].isin(["1", "2", "4"])].copy()
        h["g"] = np.where(h["cor_resp"] == "1", "B", "N")
        h["uf"] = uf
        h["cel"] = (str(uf) + "|" + h["D0140"].str.strip() + "|" + h["D0120"].str.strip())
        e = h["D0250"].str.strip()
        h["i2_den"] = e != ""
        h["i2"] = e.isin(["1", "2"])
        dens = num(h["D0240"])
        h["i6_den"] = dens.notna()
        h["i6"] = dens > 2
        pos = h["D0190"].str.strip()
        h["i7_den"] = pos != ""
        h["i7"] = pos.isin(["1", "2"])
        hb2.append(h[["g", "cel", "peso", "i2_den", "i2", "i6_den", "i6", "i7_den", "i7"]])
        # --- VI2 população (leitura 7) e bootstrap Poisson por domicílio (leitura 8)
        q = p[p["cor"].isin(["1", "2", "4"])].copy()
        q["g17"] = pd.to_numeric(q["P0180"], errors="coerce") - 1
        q = q[q["g17"].isin([3, 4, 5])]
        nv = pd.to_numeric(q["P0760"], errors="coerce")
        fora = ~nv.between(1, 7)
        cont["p0760_fora"] += int(fora.sum())
        q["nivel"] = np.select([nv.between(1, 2), nv.between(3, 5), nv.between(6, 7)], ["L1", "L2", "L3"], "fora")
        q["g"] = np.where(q["cor"] == "1", "B", "N")
        q["uf"] = uf
        pop_parts.append(q.groupby(["g", "uf", "g17", "nivel"])["peso"].sum().rename("pop").reset_index())
        cols = [(g, n) for g in ("N", "B") for n in ("L1", "L2", "L3", "tot")]
        M = np.zeros((q["P0100"].nunique(), 8))
        idx = pd.factorize(q["P0100"])[0]
        for j, (g, n) in enumerate(cols):
            m = (q["g"] == g).to_numpy() & ((q["nivel"] == n).to_numpy() if n != "tot" else np.ones(len(q), bool))
            np.add.at(M[:, j], idx[m], q["peso"].to_numpy()[m])
        W = rng.poisson(1.0, size=(REPS, M.shape[0])).astype(float)
        boot += (W @ M).reshape(REPS, 2, 4)
    for k, v in cont.items():
        put("info", f"censo {k}", v)

    # --- HB0
    put("ponto", "HB0 censo pct cor ignorada ou imputada BR", 100 * hb0["ign"] / hb0["tot"])
    c = pd.concat(conc)
    put("ponto", "HB0 censo pct domicilios com morador de outro grupo BR", 100 * (c["peso"] * c["disc"]).sum() / c["peso"].sum())

    # --- HB2 amostra
    h = pd.concat(hb2)
    for i in ("i2", "i6", "i7"):
        base = h[h[f"{i}_den"]]
        for g in ("N", "B"):
            b = base[base["g"] == g]
            put("ponto", f"HB2 amostra {i} {g}", 100 * (b["peso"] * b[i]).sum() / b["peso"].sum())
        put("info", f"HB2 amostra {i} em branco (fora)", int((~h[f"{i}_den"]).sum()))
    b = h[h["i2_den"]]
    t = pd.DataFrame({"cel": b["cel"], "g": b["g"], "den": b["peso"], "nume": b["peso"] * b["i2"]})
    r = decompor(t, "cel")
    put("ponto", "HB2 amostra I2 W (dentro / delta)", r["dentro"] / r["delta"])
    put("info", "HB2 amostra I2 entre / delta", r["entre"] / r["delta"])
    put("info", "HB2 amostra I2 identidade entre + dentro - delta", r["entre"] + r["dentro"] - r["delta"])
    put("info", "HB2 amostra celulas / com um so grupo", f"{r['celulas']} / {r['celulas_um_grupo']}")

    # --- HB2 universo (leitura 5)
    za = raiz / "data/raw/externos/censo_2022" / AGREG
    put("info", "agregados Parte 2 SHA-256 igual ao MANIFEST", int(sha256(za) == sha.get(AGREG)))
    assert sha256(za) == sha.get(AGREG)
    vs = [f"V{341 + i:05d}" for i in range(40)]
    with zipfile.ZipFile(za) as z:
        nomes = [n for n in z.namelist() if n.lower().endswith(".csv")]
        assert len(nomes) == 1, z.namelist()
        with z.open(nomes[0]) as f:
            bruto = f.read()
    try:
        texto = bruto.decode("utf-8")
    except UnicodeDecodeError:
        texto = bruto.decode("latin-1")
    ag = pd.read_csv(io.StringIO(texto), sep=";", usecols=lambda x: x in vs + ["setor", "CD_SETOR"], dtype=str,
                     keep_default_na=False)
    chave = "setor" if "setor" in ag.columns else "CD_SETOR"
    put("info", "agregados Parte 2 setores", len(ag))
    nao_num = set()
    for v in vs:
        s = ag[v].str.strip()
        nao_num |= set(s[~s.str.fullmatch(r"\d+(\.\d+)?")].unique())
    put("info", "agregados Parte 2 valores nao numericos", " ".join(sorted(nao_num)) or "nenhum")
    assert nao_num <= {"X"}, nao_num
    mun = ag[chave].str.strip().str.slice(0, 7)
    for x in (1, 2):
        val = {v: pd.to_numeric(ag[v].str.strip().replace("X", str(x))).astype(float) for v in vs}
        bloco = lambda k, r: val[f"V{341 + 5 * k + r:05d}"]
        partes = []
        for g, rs in (("B", [0]), ("N", [1, 3])):
            den = sum(bloco(k, r) for k in range(8) for r in rs)
            nu = sum(bloco(k, r) for k in (0, 1) for r in rs)
            partes.append(pd.DataFrame({"cel": mun, "g": g, "den": den, "nume": nu}))
        r = decompor(pd.concat(partes), "cel")
        put("ponto", f"HB2 universo I2 X={x} entre municipios / delta", r["entre"] / r["delta"])
        put("info", f"HB2 universo I2 X={x} pN", r["pN"])
        put("info", f"HB2 universo I2 X={x} pB", r["pB"])

    # --- VI2 (leituras 7 e 8)
    ob = pd.read_csv(raiz / "data/raw/fase6_f3/vi2_obitos_15_29.csv")
    pop = pd.concat(pop_parts).groupby(["g", "uf", "g17", "nivel"])["pop"].sum()
    k = ob[ob["nivel"] != "ign"].pivot_table(index=["raca", "uf", "g17"], columns="nivel", values="obitos",
                                             aggfunc="sum", fill_value=0)
    ign = ob[ob["nivel"] == "ign"].groupby(["raca", "uf", "g17"])["obitos"].sum()
    k = k.reindex(k.index.union(ign.index), fill_value=0)[["L1", "L2", "L3"]].astype(float)
    ig = ign.reindex(k.index, fill_value=0).astype(float)
    tot = k.sum(axis=1)
    share = k.div(tot.where(tot > 0), axis=0)
    br = k.groupby(level=["raca", "g17"]).sum()
    br_share = br.div(br.sum(axis=1), axis=0)
    sem = tot == 0
    put("info", "VI2 celulas sem conhecido (repartidas no Brasil)", int((sem & (ig > 0)).sum()))
    fb = br_share.reindex(pd.MultiIndex.from_arrays([k.index.get_level_values(0), k.index.get_level_values(2)])).to_numpy()
    share = share.to_numpy().copy()
    share[sem.to_numpy()] = fb[sem.to_numpy()]
    cen = {"principal": k + share * ig.to_numpy()[:, None],
           "limite L1": k.assign(L1=k["L1"] + ig), "limite L3": k.assign(L3=k["L3"] + ig)}
    P = pop.groupby(level=["g", "nivel"]).sum()
    Ptot = pop.groupby(level="g").sum()                 # 15–29, todos os níveis (inclusive fora de 1–7)
    put("info", "VI2 populacao 15-29 N / B", f"{Ptot['N']:.0f} / {Ptot['B']:.0f}")
    lnb = np.log(boot)                                  # réplicas × raça × nível
    var_pop = np.var(lnb[:, 0, :] - lnb[:, 1, :], axis=0, ddof=1)
    regra = {}
    for nome, kk in cen.items():
        D = kk.groupby(level="raca").sum()
        acima = []
        for j, nv in enumerate(("L1", "L2", "L3")):
            tN = 1e5 * D.loc["N", nv] / 3 / P[("N", nv)]
            tB = 1e5 * D.loc["B", nv] / 3 / P[("B", nv)]
            R = tN / tB
            ep = np.sqrt(1 / D.loc["N", nv] + 1 / D.loc["B", nv] + var_pop[j])
            li = R * np.exp(-Z * ep)
            bloco = "ponto" if nome == "principal" else "info"
            put(bloco, f"VI2 {nome} {nv} razao", R)
            put(bloco, f"VI2 {nome} {nv} taxa N", tN)
            put(bloco, f"VI2 {nome} {nv} taxa B", tB)
            put("info", f"VI2 {nome} {nv} IC inferior", li)
            if nome == "principal":
                put("info", f"VI2 principal {nv} obitos N / B", f"{D.loc['N', nv]:.1f} / {D.loc['B', nv]:.1f}")
            acima.append(li > 1)
        regra[nome] = all(acima)
    sup = any(cen["principal"].groupby(level="raca").sum().min() < 20)
    put("decisao", "VI2 regra acima de 1 em cada nivel (principal e os dois limites)",
        int(all(regra.values()) and not sup))
    Dt = ob.groupby("raca")["obitos"].sum()
    tN, tB = 1e5 * Dt["N"] / 3 / Ptot["N"], 1e5 * Dt["B"] / 3 / Ptot["B"]
    put("ponto", "VI2 bruta 15-29 razao", tN / tB)
    return out


def main(argv: list[str]) -> int:
    raiz = Path(argv[0]) if argv else Path(__file__).resolve().parents[2]
    out = calcular(raiz)
    saida = raiz / "docs/auditoria/fase6_f3_censo_calculo.csv"
    with open(saida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bloco", "chave", "valor"])
        for b, k, v in out:
            w.writerow([b, k, repr(float(v)) if isinstance(v, (float, np.floating)) else v])
    print(f"{saida.name}: {len(out)} linhas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
