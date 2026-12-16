"""IR3 (alíquota efetiva de IRPF por raça) e IR4 (trabalho × capital no Δ do IR1), F1.

Ambos usam a PNADC corrigida do IR1 (M1, adultos 18+, Tabela IV/RB3, unidade titular, S0/S1/S2; S3a/S3b pelos Desvios IR3-2/IR4-2) e curvas por posto
da população adulta tiradas dos colchetes do IRPF (c1–c99, m1–m9, dm1–dm10):
  t(p) = Imposto Devido ÷ RB3 do colchete (IR3);  c(p) = renda de capital ÷ RB3 do colchete (IR4),
interpoladas linearmente entre os pontos médios dos colchetes no posto; abaixo do primeiro colchete, 0; acima do
último ponto médio, o valor do dm10. Rao–Wu (500 réplicas, mesma semente do IR1), correção refeita em cada réplica.

Validações (fichas, §8, com os Desvios IR3-1 (a) e IR4-1 (a) aprovados em 12/12/2026), antes de qualquer número
por raça; se falhar, sai com código 1:
  IR3: alíquota efetiva agregada dos declarantes reconstruída (Σ imposto ÷ Σ renda acima do posto de entrada do
       IRPF) × a da Tabela IV (Σ Imposto Devido ÷ Σ RB3), ±0,5 p.p.; a falta de imposto em nível vai na ressalva;
  IR4: c(p) = capital ÷ soma das partes da RB3 (não ÷ RB3); soma das partes × RB3 do c50 para cima, ±2%, exigida em
       2017–2019; em 2022–2024 a diferença é declarada (a Receita não publica o que mudou).
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

from src.auditoria import ir1_f3_bfm as bfm
from src.auditoria.ir1_f2_pnadc import ANOS, AUD, B_REP, carregar

IMP = "Imposto Devido"
TRIB = "Rendimentos Tributaveis | "
EXC = "Rendimentos Sujeitos a Tributacao Exclusiva/Definitiva | "
ISE = "Rendimentos Isentos | "
SOCIO = ISE + "Rendim. Socio/Titular ME/EPP Opt SIMPLES"
CAPITAL = [ISE + "Lucros e dividendos", EXC + "Rendimentos de Aplicacoes Financeiras",
           EXC + "Ganhos de Capital na Alienacao de Bens/Direitos", EXC + "Ganhos Liquidos em Renda Variavel",
           EXC + "Juros sobre Capital Proprio", SOCIO]          # lista fechada na ficha IR4, §5
# componentes da RB3 (definição da Receita na Tabela IV) para a validação do IR4
RB3_PARTES = [TRIB + c for c in ("Rendimentos recebidos de Pessoa Juridica pelo Titular",
                                 "Rendimentos recebidos de Pessoa Juridica pelos Dependentes",
                                 "Rendimentos recebidos de Pessoa Fisica/Exterior - Alugueis",
                                 "Rendimentos recebidos de Pessoa Fisica/Exterior - Outros",
                                 "Resultado Tributavel da Atividade Rural", "Outros Rendimentos Tributaveis")] + \
             [EXC + c for c in ("13o salario", "Rendimentos de Aplicacoes Financeiras",
                                "Ganhos de Capital na Alienacao de Bens/Direitos", "Participacao nos Lucros ou Resultados",
                                "Rendimentos Recebidos Acumuladamente", "Ganhos Liquidos em Renda Variavel",
                                "Juros sobre Capital Proprio", "Outros")] + \
             [ISE + c for c in ("Lucros e dividendos", "Rendim. Socio/Titular ME/EPP Opt SIMPLES",
                                "Parcela isenta de aposentadoria etc", "Pensao, proventos de aposentadoria etc",
                                "Rendimentos de Caderneta de Poupanca etc",
                                "Incorporacao de Reservas de Capital/Bonificacoes em Acoes",
                                "Parcela isenta da Atividade Rural")]
TOL_IR3_PP, TOL_IR4, C_VAL = 0.5, 0.02, 49   # C_VAL: índice do c50
ANO_DECLARADO = 2022                         # IR4: de 2022 em diante a diferença é só declarada


def colchetes_ext(ac: int) -> pd.DataFrame:
    d = bfm._ir()
    d = d[(d.ac == ac) & (d.tabela == "IV")]
    p = d.pivot_table(index=["nivel", "ordem"], columns="coluna", values="valor")
    b = pd.concat([p.loc["c"].loc[1:99], p.loc["m"].loc[1:9], p.loc["dm"].loc[1:10]], ignore_index=True)
    return b


class Curvas:
    """t(p) e c(p) no posto da população adulta (N)."""

    def __init__(self, b: pd.DataFrame, N: float):
        n = b[bfm.QTD].to_numpy(float)
        S = b["RB3 | Soma de RB3 do Centil"].to_numpy(float)
        D = n.sum()
        vtop = np.append(np.cumsum(n[::-1])[::-1], 0) / D
        self.pm = 1 - (vtop[:-1] + vtop[1:]) / 2 * D / N          # posto do ponto médio de cada colchete
        self.lo = 1 - vtop[:-1] * D / N                          # início de cada colchete
        ok = S > 0
        cap = b[CAPITAL].sum(axis=1).to_numpy(float)
        socio = b[SOCIO].to_numpy(float)
        P = b[RB3_PARTES].sum(axis=1).to_numpy(float)
        okp = P > 0
        self.t = np.where(ok, b[IMP].to_numpy(float) / np.where(ok, S, 1), 0.0)
        self.c = np.where(okp, cap / np.where(okp, P, 1), 0.0)                 # Desvio IR4-1 (a)
        self.c_sem_socio = np.where(okp, (cap - socio) / np.where(okp, P, 1), 0.0)
        self.imposto_total = float(b[IMP].sum())
        self.aliq_tabela = 100 * self.imposto_total / float(S.sum())          # Desvio IR3-1 (a)
        self.check_rb3 = np.where(ok, P / np.where(ok, S, 1) - 1, np.nan)

    def em(self, p, v, degrau=False):
        if degrau:
            k = np.searchsorted(self.lo, p, side="right") - 1
            return np.where(k >= 0, v[np.clip(k, 0, len(v) - 1)], 0.0)
        return np.where(p < self.lo[0], 0.0, np.interp(p, self.pm, v))


def posto(Y, W):
    o = np.argsort(Y, kind="stable")
    cw = np.cumsum(W[o])
    p = np.empty_like(Y)
    p[o] = (cw - W[o] / 2) / cw[-1]
    return p


def medidas(Y, W, R, acima, cv: Curvas, h_sem, degrau=False):
    """Métricas do IR3 e do IR4 numa amostra combinada (corrigida ou não)."""
    p = posto(Y, W)
    t = cv.em(p, cv.t, degrau)
    out = {}
    for k, r in (("branca", 0), ("negra", 1)):
        m = R == r
        out[f"aliq_{k}"] = 100 * np.sum((t * Y * W)[m]) / np.sum((Y * W)[m])
        mt = m & (p > 0.99)
        out[f"aliq_top1_{k}"] = 100 * np.sum((t * Y * W)[mt]) / max(np.sum((Y * W)[mt]), 1e-9)
    h_pre = bfm.hiato(Y, W, R)
    out["hiato_pre"] = h_pre
    out["hiato_pos"] = bfm.hiato(Y * (1 - t), W, R)
    out["delta_ir"] = out["hiato_pos"] - h_pre
    t99 = float(cv.em(np.array([0.99]), cv.t, degrau)[0])
    t_cf = np.where(p > 0.99, np.maximum(t, t99), t)
    out["delta_h2"] = bfm.hiato(Y * (1 - t_cf), W, R) - out["hiato_pos"]
    out["ir_total"] = float(np.sum(t * Y * W))
    d = p >= cv.lo[0]
    out["aliq_declarantes"] = 100 * out["ir_total"] / float(np.sum((Y * W)[d]))
    for nome, cc in (("", cv.c), ("_socio_trab", cv.c_sem_socio)):
        c = np.where(acima, cv.em(p, cc), 0.0)
        out[f"delta_cap{nome}"] = h_pre - bfm.hiato(Y * (1 - c), W, R)
        out[f"frac_cap{nome}"] = 100 * out[f"delta_cap{nome}"] / (h_pre - h_sem) if h_sem is not None else np.nan
    return out


def amostra(y, wr, rc, c, S):
    Y, W, R = bfm.combinado(y, rc, c, S)
    acima = np.zeros(len(Y), bool)
    i0 = np.searchsorted(y, c["y_junc"])
    acima[i0:len(y)] = True
    acima[len(y):] = True
    return Y, W, R, acima


def rodar_ano(ano, nrep=B_REP):
    d = carregar(ano)
    y, w, rc, A, cod = bfm.preparar(ano, "M1", d)
    if bfm.topo_racial(y, w, rc)[1] < 100:
        raise ValueError(f"{ano}: 0,1% mais rico com n < 100 (empilhamento não implementado aqui)")
    ir = bfm.DistIR(bfm.colchetes(ano, "M1"))
    b = colchetes_ext(ano)
    cv = Curvas(b, w.sum())
    reps, val = [], {}
    for r in range(nrep + 1):
        wr = w if r == 0 else w * A[r - 1, cod]
        try:
            c = bfm.corrigir(y, wr, rc, ir, bfm.LIMITE[ano])
        except ValueError:
            c = bfm.corrigir(y, wr, rc, ir, bfm.LIMITE[ano], y_reserva=c0["y_junc"])
        if r == 0:
            c0 = c
        h_sem = bfm.hiato(y, wr, rc)
        linha = {"rep": r}
        for S in bfm.CENARIOS:  # Desvios IR3-2/IR4-2: + S3a/S3b
            for k, v in medidas(*amostra(y, wr, rc, c, S), cv, h_sem).items():
                linha[f"{S}_{k}"] = v
        if r == 0:
            Y, W, R, ac = amostra(y, wr, rc, c, "S0")
            val["ir_total_reconstruido"] = linha["S0_ir_total"]
            val["ir_total_tabela"] = cv.imposto_total
            val["aliq_reconstruida"] = linha["S0_aliq_declarantes"]
            val["aliq_tabela"] = cv.aliq_tabela
            ch = cv.check_rb3[C_VAL:]
            val["rb3_c50_pior_desvio_pct"] = float(np.nanmax(np.abs(ch)) * 100)
            val["rb3_c50_desvio_mediano_pct"] = float(np.nanmedian(ch) * 100)
            val["rb3_c50_colchetes_fora"] = int(np.sum(np.abs(ch) > TOL_IR4))
            sens = {f"degrau_{k}": v for k, v in medidas(Y, W, R, ac, cv, h_sem, degrau=True).items()}
            sem = medidas(y, wr, rc, np.zeros(len(y), bool), cv, None)
            sens.update({f"sem_correcao_{k}": v for k, v in sem.items()})
        reps.append(linha)
    print(f"{ano}: feito", flush=True)
    return pd.DataFrame(reps), val, sens


def resumo(reps: dict, col: str, anos) -> pd.DataFrame:
    linhas = []
    for ano in anos:
        v = reps[ano][col].to_numpy()
        linhas.append({"ano": ano, "estimativa": v[0], "ep": float(np.std(v[1:], ddof=1))})
    return pd.DataFrame(linhas)


def bh(p):
    p = np.asarray(p)
    o = np.argsort(p)
    q = np.empty_like(p)
    q[o] = np.minimum.accumulate((p[o] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    return np.minimum(q, 1)


def main() -> int:
    reps, vals, sens = {}, [], []
    for ano in ANOS:
        r, v, s = rodar_ano(ano, 0 if "--so-validacao" in sys.argv else B_REP)
        reps[ano] = r
        vals.append({"ano": ano, **v})
        sens.append({"ano": ano, **s})
    val = pd.DataFrame(vals)
    val["ir3_dif_pct"] = 100 * (val.ir_total_reconstruido / val.ir_total_tabela - 1)
    val["ir3_aliq_dif_pp"] = val.aliq_reconstruida - val.aliq_tabela
    val["ir3_ok"] = val.ir3_aliq_dif_pp.abs() <= TOL_IR3_PP
    val["ir4_declarado"] = val.ano >= ANO_DECLARADO
    val["ir4_ok"] = (val.rb3_c50_colchetes_fora == 0) | val.ir4_declarado
    val.to_csv(AUD / "ir3_ir4_validacao.csv", index=False, float_format="%.4f")
    print(val.to_string(index=False))
    ok3, ok4 = bool(val.ir3_ok.all()), bool(val.ir4_ok.all())
    print("validação IR3:", "PASSA" if ok3 else "FALHA", "| validação IR4:", "PASSA" if ok4 else "FALHA")
    if "--so-validacao" in sys.argv:
        return 0 if (ok3 and ok4) else 1
    linhas = []
    for estudo, ok, cols in (("IR3", ok3, ["aliq_branca", "aliq_negra", "aliq_top1_branca", "aliq_top1_negra",
                                           "hiato_pre", "hiato_pos", "delta_ir", "delta_h2"]),
                             ("IR4", ok4, ["delta_cap", "frac_cap", "delta_cap_socio_trab", "frac_cap_socio_trab"])):
        if not ok:
            continue
        for S in bfm.CENARIOS:
            for col in cols:
                rs = resumo(reps, f"{S}_{col}", ANOS)
                for _, x in rs.iterrows():
                    linhas.append({"estudo": estudo, "S": S, "medida": col, "ano": int(x.ano),
                                   "estimativa": x.estimativa, "ep": x.ep})
            if estudo == "IR4":
                v = reps[2024][f"{S}_frac_cap"].to_numpy() - reps[2017][f"{S}_frac_cap"].to_numpy()
                linhas.append({"estudo": estudo, "S": S, "medida": "frac_cap 2024−2017", "ano": 0,
                               "estimativa": v[0], "ep": float(np.std(v[1:], ddof=1))})
    res = pd.DataFrame(linhas)
    if len(res):
        res["ic_inf"], res["ic_sup"] = res.estimativa - 1.96 * res.ep, res.estimativa + 1.96 * res.ep
        m = (res.estudo == "IR3") & (res.S == "S0") & (res.medida == "delta_ir")
        if m.any():
            res.loc[m, "q"] = bh(2 * norm.sf(np.abs(res.loc[m, "estimativa"] / res.loc[m, "ep"])))
            mexe = (res.q < 0.05) & (res.estimativa.abs() >= 2)
            nao = (res.ic_inf >= -2) & (res.ic_sup <= 2)
            res.loc[m, "decisao"] = np.where(mexe[m], "mexe", np.where(nao[m], "não mexe", "inconclusivo"))
        m = (res.estudo == "IR4") & (res.S == "S0") & (res.medida == "frac_cap")
        res.loc[m, "decisao"] = np.where(res.loc[m, "ic_inf"] > 50, "maior parte",
                                         np.where(res.loc[m, "ic_sup"] < 50, "minoria", "inconclusivo"))
        m = (res.estudo == "IR4") & (res.S == "S0") & (res.medida == "frac_cap 2024−2017")
        res.loc[m, "decisao"] = np.where((res.loc[m, "ic_inf"] >= -15) & (res.loc[m, "ic_sup"] <= 15),
                                         "não muda (±15 p.p.)", np.where(res.loc[m, "estimativa"].abs() >= 15,
                                                                         "muda", "inconclusivo"))
        res.to_csv(AUD / "ir3_ir4_resultados.csv", index=False, float_format="%.3f")
        pd.DataFrame(sens).to_csv(AUD / "ir3_ir4_sensibilidades.csv", index=False, float_format="%.3f")
        pd.set_option("display.width", 220)
        print(res.round(2).to_string(index=False))
    return 0 if (ok3 and ok4) else 1


if __name__ == "__main__":
    sys.exit(main())
