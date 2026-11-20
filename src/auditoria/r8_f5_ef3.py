"""Rumo ao 8, Fase 5, EF3: em que série o atraso escolar aparece e onde se concentra (docs/studies/EF3/ficha.md).

Parte A (PNADC trimestral, por pessoa): distorção idade-série (idade em 31/03 ≥ esperada + 2) por raça × série, etapa,
rede e área; série de aparecimento (regra §5); diferença dentro de rede × área × UF; transição EF → EM aos 15–17.
Toda estatística é função de totais ponderados por UPA; EPs pelo método delta sobre a covariância Estrato/UPA dos totais
(`variancia.variancia_linearizada`, como no EF1).

Parte B (ecológica, escola a escola, 2024): % negra das matrículas (Censo Escolar) × taxas de reprovação, abandono e
TDI (indicadores do INEP), anos finais e médio; β por 10 p.p. em b1 (bruta), b2 (EF município), b3 (EF município × rede ×
localização); EP CR1 por município, k com as dummies.

Leituras fixadas antes de rodar: ficha §13 (79cae22). Saídas em docs/auditoria/r8_f5_ef3_*.csv e r8_f5_ef3_decisao.json.

Uso:
    python -m src.auditoria.r8_f5_ef3
"""
from __future__ import annotations

import io
import json
import zipfile

import duckdb
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from scipy import stats
from statsmodels.stats.multitest import multipletests

from src.auditoria.r8_f3_ppml import SAIDA
from src.inference import precisao, variancia
from src.processing.agregacoes_pnadc import PARQUET_GLOB
from src.auditoria.r8_f5_qualidade_raca import INEP

Z95 = 1.959963984540054
FATOR_EMD = 2.80
LIMIAR = 0.03  # regra A: 3 p.p.
JANELAS = {"2016": [(2016, t) for t in (1, 2, 3, 4)],
           "2025T3-2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]}
RACAS = {"Branca": ["1"], "Negra": ["2", "4"]}
ETAPAS = {"anos iniciais": range(1, 6), "anos finais": range(6, 10), "médio": range(10, 13)}
ROT_SERIE = {s: (f"{s}º EF" if s <= 9 else f"{s - 9}ª EM") for s in range(1, 13)}
REDE = {"1": "privada", "2": "pública"}
AREA = {"1": "urbana", "2": "rural"}

SQL_MICRO = """
    SELECT m.ano, m.V2009 AS idade, m.V2010 AS cor, m.V2008 AS dia, m.V20081 AS mes, m.V20082 AS anasc,
           m.V3002 AS freq, m.V3002A AS rede, m.V3003A AS curso, m.V3006 AS serie, m.V3004 AS dur,
           TRY_CAST(m.VD3004 AS DOUBLE) AS instr, m.V1022 AS area, m.UF AS uf,
           m.V1028 AS w, m.UPA AS upa, m.Estrato AS estrato
    FROM read_parquet('{glob}', hive_partitioning = 1) m
    WHERE ({filtro}) AND m.V2009 BETWEEN 6 AND 19 AND m.V2010 IN ('1','2','4') AND m.V2007 IN ('1','2')
"""


# ===================================================================================================== #
# Parte A — microdado e variáveis
# ===================================================================================================== #
def micro(tris: list[tuple[int, int]]) -> pd.DataFrame:
    filtro = " OR ".join(f"(m.ano = {a} AND m.trimestre = {t})" for a, t in tris)
    return duckdb.sql(SQL_MICRO.format(glob=PARQUET_GLOB, filtro=filtro)).df()


def variaveis(m: pd.DataFrame) -> pd.DataFrame:
    """Raça, série global 1–12, idade em 31/03, distorção (principal e com V2009), etapa, célula, exclusões (§13)."""
    d = pd.DataFrame(index=m.index)
    cor = m["cor"].astype(str)
    d["raca"] = np.where(cor == "1", "Branca", "Negra")
    curso, serie = m["curso"].astype(object), pd.to_numeric(m["serie"], errors="coerce")
    freq = m["freq"].astype(object) == "1"
    ef, em = freq & (curso == "04"), freq & (curso == "06")
    d["regular"] = ef | em                                   # base das exclusões
    oito = ef & (m["dur"].astype(object) == "1")              # EF de 8 anos (só existe até 2017)
    s = np.where(ef & serie.between(1, 9) & ~oito, serie, np.where(em & serie.between(1, 3), serie + 9, np.nan))
    d["s"] = s
    dia, mes = pd.to_numeric(m["dia"], errors="coerce"), pd.to_numeric(m["mes"], errors="coerce")
    an = pd.to_numeric(m["anasc"], errors="coerce")
    dn = dia.between(1, 31) & mes.between(1, 12) & an.between(1900, 2030)
    d["dn_ok"] = dn
    d["idade31"] = np.where(dn, m["ano"] - an - (mes > 3).astype(int), np.nan)
    esperada = 5 + s  # EF: 6 + (s − 1) = 5 + s; EM (s = 10–12): 15 + (s − 9 − 1) = 5 + s
    d["esperada"] = esperada
    d["dist"] = d["idade31"] >= esperada + 2
    d["dist_v2009"] = m["idade"] >= esperada + 2
    d["sem_serie"] = d["regular"] & np.isnan(s)
    d["etapa"] = pd.cut(pd.Series(s, index=m.index), [0, 5, 9, 12], labels=list(ETAPAS)).astype(object)
    d["rede"] = m["rede"].astype(object).map(REDE)
    d["area"] = m["area"].astype(object).map(AREA)
    d["celula"] = d["rede"].astype(str) + "/" + d["area"].astype(str) + "/" + m["uf"].astype(str)
    # transição EF → EM (15–17)
    instr = m["instr"].to_numpy(float)
    d["tr_den"] = (m["idade"].between(15, 17)) & (instr >= 3)
    d["tr_num"] = d["tr_den"] & ((instr >= 5) | (freq & curso.isin(["06", "07", "08", "09", "10", "11"])))
    return d


def rotulos(m: pd.DataFrame, d: pd.DataFrame) -> list[pd.Series]:
    """Uma série de rótulos de chave por família (NaN = a pessoa não entra nessa família)."""
    r = d["raca"]
    base = d["dn_ok"] & d["s"].notna()
    sl = pd.Series(np.where(d["s"].notna(), d["s"].fillna(0).astype(int).astype(str), ""), index=d.index)
    out = []

    def fam(mask, lab):
        out.append(pd.Series(np.where(mask, lab, None), index=d.index, dtype=object))

    for ind, msk_num in (("den", base), ("num", base & d["dist"])):
        fam(msk_num, "s|" + r + "|" + sl + "|" + ind)
        fam(msk_num, "e|" + r + "|" + d["etapa"].astype(str) + "|" + ind)
        fam(msk_num & d["rede"].notna() & d["area"].notna(),"c|" + r + "|" + d["etapa"].astype(str) + "|" + d["celula"] + "|" + ind)
        fam(msk_num & d["rede"].notna(), "r|" + r + "|" + d["etapa"].astype(str) + "|" + d["rede"].astype(str) + "|" + ind)
        fam(msk_num & d["area"].notna(), "a|" + r + "|" + d["etapa"].astype(str) + "|" + d["area"].astype(str) + "|" + ind)
    base_v = d["s"].notna()
    fam(base_v, "v|" + r + "|" + sl + "|den")
    fam(base_v & d["dist_v2009"], "v|" + r + "|" + sl + "|num")
    fam(d["tr_den"], "t|" + r + "|den")
    fam(d["tr_num"], "t|" + r + "|num")
    fam(d["regular"], "x|" + r + "|regular")
    fam(d["regular"] & ~d["dn_ok"], "x|" + r + "|sem_dn")
    fam(d["sem_serie"], "x|" + r + "|sem_serie")
    return out


class TotaisA:
    """Totais por UPA de todas as chaves; covariância dos totais T (K × K) por Estrato/UPA."""

    def __init__(self, m: pd.DataFrame, fams: list[pd.Series]):
        w = m["w"].to_numpy(float)
        upa, uniq = pd.factorize(pd.MultiIndex.from_arrays([m["estrato"].astype(str), m["upa"].astype(str)]), sort=True)
        est, _ = pd.factorize(uniq.get_level_values(0), sort=True)
        todos = pd.concat([f.dropna() for f in fams])
        self.chaves = sorted(set(todos.unique()))
        self.idx = {k: i for i, k in enumerate(self.chaves)}
        J, K = len(uniq), len(self.chaves)
        S, sw2, n = np.zeros((J, K)), np.zeros(K), np.zeros(K)
        for f in fams:
            f = f.dropna()
            pos = f.index.to_numpy()
            kid = f.map(self.idx).to_numpy(int)
            np.add.at(S, (upa[pos], kid), w[pos])
            np.add.at(sw2, kid, w[pos] ** 2)
            np.add.at(n, kid, 1)
        self.T = S.sum(axis=0)
        self.nk = np.where(sw2 > 0, self.T ** 2 / np.where(sw2 > 0, sw2, 1), 0.0)
        self.n = n
        self.V, _ = variancia.variancia_linearizada(S, np.arange(J), est)
        self.J = J

    def t(self, k: str) -> float:
        return float(self.T[self.idx[k]]) if k in self.idx else 0.0

    def nkish(self, k: str) -> float:
        return float(self.nk[self.idx[k]]) if k in self.idx else 0.0

    def ep(self, grad: dict[str, float]) -> float:
        c = np.zeros(len(self.chaves))
        for k, g in grad.items():
            if k in self.idx:
                c[self.idx[k]] += g
        return float(np.sqrt(max(c @ self.V @ c, 0.0)))


def prop(t: TotaisA, pre: str) -> tuple[float, dict]:
    num, den = t.t(pre + "|num"), t.t(pre + "|den")
    p = num / den if den > 0 else np.nan
    return p, {pre + "|num": 1 / den, pre + "|den": -p / den} if den > 0 else {}


def dif(t: TotaisA, pre_n: str, pre_b: str) -> tuple[float, float, float, float, dict]:
    pn, gn = prop(t, pre_n)
    pb, gb = prop(t, pre_b)
    g = dict(gn)
    for k, v in gb.items():
        g[k] = g.get(k, 0) - v
    return pn, pb, pn - pb, t.ep(g), g


def linha(janela, medida, recorte, t, pre_n, pre_b, **extra) -> dict:
    pn, pb, d, ep, _ = dif(t, pre_n, pre_b)
    _, gn = prop(t, pre_n)
    _, gb = prop(t, pre_b)
    epn, epb = t.ep(gn), t.ep(gb)
    nkn, nkb = t.nkish(pre_n + "|den"), t.nkish(pre_b + "|den")
    pv = 2 * stats.norm.sf(abs(d) / ep) if ep > 0 else np.nan
    return {"janela": janela, "medida": medida, "recorte": recorte, "p_branca": pb, "p_negra": pn,
            "ep_branca": epb, "ep_negra": epn, "dif_negra_menos_branca": d, "ep": ep,
            "ic_inferior": d - Z95 * ep, "ic_superior": d + Z95 * ep, "p_valor": pv, "emd": FATOR_EMD * ep,
            "n_kish_branca": nkb, "n_kish_negra": nkn,
            "cv_branca": epb / pb if pb > 0 else np.inf, "cv_negra": epn / pn if pn > 0 else np.inf, **extra}


def dentro(t: TotaisA, janela: str, etapa: str) -> dict:
    """D_dentro = Σ_c (W_c/W)(p_Nc − p_Bc) nas células com as duas raças; R = D_dentro ÷ bruta (EP delta)."""
    cel = sorted({k.split("|")[3] for k in t.chaves if k.startswith(f"c|Negra|{etapa}|")})
    validas = [c for c in cel if t.t(f"c|Negra|{etapa}|{c}|den") > 0 and t.t(f"c|Branca|{etapa}|{c}|den") > 0]
    W = sum(t.t(f"c|Negra|{etapa}|{c}|den") for c in validas)
    W_tot = sum(t.t(f"c|Negra|{etapa}|{c}|den") for c in cel)
    a = {c: t.t(f"c|Negra|{etapa}|{c}|num") for c in validas}
    Wc = {c: t.t(f"c|Negra|{etapa}|{c}|den") for c in validas}
    b = {c: t.t(f"c|Branca|{etapa}|{c}|num") for c in validas}
    B = {c: t.t(f"c|Branca|{etapa}|{c}|den") for c in validas}
    D = sum(a.values()) / W - sum(Wc[c] * b[c] / (B[c] * W) for c in validas)
    gD = {}
    for c in validas:
        gD[f"c|Negra|{etapa}|{c}|num"] = 1 / W
        gD[f"c|Negra|{etapa}|{c}|den"] = (-D - b[c] / B[c]) / W
        gD[f"c|Branca|{etapa}|{c}|num"] = -(Wc[c] / W) / B[c]
        gD[f"c|Branca|{etapa}|{c}|den"] = (Wc[c] / W) * b[c] / B[c] ** 2
    _, _, d, ep_d, gd = dif(t, f"e|Negra|{etapa}", f"e|Branca|{etapa}")
    R = D / d
    gR = {k: v / d for k, v in gD.items()}
    for k, v in gd.items():
        gR[k] = gR.get(k, 0) - D * v / d ** 2
    ep_D, ep_R = t.ep(gD), t.ep(gR)
    lo_d, hi_d = d - Z95 * ep_d, d + Z95 * ep_d
    lo_R, hi_R = R - Z95 * ep_R, R + Z95 * ep_R
    if lo_d <= 0 <= hi_d:
        classe = "sem diferença bruta detectada"
    elif hi_R < 0.5:
        classe = "concentrado em rede/área"
    elif lo_R > 0.5:
        classe = "persiste dentro"
    else:
        classe = "indeterminado"
    return {"janela": janela, "etapa": etapa, "bruta": d, "ep_bruta": ep_d, "ic_bruta": [lo_d, hi_d],
            "dentro": D, "ep_dentro": ep_D, "ic_dentro": [D - Z95 * ep_D, D + Z95 * ep_D], "R": R, "ep_R": ep_R,
            "ic_R": [lo_R, hi_R], "celulas": len(cel), "celulas_validas": len(validas),
            "pct_negros_fora": 100 * (1 - W / W_tot), "classe": classe}


def regra_a(lin: list[dict], janela: str) -> dict:
    s = sorted([li for li in lin if li["janela"] == janela], key=lambda li: li["s"])
    for i, li in enumerate(s):
        if li["dif_negra_menos_branca"] > LIMIAR and li["ic_inferior"] > 0 and \
                any(x["dif_negra_menos_branca"] > LIMIAR for x in s[i + 1:]):
            sv = li["s"]
            classe = ("atraso se forma nos anos iniciais" if sv <= 5 else
                      "nos anos finais" if sv <= 9 else "no médio")
            return {"janela": janela, "serie_aparecimento": ROT_SERIE[sv], "s": sv, "classe": classe,
                    "publicavel_serie_decisiva": bool(li["publicavel"])}
    return {"janela": janela, "serie_aparecimento": None, "s": None, "classe": "não aparece",
            "publicavel_serie_decisiva": None}


def parte_a() -> tuple:
    series, etapas, dent, excl, sens = [], [], [], [], []
    regras, regras_v = [], []
    for jan, tris in JANELAS.items():
        m = micro(tris)
        d = variaveis(m)
        t = TotaisA(m, rotulos(m, d))
        print(f"{jan}: {len(m):,} pessoas 6–19, {t.J:,} UPAs, {len(t.chaves):,} chaves".replace(",", "."), flush=True)
        del m
        lin = []
        for sv in range(1, 13):
            li = linha(jan, "distorção 2+", ROT_SERIE[sv], t, f"s|Negra|{sv}", f"s|Branca|{sv}", s=sv)
            lin.append(li)
            sens.append(linha(jan, "distorção 2+ (idade V2009; exploratória)", ROT_SERIE[sv], t,
                              f"v|Negra|{sv}", f"v|Branca|{sv}", s=sv))
        for li in lin + sens[-12:]:
            li["publicavel"] = bool(precisao.publicavel(pd.Series([min(li["n_kish_branca"], li["n_kish_negra"])]),
                                                        pd.Series([max(li["cv_branca"], li["cv_negra"])]))[0])
        series += lin
        regras.append(regra_a(lin, jan))
        regras_v.append(regra_a(sens[-12:], jan))
        for et in ETAPAS:
            etapas.append(linha(jan, "distorção 2+", et, t, f"e|Negra|{et}", f"e|Branca|{et}", grupo="etapa"))
            for v in REDE.values():
                etapas.append(linha(jan, "distorção 2+", f"{et} · rede {v}", t, f"r|Negra|{et}|{v}",
                                    f"r|Branca|{et}|{v}", grupo="rede"))
            for v in AREA.values():
                etapas.append(linha(jan, "distorção 2+", f"{et} · {v}", t, f"a|Negra|{et}|{v}",
                                    f"a|Branca|{et}|{v}", grupo="área"))
            dent.append(dentro(t, jan, et))
        etapas.append(linha(jan, "transição EF→EM (15–17)", "frequenta EM ou EM completo | EF completo", t,
                            "t|Negra", "t|Branca", grupo="transição"))
        for r in RACAS:
            reg = t.t(f"x|{r}|regular")
            excl.append({"janela": jan, "raca": r, "pct_sem_data_nascimento": 100 * t.t(f"x|{r}|sem_dn") / reg,
                         "pct_sem_serie_valida": 100 * t.t(f"x|{r}|sem_serie") / reg})
    ser = pd.DataFrame(series)
    ser["p_valor_bh"] = multipletests(ser["p_valor"].to_numpy(), method="fdr_bh")[1]
    ser["familia"] = "EF3 A (24)"
    assert len(ser) == 24
    et = pd.DataFrame(etapas)
    et["publicavel"] = precisao.publicavel(et[["n_kish_branca", "n_kish_negra"]].min(axis=1),
                                           et[["cv_branca", "cv_negra"]].max(axis=1))
    return ser, regras, regras_v, et, pd.DataFrame(dent), pd.DataFrame(excl), pd.DataFrame(sens)


# ===================================================================================================== #
# Parte B — ecológica (2024)
# ===================================================================================================== #
COLS_CE = ["CO_ENTIDADE", "CO_UF", "CO_MUNICIPIO", "TP_DEPENDENCIA", "TP_LOCALIZACAO", "TP_SITUACAO_FUNCIONAMENTO",
           "QT_MAT_BAS", "QT_MAT_BAS_ND", "QT_MAT_BAS_BRANCA", "QT_MAT_BAS_PRETA", "QT_MAT_BAS_PARDA",
           "QT_MAT_BAS_AMARELA", "QT_MAT_BAS_INDIGENA", "QT_MAT_FUND_AF", "QT_MAT_MED"]
INDICADORES = {"tx_rend_escolas_2024.zip": ("tx_rend_escolas_2024/tx_rend_escolas_2024.xlsx",
                                            {"1_CAT_FUN_AF": "aprovação AF", "2_CAT_FUN_AF": "reprovação AF",
                                             "3_CAT_FUN_AF": "abandono AF", "1_CAT_MED": "aprovação EM",
                                             "2_CAT_MED": "reprovação EM", "3_CAT_MED": "abandono EM"}),
               "TDI_2024_ESCOLAS.zip": ("TDI_2024_ESCOLAS/TDI_ESCOLAS_2024.xlsx",
                                        {"FUN_AF_CAT_0": "TDI AF", "MED_CAT_0": "TDI EM"})}
DESFECHOS = ["reprovação", "abandono", "TDI"]
ETAPAS_B = {"anos finais": ("AF", "QT_MAT_FUND_AF"), "médio": ("EM", "QT_MAT_MED")}


def censo_escolar_2024() -> pd.DataFrame:
    z = zipfile.ZipFile(INEP / "microdados_censo_escolar_2024.zip")
    nome = next(n for n in z.namelist() if n.lower().endswith("microdados_ed_basica_2024.csv"))
    return pd.read_csv(io.TextIOWrapper(z.open(nome), encoding="latin-1"), sep=";", usecols=COLS_CE,
                       low_memory=False)


def indicadores_inep() -> pd.DataFrame:
    partes = []
    for arq, (nome, cols) in INDICADORES.items():
        with zipfile.ZipFile(INEP / arq) as zf:
            ws = load_workbook(io.BytesIO(zf.read(nome)), read_only=True).worksheets[0]
            linhas = ws.iter_rows(values_only=True)
            for _ in range(8):
                next(linhas)
            cab = list(next(linhas))
            pos = [cab.index("CO_ENTIDADE")] + [cab.index(c) for c in cols]
            dados = [[r[i] for i in pos] for r in linhas if r and isinstance(r[pos[0]], (int, float))]
        df = pd.DataFrame(dados, columns=["CO_ENTIDADE"] + list(cols.values()))
        for c in cols.values():
            df[c] = pd.to_numeric(df[c], errors="coerce")  # "--" → NaN
        partes.append(df.set_index("CO_ENTIDADE"))
    return partes[0].join(partes[1], how="outer").reset_index()


def escolas() -> pd.DataFrame:
    ce = censo_escolar_2024()
    ce = ce[ce["TP_SITUACAO_FUNCIONAMENTO"] == 1].copy()
    racas = ["QT_MAT_BAS_BRANCA", "QT_MAT_BAS_PRETA", "QT_MAT_BAS_PARDA", "QT_MAT_BAS_AMARELA", "QT_MAT_BAS_INDIGENA"]
    ce[racas + ["QT_MAT_BAS_ND", "QT_MAT_BAS"]] = ce[racas + ["QT_MAT_BAS_ND", "QT_MAT_BAS"]].fillna(0)
    ce["decl"] = ce[racas].sum(axis=1)
    ce["pct_decl"] = np.where(ce["QT_MAT_BAS"] > 0, ce["decl"] / ce["QT_MAT_BAS"], np.nan)
    ce["pct_negra"] = np.where(ce["decl"] > 0, (ce["QT_MAT_BAS_PRETA"] + ce["QT_MAT_BAS_PARDA"]) / ce["decl"], np.nan)
    ce["x"] = 10 * ce["pct_negra"]  # unidades de 10 p.p.
    ind = indicadores_inep()
    return ce.merge(ind, on="CO_ENTIDADE", how="left")


def amostra(e: pd.DataFrame, etapa: str, desfecho: str, filtro: float | None) -> pd.DataFrame:
    suf, mat = ETAPAS_B[etapa]
    y = f"{desfecho} {suf}"
    s = e[(e[mat] >= 30) & e[y].notna() & e["x"].notna()]
    if filtro is not None:
        s = s[s["pct_decl"] >= filtro]
    return s.assign(y=s[y], w=s[mat].astype(float),
                    fe_mun=s["CO_MUNICIPIO"].astype(str),
                    fe_mrl=s["CO_MUNICIPIO"].astype(str) + "|" + s["TP_DEPENDENCIA"].astype(str) + "|" +
                    s["TP_LOCALIZACAO"].astype(str))


def beta_within(s: pd.DataFrame, fe: str | None) -> dict:
    """WLS de y em x com efeito fixo absorvido (média ponderada no grupo); EP CR1 por município, k com as dummies."""
    y, x, w = s["y"].to_numpy(float), s["x"].to_numpy(float), s["w"].to_numpy(float)
    if fe is None:
        g, ng = np.zeros(len(s), int), 1
    else:
        g, u = pd.factorize(s[fe])
        ng = len(u)
    sw = np.bincount(g, w)
    xt = x - (np.bincount(g, w * x) / sw)[g]
    yt = y - (np.bincount(g, w * y) / sw)[g]
    sxx = float(np.sum(w * xt * xt))
    b = float(np.sum(w * xt * yt) / sxx)
    e = yt - b * xt
    cl, ucl = pd.factorize(s["CO_MUNICIPIO"])
    G, n, k = len(ucl), len(s), ng + 1
    sc = np.bincount(cl, w * xt * e)
    v = float(np.sum(sc ** 2) / sxx ** 2) * G / (G - 1) * (n - 1) / (n - k)
    ep = float(np.sqrt(v))
    return {"beta": b, "ep": ep, "ic_inferior": b - Z95 * ep, "ic_superior": b + Z95 * ep,
            "p_valor": 2 * stats.norm.sf(abs(b) / ep), "emd": FATOR_EMD * ep, "escolas": n, "municipios": G,
            "grupos_ef": ng if fe else 0}


def parte_b(e: pd.DataFrame) -> tuple[pd.DataFrame, list, pd.DataFrame]:
    lin = []
    for filtro, rot in ((0.5, "principal (≥ 50% declaradas)"), (None, "sem filtro de declaração"),
                        (0.8, "≥ 80% declaradas")):
        for etapa in ETAPAS_B:
            for desf in DESFECHOS + ["aprovação"]:
                s = amostra(e, etapa, desf, filtro)
                for esp, fe in (("b1", None), ("b2", "fe_mun"), ("b3", "fe_mrl")):
                    lin.append({"amostra": rot, "etapa": etapa, "desfecho": desf, "especificacao": esp,
                                "media_y": float(np.average(s["y"], weights=s["w"])),
                                "media_pct_negra": float(np.average(s["pct_negra"], weights=s["w"])),
                                **beta_within(s, fe)})
    b = pd.DataFrame(lin)
    conf = (b["amostra"] == "principal (≥ 50% declaradas)") & b["desfecho"].isin(DESFECHOS)
    b["familia"] = np.where(conf, "EF3 B (18)", np.where(b["desfecho"] == "aprovação", "descritiva",
                                                        "exploratória (filtro)"))
    b["p_valor_bh"] = np.nan
    b.loc[conf, "p_valor_bh"] = multipletests(b.loc[conf, "p_valor"].to_numpy(), method="fdr_bh")[1]
    assert conf.sum() == 18
    regras = []
    for (rot, etapa, desf), g in b[b["desfecho"].isin(DESFECHOS)].groupby(["amostra", "etapa", "desfecho"], sort=False):
        b1, b2 = g.set_index("especificacao").loc["b1"], g.set_index("especificacao").loc["b2"]
        if b2["ic_inferior"] > 0:
            classe = "dentro do município"
        elif b1["ic_inferior"] > 0 and b2["ic_inferior"] <= 0 <= b2["ic_superior"]:
            classe = "entre municípios"
        else:
            classe = "sem associação detectada"
        regras.append({"amostra": rot, "etapa": etapa, "desfecho": desf, "classe": classe,
                       "b2_negativo_ic_exclui_0": bool(b2["ic_superior"] < 0)})
    # qualidade do campo na amostra analítica e correlação % não declarada × % negra
    qual = []
    for etapa, (suf, mat) in ETAPAS_B.items():
        s = e[(e[mat] >= 30) & e["QT_MAT_BAS"].gt(0)]
        s50 = s[s["pct_decl"] >= 0.5]
        ok = s["pct_negra"].notna()
        qual.append({"etapa": etapa, "escolas_com_30+": len(s), "escolas_filtro_50": len(s50),
                     "pct_escolas_filtro_50": 100 * len(s50) / len(s),
                     "pct_nd_matriculas_todas": 100 * s["QT_MAT_BAS_ND"].sum() / s["QT_MAT_BAS"].sum(),
                     "pct_nd_matriculas_filtro_50": 100 * s50["QT_MAT_BAS_ND"].sum() / s50["QT_MAT_BAS"].sum(),
                     "corr_pct_nd_pct_negra": float(np.corrcoef(1 - s.loc[ok, "pct_decl"], s.loc[ok, "pct_negra"])[0, 1])})
    return b, regras, pd.DataFrame(qual)


def nd_por_uf(e: pd.DataFrame) -> pd.DataFrame:
    """% de matrículas sem cor/raça por UF, escolas em atividade com matrícula (para a verificação em DuckDB)."""
    s = e[e["QT_MAT_BAS"] > 0]
    g = s.groupby("CO_UF")[["QT_MAT_BAS_ND", "QT_MAT_BAS"]].sum()
    return (100 * g["QT_MAT_BAS_ND"] / g["QT_MAT_BAS"]).rename("pct_nd").reset_index()


# ===================================================================================================== #
def main() -> None:
    P = SAIDA / "r8_f5_ef3_"
    ser, regras, regras_v, et, dent, excl, sens = parte_a()
    ser.to_csv(f"{P}series.csv", index=False)
    et.to_csv(f"{P}etapas.csv", index=False)
    dent.to_csv(f"{P}dentro.csv", index=False)
    excl.to_csv(f"{P}exclusoes.csv", index=False)
    sens.to_csv(f"{P}series_v2009_exploratoria.csv", index=False)
    print("parte A ok", flush=True)

    e = escolas()
    b, regras_b, qual = parte_b(e)
    b.to_csv(f"{P}ecologico.csv", index=False)
    qual.to_csv(f"{P}ecologico_qualidade.csv", index=False)
    nd_por_uf(e).to_csv(f"{P}nd_uf.csv", index=False)

    h1 = {r["janela"]: ("não refutada" if r["s"] is not None and r["s"] <= 5 else "refutada") for r in regras}
    h2 = {r["janela"]: ("não refutada" if r["s"] is not None and 6 <= r["s"] <= 9 else "refutada") for r in regras}
    h3 = {f"{d['janela']} {d['etapa']}": ("refutada" if d["classe"] == "persiste dentro" else
                                         "não refutada" if d["classe"] == "concentrado em rede/área" else d["classe"])
          for d in dent.to_dict("records")}
    princ = [r for r in regras_b if r["amostra"] == "principal (≥ 50% declaradas)"]
    h4 = "não refutada" if any(r["classe"] == "dentro do município" for r in princ) else "refutada"
    dec = {"regra_A": regras, "regra_A_v2009_exploratoria": regras_v, "H1": h1, "H2": h2,
           "regra_A_dentro": dent.to_dict("records"), "H3": h3, "regra_B": regras_b,
           "H4": f"{h4} ({sum(r['classe'] == 'dentro do município' for r in princ)} de 6 'dentro do município')"}
    (SAIDA / "r8_f5_ef3_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=2, default=float),
                                                  encoding="utf-8")
    print(json.dumps({k: dec[k] for k in ("regra_A", "H1", "H2", "H3", "H4")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
