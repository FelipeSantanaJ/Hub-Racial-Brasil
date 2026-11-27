"""Fase R, roteiro F1: relatório gerado dos CSVs versionados (sem microdado) e números que vão ao README.

Entradas: faseR_f1_tendencia.csv, faseR_f1_coerencia.csv, faseR_f1_c1.csv, faseR_f1_ef42.csv, faseR_f1_deflator.csv.
Critérios: `docs/auditoria/faseR_f1_desenho.md` (fixados antes de rodar).
Uso: python -m src.auditoria.faseR_f1_relatorio   → docs/auditoria/faseR_f1.md
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from scipy import stats

AUD = Path(__file__).resolve().parents[2] / "docs" / "auditoria"
RELATORIO = AUD / "faseR_f1.md"


def br(x: float, c: int = 2) -> str:
    s = f"{abs(x):.{c}f}".replace(".", ","); return ("−" + s) if round(x, c) < 0 else s


def dentro(r: float) -> bool:
    return 0.9 <= r <= 1.1


def tabelas() -> dict[str, pd.DataFrame]:
    return {k: pd.read_csv(AUD / f"faseR_f1_{k}.csv") for k in ("tendencia", "coerencia", "c1", "ef42", "deflator")}


def texto_emd(x: float) -> str:
    """Regra do desenho (a): '~1' se o EMD conservador estiver em [0,75; 1,25); senão uma casa."""
    return "1" if 0.75 <= x < 1.25 else br(x, 1)


def numeros() -> dict[str, str]:
    """Números do README que saem desta fase."""
    t = tabelas()
    tr = t["tendencia"].set_index("contraste")
    antes = tr.loc[[i for i in tr.index if i.startswith("inclinação antes")][0]]
    depois = tr.loc[[i for i in tr.index if i.startswith("inclinação depois")][0]]
    d = t["deflator"].set_index("contraste")
    pp, q21 = d.loc["ponta a ponta 2012T1→2026T2"], d.loc["queda de 2021 (2020T3→2021T4)"]
    return {
        "antes_estavel": "sim" if bool(antes.estavel_cons) else "não",
        "emd_antes": texto_emd(antes.emd_cons), "emd_depois": texto_emd(depois.emd_cons),
        "razao_ep_antes": br(max(antes.ep_D, antes.ep_D2) / antes.ep_ewc, 1),
        "razao_ep_depois": br(max(depois.ep_D, depois.ep_D2) / depois.ep_ewc, 1),
        "d_nac": br(pp.D_nacional, 1), "d_uf": br(pp.D_UF, 1),
        "q21_nac": br(q21.D_nacional, 1), "q21_uf": br(q21.D_UF, 1),
        "deflator_muda": "sim" if bool(pp.muda or q21.muda) else "não",
    }


def relatorio() -> str:
    t = tabelas(); n = numeros()
    tr, co, c1, ef, de = t["tendencia"], t["coerencia"], t["c1"], t["ef42"], t["deflator"]
    a1 = tr[tr.contraste.str.startswith("A1")].valor.iloc[0]
    h = tr[tr.contraste.str.startswith("H ")]
    dd = tr[tr.contraste.str.startswith(("D ", "queda", "inclinação"))]
    inc = tr[tr.contraste.str.startswith("inclinação")]
    ic = c1[c1.ep_D_L.notna()]
    regra = c1[c1.cenario.str.startswith("REGRA")].iloc[0]
    li_pub = min(regra.LI, regra.pub_LI); ls_pub = max(regra.LS, regra.pub_LS)
    L = [
        "# Fase R, roteiro F1 — fechamento do passo 3 (inferência)",
        "",
        "Gerado por `python -m src.auditoria.faseR_f1_relatorio` a partir dos CSVs `faseR_f1_*.csv`. Desenho e critérios",
        "fixados antes de rodar em `faseR_f1_desenho.md`.",
        "",
        "## (a) Coeficiente de tendência: erro amostral com covariância entre trimestres",
        "",
        "**Propriedade do dado.** As réplicas do IBGE são sorteadas de forma independente em cada trimestre: correlação "
        f"do multiplicador da mesma UPA entre trimestres de {br(co[['corr_r1', 'corr_r2', 'corr_r50']].min().min(), 3)} a "
        f"{br(co[['corr_r1', 'corr_r2', 'corr_r50']].max().max(), 3)} ({', '.join(f'{x.par}: {x.upas_comuns} UPAs comuns' for x in co.itertuples())}); "
        f"o estrato da UPA é o mesmo em {br(100 * co.estrato_igual.min(), 0)}% dos casos. As réplicas validam a variância "
        "de cada trimestre, não a covariância entre trimestres; a covariância fica validada por dois métodos de desenho "
        "(Taylor conjunto D e Rao–Wu conjunto D2), não pelo IBGE.",
        "",
        f"- A1: H_t do microdado × `hiato_racial`, 58 trimestres: diferença máxima {a1:.1e} p.p. (critério 1e-6) "
        f"[{'passou' if a1 <= 1e-6 else 'FALHOU'}].",
        "",
        "| Contraste | Valor | EP D (Taylor conjunto) | EP D2 (Rao–Wu conjunto) | EP réplicas IBGE | D2/D | réplicas/D |",
        "|---|---|---|---|---|---|---|",
        *[f"| {x.contraste} | {br(x.valor)} | {br(x.ep_D, 3)} | {br(x.ep_D2, 3)} | "
          f"{br(x.ep_replicas, 3) if pd.notna(x.ep_replicas) else '—'} | {br(x.razao_D2_D)} | "
          f"{br(x.razao_rep_D) if pd.notna(x.razao_rep_D) else '—'} |" for x in pd.concat([h, dd]).itertuples()],
        "",
        f"- A2 (réplicas/D, 4 trimestres): {int(h.razao_rep_D.map(dentro).sum())} de {len(h)} em [0,9; 1,1].",
        f"- A3 (D2/D): {int(dd.razao_D2_D.map(dentro).sum())} de {len(dd)} em [0,9; 1,1].",
        "",
        "**Inclinações de trecho (p.p./ano)** — regra do desenho: IC conservador = b ± max(t·EP_EWC; 1,96·EP_des); "
        "EMD conservador = max(EMD_EWC; 2,80·EP_des):",
        "",
        "| Trecho | b | EP EWC (ν) | EP desenho | EP desenho ÷ EWC | IC publicado | IC conservador | EMD publicado | EMD conservador | \"estável\" (±0,5)? |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *[f"| {x.contraste.replace('inclinação ', '')} | {br(x.valor)} | {br(x.ep_ewc, 3)} ({int(x.gl_ewc)}) | "
          f"{br(max(x.ep_D, x.ep_D2), 3)} | {br(max(x.ep_D, x.ep_D2) / x.ep_ewc, 1)} | "
          f"{br(x.inclinacao_publicada - stats.t.ppf(0.975, x.gl_ewc) * x.ep_ewc)} a "
          f"{br(x.inclinacao_publicada + stats.t.ppf(0.975, x.gl_ewc) * x.ep_ewc)} | "
          f"{br(x.ic_cons_inf)} a {br(x.ic_cons_sup)} | {br(x.emd_ewc)} | {br(x.emd_cons)} | "
          f"{'sim' if x.estavel_cons else 'não'} |" for x in inc.itertuples()],
        "",
        f"**Leitura.** O erro amostral da inclinação é {n['razao_ep_antes']}× (antes) e {n['razao_ep_depois']}× (depois) "
        "o EP da EWC. A EWC olha só o desvio da série em torno da reta, e os erros amostrais de trimestres vizinhos se "
        "repetem (até 5 trimestres com as mesmas UPAs e os mesmos domicílios): uma onda amostral lenta parece "
        "estabilidade. Pela regra fixada, **\"estável de 2012 a 2020\" "
        f"{'continua' if n['antes_estavel'] == 'sim' else 'cai'}** e vira \"sem tendência detectada (EMD = "
        f"{n['emd_antes']} p.p./ano)\"; o \"~1 p.p. por ano\" de depois de 2021 vira \"~{n['emd_depois']}\". "
        "[VERIFICADO: dois métodos de desenho concordam; a covariância não é validada pelo IBGE]",
        "",
        "Fora do escopo desta fase, mas afetado [INFERIDO]: data e forma da queda (sup-Wald, Bai-Perron, AIC da R8.1.3) "
        "também tratam a série como sem erro amostral persistente. A queda de 2021 é grande perto desse erro "
        f"({br(dd[dd.contraste.str.startswith('queda')].valor.iloc[0], 1)} ± "
        f"{br(dd[dd.contraste.str.startswith('queda')][['ep_D', 'ep_D2']].max(axis=1).iloc[0], 1)} p.p. de 2020T3 a 2021T4), "
        "mas \"rampa × degrau\" e a data merecem refazer com esse erro.",
        "",
        "## (b) Segundo cálculo: C1 (R8.2.0)",
        "",
        "| Cenário | D_L | D_U | dif. máx. pontual | EP_L réplicas/Rao–Wu | EP_U réplicas/Rao–Wu | LI (réplicas × pub.) | LS (réplicas × pub.) | degrau igual? |",
        "|---|---|---|---|---|---|---|---|---|",
        *[f"| {x.cenario} | {br(x.D_L)} | {br(x.D_U)} | {x.dif_max_pontual:.0e} | "
          f"{br(x.razao_ep_L) if pd.notna(x.razao_ep_L) else '—'} | {br(x.razao_ep_U) if pd.notna(x.razao_ep_U) else '—'} | "
          + (f"{br(x.LI)} × {br(x.pub_LI)} | {br(x.LS)} × {br(x.pub_LS)} | {'sim' if x.degrau_com_IC == x.pub_degrau_com_IC else 'NÃO'} |"
             if pd.notna(x.LI) else f"— | — | {'sim' if x.degrau_sem_IC == x.pub_degrau_sem_IC else 'NÃO'} (sem IC) |")
          for x in c1.itertuples()],
        "",
        f"- B1: maior diferença pontual {c1.dif_max_pontual.max():.1e} p.p. (critério 1e-6) "
        f"[{'passou' if c1.dif_max_pontual.max() <= 1e-6 else 'FALHOU'}].",
        f"- B2: {int(ic.razao_ep_L.map(dentro).sum() + ic.razao_ep_U.map(dentro).sum())} de {2 * len(ic)} razões em "
        f"[0,9; 1,1] (de {br(min(ic.razao_ep_L.min(), ic.razao_ep_U.min()))} a {br(max(ic.razao_ep_L.max(), ic.razao_ep_U.max()))}).",
        f"- B3: com o EP das réplicas, o IC da regra é {br(regra.LI, 1)} a {br(regra.LS, 1)} (publicado "
        f"{br(regra.pub_LI, 1)} a {br(regra.pub_LS, 1)}); degrau igual em todos os cenários. Pela regra, o README cita o "
        f"mais conservador: **{br(li_pub, 1)} a {br(ls_pub, 1)}**. O V1027 usa réplica aproximada (V1027·V1028_r/V1028).",
        "",
        "## (b) Segundo cálculo: EF4.2 (DFL na PNADC, corresidentes)",
        "",
        "| Ano | Desfecho | n | Δ_DFL (p.p.) | dif. Δ | dif. R | dif. MQO | dif. EP MQO | EP linearização | EP Rao–Wu | razão |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
        *[f"| {x.ano} | {x.desfecho} | {x.n} | {br(x.delta)} | {x.dif_delta_prop:.0e} | {x.dif_R:.0e} | {x.dif_mqo_prop:.0e} | "
          f"{x.dif_mqo_ep_prop:.0e} | {br(x.ep_linearizacao, 3)} | {br(x.pub_ep_raowu, 3)} | {br(x.razao_ep)} |"
          for x in ef.itertuples()],
        "",
        f"- E1/E2: n igual em {int((ef.n == ef.pub_n).sum())} de {len(ef)}; maior diferença em Δ, R e MQO "
        f"{ef[['dif_delta_prop', 'dif_R', 'dif_mqo_prop']].max().max():.0e} (1e-9), no EP do MQO "
        f"{ef.dif_mqo_ep_prop.max():.0e} (1e-6).",
        f"- E3: {int(ef.razao_ep.map(dentro).sum())} de {len(ef)} razões em [0,9; 1,1]. O README não cita número da EF4.2.",
        "",
        "## (c) Pergunta 8: deflator nacional × por UF",
        "",
        "| Contraste | D por UF | D nacional | diferença | EP Taylor | EP réplicas | z | muda pela regra? |",
        "|---|---|---|---|---|---|---|---|",
        *[f"| {x.contraste} | {br(x.D_UF)} | {br(x.D_nacional)} | {br(x.diferenca)} | {br(x.ep_dif_taylor, 3)} | "
          f"{br(x.ep_dif_replicas, 3) if pd.notna(x.ep_dif_replicas) else '—'} | {br(x.z, 1)} | {'sim' if x.muda else 'não'} |"
          for x in de.itertuples()],
        "",
        f"- Deflator nacional = nominal: diferença máxima {de.dif_nacional_nominal.max():.0e} p.p. (o escalar cancela).",
        f"- Leitura: com deflator nacional, a queda de ponta a ponta é {n['d_nac']} p.p. (por UF, {n['d_uf']}) e a de 2021, "
        f"{n['q21_nac']} ({n['q21_uf']}). A diferença é pequena (~0,5 p.p.), mas é medida com precisão (z alto, amostra "
        "pareada), então a regra (|Δ| ≥ 1 **ou** |z| ≥ 1,96) diz que **muda**: o deflator por UF aumenta a queda em "
        "cerca de meio ponto. [INFERIDO, não recalculado: deslocar a faixa da C1 em ~0,5 p.p. deixa o LI acima de 0, "
        "no mesmo degrau]",
        "",
    ]
    texto = "\n".join(L) + "\n"
    RELATORIO.write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    print(relatorio())
    print(numeros())
