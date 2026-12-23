"""Revisão 5, item 8: compara os valores independentes (`revisao5_item8_indep.json`) com os do Hub.

Roda depois de `revisao5_validacao.py`. Grava `docs/auditoria/revisao5_item8.csv` e `docs/auditoria/revisao5_item8.md`.
Uso: python -m src.auditoria.revisao5_comparar
"""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
A = RAIZ / "docs" / "auditoria"
INDEP = A / "revisao5_item8_indep.json"
CSV = A / "revisao5_item8.csv"
MD = A / "revisao5_item8.md"
TOL = {"ponto": 1e-6, "ep": 1e-3}
# V2–V4 rodaram em 23/12/2026, depois da permissão do Felipe para ler os microdados extraídos (parquets da ingestão).


def _hub_v1() -> dict:
    a = pd.read_parquet(RAIZ / "data" / "processed" / "a2_metricas_hiato.parquet",
                        columns=["ano", "trimestre", "conceito", "comparacao", "media_branca", "media_grupo",
                                 "hiato_percentual", "ep_hiato_percentual"])
    a = a[(a.conceito == "mensal") & (a.comparacao == "Branca × Negra")].set_index(["ano", "trimestre"])
    base = json.loads((A / "r8_f2_c1_base.json").read_text(encoding="utf-8"))
    return {"a2": a, "base": base}


def linhas() -> list[dict]:
    ind = json.loads(INDEP.read_text(encoding="utf-8"))
    h = _hub_v1()
    out = []

    def add(alvo, nome, hub, indep, tipo, fonte, nota=""):
        err = abs(indep - hub) / max(abs(hub), 1e-12)
        tol = TOL.get(tipo)
        ver = ("reproduz" if err <= tol else "investigar") if tol else "consistente (Monte Carlo)" if err <= 0.05 \
            else "investigar"
        out.append({"alvo": alvo, "numero": nome, "hub": f"{hub:.10g}", "independente": f"{indep:.10g}",
                    "erro_relativo": f"{err:.2e}", "tolerancia": f"{tol:g}" if tol else "0,05 (MC)", "veredito": ver,
                    "fonte_hub": fonte, "nota": nota})

    for rot, (ano, tri) in {"2012T1": (2012, 1), "2026T2": (2026, 2)}.items():
        r = h["a2"].loc[(ano, tri)]
        v = ind["V1"][rot]
        add("V1", f"média Branca {rot}", r.media_branca, v["media_branca"], "ponto", "a2_metricas_hiato")
        add("V1", f"média Negra {rot}", r.media_grupo, v["media_negra"], "ponto", "a2_metricas_hiato")
        add("V1", f"hiato % {rot}", r.hiato_percentual, v["hiato_pct"], "ponto", "a2_metricas_hiato")
        add("V1", f"EP Taylor do hiato % {rot}", r.ep_hiato_percentual, v["ep_hiato_pct"], "ep", "a2_metricas_hiato")
    b = h["base"]
    add("V1", "queda D", b["D"], ind["V1"]["queda_D"], "ponto", "r8_f2_c1_base.json")
    for k, kk in (("ep_D", "ep_D"), ("LI_sem_limites", "ic_inf"), ("LS_sem_limites", "ic_sup")):
        add("V1b", f"{k} (Rao–Wu)", b[k], ind["V1b"][kk], "mc", "r8_f2_c1_base.json",
            f"independente com B = {ind['V1b']['2012T1']['B']}; Hub com 500 réplicas")
    t = ind["V1"]
    add("V1", "ep_D se fosse Taylor (não é o publicado)", b["ep_D"], t["ep_D"], "mc", "r8_f2_c1_base.json",
        "o IC publicado usa Rao–Wu (R8.2.0 §5); o desenho supôs Taylor por engano")

    # V2 / V2h: D1 na escala da manchete (PPML) e em log (log-OLS), Negra, 2025T3–2026T2
    e = pd.read_csv(A / "r8_f3_d1_escalas.csv")
    e = e[(e.amostra == "2025T3-2026T2") & (e.raca == "Negra")]
    for alvo, nota in (("V2h", "faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação"),
                       ("V2", "faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas")):
        v = ind[alvo]
        for esc, rot in (("ppml", "PPML"), ("logols", "log-OLS")):
            q = e[e.escala == rot]
            q = q.set_index(q.especificacao.str.split().str[0])
            for k in ("E0", "E4", "E8"):
                add(alvo, f"{rot} β Negra {k}", q.loc[k, "hiato_lp"], -v[esc][k]["beta_negra"], "ponto",
                    "r8_f3_d1_escalas.csv", nota)
            hp, ip = float(q.loc["E8", "pct_associada"]), v[esc]["pct_associada"]
            out.append({"alvo": alvo, "numero": f"{rot} % associada (E8)", "hub": f"{hp:.10g}",
                        "independente": f"{ip:.10g}", "erro_relativo": f"{abs(ip - hp):.2e} p.p.",
                        "tolerancia": "0,05 p.p.", "veredito": "reproduz" if abs(ip - hp) <= 0.05 else "investigar",
                        "fonte_hub": "r8_f3_d1_escalas.csv", "nota": nota})
            add(alvo, f"{rot} não associada em % da renda (E8)", q.loc["E8", "hiato_pct_renda"],
                v[esc]["nao_associada_pct_renda"], "ponto", "r8_f3_d1_escalas.csv", nota)

    # V3: I1
    dec = json.loads((A / "r8_f3_i1_decisao.json").read_text(encoding="utf-8"))
    v3 = ind["V3"]
    for k, kk in (("brasil_censo", "brasil_censo"), ("brasil_pnadc", "brasil_pnadc"),
                  ("dif_brasil", "diferenca_censo_menos_pnadc"), ("pearson", "pearson_ufs")):
        add("V3", k, dec[k], v3[kk], "ponto", "r8_f3_i1_decisao.json",
            "20+ nas duas fontes (o Censo público só tem faixas de 5 anos; a ficha diz 18+, o Hub usa 20+)")
    i1 = pd.read_parquet(RAIZ / "data" / "processed" / "i1_censo_pnadc.parquet",
                         columns=["fonte", "especificacao", "uf", "medida", "estimativa"])
    i1 = i1[(i1.especificacao == "principal") & (i1.medida == "Branca × Negra: razão das médias − 1 (%)")]
    hub_uf = {(r.uf, r.fonte): r.estimativa for r in i1.itertuples()}
    pior = max((abs(v3["uf"][u][f] - hub_uf[(u, fo)]) / abs(hub_uf[(u, fo)]), u, fo)
               for u in v3["uf"] for f, fo in (("censo", "Censo 2022"), ("pnadc", "PNADC 2022T3")))
    out.append({"alvo": "V3", "numero": "hiato por UF (27 UFs × 2 fontes), pior caso", "hub": "i1_censo_pnadc",
                "independente": f"UF {pior[1]}, {pior[2]}", "erro_relativo": f"{pior[0]:.2e}", "tolerancia": "1e-06",
                "veredito": "reproduz" if pior[0] <= 1e-6 else "investigar", "fonte_hub": "i1_censo_pnadc.parquet",
                "nota": ""})

    # V4: E3, 9º ano
    e3 = pd.read_parquet(RAIZ / "data" / "processed" / "e3_saeb_proficiencia.parquet")
    e3 = e3[e3.serie == "9º ano EF"]
    for disc in ("LP", "MT"):
        q = e3[e3.disciplina == disc]
        v = ind["V4"][disc]
        med = q[q.especificacao == "média"].set_index("raca").estimativa
        add("V4", f"{disc} DP da série", float(q.dp_serie.iloc[0]), v["dp_total"], "ponto", "e3_saeb_proficiencia")
        for r, kk in (("Branca", "media_branca"), ("Preta", "media_preta"), ("Parda", "media_parda")):
            add("V4", f"{disc} média {r}", med[r], v[kk], "ponto", "e3_saeb_proficiencia")
        br = q[(q.raca == "Branca − Negra") & (q.especificacao == "bruto (amostra com INSE)")].iloc[0]
        for k, col in (("pontos", "estimativa"), ("DP", "estimativa_dp")):
            add("V4", f"{disc} Branca − Negra bruto ({k})", br[col],
                v["dif_pontos_com_inse"] if k == "pontos" else v["dif_dp_com_inse"], "ponto", "e3_saeb_proficiencia",
                "amostra com INSE válido, a do número publicado")
    return out


def relatorio(L: list[dict]) -> str:
    ind = json.loads(INDEP.read_text(encoding="utf-8"))
    v1b = ind["V1b"]
    f = lambda x: f"{x:.2f}".replace(".", ",")
    R = ["# Revisão 5, item 8 — validação independente: resultado",
         "",
         "*Gerado por `python -m src.auditoria.revisao5_comparar`; desenho em "
         "[revisao5_item8_desenho.md](revisao5_item8_desenho.md) (aprovado pelo Felipe em 23/12/2026).*",
         "",
         "## Resumo",
         "",
         f"- **V1 (C1, IC sem limites):** médias, hiato % e EP de Taylor de 2012T1 e 2026T2 reproduzem a tabela do Hub "
         f"(erro relativo máximo {max(float(l['erro_relativo']) for l in L if l['alvo'] == 'V1' and l['tolerancia'] != '0,05 (MC)'):.1e}).",
         f"- **Emenda V1b (declarada depois de ver a comparação):** o desenho supôs que o IC publicado usava o EP de "
         f"Taylor; o código e o R8.2.0 §5 usam bootstrap de Rao–Wu com 500 réplicas. Um Rao–Wu escrito do zero, com "
         f"{v1b['2012T1']['B']} réplicas, dá EP de D = {f(v1b['ep_D'])} e IC de {f(v1b['ic_inf'])} a "
         f"{f(v1b['ic_sup'])} p.p.; o Hub publica 2,7 a 14,5 (EP {f(json.loads((A / 'r8_f2_c1_base.json').read_text(encoding='utf-8'))['ep_D'])}). "
         "A diferença cabe no erro de Monte Carlo de 500 réplicas (cerca de 3% no EP). Conclusão do C1 inalterada; o "
         "último dígito do limite superior publicado depende desse ruído.",
         "- **V2 (D1/R8.3.1):** com as faixas de idade do Hub (V2h), os coeficientes de E0 a E8 nas duas escalas "
         "reproduzem a tabela do Hub; com as faixas que escolhi antes de ver o código (V2), a parte associada muda "
         "no máximo 0,08 p.p. A ficha diz só \"faixas de 5 anos\"; o Hub usa 18–24, 25–29, …, 65+. Em E8 uma coluna "
         "colinear é descartada no meu cálculo (QR com pivoteamento).",
         "- **V3 (I1):** Censo, PNADC, diferença e correlação entre as 27 UFs reproduzem o Hub. A ficha diz 18+, mas o "
         "Censo público só traz a idade em faixas de 5 anos; o Hub e esta validação usam 20+. A primeira versão do meu "
         "código deixava entrar a categoria 99 de P0180, que não é idade; corrigida depois da comparação.",
         "- **V4 (E3):** DP da série, médias por cor e diferença bruta Branca − Negra do 9º ano reproduzem o Hub. O "
         "número publicado (0,4 DP) é o bruto na amostra com INSE válido; em todos os alunos válidos a diferença muda "
         "na 4ª casa.",
         "- **Origem dos dados:** V2–V4 leem os parquets extraídos pela ingestão do Hub, que só seleciona colunas "
         "(conferido em `ingestion.censo_2022` e `ingestion.externos_educacao`); os zips do IBGE e do INEP não foram "
         "lidos nesta sessão. Nada foi simulado nem substituído.",
         "",
         "## Comparação número a número",
         "",
         "| Alvo | Número | Hub | Independente | Erro relativo | Tolerância | Veredito | Nota |",
         "|---|---|---:|---:|---:|---|---|---|"]
    R += [f"| {l['alvo']} | {l['numero']} | {l['hub']} | {l['independente']} | {l['erro_relativo']} | {l['tolerancia']} "
          f"| {l['veredito']} | {l['nota']} |" for l in L]
    R += ["", "## Mudanças feitas depois de ver a comparação", "",
          "- V1b (bootstrap de Rao–Wu) acrescentado: o IC publicado não usa Taylor.",
          "- V2h acrescentado com as faixas de idade do Hub; V2 (faixas minhas) mantido como estava.",
          "- V3: categoria 99 de P0180 excluída (erro meu).",
          "- V4: diferença na amostra com INSE válido acrescentada (a do número publicado); a de todos os alunos "
          "fica no JSON.",
          "- PPML: meio-passo pela verossimilhança e descarte de colunas colineares; critério |Δβ|∞ < 1e-12, aceite até "
          "1e-9 se o passo parar de cair (último passo de cada ajuste no JSON).",
          "",
          "**Achados para as fichas (não corrigidos aqui):** a ficha I1 §4 diz 18+, mas o cálculo usa 20+; a ficha D1 "
          "§3 não fixa os limites das faixas de idade (o código usa 18–24, …, 65+). Nenhum resultado do Hub foi "
          "alterado.", ""]
    return "\n".join(R)


def main() -> int:
    L = linhas()
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(L[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(L)
    CSV.write_text(b.getvalue(), encoding="utf-8", newline="\n")
    MD.write_text(relatorio(L), encoding="utf-8", newline="\n")
    for l in L:
        print(l["alvo"], l["numero"], l["erro_relativo"], l["veredito"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
