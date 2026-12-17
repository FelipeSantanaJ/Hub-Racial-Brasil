"""IR5 — correção do topo pelo IRPF por grande região (M1), F1.

Para cada região e ano com centis do IRPF por UF (AC 2022–2024; Tabela IV/RB3): a distribuição do IRPF da região é a
soma das distribuições das suas UFs (cada UF interpolada como no IR1, `DistIR`); a correção do IR1 (`corrigir`, junção
endógena, replace) é feita só com os adultos da PNADC residentes na região. S0 da região: composição racial do 0,1%
mais rico dela; com n < 100, empilha 2022–2024; se ainda < 100, usa o S0 nacional do ano (ficha §5).
S3a/S3b (Desvio IR5-2): composição da faixa acima de R$ 1,2 mi do painel do IRPF na própria região, exercício 2026,
fixa nos anos (`ir5_s3_f1`); o Brasil usa o S3 nacional do IR1. Sensibilidade descritiva; decisões só em S0.
Rao–Wu, 500 réplicas, correção refeita; o Brasil corrigido entra em cada réplica para a diferença pareada.

Validação (ficha §8) antes de qualquer número por raça: soma das UFs (com o exterior) = Brasil na Tabela IV —
pessoas e RB3 totais, e pessoas e RB3 acima de cada limite de colchete do Brasil do c50 para cima — ±0,5%. Se falhar, sai
com código 1.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

from src.auditoria import ir1_f3_bfm as bfm
from src.auditoria.ir1_f2_pnadc import AUD, B_REP, RAIZ, carregar

ANOS = (2022, 2023, 2024)
REGIOES = {1: "Norte", 2: "Nordeste", 3: "Sudeste", 4: "Sul", 5: "Centro-Oeste"}
UF_REG = {**dict.fromkeys(["RO", "AC", "AM", "RR", "PA", "AP", "TO"], 1),
          **dict.fromkeys(["MA", "PI", "CE", "RN", "PB", "PE", "AL", "SE", "BA"], 2),
          **dict.fromkeys(["MG", "ES", "RJ", "SP"], 3), **dict.fromkeys(["PR", "SC", "RS"], 4),
          **dict.fromkeys(["MS", "MT", "GO", "DF"], 5)}
TOL = 0.005
K_TOPO = 116                 # Desvio IR5-1 (aprovado 12/12/2026): dm9–dm10 (0,02% do topo) com tolerância própria
TOL_TOPO_PES, TOL_TOPO_RB3 = 0.05, 0.01
UFD = None


def _uf() -> pd.DataFrame:
    global UFD
    if UFD is None:
        UFD = pd.read_parquet(RAIZ / "data/raw/externos/parquet/irpf_centis_uf.parquet")
    return UFD


def colchetes_uf(ac: int, uf: str) -> pd.DataFrame:
    _, c_lim, c_soma = bfm.MEDIDAS["M1"][:3]
    d = _uf()
    d = d[(d.ac == ac) & (d.uf == uf)]
    p = d.pivot_table(index=["nivel", "ordem"], columns="coluna", values="valor")
    b = pd.concat([p.loc["c"].loc[1:99], p.loc["m"].loc[1:9], p.loc["dm"].loc[1:10]], ignore_index=True)
    return pd.DataFrame({"n": b[bfm.QTD], "soma": b[c_soma], "lim": b[c_lim], "dep": np.nan, "conj": np.nan})


class Mistura:
    """Soma de distribuições do IRPF (mesma interface usada por `corrigir`: y, m, acima, sinteticos)."""

    def __init__(self, partes):
        y = np.concatenate([p.y for p in partes])
        m = np.concatenate([p.m for p in partes])
        o = np.argsort(y, kind="stable")
        self.y, self.m = y[o], m[o]
        self.acima_cum = np.cumsum(self.m[::-1])[::-1]
        self.renda_cum = np.cumsum((self.y * self.m)[::-1])[::-1]

    acima = bfm.DistIR.acima
    sinteticos = bfm.DistIR.sinteticos


def dist_ufs(ac):
    ufs = sorted(_uf().loc[_uf().ac == ac, "uf"].unique())
    return {uf: bfm.DistIR(colchetes_uf(ac, uf)) for uf in ufs}, {uf: colchetes_uf(ac, uf) for uf in ufs}


def validar(ac, dists, cols) -> list[dict]:
    br = bfm.colchetes(ac, "M1")
    tot = Mistura(list(dists.values()))
    linhas = [{"ano": ac, "teste": "pessoas, total", "uf_soma": sum(c.n.sum() for c in cols.values()), "brasil": br.n.sum()},
              {"ano": ac, "teste": "RB3, total", "uf_soma": sum(c.soma.sum() for c in cols.values()), "brasil": br.soma.sum()}]
    n = br.n.to_numpy(float)
    acima_br = np.cumsum(n[::-1])[::-1]
    renda_br = np.cumsum(br.soma.to_numpy(float)[::-1])[::-1]
    for k in range(50, len(br)):                     # pessoas acima do limite do colchete k−1 do Brasil (c50 em diante)
        lim = br.lim.iloc[k - 1]
        linhas.append({"ano": ac, "teste": f"pessoas acima do colchete {k}", "uf_soma": float(tot.acima(lim)),
                       "brasil": acima_br[k]})
        i = np.searchsorted(tot.y, lim, side="right")
        linhas.append({"ano": ac, "teste": f"RB3 acima do colchete {k}",
                       "uf_soma": float(tot.renda_cum[i]) if i < len(tot.y) else 0.0, "brasil": renda_br[k]})
    for x in linhas:
        x["dif_pct"] = 100 * (x["uf_soma"] / x["brasil"] - 1)
        k = int(x["teste"].rsplit(" ", 1)[1]) if "colchete" in x["teste"] else 0
        tol = TOL if k < K_TOPO else (TOL_TOPO_PES if x["teste"].startswith("pessoas") else TOL_TOPO_RB3)
        x["tol_pct"] = 100 * tol
        x["ok"] = abs(x["dif_pct"]) <= 100 * tol
    return linhas


def preparar_ano(ano):
    d = carregar(ano)
    y, w, rc, A, cod = bfm.preparar(ano, "M1", d)
    u = d[d.adulto]
    o = np.argsort(u.y_m1.to_numpy(), kind="stable")
    reg = u.uf.astype(str).str[0].astype(int).to_numpy()[o]
    return y, w, rc, A, cod, reg


def main() -> int:
    so_val = "--so-validacao" in sys.argv
    val, dados = [], {}
    for ac in ANOS:
        dists, cols = dist_ufs(ac)
        val += validar(ac, dists, cols)
        dados[ac] = dists
    vd = pd.DataFrame(val)
    vd.to_csv(AUD / "ir5_validacao.csv", index=False, float_format="%.4f")
    print(vd.groupby(["ano"]).agg(pior=("dif_pct", lambda s: s.abs().max()), fora=("ok", lambda s: (~s).sum())))
    print(vd[~vd.ok].to_string(index=False))
    ok = bool(vd.ok.all())
    print("validação IR5:", "PASSA" if ok else "FALHA")
    if so_val or not ok:
        return 0 if ok else 1
    return rodar(dados)


def composicao_s3_regiao() -> dict:
    d = pd.read_csv(AUD / "ir5_s3_f1_composicao.csv").set_index(["regiao", "S"])
    return {(r, S): d.loc[(nome, S), ["branca", "negra", "outra"]].to_numpy(float)
            for r, nome in REGIOES.items() for S in ("S3a", "S3b")}


def rodar(dados) -> int:
    s3 = composicao_s3_regiao()
    prep = {ac: preparar_ano(ac) for ac in ANOS}
    # S0 por região: n do 0,1% mais rico; empilhamento 2022–2024; nacional se ainda < 100
    comp, regra = {}, {}
    for r in REGIOES:
        soma, ntot, ns = np.zeros(3), 0, {}
        for ac in ANOS:
            y, w, rc, A, cod, reg = prep[ac]
            m = reg == r
            c, n = bfm.topo_racial(y[m], w[m], rc[m])
            soma += c / w[m].sum()
            ntot += n
            ns[ac] = n
        for ac in ANOS:
            if ns[ac] >= 100:
                comp[r, ac], regra[r, ac] = None, f"próprio (n={ns[ac]})"
            elif ntot >= 100:
                comp[r, ac], regra[r, ac] = soma / soma.sum(), f"empilhado 2022–2024 (n={ntot})"
            else:
                comp[r, ac], regra[r, ac] = "nacional", f"nacional (n empilhado={ntot})"
    linhas = []
    for ac in ANOS:
        y, w, rc, A, cod, reg = prep[ac]
        ir_br = bfm.DistIR(bfm.colchetes(ac, "M1"))
        ir_reg = {r: Mistura([dd for uf, dd in dados[ac].items() if UF_REG.get(uf) == r]) for r in REGIOES}
        c0 = {}
        for rep in range(B_REP + 1):
            wr = w if rep == 0 else w * A[rep - 1, cod]
            linha = {"ano": ac, "rep": rep}
            try:
                cb = bfm.corrigir(y, wr, rc, ir_br, bfm.LIMITE[ac])
            except ValueError:
                cb = bfm.corrigir(y, wr, rc, ir_br, bfm.LIMITE[ac], y_reserva=c0["BR"]["y_junc"])
            c0.setdefault("BR", cb)
            linha["BR_sem"] = bfm.hiato(y, wr, rc)
            for S in bfm.CENARIOS:
                linha[f"BR_{S}"] = bfm.hiato(*bfm.combinado(y, rc, cb, S))
            for r in REGIOES:
                m = reg == r
                cf = comp[r, ac]
                if isinstance(cf, str):
                    cf = cb["comp_s0"]
                yy, ww, rr = y[m], wr[m], rc[m]
                try:
                    c = bfm.corrigir(yy, ww, rr, ir_reg[r], bfm.LIMITE[ac], comp_fixa=cf)
                except ValueError:
                    c = bfm.corrigir(yy, ww, rr, ir_reg[r], bfm.LIMITE[ac], y_reserva=c0[r]["y_junc"], comp_fixa=cf)
                c0.setdefault(r, c)
                linha[f"{r}_sem"] = bfm.hiato(yy, ww, rr)
                for S in ("S0", "S1", "S2"):
                    linha[f"{r}_{S}"] = bfm.hiato(*bfm.combinado(yy, rr, c, S))
                for S in ("S3a", "S3b"):     # composição da região, não a nacional que `combinado` usaria
                    linha[f"{r}_{S}"] = bfm.hiato(*bfm.combinado(yy, rr, {**c, "comp_s0": s3[r, S]}, "S0"))
                if rep == 0:
                    linha[f"{r}_p_junc"] = c["p_junc"]
                    linha[f"{r}_branca_s0"] = 100 * c["comp_s0"][0]
            linhas.append(linha)
            if rep % 100 == 0:
                print(f"{ac}: réplica {rep}", flush=True)
    rp = pd.DataFrame(linhas)
    res = []
    for ac in ANOS:
        x = rp[rp.ano == ac]
        for g in ["BR"] + list(REGIOES):
            nome = "Brasil" if g == "BR" else REGIOES[g]
            for S in bfm.CENARIOS:
                v = (x[f"{g}_{S}"] - x[f"{g}_sem"]).to_numpy()
                dv = v - (x[f"BR_{S}"] - x["BR_sem"]).to_numpy()
                for med, vv in (("hiato_sem", x[f"{g}_sem"].to_numpy()), ("hiato_corrigido", x[f"{g}_{S}"].to_numpy()),
                                ("delta", v), ("delta_menos_brasil", dv)):
                    if med == "hiato_sem" and S != "S0":
                        continue
                    if g == "BR" and med == "delta_menos_brasil":
                        continue
                    ep = float(np.std(vv[1:], ddof=1))
                    res.append({"ano": ac, "regiao": nome, "S": S, "medida": med, "estimativa": vv[0], "ep": ep,
                                "ic_inf": vv[0] - 1.96 * ep, "ic_sup": vv[0] + 1.96 * ep,
                                "s0_regra": regra.get((g, ac), "") if g != "BR" else "",
                                "p_junc": x[f"{g}_p_junc"].iloc[0] if g != "BR" else np.nan,
                                "branca_topo_s0": x[f"{g}_branca_s0"].iloc[0] if g != "BR" else np.nan})
        # H2: menor Δ entre Sul e Sudeste − maior Δ entre Norte e Nordeste
        for S in ("S0", "S3a", "S3b"):
            dS = {r: (x[f"{r}_{S}"] - x[f"{r}_sem"]).to_numpy() for r in REGIOES}
            h2 = np.minimum(dS[3], dS[4]) - np.maximum(dS[1], dS[2])
            ep = float(np.std(h2[1:], ddof=1))
            res.append({"ano": ac, "regiao": "Sul/Sudeste − Norte/Nordeste", "S": S,
                        "medida": "h2_min_SSE_menos_max_NNE", "estimativa": h2[0], "ep": ep,
                        "ic_inf": h2[0] - 1.96 * ep, "ic_sup": h2[0] + 1.96 * ep})
    res = pd.DataFrame(res)
    m = (res.S == "S0") & (res.medida == "delta")
    q = bfm_bh(2 * norm.sf(np.abs(res.loc[m, "estimativa"] / res.loc[m, "ep"])))
    res.loc[m, "q"] = q
    mexe = (q < 0.05) & (res.loc[m, "estimativa"].abs() >= 2)
    nao = (res.loc[m, "ic_inf"] >= -2) & (res.loc[m, "ic_sup"] <= 2)
    res.loc[m, "decisao"] = np.where(mexe, "mexe", np.where(nao, "não mexe", "inconclusivo"))
    m = (res.S == "S0") & (res.medida == "delta_menos_brasil")
    dentro = (res.loc[m, "ic_inf"] >= -10) & (res.loc[m, "ic_sup"] <= 10)
    fora = (res.loc[m, "ic_inf"] > 10) | (res.loc[m, "ic_sup"] < -10)
    res.loc[m, "decisao"] = np.where(dentro, "parecido (±10)", np.where(fora, "diferente", "inconclusivo"))
    res.to_csv(AUD / "ir5_resultados.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 250)
    print(res[res.S == "S0"].round(2).to_string(index=False))
    return 0


def bfm_bh(p):
    from src.auditoria.ir3_ir4_topo import bh
    return bh(np.asarray(p))


if __name__ == "__main__":
    sys.exit(main())
