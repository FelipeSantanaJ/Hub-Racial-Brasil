"""Fase 6, F3, bloco 1 (DATASUS) e 1b (população): segundo cálculo independente de SA0, VI0, SA1, SA2, VI1 e do 14% da VI2.

Desenho: docs/auditoria/fase6_f3_desenho.md (§2 regras, §3 alvos, §10 leituras fixadas antes de rodar).
Rodado como arquivo (`python -I -X utf8`), sem importar nada de `src/`, sem DuckDB e sem statsmodels; numpy e pandas.

Entrada: os `.dbf` que `fase6_f3_dbc.py` descomprimiu dos `.dbc` originais (SHA-256 conferido lá), lidos aqui por um
leitor de DBF próprio (cabeçalho, descritores, registros de largura fixa), e uma consulta nova à API do SIDRA (tabela
9606), comparada valor a valor com o JSON guardado pelo Hub. Saída: docs/auditoria/fase6_f3_datasus_calculo.csv
(bloco, chave, valor), sem ler nenhuma tabela de resultado do Hub.

Uso: .venv/Scripts/python -I -X utf8 src/auditoria/fase6_f3_datasus.py [raiz] [--sem-rede]
"""
import csv
import json
import os
import ssl
import struct
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

URL_SIDRA = ("https://apisidra.ibge.gov.br/values/t/9606/n1/all/n3/all/v/93/p/2022/c86/95251,2776,2777,2778,2779,2780"
             "/c2/4,5/c287/93070,93084,93085,93086,93087,93088,93089,93090,93091,93092,93093,93094,93095,93096,93097,"
             "93098,49108,49109,60040,60041,6653")
UFS = [11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]
Z = 1.959963984540054
GRUPOS = {  # 3 primeiros caracteres de CAUSABAS (SA0/SA1 §13)
    "circulatorias": [("I00", "I99")], "neoplasias": [("C00", "D48")], "externas": [("V01", "Y98")],
    "infecciosas": [("A00", "B99")], "respiratorias": [("J00", "J99")], "endocrinas": [("E00", "E90")],
    "mal definidas": [("R00", "R99")],
}
HOM = [("X85", "Y09"), ("Y35", "Y36")]
IND = [("Y10", "Y34")]
Y35 = [("Y35", "Y35")]
MAT = [("O00", "O95"), ("O98", "O99")]
SIM_COLS = ["DTOBITO", "CODMUNRES", "RACACOR", "SEXO", "IDADE", "CAUSABAS", "ESC"]
SINASC_COLS = ["DTNASC", "CODMUNRES", "RACACOR", "RACACORMAE", "CONSULTAS", "MESPRENAT", "IDADEMAE"]


# ---------------------------------------------------------------- leitura do DBF (código próprio)
def ler_dbf(p: Path, colunas: list[str]) -> tuple[pd.DataFrame, int]:
    with open(p, "rb") as f:
        cab = f.read(32)
        n, tam_cab, tam_reg = struct.unpack("<IHH", cab[4:12])
        campos, pos = {}, 1                      # byte 0 do registro = marca de apagado
        while True:
            d = f.read(32)
            if d[0] == 0x0D:
                break
            nome = d[:11].split(b"\0")[0].decode("ascii")
            campos[nome] = (pos, d[16])
            pos += d[16]
    assert pos == tam_reg, (p.name, pos, tam_reg)
    m = np.memmap(p, dtype=np.uint8, mode="r", offset=tam_cab, shape=(n, tam_reg))
    vivo = m[:, 0] != ord("*")
    out = {}
    for c in colunas:
        ini, larg = campos[c]
        b = np.ascontiguousarray(m[:, ini:ini + larg]).view(f"S{larg}").ravel()
        out[c] = pd.Series(np.char.strip(b[vivo]).astype(str), dtype="string")
    return pd.DataFrame(out), int(vivo.sum())


def em(cod: pd.Series, faixas) -> np.ndarray:
    c3 = cod.str.slice(0, 3)
    r = np.zeros(len(cod), dtype=bool)
    for a, b in faixas:
        r |= ((c3 >= a) & (c3 <= b)).to_numpy(dtype=bool, na_value=False)
    return r


def preparar_sim(df: pd.DataFrame) -> pd.DataFrame:
    o = pd.DataFrame(index=df.index)
    o["ano"] = pd.to_numeric(df["DTOBITO"].str.slice(4, 8), errors="coerce").astype(float)
    o["uf"] = pd.to_numeric(df["CODMUNRES"].str.slice(0, 2), errors="coerce").astype(float)
    o["uf_ok"] = o["uf"].isin(UFS)
    o["raca"] = df["RACACOR"].fillna("")
    o["ign"] = ~o["raca"].isin(["1", "2", "3", "4", "5"])
    o["sexo"] = df["SEXO"].fillna("")
    idade = pd.to_numeric(df["IDADE"], errors="coerce").astype(float)
    d1 = idade // 100
    anos = np.where(d1.isin([0, 1, 2, 3]), 0, np.where(d1 == 4, idade - 400, np.where(d1 == 5, idade - 400, np.nan)))
    o["idade_cod"] = idade
    o["anos"] = anos                             # 5xx = 100 + (IDADE − 500) = IDADE − 400
    o["menor1"] = d1.isin([0, 1, 2, 3]).to_numpy(dtype=bool, na_value=False)
    o["causa"] = df["CAUSABAS"].fillna("")
    o["esc"] = df["ESC"].fillna("")
    for g, fx in GRUPOS.items():
        o[g] = em(o["causa"], fx)
    o["hom"] = em(o["causa"], HOM)
    o["ind"] = em(o["causa"], IND)
    o["y35"] = em(o["causa"], Y35)
    o["materno"] = em(o["causa"], MAT) & (o["sexo"] == "2").to_numpy() & o["idade_cod"].between(410, 449).to_numpy()
    o["c15_29"] = o["idade_cod"].between(415, 429).to_numpy()
    o["hom15_29"] = o["hom"] & o["c15_29"]
    o["todas"] = True
    o["valido"] = o["uf_ok"] & o["sexo"].isin(["1", "2"]) & o["anos"].notna()
    o["g17"] = np.minimum(o["anos"] // 5, 16).fillna(-1).astype(int)   # −1 = idade ignorada (fora de "valido")
    return o


def preparar_sinasc(df: pd.DataFrame) -> pd.DataFrame:
    o = pd.DataFrame(index=df.index)
    o["ano"] = pd.to_numeric(df["DTNASC"].str.slice(4, 8), errors="coerce").astype(float)
    o["uf"] = pd.to_numeric(df["CODMUNRES"].str.slice(0, 2), errors="coerce").astype(float)
    o["uf_ok"] = o["uf"].isin(UFS)
    o["mae"] = df["RACACORMAE"].fillna("")
    o["rn"] = df["RACACOR"].fillna("")
    o["ign_mae"] = ~o["mae"].isin(["1", "2", "3", "4", "5"])
    o["ign_rn"] = ~o["rn"].isin(["1", "2", "3", "4", "5"])
    o["consultas"] = df["CONSULTAS"].fillna("")
    o["mes"] = pd.to_numeric(df["MESPRENAT"], errors="coerce").astype(float)
    idm = pd.to_numeric(df["IDADEMAE"], errors="coerce").astype(float)
    o["faixa_mae"] = np.where(idm.isna() | (idm == 99), np.nan, np.where(idm < 20, 0, np.where(idm <= 34, 1, 2)))
    return o


# ---------------------------------------------------------------- SIDRA 9606
def sidra(raiz: Path, rede: bool) -> tuple[pd.DataFrame, dict]:
    guardado = json.loads((raiz / "data/raw/externos/sidra_9606_censo2022_uf_cor_sexo_quinquenal.json")
                          .read_text(encoding="utf-8"))
    info = {"sidra_consulta": "não feita (--sem-rede)"}
    dados = guardado
    if rede:
        ctx = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE") or None)
        with urllib.request.urlopen(URL_SIDRA, context=ctx, timeout=300) as r:
            novo = json.loads(r.read().decode("utf-8"))
        chave = lambda d: {(x["D1C"], x["D4C"], x["D5C"], x["D6C"]): x["V"] for x in d[1:]}
        a, b = chave(novo), chave(guardado)
        info["sidra_linhas"] = len(a)
        info["sidra_iguais_ao_guardado"] = int(a == b)
        info["sidra_valores_diferentes"] = sum(1 for k in a.keys() & b.keys() if a[k] != b[k])
        info["sidra_consulta"] = "feita"
        dados = novo
    rows = []
    cor = {"Total": "Total", "Branca": "1", "Preta": "2", "Amarela": "3", "Parda": "4", "Indígena": "5"}
    for x in dados[1:]:
        ini = int(x["D6N"].split()[0])          # número inicial do rótulo ("0 a 4 anos", "100 anos ou mais")
        rows.append({"uf": int(x["D1C"]) if x["NC"] == "3" else 0, "raca": cor[x["D4N"]],
                     "sexo": "1" if x["D5N"] == "Homens" else "2", "g17": min(ini // 5, 16),
                     "pop": float(x["V"]) if x["V"] not in ("-", "...", "X") else 0.0})
    p = pd.DataFrame(rows).groupby(["uf", "raca", "sexo", "g17"], as_index=False)["pop"].sum()
    return p, info


# ---------------------------------------------------------------- contas
def completude(df: pd.DataFrame, marca: np.ndarray, ign: str) -> tuple[float, dict]:
    d = df[marca]
    br = 100 * d[ign].mean() if len(d) else np.nan
    u = d[d["uf_ok"]].groupby("uf")[ign].mean() * 100
    return br, u.to_dict()


def pop_raca(P: pd.DataFrame, raca: str, ufs) -> pd.DataFrame:
    if raca == "N":
        q = P[P["raca"].isin(["2", "4"])]
    else:
        q = P[P["raca"] == raca]
    return q[q["uf"].isin(ufs)].groupby(["uf", "sexo", "g17"])["pop"].sum()


def obitos_raca(d: pd.DataFrame, raca: str) -> pd.Series:
    q = d[d["raca"].isin(["2", "4"])] if raca == "N" else d[d["raca"] == raca]
    return q.groupby(["uf", "sexo", "g17"]).size().astype(float)


def padronizada(d: pd.DataFrame, P: pd.DataFrame, ufs, a: str, b: str, por_uf: bool, grupos=None) -> dict:
    """TP_a, TP_b, Var, razão a ÷ b, IC (SA1 §13). Pesos: população Total do Brasil (idade × sexo) ou da UF × idade ×
    sexo ÷ Brasil (R_asu). grupos = subconjunto dos 17 grupos de idade (15–29 = 3–5)."""
    tot = P[(P["raca"] == "Total") & (P["uf"].isin(UFS))]
    if grupos is not None:
        tot = tot[tot["g17"].isin(grupos)]
        d = d[d["g17"].isin(grupos)]
    res = {}
    if por_uf:
        w = tot[tot["uf"].isin(ufs)].groupby(["uf", "sexo", "g17"])["pop"].sum()
    else:
        w = tot.groupby(["sexo", "g17"])["pop"].sum()
    Pa, Pb = pop_raca(P, a, ufs), pop_raca(P, b, ufs)
    Da, Db = obitos_raca(d, a), obitos_raca(d, b)
    if not por_uf:
        Pa, Pb = Pa.groupby(level=["sexo", "g17"]).sum(), Pb.groupby(level=["sexo", "g17"]).sum()
        Da, Db = Da.groupby(level=["sexo", "g17"]).sum(), Db.groupby(level=["sexo", "g17"]).sum()
    t = pd.DataFrame({"w": w, "Pa": Pa, "Pb": Pb, "Da": Da, "Db": Db}).fillna({"Da": 0.0, "Db": 0.0})
    fora = (t["Pa"].fillna(0) <= 0) | (t["Pb"].fillna(0) <= 0) | t["w"].isna()
    res["estratos_fora"] = int(fora.sum())
    t = t[~fora]
    wn = t["w"] / t["w"].sum()
    TPa, TPb = (wn * t["Da"] / t["Pa"]).sum(), (wn * t["Db"] / t["Pb"]).sum()
    Va, Vb = (wn ** 2 * t["Da"] / t["Pa"] ** 2).sum(), (wn ** 2 * t["Db"] / t["Pb"] ** 2).sum()
    R = TPa / TPb
    ep = np.sqrt(Va / TPa ** 2 + Vb / TPb ** 2)
    res.update(TPa=1e5 * TPa, TPb=1e5 * TPb, R=R, ep_lnR=ep, li=R * np.exp(-Z * ep), ls=R * np.exp(Z * ep),
               Da=float(t["Da"].sum()), Db=float(t["Db"].sum()))
    return res


def calcular(raiz: Path, rede: bool) -> list[tuple[str, str, object]]:
    out: list[tuple[str, str, object]] = []
    put = lambda bloco, chave, v: out.append((bloco, chave, v))
    reg = {(r["fonte"], int(r["ano"])): r for r in
           csv.DictReader(open(raiz / "data/raw/externos/datasus/_downloads.csv", encoding="utf-8"))}
    pasta = raiz / "data/raw/fase6_f3/dbf"

    sim = {}
    for ano in (2022, 2023, 2024):
        df, n = ler_dbf(pasta / f"DOBR{ano}.dbf", SIM_COLS)
        put("info", f"sim {ano} registros", n)
        put("info", f"sim {ano} registros = _downloads", int(n == int(reg[("sim", ano)]["linhas"])))
        s = preparar_sim(df)
        put("info", f"sim {ano} ano de DTOBITO diferente", int((s["ano"] != ano).sum()))
        sim[ano] = s[s["ano"] == ano].reset_index(drop=True)
    nasc = {}
    for ano in (2015, 2022, 2023, 2024):
        df, n = ler_dbf(pasta / f"DNBR{ano}.dbf", SINASC_COLS)
        put("info", f"sinasc {ano} registros", n)
        put("info", f"sinasc {ano} registros = _downloads", int(n == int(reg[("sinasc", ano)]["linhas"])))
        s = preparar_sinasc(df)
        put("info", f"sinasc {ano} ano de DTNASC diferente", int((s["ano"] != ano).sum()))
        nasc[ano] = s[s["ano"] == ano].reset_index(drop=True)

    P, info = sidra(raiz, rede)
    for k, v in info.items():
        put("info", k, v)

    # --- completude e exclusões (SA0, VI0; leituras 3 e 4)
    recortes = ["todas", "menor1", "materno", *GRUPOS, "hom", "hom15_29", "y35", "ind"]
    fora: dict[tuple[str, int], set] = {}
    for ano, s in sim.items():
        for rc in recortes:
            br, u = completude(s, s[rc].to_numpy(dtype=bool), "ign")
            if ano == 2022:
                put("ponto", f"SA0 completude sim {rc} 2022 BR", br)
            fora[(rc, ano)] = {k for k, v in u.items() if v > 10}
    for ano, s in nasc.items():
        for campo, ign in (("mae", "ign_mae"), ("rn", "ign_rn")):
            br, u = completude(s, np.ones(len(s), dtype=bool), ign)
            if ano == 2022:
                put("ponto", f"SA0 completude sinasc {campo} 2022 BR", br)
            fora[(f"sinasc_{campo}", ano)] = {k for k, v in u.items() if v > 10}
    for (rc, ano), f in sorted(fora.items()):
        put("info", f"UFs fora {rc} {ano}", " ".join(str(x) for x in sorted(f)) or "nenhuma")
    c = {r[1]: r[2] for r in out if r[0] == "ponto"}
    maximo = max([c[f"SA0 completude sim {g} 2022 BR"] for g in GRUPOS] +
                 [c["SA0 completude sinasc mae 2022 BR"], c["SA0 completude sinasc rn 2022 BR"]])
    put("ponto", "SA0 maximo grupos de causa e nascidos vivos 2022", maximo)

    # --- VI0
    s22 = sim[2022]
    peso = 100 * s22["ind"].sum() / (s22["hom"].sum() + s22["ind"].sum())
    put("ponto", "VI1 peso indeterminada 2022 BR", peso)
    # 2ª leitura, acrescentada DEPOIS da comparação (24/12/2026): o universo das taxas da VI1 (UF válida, sexo e idade
    # conhecidos). A leitura 8 do desenho (todos os registros, como a VI0 define o peso) continua sendo a principal.
    v = s22[s22["valido"]]
    put("info", "VI1 peso indeterminada 2022 BR (2a leitura posterior: universo das taxas)",
        100 * v["ind"].sum() / (v["hom"].sum() + v["ind"].sum()))

    def dentro(s, rc, ano):
        return s["valido"] & ~s["uf"].isin(fora[(rc, ano)])

    # --- SA1, 2022
    for rc in ("externas", "todas"):
        ufs = [u for u in UFS if u not in fora[(rc, 2022)]]
        d = s22[dentro(s22, rc, 2022) & s22[rc]]
        for nome, por_uf in (("R_as", False), ("R_asu", True)):
            r = padronizada(d, P, ufs, "N", "1", por_uf)
            for k, v in r.items():
                put("ponto", f"SA1 {rc} {nome} {k}", v)
        r = padronizada(d, P, ufs, "4", "1", False)
        put("ponto", f"SA1 {rc} Parda R_as R", r["R"])
        r = padronizada(d, P, ufs, "2", "1", False)
        put("ponto", f"SA1 {rc} Preta R_as R", r["R"])
    pub = {}
    d = s22[s22["valido"] & s22["todas"]]
    for u in UFS:
        r = padronizada(d[d["uf"] == u], P, [u], "N", "1", False)
        publica = (u not in fora[("todas", 2022)]) and r["Da"] >= 20 and r["Db"] >= 20
        put("info", f"SA1 por UF todas {u} R_as", r["R"])
        put("info", f"SA1 por UF todas {u} publica", int(publica))
        if publica:
            pub[u] = r["R"]
    put("ponto", "SA1 por UF todas minimo publicavel", min(pub.values()))
    put("ponto", "SA1 por UF todas maximo publicavel", max(pub.values()))
    sul_sudeste = [u for u in pub if u // 10 in (3, 4)]
    nordeste = [u for u in pub if u // 10 == 2]
    put("decisao", "SA1 regra Sul e Sudeste abaixo de 1 e Nordeste acima",
        int(all(pub[u] < 1 for u in sul_sudeste) and all(pub[u] > 1 for u in nordeste)
            and len(sul_sudeste) > 0 and len(nordeste) > 0))
    put("info", "SA1 por UF publicaveis Sul+Sudeste / Nordeste", f"{len(sul_sudeste)} / {len(nordeste)}")

    # --- SA2, pré-natal
    for ano in (2015, 2024):
        n = nasc[ano]
        n = n[n["uf_ok"] & ~n["uf"].isin(fora[("sinasc_mae", ano)])]
        for ind in ("7+", "1tri"):
            if ind == "7+":
                den = n["consultas"].isin(["1", "2", "3", "4"])
                num = n["consultas"] == "4"
            else:
                den = n["mes"].between(1, 9) | (n["consultas"] == "1")
                num = n["mes"].between(1, 3)
            p = lambda m: 100 * (num & den & m).sum() / (den & m).sum()
            pN, pB = p(n["mae"].isin(["2", "4"])), p(n["mae"] == "1")
            put("ponto", f"SA2 prenatal {ind} {ano} p_N", pN)
            put("ponto", f"SA2 prenatal {ind} {ano} p_B", pB)
            put("ponto", f"SA2 prenatal {ind} {ano} bruta (B-N)", pB - pN)
            # 2ª leitura, acrescentada DEPOIS da comparação (24/12/2026): só mães com idade conhecida (o universo da
            # padronização; IDADEMAE 99 ou nulo fora). A leitura 7 (todas as mães) continua sendo a principal.
            k = n["faixa_mae"].notna()
            q2 = lambda mk: 100 * (num & den & mk & k).sum() / (den & mk & k).sum()
            p2N, p2B = q2(n["mae"].isin(["2", "4"])), q2(n["mae"] == "1")
            put("info", f"SA2 prenatal {ind} {ano} p_N (2a leitura posterior: idade da mae conhecida)", p2N)
            put("info", f"SA2 prenatal {ind} {ano} bruta (B-N) (2a leitura posterior: idade da mae conhecida)", p2B - p2N)
            put("info", f"SA2 prenatal {ind} {ano} denominador N com idade da mae ignorada",
                int((den & n["mae"].isin(["2", "4"]) & ~k).sum()))
            put("info", f"SA2 prenatal {ind} {ano} denominador B com idade da mae ignorada",
                int((den & (n["mae"] == "1") & ~k).sum()))
            for g, mk in (("N", n["mae"].isin(["2", "4"])), ("B", n["mae"] == "1")):
                put("info", f"SA2 prenatal {ind} {ano} denominador {g}", int((den & mk).sum()))
                put("info", f"SA2 prenatal {ind} {ano} numerador {g}", int((num & den & mk).sum()))
            if ano == 2024:
                t = n[n["faixa_mae"].notna()].copy()
                t["num"], t["den"] = (num & den)[t.index], den[t.index]
                w = t.groupby(["uf", "faixa_mae"]).size()
                g = lambda m: t[m].groupby(["uf", "faixa_mae"]).agg(num=("num", "sum"), den=("den", "sum"))
                gN, gB = g(t["mae"].isin(["2", "4"])), g(t["mae"] == "1")
                e = pd.DataFrame({"w": w, "nN": gN["num"], "dN": gN["den"], "nB": gB["num"], "dB": gB["den"]})
                ok = (e["dN"] > 0) & (e["dB"] > 0)
                e = e[ok]
                wn = e["w"] / e["w"].sum()
                pad = 100 * (wn * (e["nB"] / e["dB"] - e["nN"] / e["dN"])).sum()
                put("ponto", f"SA2 prenatal {ind} {ano} padronizada (B-N)", pad)
                put("info", f"SA2 prenatal {ind} {ano} estratos fora", int((~ok).sum()))

    # --- SA2, RMM 2022–2024
    D = {g: 0.0 for g in ("N", "1", "2")}
    NV = {g: 0.0 for g in ("N", "1", "2")}
    reg_D = {(r, g): 0.0 for r in range(1, 6) for g in ("N", "1")}
    reg_NV = {(r, g): 0.0 for r in range(1, 6) for g in ("N", "1")}
    for ano in (2022, 2023, 2024):
        excl = fora[("materno", ano)] | fora[("sinasc_mae", ano)]
        s = sim[ano]
        s = s[s["materno"] & s["uf_ok"] & ~s["uf"].isin(excl)]
        n = nasc[ano]
        n = n[n["uf_ok"] & ~n["uf"].isin(excl)]
        for g, cods in (("N", ["2", "4"]), ("1", ["1"]), ("2", ["2"])):
            D[g] += s["raca"].isin(cods).sum()
            NV[g] += n["mae"].isin(cods).sum()
            if g in ("N", "1"):
                for r in range(1, 6):
                    reg_D[(r, g)] += (s["raca"].isin(cods) & (s["uf"] // 10 == r)).sum()
                    reg_NV[(r, g)] += (n["mae"].isin(cods) & (n["uf"] // 10 == r)).sum()
    rmm = {g: 1e5 * D[g] / NV[g] for g in D}
    put("ponto", "SA2 RMM 2022-24 Negra/Branca", rmm["N"] / rmm["1"])
    put("ponto", "SA2 RMM 2022-24 Preta/Branca", rmm["2"] / rmm["1"])
    rr = {r: (reg_D[(r, "N")] / reg_NV[(r, "N")]) / (reg_D[(r, "1")] / reg_NV[(r, "1")]) for r in range(1, 6)}
    for r, v in rr.items():
        put("info", f"SA2 RMM 2022-24 regiao {r} Negra/Branca", v)
    put("decisao", "SA2 regra RMM Norte e Nordeste abaixo de 1", int(rr[1] < 1 and rr[2] < 1))

    # --- VI1, 2022
    for rc, grupos in (("hom", None), ("hom15_29", [3, 4, 5])):
        ufs = [u for u in UFS if u not in fora[(rc, 2022)]]
        base = s22[dentro(s22, rc, 2022)]
        d = base[base[rc]]
        for nome, por_uf in (("R_as", False), ("R_asu", True)):
            r = padronizada(d, P, ufs, "N", "1", por_uf, grupos)
            for k, v in r.items():
                put("ponto", f"VI1 {rc} {nome} {k}", v)
        lim = base[base[rc] | (base["ind"] & (base["c15_29"] if grupos else True))]
        r = padronizada(lim, P, ufs, "N", "1", True, grupos)
        put("ponto", f"VI1 {rc} limite R_asu R", r["R"])
        put("ponto", f"VI1 {rc} pct cor ignorada (universo das taxas)", 100 * d["ign"].mean())
        todos = s22[s22[rc]]
        put("info", f"VI1 {rc} pct cor ignorada (todos os registros)", 100 * todos["ign"].mean())
        for raca, nome in (("4", "Parda"), ("2", "Preta")):
            put("ponto" if rc == "hom" else "info", f"VI1 {rc} {nome} R_as R",
                padronizada(d, P, ufs, raca, "1", False, grupos)["R"])
    excl = fora[("y35", 2022)] | fora[("y35", 2023)] | fora[("y35", 2024)]
    put("info", "VI1 Y35 UFs fora (qualquer ano)", " ".join(str(x) for x in sorted(excl)) or "nenhuma")
    ufs = [u for u in UFS if u not in excl]
    taxa = {}
    for g, cods in (("N", ["2", "4"]), ("1", ["1"])):
        dd = sum(((s["y35"]) & s["valido"] & ~s["uf"].isin(excl) & s["raca"].isin(cods)).sum() for s in sim.values())
        pp = P[(P["uf"].isin(ufs)) & (P["raca"].isin(cods))]["pop"].sum()
        taxa[g] = 1e5 * dd / 3 / pp
        put("info", f"VI1 Y35 2022-24 obitos {g}", int(dd))
    put("ponto", "VI1 Y35 2022-24 taxa Negra", taxa["N"])
    put("ponto", "VI1 Y35 2022-24 taxa Branca", taxa["1"])
    put("ponto", "VI1 Y35 2022-24 razao", taxa["N"] / taxa["1"])

    # --- VI2, 14% (leitura 10)
    excl = fora[("hom15_29", 2022)] | fora[("hom15_29", 2023)] | fora[("hom15_29", 2024)]
    num = den = num_t = den_t = 0
    for s in sim.values():
        h = s[s["hom15_29"]]
        u = h[h["valido"] & ~h["uf"].isin(excl) & h["raca"].isin(["1", "2", "4"])]
        ign = ~u["esc"].isin(["1", "2", "3", "4", "5"])
        num, den = num + ign.sum(), den + len(u)
        num_t, den_t = num_t + (~h["esc"].isin(["1", "2", "3", "4", "5"])).sum(), den_t + len(h)
    put("ponto", "VI2 esc ignorada 15-29 2022-24 (universo da VI2)", 100 * num / den)
    # numerador da VI2 por escolaridade para o bloco 2 (leitura 7 do §10.2): fora do git, em data/raw/fase6_f3/
    partes = []
    for s in sim.values():
        h = s[s["hom15_29"] & s["valido"] & ~s["uf"].isin(excl) & s["raca"].isin(["1", "2", "4"])]
        nivel = h["esc"].map({"1": "L1", "2": "L1", "3": "L1", "4": "L2", "5": "L3"}).fillna("ign")
        partes.append(pd.DataFrame({"raca": np.where(h["raca"] == "1", "B", "N"), "uf": h["uf"].astype(int),
                                    "g17": h["g17"], "nivel": nivel}))
    vi2 = pd.concat(partes).groupby(["raca", "uf", "g17", "nivel"]).size().rename("obitos").reset_index()
    (raiz / "data/raw/fase6_f3").mkdir(parents=True, exist_ok=True)
    vi2.to_csv(raiz / "data/raw/fase6_f3/vi2_obitos_15_29.csv", index=False)
    put("info", "VI2 obitos 15-29 gravados para o bloco 2", int(vi2["obitos"].sum()))
    put("info", "VI2 esc ignorada 15-29 2022-24 (todos os registros)", 100 * num_t / den_t)
    put("info", "VI2 UFs fora (hom15_29, qualquer ano)", " ".join(str(x) for x in sorted(excl)) or "nenhuma")
    return out


def main(argv: list[str]) -> int:
    pos = [a for a in argv if not a.startswith("--")]
    raiz = Path(pos[0]) if pos else Path(__file__).resolve().parents[2]
    out = calcular(raiz, rede="--sem-rede" not in argv)
    saida = raiz / "docs/auditoria/fase6_f3_datasus_calculo.csv"
    with open(saida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bloco", "chave", "valor"])
        for b, k, v in out:
            w.writerow([b, k, repr(float(v)) if isinstance(v, (float, np.floating)) else v])
    print(f"{saida.name}: {len(out)} linhas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
