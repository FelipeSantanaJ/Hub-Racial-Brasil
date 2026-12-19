"""Rumo ao 8, Fase 5, EF6: superior — acesso, tipo de curso/IES ou evasão? (docs/studies/EF6/ficha.md, §3, §5, §13).

Partes (leituras L1–L12 da §13, fixadas antes de rodar):
  A. PNADC: s3 = L3 / (L3 + L4), L_k = ln(τk_B/τk_N) aos 25–29, com os totais e a covariância do EF1 (L10).
  B. Censo Superior: declaração (L9), segmentação D por rede × modalidade × área CINE (L4), alto retorno (L5),
     pseudo-coorte R_r = Σ concluintes_r(t + k) ÷ Σ ingressantes_r(t) com limites de declaração (L6–L8).
Contagens do EaD são repartidas por município: tudo é somado por `CO_CURSO` antes (L1).

Saídas em docs/auditoria/r8_f5_ef6_*.csv e r8_f5_ef6_decisao.json.

Uso:
    python -m src.auditoria.r8_f5_ef6
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.auditoria import r8_f5_ef1 as EF
from src.auditoria.r8_f3_ppml import SAIDA

Z95 = EF.Z95
INEP = Path(__file__).resolve().parents[2] / "data" / "raw" / "externos" / "inep"
ANOS = list(range(2014, 2024))
T_COORTE = [2014, 2015, 2016, 2017]
SEMENTE = 20261120
B_BOOT = 1000
SUPRESSAO = 30
CORES = ["BRANCA", "PRETA", "PARDA", "AMARELA", "INDIGENA", "CORND"]
QT = ["QT_ING", "QT_CONC"] + [f"QT_{f}_{c}" for f in ("ING", "CONC") for c in CORES]
ATRIB = ["TP_CATEGORIA_ADMINISTRATIVA", "TP_MODALIDADE_ENSINO", "TP_GRAU_ACADEMICO", "CO_CINE_AREA_GERAL",
         "CO_CINE_AREA_DETALHADA", "NO_CURSO"]
REDE = {"1": "federal", "2": "estadual/municipal", "3": "estadual/municipal"}  # demais: privada (L3)
MODAL = {"1": "presencial", "2": "EaD"}
K_GRAU = {"1": 5, "2": 4, "3": 3, "4": 5}  # L6; Medicina (CINE detalhada 0912) = 6
MEDICINA_CINE = "0912"


# ===================================================================================================== #
# Censo Superior: leitura e soma por curso
# ===================================================================================================== #
def ler_ano(ano: int) -> pd.DataFrame:
    z = zipfile.ZipFile(INEP / f"microdados_censo_da_educacao_superior_{ano}.zip")
    nome = [n for n in z.namelist() if "CADASTRO_CURSOS" in n.upper() and n.upper().endswith(".CSV")][0]
    d = pd.read_csv(z.open(nome), sep=";", encoding="latin-1", dtype=str,
                    usecols=["CO_CURSO", "TP_NIVEL_ACADEMICO"] + ATRIB + QT)
    d = d[d["TP_NIVEL_ACADEMICO"] == "1"]
    for c in QT:
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0.0)
    at = d.groupby("CO_CURSO")[ATRIB].first()
    assert (d.groupby("CO_CURSO")[ATRIB[:5]].nunique(dropna=False) <= 1).all().all(), ano  # L1
    c = d.groupby("CO_CURSO")[QT].sum().join(at)
    c["rede"] = c["TP_CATEGORIA_ADMINISTRATIVA"].map(REDE).fillna("privada")
    c["modalidade"] = c["TP_MODALIDADE_ENSINO"].map(MODAL)
    c["ano"] = ano
    for f in ("ING", "CONC"):
        c[f"{f}_N"] = c[f"QT_{f}_PRETA"] + c[f"QT_{f}_PARDA"]
        c[f"{f}_B"] = c[f"QT_{f}_BRANCA"]
        c[f"{f}_ND"] = c[f"QT_{f}_CORND"]
    return c


def cursos() -> dict[int, pd.DataFrame]:
    out = {}
    for a in ANOS:
        out[a] = ler_ano(a)
        print(f"{a}: {len(out[a]):,} cursos de graduação".replace(",", "."), flush=True)
    return out


# ===================================================================================================== #
# B1. declaração (L9) e totais para o E6
# ===================================================================================================== #
def declaracao(cs: dict[int, pd.DataFrame]) -> pd.DataFrame:
    linhas = []
    for a, c in cs.items():
        for rede, g in [("Total", c)] + list(c.groupby("rede")):
            for f, rot in (("ING", "ingressantes"), ("CONC", "concluintes")):
                tot = g[f"QT_{f}"].sum()
                linhas.append({"ano": a, "rede": rede, "fluxo": rot, "total": tot,
                               "pct_nao_declarada": 100 * g[f"QT_{f}_CORND"].sum() / tot if tot else np.nan})
    return pd.DataFrame(linhas)


def totais_e6(cs: dict[int, pd.DataFrame]) -> pd.DataFrame:
    """Ingressantes Brancos e Negros por recorte do E6 (Privada = categorias ≠ 1, 2, 3), para a verificação (iii)."""
    linhas = []
    for a in (2014, 2023):
        c = cs[a]
        cat = c["TP_CATEGORIA_ADMINISTRATIVA"]
        for rec, g in (("Total", c), ("Pública federal", c[cat == "1"]), ("Privada", c[~cat.isin(["1", "2", "3"])])):
            for r, col in (("Branca", "ING_B"), ("Negra", "ING_N")):
                linhas.append({"ano": a, "grupo": rec, "raca": r, "ingressantes": g[col].sum()})
    return pd.DataFrame(linhas)


# ===================================================================================================== #
# B2. segmentação D (L4) e alto retorno (L5)
# ===================================================================================================== #
def celula(c: pd.DataFrame, so_presencial: bool) -> pd.Series:
    cel = c["rede"] + " · " + c["modalidade"] + " · " + c["CO_CINE_AREA_GERAL"].fillna("NA")
    return cel if not so_presencial else cel.where(c["modalidade"] == "presencial")


def duncan(n: np.ndarray, b: np.ndarray) -> float:
    return float(0.5 * np.abs(n / n.sum() - b / b.sum()).sum())


def segmentacao(cs: dict[int, pd.DataFrame]) -> pd.DataFrame:
    rng = np.random.default_rng(SEMENTE)
    linhas = []
    for a in (2014, 2023):
        for rot, so_p in (("todas as modalidades", False), ("só presencial", True)):
            c = cs[a]
            cel = celula(c, so_p)
            c = c[cel.notna()]
            cod, uniq = pd.factorize(cel[cel.notna()], sort=True)
            n, b = c["ING_N"].to_numpy(), c["ING_B"].to_numpy()
            agN, agB = np.bincount(cod, n, len(uniq)), np.bincount(cod, b, len(uniq))
            d = duncan(agN, agB)
            reps = np.empty(B_BOOT)
            for i in range(B_BOOT):
                s = rng.integers(0, len(c), len(c))
                reps[i] = duncan(np.bincount(cod[s], n[s], len(uniq)), np.bincount(cod[s], b[s], len(uniq)))
            linhas.append({"ano": a, "recorte": rot, "celulas": len(uniq), "cursos": len(c), "D": d,
                           "estab_p2_5": float(np.percentile(reps, 2.5)), "estab_p97_5": float(np.percentile(reps, 97.5)),
                           "ing_negros_declarados": agN.sum(), "ing_brancos_declarados": agB.sum()})
    return pd.DataFrame(linhas)


def alto_retorno(cs: dict[int, pd.DataFrame]) -> pd.DataFrame:
    linhas = []
    for a in (2014, 2023):
        c = cs[a]
        nome = c["NO_CURSO"].str.upper().fillna("")
        grupos = {"Medicina (E6: nome)": nome.str.contains("MEDICINA") & ~nome.str.contains("VETERIN"),
                  "Medicina (CINE 0912, sensibilidade)": c["CO_CINE_AREA_DETALHADA"] == MEDICINA_CINE,
                  "Direito (E6: nome)": nome.str.contains("DIREITO"),
                  "Engenharias (E6: nome)": nome.str.contains("ENGENHARIA")}
        grupos["Três cursos (E6)"] = grupos["Medicina (E6: nome)"] | grupos["Direito (E6: nome)"] | \
            grupos["Engenharias (E6: nome)"]
        # Desvio 86 (a), 19/12/2026: Medicina pela CINE 0912 (sem Biomedicina); o grupo acima fica com o rótulo fixado
        grupos["Três cursos (Medicina pela CINE)"] = grupos["Medicina (CINE 0912, sensibilidade)"] | \
            grupos["Direito (E6: nome)"] | grupos["Engenharias (E6: nome)"]
        for g, sel in grupos.items():
            pn = 100 * c.loc[sel, "ING_N"].sum() / c["ING_N"].sum()
            pb = 100 * c.loc[sel, "ING_B"].sum() / c["ING_B"].sum()
            linhas.append({"ano": a, "grupo": g, "pct_dos_ing_negros": pn, "pct_dos_ing_brancos": pb,
                           "razao_N_sobre_B": pn / pb, "dif_pp": pn - pb})
    return pd.DataFrame(linhas)


# ===================================================================================================== #
# B3. pseudo-coorte (L6–L8)
# ===================================================================================================== #
def k_curso(c: pd.DataFrame) -> pd.Series:
    k = c["TP_GRAU_ACADEMICO"].map(K_GRAU)
    return k.where(c["CO_CINE_AREA_DETALHADA"] != MEDICINA_CINE, np.where(k.notna(), 6, np.nan))


def pares(cs: dict[int, pd.DataFrame], delta: int = 0, ts=T_COORTE) -> pd.DataFrame:
    out = []
    for t in ts:
        c = cs[t].copy()
        c["k"] = k_curso(c) + delta
        c = c[c["k"].notna()]
        c = c[(c["ING_B"] >= SUPRESSAO) & (c["ING_N"] >= SUPRESSAO)]  # L7, contagem declarada
        for k, g in c.groupby("k"):
            alvo = t + int(k)
            if alvo > ANOS[-1]:
                continue
            conc = cs[alvo][["CONC_B", "CONC_N", "CONC_ND"]]
            g = g[["rede", "modalidade", "ING_B", "ING_N", "ING_ND"]].join(conc, how="left")
            g["presente"] = g["CONC_B"].notna()
            g[["CONC_B", "CONC_N", "CONC_ND"]] = g[["CONC_B", "CONC_N", "CONC_ND"]].fillna(0.0)
            g["t"], g["k"] = t, int(k)
            out.append(g.reset_index())
    return pd.concat(out, ignore_index=True)


def razoes(s: pd.Series) -> dict:
    iB, iN, iD, cB, cN, cD = (s[x] for x in ("ING_B", "ING_N", "ING_ND", "CONC_B", "CONC_N", "CONC_ND"))
    lim = {"central": (cN / iN, cB / iB), "N+": ((cN + cD) / (iN + iD), cB / iB),
           "B+": (cN / iN, (cB + cD) / (iB + iD)),
           "cruzado max": ((cN + cD) / iN, cB / (iB + iD)), "cruzado min": (cN / (iN + iD), (cB + cD) / iB)}
    out = {}
    for nome, (rn, rb) in lim.items():
        out[f"R_N {nome}"], out[f"R_B {nome}"], out[f"R_N/R_B {nome}"] = rn, rb, rn / rb
    return out


def classe_evasao(r_np: float, r_bp: float) -> str:
    if r_np < 0.9 and r_bp < 0.9:
        return "evasão maior entre negros no registro"
    if r_np > 1.1 and r_bp > 1.1:
        return "evasão menor entre negros no registro"
    return "não identificado pela declaração"


def pseudo_coorte(cs: dict[int, pd.DataFrame]) -> pd.DataFrame:
    cols = ["ING_B", "ING_N", "ING_ND", "CONC_B", "CONC_N", "CONC_ND"]
    linhas = []

    def add(rotulo: str, recorte: str, grupo: str, p: pd.DataFrame, todos: pd.DataFrame) -> None:
        s = p[cols].sum()
        r = razoes(s)
        linhas.append({"variante": rotulo, "recorte": recorte, "grupo": grupo, "cursos_ano": len(p),
                       "pct_ing_mantidos_presentes": 100 * p["ING_B"].add(p["ING_N"]).sum() /
                       todos["ING_B"].add(todos["ING_N"]).sum(), **s.to_dict(), **r,
                       "classe": classe_evasao(r["R_N/R_B N+"], r["R_N/R_B B+"])})

    for delta, rot in ((0, "principal (k da §13)"), (-1, "k − 1"), (1, "k + 1")):
        p = pares(cs, delta)
        pres = p[p["presente"]]
        add(rot, "agregado", "Total (t 2014–2017)", pres, p)
        if delta == 0:
            add("ausente = 0 concluintes", "agregado", "Total (t 2014–2017)", p, p)
            for t, g in pres.groupby("t"):
                add(rot, "por t", str(t), g, p[p["t"] == t])
            for (rd, md), g in pres.groupby(["rede", "modalidade"]):
                add(rot, "rede × modalidade", f"{rd} · {md}", g, p[(p["rede"] == rd) & (p["modalidade"] == md)])
            for k, g in pres.groupby("k"):
                add(rot, "por k", str(k), g, p[p["k"] == k])
    return pd.DataFrame(linhas)


# ===================================================================================================== #
# A. PNADC: acesso × evasão (L10)
# ===================================================================================================== #
def parcela_acesso(t: EF.Totais, janela: str) -> dict:
    f = "25–29"
    v = {}
    L = {}
    for k, num, den in (("τ3", "c3", "c2"), ("τ4", "c4", "c3")):
        p = {("Branca", f, num): 1, ("Branca", f, den): -1, ("Negra", f, num): -1, ("Negra", f, den): 1}
        L[k], v[k] = t.comb(p)[0], t.vetor(p)
    S = L["τ3"] + L["τ4"]
    vS = v["τ3"] + v["τ4"]
    epS = float(np.sqrt(vS @ t.V @ vS))
    s3 = L["τ3"] / S
    c = (v["τ3"] - s3 * vS) / S
    ep = float(np.sqrt(max(c @ t.V @ c, 0.0)))
    lo, hi = s3 - Z95 * ep, s3 + Z95 * ep
    if S - Z95 * epS <= 0 <= S + Z95 * epS:
        classe = "acesso e evasão comparáveis (L3 + L4 com IC incluindo 0: parcela não definida)"
    elif s3 >= 0.6 and lo > 0.5:
        classe = "acesso domina"
    elif s3 <= 0.4 and hi < 0.5:
        classe = "evasão domina"
    else:
        classe = "acesso e evasão comparáveis"
    return {"janela": janela, "L3": L["τ3"], "ep_L3": float(np.sqrt(v["τ3"] @ t.V @ v["τ3"])), "L4": L["τ4"],
            "ep_L4": float(np.sqrt(v["τ4"] @ t.V @ v["τ4"])), "L3_mais_L4": S, "ep_L3_mais_L4": epS,
            "s3_parcela_acesso": s3, "ep_s3": ep, "ic_inferior": lo, "ic_superior": hi, "s4_parcela_evasao": 1 - s3,
            "classe": classe}


# ===================================================================================================== #
def decide(pn: pd.DataFrame, seg: pd.DataFrame, pc: pd.DataFrame) -> dict:
    principal = pn[pn["janela"] == "2025T3-2026T2"].iloc[0]
    d23 = float(seg[(seg["ano"] == 2023) & (seg["recorte"] == "todas as modalidades")]["D"].iloc[0])
    seg_cl = "segmentação relevante" if d23 >= 0.20 else ("baixa" if d23 < 0.10 else "moderada")
    ag = pc[(pc["variante"] == "principal (k da §13)") & (pc["recorte"] == "agregado")].iloc[0]
    ev = ag["classe"]
    h1 = "refutada" if principal["classe"] == "evasão domina" else "não refutada"
    h2 = "refutada" if (principal["classe"] == "acesso domina" or ag["R_N/R_B N+"] >= 0.9 or ag["R_N/R_B B+"] >= 0.9) \
        else "não refutada"
    h3 = "refutada" if d23 < 0.10 else ("prevista (D ≥ 0,20)" if d23 >= 0.20 else "não refutada, não prevista (moderada)")
    return {"acesso_evasao_principal": principal["classe"], "s3_principal": float(principal["s3_parcela_acesso"]),
            "acesso_evasao_2016": pn[pn["janela"] == "2016"].iloc[0]["classe"], "D_2023": d23,
            "segmentacao": seg_cl, "evasao_registro": ev, "R_N/R_B N+": float(ag["R_N/R_B N+"]),
            "R_N/R_B B+": float(ag["R_N/R_B B+"]), "H1": h1, "H2": h2, "H3": h3}


def main() -> None:
    pn = []
    for jan in EF.CONFIRMATORIAS:
        m = EF.micro(EF.JANELAS[jan], 6, 34)
        t = EF.totais_janela(m)
        del m
        pn.append(parcela_acesso(t, jan))
    pn = pd.DataFrame(pn)
    pn.to_csv(SAIDA / "r8_f5_ef6_pnadc.csv", index=False)

    cs = cursos()
    declaracao(cs).to_csv(SAIDA / "r8_f5_ef6_declaracao.csv", index=False)
    totais_e6(cs).to_csv(SAIDA / "r8_f5_ef6_totais_e6.csv", index=False)
    seg = segmentacao(cs)
    seg.to_csv(SAIDA / "r8_f5_ef6_segmentacao.csv", index=False)
    alto_retorno(cs).to_csv(SAIDA / "r8_f5_ef6_alto_retorno.csv", index=False)
    pc = pseudo_coorte(cs)
    pc.to_csv(SAIDA / "r8_f5_ef6_pseudocoorte.csv", index=False)

    dec = decide(pn, seg, pc)
    (SAIDA / "r8_f5_ef6_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=2, default=float),
                                                  encoding="utf-8")
    print(json.dumps(dec, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    import sys
    if "--alto-retorno" in sys.argv:  # regrava só o alto retorno (Desvio 86 (a)), sem PNADC nem bootstrap
        alto_retorno(cursos()).to_csv(SAIDA / "r8_f5_ef6_alto_retorno.csv", index=False)
    else:
        main()
