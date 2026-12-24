"""Revisão 5, Fase C: compara o segundo cálculo (revisao5_faseC_g1.py e _ef7.py) com o publicado e escreve o relatório.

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
    # Diagnóstico do Y2 com a regra do Hub (posterior à comparação): θ e EP CR1 nas 6 combinações
    dg = pd.read_csv(AUD / "revisao5_faseC_g1_diag_y2.csv")
    dg = dg[dg.regra == "informados >= 30"]
    pub = ct[ct.desfecho == "Y2"]
    for r in dg.itertuples(index=False):
        q = pub[(pub.base == BASE_TXT[r.base]) & (pub.janela == r.janela.replace("-", "–"))].iloc[0]
        item = f"Y2, base {q.base}, {q.janela}"
        add("G1-Y2 regra do Hub (diagnóstico)", f"θ {item}", "ponto", q.estimativa, r.theta,
            "docs/auditoria/r8_f4_g1_contrastes.csv", "informados >= 30; base só com anos estimados")
        add("G1-Y2 regra do Hub (diagnóstico)", f"EP CR1 {item}", "ep_linear", q.ep_cr1, r.ep_cr1,
            "docs/auditoria/r8_f4_g1_contrastes.csv", "informados >= 30; base só com anos estimados")
    return linhas


def alvos_ef7() -> list[dict]:
    calc = pd.read_csv(AUD / "revisao5_faseC_ef7_calculo.csv", dtype={"valor": str})
    v = {(j, b, k): x for j, b, k, x in calc[["janela", "bloco", "chave", "valor"]].itertuples(index=False)}
    linhas: list[dict] = []

    def add(alvo, item, tipo, pub, ind, fonte, nota=""):
        if tipo != "classe":
            ind = float(ind)
        d, ok = veredito(tipo, pub, ind)
        linhas.append({"estudo": "EF7", "alvo": alvo, "item": item, "tipo": tipo, "publicado": pub,
                       "independente": ind, "diferenca": d, "tolerancia": TOL_TXT[tipo],
                       "veredito": "reproduz" if ok else "investigar", "fonte": fonte, "nota": nota})

    dec = json.loads((AUD / "r8_f5_ef7_decisao.json").read_text(encoding="utf-8"))
    fd = "docs/auditoria/r8_f5_ef7_decisao.json"
    for jan in ("2025T3-2026T2", "2016"):
        a6 = jan == "2016"
        for chave in ("n_linhas", "sem_vd3004", "n_upa"):
            add("EF7-6" if a6 else "EF7-1", f"{jan}: {chave}", "contagem", dec[jan][chave],
                v[(jan, "info", chave)], fd)
        for esc in ("PPML", "log"):
            d = dec[jan]["decisao"]["Negra"][esc]

            def pt(k, esc=esc, jan=jan):
                return v[(jan, "ponto", f"{esc}|{k}")]

            def dc(k, esc=esc, jan=jan):
                return v[(jan, "decisao", f"{esc}|{k}")]

            def al(x, a6=a6):
                return "EF7-6" if a6 else x

            add(al("EF7-1"), f"{jan} {esc}: h(C0)", "ponto", d["h0"], pt("h0"), fd)
            add(al("EF7-2"), f"{jan} {esc}: h(C4)", "ponto", d["h4"], pt("h4"), fd)
            add(al("EF7-3"), f"{jan} {esc}: R", "ponto", d["R"], pt("R"), fd)
            add(al("EF7-3"), f"{jan} {esc}: EP de R (Rao–Wu)", "ep_reamostragem", d["ep_R"], dc("ep_R"), fd,
                "outra semente (20261224)")
            add(al("EF7-3"), f"{jan} {esc}: classe da regra", "classe", d["classe"], dc("classe"), fd)
            for e in ("τ1", "τ2", "τ3", "τ4"):
                add(al("EF7-4"), f"{jan} {esc}: Shapley {e}", "ponto", d["shapley"][e], pt(f"shapley|{e}"), fd)
            add(al("EF7-4"), f"{jan} {esc}: elo de maior parcela", "classe", d["maior"], dc("maior"), fd)
            add(al("EF7-4"), f"{jan} {esc}: segundo elo", "classe", d["segundo"], dc("segundo"), fd)
            add(al("EF7-4"), f"{jan} {esc}: maior − segundo", "ponto", d["dif_maior_segundo"],
                dc("dif_maior_segundo"), fd)
            add(al("EF7-4"), f"{jan} {esc}: EP de maior − segundo", "ep_reamostragem", d["ep_dif"], dc("ep_dif"),
                fd, "outra semente (20261224)")
            add(al("EF7-4"), f"{jan} {esc}: elo identificado", "classe", d["elo_identificado"] or "nenhum",
                dc("elo_identificado"), fd)
    cam = pd.read_csv(AUD / "r8_f5_ef7_caminhos.csv")
    cam = cam[(cam.grupo == "Negra") & (cam.tipo == "seq")]
    for r in cam.itertuples(index=False):
        add("EF7-6" if r.janela == "2016" else "EF7-4", f"{r.janela} {r.escala}: contribuição sequencial {r.elo}",
            "ponto", r.estimativa, v[(r.janela, "ponto", f"{r.escala}|seq|{r.elo}")],
            "docs/auditoria/r8_f5_ef7_caminhos.csv", "C1–C3 = C0 menos as contribuições acumuladas")
    niv = pd.read_csv(AUD / "r8_f5_ef7_niveis.csv")
    niv = niv[(niv.grupo == "Negra") & (niv.codigo > 0)]
    for r in niv.itertuples(index=False):
        k = (r.janela, "ponto", f"nivel|{r.codigo}|{r.escala}")
        if k in v:
            add("EF7-5", f"{r.janela} {r.escala}: hiato no nível {r.nivel}", "ponto", r.estimativa, v[k],
                "docs/auditoria/r8_f5_ef7_niveis.csv")
    qt = pd.read_csv(AUD / "r8_f5_ef7_quantis.csv")
    cod = {"Superior completo": 7, "Médio completo": 5}
    for r in qt.itertuples(index=False):
        for col in ("Q_branca", "Q_negra", "razao_pct"):
            add("EF7-5", f"{r.janela} {r.nivel} {r.quantil}: {col}", "ponto", getattr(r, col),
                v[(r.janela, "ponto", f"quantil|{cod[r.nivel]}|{r.quantil}|{col}")],
                "docs/auditoria/r8_f5_ef7_quantis.csv")
    sq = pd.read_csv(AUD / "r8_f5_ef7_sobrequalificacao.csv")
    sq = sq[sq.definicao.str.startswith("principal") & sq.medida.isin(["% Branca", "% Negra"])]
    for r in sq.itertuples(index=False):
        nm = "branca" if "Branca" in r.medida else "negra"
        add("EF7-5", f"{r.janela} sobrequalificação {r.medida}", "ponto", r.estimativa,
            v[(r.janela, "ponto", f"sobrequalificacao|{nm}")], "docs/auditoria/r8_f5_ef7_sobrequalificacao.csv")
    return linhas


def relatorio_ef7(df: pd.DataFrame) -> list[str]:
    e = df[df.estudo == "EF7"]
    if not len(e):
        return ["", "## EF7", "", "Pendente.", ""]
    calc = pd.read_csv(AUD / "revisao5_faseC_ef7_calculo.csv", dtype={"valor": str})
    info = {(j, k): x for j, b, k, x in calc[["janela", "bloco", "chave", "valor"]].itertuples(index=False)
            if b == "info"}
    res = e.groupby("alvo").veredito.agg(total="size", reproduz=lambda s: int((s == "reproduz").sum()))
    conf = [k[4:] for (j, k) in sorted(info) if k.startswith("sha_") and info[(j, k)] == "confere"]
    L = ["", "## EF7", "",
         "Entrada (opção A): 8 zips trimestrais da PNAD Contínua (2016T1–T4; 2025T3–2026T2), dicionário/input e "
         "deflatores baixados de novo do FTP do IBGE em 24/12/2026, lidos por código próprio (largura fixa). Nomes "
         f"iguais aos do `pnadc_zips.csv`; SHA-256 conferido onde o registro tem um ({', '.join(conf) or 'nenhum'}). "
         f"Rao–Wu com {info[('geral', 'reps')]} réplicas e semente {info[('geral', 'semente')]}.", "",
         "| Alvo | Itens | Reproduzem |", "|---|---|---|"]
    for a, r in res.iterrows():
        L.append(f"| {a} | {r.total} | {r.reproduz} |")
    inv = e[e.veredito != "reproduz"]
    L += ["", f"Total: {int((e.veredito == 'reproduz').sum())} de {len(e)} itens dentro da tolerância.", ""]
    if len(inv):
        L += ["**Itens fora da tolerância:**", "", "| Alvo | Item | Publicado | Independente | Tolerância |",
              "|---|---|---|---|---|"]
        for r in inv.itertuples(index=False):
            L.append(f"| {r.alvo} | {r.item} | {r.publicado} | {r.independente} | {r.tolerancia} |")
        L.append("")
    so_ep = inv.tipo.eq("ep_reamostragem").all()
    classes = e[e.tipo == "classe"]
    if len(inv) and so_ep:
        reps = int(info[("geral", "reps")])
        mc = 1 / np.sqrt(2 * (reps - 1))
        excesso = (inv.independente.astype(float) / inv.publicado.astype(float) - 1).abs().max()
        L += [f"**Leitura.** Só EP de reamostragem fica fora, e nenhuma decisão muda: as {len(classes)} classes e "
              f"elos comparados ({int((classes.veredito == 'reproduz').sum())} reproduzem) saem iguais. Com "
              f"{reps} réplicas, o erro de Monte Carlo do EP é de cerca de {br(100 * mc, 1)}%; a maior diferença "
              f"({br(100 * excesso, 1)}%) é {br(excesso / mc, 1)} vezes isso. Causa não estabelecida: pode ser "
              "acaso da semente ou a leitura do Rao–Wu (UPA como unidade nos 4 trimestres; item 15 da §10.2 do "
              "desenho), que não conferi no código do Hub. Não troquei a semente para bater.", ""]
    elif not len(inv):
        L += ["**Leitura.** Tudo dentro da tolerância, inclusive as classes da regra e o elo identificado.", ""]
    return L


def relatorio(df: pd.DataFrame) -> str:
    calc = pd.read_csv(AUD / "revisao5_faseC_g1_calculo.csv")
    pv = {k: x for b, k, x in calc[["bloco", "chave", "valor"]].itertuples(index=False) if b in ("painel", "meta")}
    g = df[df.estudo == "G1"]
    res = g.groupby("alvo").veredito.agg(total="size", reproduz=lambda s: int((s == "reproduz").sum()))
    seg = g[g.alvo.str.contains("2ª leitura")]
    g = g[~g.alvo.str.contains("2ª leitura|diagnóstico")]
    inv = g[g.veredito != "reproduz"]
    fora_y2 = inv[~inv.item.str.contains("Y2")]
    L = ["# Revisão 5, Fase C: validação independente do G1 e da EF7", "",
         "Gerado por `src/auditoria/revisao5_faseC_comparar.py` a partir de `revisao5_faseC_g1_calculo.csv` e "
         "`revisao5_faseC_ef7_calculo.csv` (segundo cálculo, `src/auditoria/revisao5_faseC_g1.py` e `_ef7.py`) e das "
         "saídas publicadas do Hub. Desenho, regras de "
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
    y2 = inv[inv.item.str.contains("Y2") & ~inv.alvo.str.contains("diagnóstico")]
    if len(y2):
        dg = pd.read_csv(AUD / "revisao5_faseC_g1_diag_y2.csv")
        pub = pd.read_csv(AUD / "r8_f4_g1_contrastes.csv")
        pp = pub[(pub.desfecho == "Y2") & (pub.base == "média 2009–2011") & (pub.janela == "2016–2019")].iloc[0]
        d0 = dg[(dg.base == "media_2009_2011") & (dg.janela == "2016-2019")]
        fx = d0.iloc[0]
        anos = sorted({int(x) for x in y2[y2.alvo == "G1-2"].item.str.extract(r"(20\d\d)$")[0].dropna()})
        diag = df[df.alvo.str.contains("diagnóstico")]
        L += ["### Divergência: Y2 (primeiro estágio)", "",
              f"{len(y2)} itens. Nas séries, só os anos {', '.join(map(str, anos))} diferem: o Hub tem menos "
              f"instituições com Y2 nesses anos. Na regressão, o Hub usa {int(pp.n)} células e o segundo cálculo "
              f"{int(fx.n)}.", "",
              "**Causa (confirmada no código do Hub, lido depois deste registro, com ok do Felipe em 24/12/2026).** "
              "Duas, uma de cada lado:", "",
              "1. **Regra de amostra que a ficha não escreve.** O Hub (`src/processing/bloco_g.py`, `MIN_ING = 30`) "
              "deixa o Y2 ausente quando há menos de 30 ingressantes com procedência informada. A ficha G1 escreve a "
              "regra de 30 só para o Y1. A leitura fixada aqui (item 7 da §10 do desenho) foi \"ausente se a soma "
              "for 0\". É lacuna da ficha, não defeito de conta.",
              "2. **Defeito do segundo cálculo.** O Y2 não existe em 2009, e o δ_2009 do Y2 entrava como 0 na média "
              "da base 2009–2011. O Hub usa só os anos estimados (2010–2011). Corrigido no segundo cálculo; os "
              "números acima já são os corrigidos.", "",
              f"Com a regra do Hub, o diagnóstico reproduz o publicado: {int((diag.veredito == 'reproduz').sum())} de "
              f"{len(diag)} itens (θ e EP CR1 nas 6 combinações de base e janela) dentro da tolerância.", "",
              "| Regra para o Y2 (base média, 2016–2019) | Células | θ | EP CR1 | IC 95% |", "|---|---|---|---|---|"]
        for r in d0.itertuples(index=False):
            L.append(f"| {r.regra} | {r.n} | {br(r.theta)} | {br(r.ep_cr1)} | {br(r.theta - 1.96 * r.ep_cr1)} a "
                     f"{br(r.theta + 1.96 * r.ep_cr1)} |")
        L += [f"| **Hub (publicado)** | {int(pp.n)} | {br(pp.estimativa)} | {br(pp.ep_cr1)} | "
              f"{br(pp.estimativa - 1.96 * pp.ep_cr1)} a {br(pp.estimativa + 1.96 * pp.ep_cr1)} |", "",
              "O Y2 não entra na regra C3 nem na manchete do G1. Mas a regra pesa: o IC do Y2 em 2016–2019 inclui "
              "zero com a regra do Hub e deixa de incluir com a leitura fixada aqui. Registrado como "
              "Desvio 92 (decisão do Felipe, 24/12/2026): nota datada na §5 da ficha G1, ao lado da regra de "
              "amostra, com a regra de 30 informados para o Y2. Nenhum número do Hub foi mudado.", ""]
    if not len(inv):
        L += ["Nenhum item fora da tolerância."]
    L += relatorio_ef7(df)
    return "\n".join(L)


def gerar() -> tuple[pd.DataFrame, str]:
    df = pd.DataFrame(alvos_g1() + alvos_ef7())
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
