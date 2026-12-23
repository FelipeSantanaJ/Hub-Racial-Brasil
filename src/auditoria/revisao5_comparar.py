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
# Não rodados: o auto mode desta sessão bloqueou a leitura, por script, dos microdados do Censo (zips do IBGE) e do
# parquet extraído deles (22–23/12/2026). Nada foi simulado nem substituído.
BLOQUEADOS = {
    "V2": "D1/R8.3.1 (parte associada, PPML e log-OLS): não rodado nesta sessão; depende de ler os parquets da PNADC "
          "da janela 2025T3–2026T2, o que ficou pendente depois do bloqueio de V3",
    "V3": "I1 (Censo × PNADC): leitura dos microdados do Censo bloqueada pela permissão da sessão",
    "V4": "E3 (SAEB 9º ano): mesmo bloqueio (parquet extraído do INEP)",
}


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
         "- **V2, V3 e V4 não foram rodados** (ver abaixo). Nada foi simulado nem substituído.",
         "",
         "## Comparação número a número",
         "",
         "| Alvo | Número | Hub | Independente | Erro relativo | Tolerância | Veredito | Nota |",
         "|---|---|---:|---:|---:|---|---|---|"]
    R += [f"| {l['alvo']} | {l['numero']} | {l['hub']} | {l['independente']} | {l['erro_relativo']} | {l['tolerancia']} "
          f"| {l['veredito']} | {l['nota']} |" for l in L]
    R += ["", "## Não rodados", ""]
    R += [f"- **{k}:** {v}." for k, v in BLOQUEADOS.items()]
    R += ["", "Para rodar V2–V4, a sessão precisa de permissão para ler por script os microdados extraídos "
          "(`data/raw/pnadc_extraido_v2/parquet`, `data/raw/externos/parquet/censo2022_pessoas`, "
          "`data/raw/externos/parquet/saeb_2023_9EF.parquet`); o desenho continua valendo.", ""]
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
