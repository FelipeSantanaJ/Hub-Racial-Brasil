"""Revisão 5, Fase C: compara o segundo cálculo (revisao5_faseC_g1.py) com o publicado e escreve o relatório.

Lê só arquivos versionados: o cálculo independente (docs/auditoria/revisao5_faseC_g1_calculo.csv) e as saídas
publicadas do Hub (r8_f4_g1_contrastes.csv, r8_f4_g1_decisao.json, r8_f4_g1_pretendencia.csv,
data/processed/g1_series_grupos.parquet) e a §4 da ficha G1. Tolerâncias: §5 do desenho, fixadas antes.

    python -X utf8 -m src.auditoria.revisao5_faseC_comparar [--checar]
Grava docs/auditoria/revisao5_faseC.csv e docs/auditoria/revisao5_faseC.md.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re

import numpy as np
import pandas as pd

RAIZ = pathlib.Path(__file__).resolve().parents[2]
AUD = RAIZ / "docs" / "auditoria"
CSV = AUD / "revisao5_faseC.csv"
MD = AUD / "revisao5_faseC.md"
TOL = {"contagem": 0.0, "ponto": 1e-6, "ep_linear": 1e-3, "ep_reamostragem": 0.10, "classe": 0.0, "identidade": 1e-9}
TOL_TXT = {"contagem": "igual", "ponto": "erro relativo ≤ 1e-6", "ep_linear": "erro relativo ≤ 1e-3",
           "ep_reamostragem": "±10% do publicado", "classe": "igual", "identidade": "≤ 1e-9 (absoluta)"}
BASE_TXT = {"media_2009_2011": "média 2009–2011", "2012": "2012"}


def br(x: float, d: int = 2) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def veredito(tipo: str, pub, ind) -> tuple[float | str, bool]:
    if tipo == "classe":
        return ("" if str(pub) == str(ind) else "difere"), str(pub) == str(ind)
    pub, ind = float(pub), float(ind)
    d = ind - pub
    if tipo == "contagem":
        return d, d == 0
    if tipo == "identidade":
        return d, abs(ind) <= TOL["identidade"]
    return d, abs(d) <= TOL[tipo] * max(abs(pub), 1.0 if tipo == "ponto" else 1e-12)


def alvos_g1() -> list[dict]:
    calc = pd.read_csv(AUD / "revisao5_faseC_g1_calculo.csv")
    v = {(b, k): x for b, k, x in calc[["bloco", "chave", "valor"]].itertuples(index=False)}
    num = lambda b, k: float(v[(b, k)])  # noqa: E731
    linhas: list[dict] = []

    def add(alvo, item, tipo, pub, ind, fonte, nota=""):
        d, ok = veredito(tipo, pub, ind)
        linhas.append({"estudo": "G1", "alvo": alvo, "item": item, "tipo": tipo, "publicado": pub,
                       "independente": ind, "diferenca": d, "tolerancia": TOL_TXT[tipo],
                       "veredito": "reproduz" if ok else "investigar", "fonte": fonte, "nota": nota})

    # G1-1: painel (contagens da §4 da ficha)
    ficha = (RAIZ / "docs" / "studies" / "G1" / "ficha.md").read_text(encoding="utf-8")
    m = re.search(r"\((\d+): (\d+) federais, (\d+) estaduais,\s+(\d+) municipais\)", ficha)
    t = re.search(r"2009–2012 \((\d+) federais\)", ficha)
    c = re.search(r"mesmo critério; (\d+): (\d+) estaduais e (\d+) municipais", ficha)
    f = re.search(r"reserva própria antes de 2013 \((\d+)\)", ficha)
    for chave, pub in [("painel_balanceado", m[1]), ("federais", m[2]), ("estaduais", m[3]), ("municipais", m[4]),
                       ("tratadas", t[1]), ("controles", c[1]), ("controles_estaduais", c[2]),
                       ("controles_municipais", c[3]), ("federais_com_reserva", f[1])]:
        add("G1-1", chave, "contagem", int(pub), int(num("painel", chave)), "docs/studies/G1/ficha.md §4")

    # G1-2: séries por grupo e ano (duas leituras fixadas antes; §10 item 12 do desenho)
    s = pd.read_parquet(RAIZ / "data" / "processed" / "g1_series_grupos.parquet")
    s = s[s.grupo.isin(["tratada", "controle"])]
    for leitura in ("serie_peso2012", "serie_razao_somas"):
        for r in s.itertuples(index=False):
            ind = v.get((leitura, f"{r.desfecho}|{r.grupo}|{int(r.ano)}"))
            if ind is None or pd.isna(r.media) or pd.isna(ind):
                continue
            add("G1-2" + ("" if leitura == "serie_peso2012" else " (2ª leitura)"), f"{r.desfecho} {r.grupo} {int(r.ano)}",
                "ponto", float(r.media), float(ind), "data/processed/g1_series_grupos.parquet")
    for r in s.itertuples(index=False):
        ind = v.get(("serie_n", f"{r.desfecho}|{r.grupo}|{int(r.ano)}"))
        if ind is not None and not pd.isna(r.n_instituicoes):
            add("G1-2", f"n {r.desfecho} {r.grupo} {int(r.ano)}", "contagem", int(r.n_instituicoes), int(ind),
                "data/processed/g1_series_grupos.parquet")

    # G1-3 a G1-8: contrastes, EP, bootstrap
    ct = pd.read_csv(AUD / "r8_f4_g1_contrastes.csv")
    for r in ct.itertuples(index=False):
        b = {"média 2009–2011": "media_2009_2011", "2012": "2012"}.get(r.base)
        if b is None:
            continue
        j = r.janela.replace("–", "-")
        k = f"{r.desfecho}|{b}|{j}"
        alvo = "G1-3" if (b == "media_2009_2011" and r.desfecho in ("Y1b", "Y1c")) else "G1-8"
        item = f"{r.desfecho}, base {r.base}, {r.janela}"
        fonte = "docs/auditoria/r8_f4_g1_contrastes.csv"
        add(alvo, f"θ {item}", "ponto", r.estimativa, num("contraste", k + "|theta"), fonte)
        add("G1-5", f"EP CR1 {item}", "ep_linear", r.ep_cr1, num("contraste", k + "|ep_cr1"), fonte)
        add("G1-7", f"EP bootstrap {item}", "ep_reamostragem", r.ep_boot, num("contraste", k + "|ep_boot"), fonte,
            "outra semente (20261224)")
        cr1_nos_dois = (r.ep == r.ep_cr1) and (num("contraste", k + "|ep") == num("contraste", k + "|ep_cr1"))
        add("G1-7", f"EP usado {item}", "ep_linear" if cr1_nos_dois else "ep_reamostragem", r.ep,
            num("contraste", k + "|ep"), fonte, "maior entre CR1 e bootstrap")
        n_ind = num("regressao", f"{r.desfecho}|n")
        add("G1-1", f"n {r.desfecho} (células na regressão)", "contagem", int(r.n), int(n_ind), fonte) \
            if (b == "media_2009_2011" and j == "2016-2019") else None

    # G1-3: δ pré-lei (pretendência)
    pr = pd.read_csv(AUD / "r8_f4_g1_pretendencia.csv")
    for r in pr.itertuples(index=False):
        for a in (2009, 2010, 2011):
            add("G1-3", f"δ {r.desfecho} {a}", "ponto", getattr(r, f"delta_{a}"), num("delta", f"{r.desfecho}|{a}"),
                "docs/auditoria/r8_f4_g1_pretendencia.csv")

    # G1-4, G1-5, G1-6: identidade, regra C3, EMD
    dec = json.loads((AUD / "r8_f4_g1_decisao.json").read_text(encoding="utf-8"))
    fonte = "docs/auditoria/r8_f4_g1_decisao.json"
    ident = max(num("identidade", f"{b}|{j}") for b in ("media_2009_2011", "2012")
                for j in ("2013-2015", "2016-2019", "2020-2023"))
    add("G1-4", "θ_Y1b − θ_Y1c − θ_Y3 (máx. nas 6 combinações)", "identidade",
        dec["identidade_Y1b_menos_Y1c_menos_Y3_max"], ident, fonte)
    ep_tipo = lambda y: "ep_linear" if num("contraste", f"{y}|media_2009_2011|2016-2019|ep") == num(  # noqa: E731
        "contraste", f"{y}|media_2009_2011|2016-2019|ep_cr1") else "ep_reamostragem"
    add("G1-5", "limite inferior θ_Y1b (C3)", ep_tipo("Y1b"), dec["principal"]["li_Y1b"], num("c3", "li_Y1b"), fonte)
    add("G1-5", "limite superior θ_Y1c (C3)", ep_tipo("Y1c"), dec["principal"]["ls_Y1c"], num("c3", "ls_Y1c"), fonte)
    add("G1-5", "saída da regra C3", "classe", dec["principal"]["saida"], v[("c3", "saida")], fonte)
    for y in ("Y1", "Y1c", "Y1b"):
        add("G1-6", f"EMD {y}, 2016–2019", ep_tipo(y), dec["emd"][y], num("emd", y), fonte)
    return linhas


def relatorio(df: pd.DataFrame) -> str:
    calc = pd.read_csv(AUD / "revisao5_faseC_g1_calculo.csv")
    pv = {k: x for b, k, x in calc[["bloco", "chave", "valor"]].itertuples(index=False) if b in ("painel", "meta")}
    g = df[df.estudo == "G1"]
    res = g.groupby("alvo").veredito.agg(total="size", reproduz=lambda s: int((s == "reproduz").sum()))
    seg = g[g.alvo.str.contains("2ª leitura")]
    g = g[~g.alvo.str.contains("2ª leitura")]
    inv = g[g.veredito != "reproduz"]
    fora_y2 = inv[~inv.item.str.contains("Y2")]
    L = ["# Revisão 5, Fase C: validação independente do G1 e da EF7", "",
         "Gerado por `src/auditoria/revisao5_faseC_comparar.py` a partir de `revisao5_faseC_g1_calculo.csv` "
         "(segundo cálculo, `src/auditoria/revisao5_faseC_g1.py`) e das saídas publicadas do Hub. Desenho, regras de "
         "independência, leituras e tolerâncias: [revisao5_faseC_desenho.md](revisao5_faseC_desenho.md), aprovadas "
         "antes de rodar. Nenhum resultado do Hub foi alterado.", "",
         "**Declaração de contaminação.** O segundo cálculo foi escrito a partir das fichas G1 e R8.4.1 e dos "
         "dicionários do INEP, sem ler o código do Hub que monta o painel ou estima o G1. Quem escreveu conhecia os "
         "números publicados: não é cego. Independência de código, não de pessoa.", "",
         "## G1", "",
         f"Entrada: os 15 zips do Censo da Educação Superior (2009–2023), com SHA-256 conferido contra o MANIFEST "
         f"antes de abrir. Bootstrap com {int(float(pv['reps']))} réplicas e semente {int(float(pv['semente']))}.", "",
         "| Alvo | Itens | Reproduzem |", "|---|---|---|"]
    for a, r in res.iterrows():
        L.append(f"| {a} | {r.total} | {r.reproduz} |")
    L += ["", f"Total (sem a 2ª leitura das séries): {int((g.veredito == 'reproduz').sum())} de {len(g)} itens dentro "
          f"da tolerância. Fora dela: {len(inv)}, {len(inv) - len(fora_y2)} deles no Y2.", "",
          f"A 2ª leitura das séries (razão de somas) reproduz {int((seg.veredito == 'reproduz').sum())} de {len(seg)}: "
          "o Hub usa a média ponderada pelo peso fixo de 2012, a leitura principal fixada antes.", "",
          "**Leitura.** O painel (instituições, tratadas, controles), as séries, os δ e os contrastes θ de Y1, Y1b, "
          "Y1c e Y3, os EP CR1, a identidade, os limites e a saída da regra C3 e o EMD saem iguais a partir dos zips "
          "do INEP, com código que não usa nada do Hub. O bootstrap, com outra semente, fica dentro de ±10%.", ""]
    L += ["**Observações do cálculo (não são divergências):**", "",
          f"- Células em que a soma das 6 categorias de cor difere de `QT_ING`: "
          f"{int(float(pv['celulas_soma_cor_difere_qt_ing']))}.",
          f"- Instituições com categoria administrativa diferente da de 2012 em algum ano: "
          f"{int(float(pv['ies_categoria_muda']))}.",
          f"- Células sem Y1 (menos de 30 declarados): {int(float(pv['celulas_y1_ausente']))}; sem Y2 "
          f"(procedência não informada): {int(float(pv['celulas_y2_ausente']))}.", ""]
    if len(fora_y2):
        L += ["**Itens fora da tolerância, fora do Y2:**", "", "| Alvo | Item | Publicado | Independente | Tolerância |",
              "|---|---|---|---|---|"]
        for r in fora_y2.itertuples(index=False):
            L.append(f"| {r.alvo} | {r.item} | {r.publicado} | {r.independente} | {r.tolerancia} |")
        L.append("")
    y2 = inv[inv.item.str.contains("Y2")]
    if len(y2):
        dg = pd.read_csv(AUD / "revisao5_faseC_g1_diag_y2.csv")
        pub = pd.read_csv(AUD / "r8_f4_g1_contrastes.csv")
        pub = pub[(pub.desfecho == "Y2") & (pub.base == "média 2009–2011") & (pub.janela == "2016–2019")].iloc[0]
        anos = sorted({int(x) for x in y2[y2.alvo == "G1-2"].item.str.extract(r"(20\d\d)$")[0].dropna()})
        L += ["### Divergência: Y2 (primeiro estágio)", "",
              f"{len(y2)} itens. Nas séries, só os anos {', '.join(map(str, anos))} diferem: o Hub tem menos "
              f"instituições com Y2 nesses anos. Na regressão, o Hub usa {int(pub.n)} células e o segundo cálculo "
              f"{int(dg.n.iloc[0])}, e θ (base média 2009–2011, 2016–2019) fica em {br(pub.estimativa)} no Hub e "
              f"{br(dg.theta_media_2009_2011_2016_2019.iloc[0])} aqui.", "",
              "**Causa provável: ficha ambígua.** A ficha define o Y2 como a % de escola pública entre os de "
              "procedência informada e não traz regra de amostra para ele; a regra de < 30 é escrita só para o Y1. "
              "O Hub usa alguma regra de amostra a mais, que a ficha não registra. Diagnóstico feito depois da "
              "comparação, sem trocar a leitura fixada (`revisao5_faseC_g1.py --diag-y2`):", "",
              "| Regra para o Y2 | Células | θ | EP CR1 |", "|---|---|---|---|"]
        for r in dg.itertuples(index=False):
            L.append(f"| {r.regra} | {r.n} | {br(r.theta_media_2009_2011_2016_2019)} | {br(r.ep_cr1)} |")
        L += [f"| **Hub (publicado)** | {int(pub.n)} | {br(pub.estimativa)} | {br(pub.ep_cr1)} |", "",
              "Nenhuma regra simples reproduz o Hub: \"informados ≥ 30\" acerta a contagem de células, mas não o θ. "
              "O Y2 não entra na regra C3 nem na manchete do G1. Mas a regra pesa: com o IC de 95% (θ ± 1,96 × EP "
              "CR1), " + "; ".join(f"{r.regra}: {br(r.theta_media_2009_2011_2016_2019 - 1.96 * r.ep_cr1)} a "
                                   f"{br(r.theta_media_2009_2011_2016_2019 + 1.96 * r.ep_cr1)}"
                                   for r in dg.itertuples(index=False))
              + f"; Hub: {br(pub.estimativa - 1.96 * pub.ep_cr1)} a {br(pub.estimativa + 1.96 * pub.ep_cr1)}. "
              "Em parte das regras o intervalo do Y2 deixa de incluir zero, então a regra de amostra do Y2 precisa "
              "ficar escrita. Fechar a causa exige ler o código do Hub que monta o Y2, o que só faço com o seu ok, "
              "depois deste registro. Nenhum número do Hub foi mudado.", ""]
    if not len(inv):
        L += ["Nenhum item fora da tolerância."]
    L += ["", "## EF7", "", "Pendente: roda depois do G1, pela opção A do desenho (zips da PNAD baixados de novo).", ""]
    return "\n".join(L)


def gerar() -> tuple[pd.DataFrame, str]:
    df = pd.DataFrame(alvos_g1())
    return df, relatorio(df)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checar", action="store_true")
    a = ap.parse_args()
    df, md = gerar()
    texto_csv = df.to_csv(index=False, lineterminator="\n")
    if a.checar:
        ok = CSV.read_text(encoding="utf-8") == texto_csv and MD.read_text(encoding="utf-8") == md + "\n"
        print("em dia" if ok else "desatualizado")
        raise SystemExit(0 if ok else 1)
    CSV.write_text(texto_csv, encoding="utf-8")
    MD.write_text(md + "\n", encoding="utf-8")
    print(df.groupby(["alvo", "veredito"]).size().to_string())


if __name__ == "__main__":
    main()
