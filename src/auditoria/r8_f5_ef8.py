"""Rumo ao 8, Fase 5, EF8: mapa do funil (síntese de EF1–EF7). Nada é estimado de novo: cada número é lido dos
CSV/JSON das fichas de origem em docs/auditoria; as regras são as leituras L1–L10 da §13 da ficha EF8.

Saídas (docs/auditoria): r8_f5_ef8_mapa.csv, r8_f5_ef8_candidatas.csv, r8_f5_ef8_conflitos.csv,
r8_f5_ef8_cadeia.csv, r8_f5_ef8_parada.csv, r8_f5_ef8_decisao.json.

Uso:
    python -m src.auditoria.r8_f5_ef8
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]
A = R / "docs" / "auditoria"
E = R / "docs" / "studies"
Z = 1.959963984540054
PRINC, J16 = "2025T3-2026T2", "2016"
JANELAS = [PRINC, J16]
ELOS = ["T0", "P", "τ1", "τ2", "τ3", "τ4", "S"]
DESC = {"T0": "acesso: frequenta (6–14)", "P": "permanência: frequenta | EF e EM incompleto (15–17)",
        "τ1": "conclusão do EF aos 16", "τ2": "EM | EF, aos 19", "τ3": "ingresso no superior | EM, 18–24",
        "τ4": "conclusão do superior | ingresso, 25–29", "S": "salário: hiato de renda, P1 da manchete, 25–64"}
NAO_DECIDIDA = ("indeterminado", "não identificado", "sem diferença bruta detectada")


def j(nome: str) -> dict:
    return json.loads((A / nome).read_text(encoding="utf-8"))


def decidida(classe: str) -> bool:
    return not any(str(classe).startswith(x) for x in NAO_DECIDIDA)


# ------------------------------------------------------------------------------------------------- candidatas
def candidatas() -> pd.DataFrame:
    """L4/L5: análises ligadas a cada elo que produzem R = condicional ÷ bruta, por janela."""
    li = []
    ef3 = j("r8_f5_ef3_decisao.json")["regra_A_dentro"]
    for r in ef3:
        elo = {"anos iniciais": "τ1", "anos finais": "τ1", "médio": "τ2"}[r["etapa"]]
        li.append(dict(janela=r["janela"], elo=elo, fonte="EF3", analise=f"distorção 2+, {r['etapa']}",
                       fator="rede × área × UF (dentro)", desfecho="precursor (distorção idade-série)",
                       R=r["R"], R_ic_inf=r["ic_R"][0], R_ic_sup=r["ic_R"][1], classe=r["classe"]))
    r4 = j("r8_f5_ef5_decisao.json")["R4"]
    for r in r4:
        if r["peso_pi"] != "conjunta":
            continue
        jan = PRINC if r["ano"] == 2025 else J16
        li.append(dict(janela=jan, elo=r["elo"].split()[0], fonte="EF5 R4", analise=f"{r['elo']} (Visita 5 {r['ano']})",
                       fator="renda domiciliar per capita (terços de VD5008)", desfecho="o próprio elo",
                       R=r["razao_W_B"], R_ic_inf=r["ic_inferior"], R_ic_sup=r["ic_superior"], classe=r["classe"]))
    ef4 = j("r8_f5_ef4_decisao.json")["regra"]
    for nivel, elo in (("medio", "τ2"), ("superior", "τ4")):
        for v, d in ef4[nivel]["por_versao"].items():
            for jan in JANELAS:  # PNAD 2014, única: vale para as duas janelas (L5)
                li.append(dict(janela=jan, elo=elo, fonte="EF4", analise=f"{nivel} completo, versão {v} (PNAD 2014, 25–64)",
                               fator="origem (escolaridade e ocupação dos pais, UF e área aos 15; S4)",
                               desfecho="nível acumulado, 25–64, PNAD 2014", R=d["R"], R_ic_inf=np.nan,
                               R_ic_sup=np.nan, classe=d["classe"]))
    ef7 = j("r8_f5_ef7_decisao.json")
    for jan in JANELAS:
        d = ef7[jan]["decisao"]["Negra"]["PPML"]
        li.append(dict(janela=jan, elo="S", fonte="EF7", analise="regra §5, PPML (log ao lado no mapa)",
                       fator=f"instrução (trilha; maior elo Shapley {d['maior']})", desfecho="o próprio elo",
                       R=d["R"], R_ic_inf=d["ic_R"][0], R_ic_sup=d["ic_R"][1], classe=d["classe"]))
    c = pd.DataFrame(li)
    c["decidida"] = c["classe"].map(decidida)
    return c


# ------------------------------------------------------------------------------------------------- outros
def outros(jan: str) -> dict[str, list[str]]:
    """L4: testados fora da seleção de fator (texto com o resultado lido da origem)."""
    o: dict[str, list[str]] = {e: [] for e in ELOS}
    ef2 = j("r8_f5_ef2_decisao.json")
    o["P"].append("EF2.3 ordem trabalho × saída: " + ef2["hipoteses"]["H3 (trabalho precede saída)"])
    o["τ2"].append("EF2.2 trabalho 18–19 (renda, origem): " + "; ".join(
        f"{r['janela']}: {r['classe']}" for r in ef2["regra_EF2.2"] if r["idade"] == "18–19"))
    o["τ2"].append("EF2 H5 'precisa trabalhar': " + "; ".join(f"{r['serie']} {r['H5']}" for r in ef2["H5"]))
    ef3 = j("r8_f5_ef3_decisao.json")
    o["τ1"].append(f"EF3 regra B (ecológica, 2024): {ef3['H4']}")
    o["τ2"].append(f"EF3 regra B (ecológica, 2024): {ef3['H4']}")
    ef5 = j("r8_f5_ef5_decisao.json")
    o["τ2"].append(f"EF5 R1 gravidez/cuidado: {ef5['R1']['classe']}")
    o["τ2"].append(f"EF5 R2 homicídio 15–29: {ef5['R2']['classe']}")
    jr3 = jan
    for r in ef5["R3"]:
        if r["janela"] == jr3:
            o["τ2"].append(f"EF5 R3 rural × urbano, {r['desfecho']}: {r['classe']}")
    o["τ2"].append("EF4.3 território por UF: descritivo, sem regra")
    o["τ4"].append("EF4.3 território por UF: descritivo, sem regra")
    ef6 = j("r8_f5_ef6_decisao.json")
    acesso = ef6["acesso_evasao_principal"] if jan == PRINC else ef6["acesso_evasao_2016"]
    o["τ3"].append(f"EF6 acesso × evasão: {acesso}")
    o["τ3"].append(f"EF6 segmentação por tipo (2023): {ef6['segmentacao']}")
    o["τ3"].append("G1 cotas (Fase 4): saída C do C3, não identificado")
    o["τ4"].append(f"EF6 pseudo-coorte (evasão): {ef6['evasao_registro']}")
    return o


# ------------------------------------------------------------------------------------------------- parada
def item_parada(ficha: str) -> str:
    s = (E / ficha / "ficha.md").read_text(encoding="utf-8")
    m = re.search(rf"<!-- r8f5:{ficha.lower()}:s11:inicio -->(.*?)<!-- r8f5:{ficha.lower()}:s11:fim -->", s, re.S)
    assert m, f"{ficha}: §11 sem marcadores"
    p = re.search(r"^- Ponto de parada:(.*?)(?=^- |\Z)", m.group(1), re.S | re.M)
    assert p, f"{ficha}: §11 sem item 'Ponto de parada'"
    return " ".join(p.group(1).split())


PARADA_EF1 = ("a PNADC não vê o que vem antes do fundamental (pré-escola, alfabetização) nem a frequência efetiva; "
              "para T0/P seria preciso registro escolar com frequência por aluno")
FONTES_PARADA = {"T0": ["EF1"], "P": ["EF1"], "τ1": ["EF3", "EF5"], "τ2": ["EF3", "EF4", "EF5"],
                 "τ3": ["EF5", "EF6"], "τ4": ["EF6", "EF4"], "S": ["EF7"]}
DADO_NOVO = [  # L8: união dos "seria preciso/faltam" dos itens de parada, cada um com a fonte e o pedido
    ("EF1", "registro escolar com frequência por aluno (pré-escola e EF)", "INEP: microdado de matrícula identificado [a confirmar]"),
    ("EF3", "microdado de matrícula com cor/raça e identificador de aluno (fluxo individual, mesma escola e série)",
     "INEP, acesso restrito/SEDAP [a confirmar]"),
    ("EF4", "suplemento de mobilidade recente ou painel longitudinal com origem e trajetória escolar",
     "IBGE (novo suplemento) [a confirmar]"),
    ("EF5", "registro escolar de disciplina por cor/raça", "INEP/redes estaduais [a confirmar]"),
    ("EF5", "gravidez com data relativa ao abandono (painel)", "ligação SINASC × matrícula [a confirmar]"),
    ("EF5", "homicídio no entorno da escola", "SIM georreferenciado × Censo Escolar [a confirmar]"),
    ("EF6", "painel de alunos do Censo Superior com a cor do ingresso fixada", "INEP, acesso restrito [a confirmar]"),
    ("EF7", "trajetória escolar (escola, curso, IES) ligada por pessoa a vínculo e salário (RAIS)",
     "INEP + MTE, acesso restrito [a confirmar]"),
]


def parada() -> pd.DataFrame:
    txt = {f: item_parada(f) for f in ["EF3", "EF4", "EF5", "EF6", "EF7"]}
    txt["EF1"] = PARADA_EF1
    return pd.DataFrame([dict(elo=e, fonte=f, ponto_de_parada=txt[f]) for e in ELOS for f in FONTES_PARADA[e]])


# ------------------------------------------------------------------------------------------------- mapa
def mapa(cand: pd.DataFrame) -> pd.DataFrame:
    ne = pd.read_csv(A / "r8_f5_ef1_niveis_elos.csv")
    ne = ne[(ne["tipo"] == "elo no tempo") & (ne["comparacao"] == "Branca / Negra")]
    ef7 = j("r8_f5_ef7_decisao.json")
    cam = pd.read_csv(A / "r8_f5_ef7_caminhos.csv")
    li = []
    for jan in JANELAS:
        out = outros(jan)
        for k, elo in enumerate(ELOS, 1):
            r: dict = dict(janela=jan, ordem=k, elo=elo, descricao=DESC[elo], classe_diferenca="descritiva")
            if elo != "S":
                x = ne[(ne["janela"] == jan) & (ne["elo_id"] == elo)]
                assert len(x) == 1, (jan, elo, len(x))
                x = x.iloc[0]
                r.update(fonte_diferenca="EF1", escala="p.p. (proporção que passa)", dif=x["dif_pp"],
                         dif_ic_inf=x["dif_pp"] - Z * x["ep_dif_pp"], dif_ic_sup=x["dif_pp"] + Z * x["ep_dif_pp"],
                         ep_dif=x["ep_dif_pp"], ln_razao=x["estimativa"], ln_ic_inf=x["ic_inferior"],
                         ln_ic_sup=x["ic_superior"], classe_ef1=x["classe"], dif_log=np.nan, dif_log_ic_inf=np.nan,
                         dif_log_ic_sup=np.nan, R_log=np.nan)
            else:
                d = ef7[jan]["decisao"]["Negra"]
                hp = cam[(cam["janela"] == jan) & (cam["estatistica"] == "Negra|PPML|h|0")].iloc[0]
                hl = cam[(cam["janela"] == jan) & (cam["estatistica"] == "Negra|log|h|0")].iloc[0]
                assert abs(hp["estimativa"] - d["PPML"]["h0"]) < 1e-9 and abs(hl["estimativa"] - d["log"]["h0"]) < 1e-9
                r.update(fonte_diferenca="EF7", escala="% (PPML: M_B ÷ M_N − 1); lp ao lado", dif=d["PPML"]["h0"],
                         dif_ic_inf=hp["ic_inferior"], dif_ic_sup=hp["ic_superior"], ep_dif=hp["ep_rao_wu"],
                         ln_razao=np.nan, ln_ic_inf=np.nan, ln_ic_sup=np.nan, classe_ef1="difere (EF7: hiato > 0)",
                         dif_log=d["log"]["h0"], dif_log_ic_inf=hl["ic_inferior"], dif_log_ic_sup=hl["ic_superior"],
                         R_log=d["log"]["R"])
            c = cand[(cand["janela"] == jan) & (cand["elo"] == elo)]
            dec = c[c["decidida"]].sort_values("R", kind="stable")
            if len(dec):
                b = dec.iloc[0]
                r.update(fator=b["fator"], fator_fonte=b["fonte"], fator_analise=b["analise"],
                         fator_desfecho=b["desfecho"], fator_R=b["R"], fator_classe=b["classe"],
                         classe_evidencia="associacional")
            else:
                r.update(fator="nenhum decidido" if len(c) else "nenhum testado", fator_fonte="", fator_analise="",
                         fator_desfecho="", fator_R=np.nan, fator_classe="",
                         classe_evidencia="não identificada" if len(c) else "descritiva")
            r["candidatas"] = "; ".join(f"{t.fonte} {t.analise}: R {t.R:.3f} ({t.classe})" for t in c.itertuples())
            r["outros_testados"] = "; ".join(out[elo])
            r["parada_fontes"] = "+".join(FONTES_PARADA[elo])
            li.append(r)
    return pd.DataFrame(li)


# ------------------------------------------------------------------------------------------------- conflitos e decisão
def dominante() -> pd.DataFrame:
    pp = pd.DataFrame(j("r8_f5_ef1_decisao.json")["particao_principal"])
    pp = pp[(pp["faixa"] == "25–29") & (pp["def_ingresso"] == "c3") & (pp["rival"] == "Negra")].copy()
    pp["dif_ic_inf"] = pp["dif_maior_segunda"] - Z * pp["ep_dif"]
    pp["dif_ic_sup"] = pp["dif_maior_segunda"] + Z * pp["ep_dif"]
    pp["decidido"] = pp["dif_ic_inf"] > 0
    pp["H3_ef1"] = pp["decisao_H2_H3"].str.startswith("H3")
    return pp[["janela", "dominante", "dif_maior_segunda", "ep_dif", "dif_ic_inf", "dif_ic_sup", "decidido", "H3_ef1"]]


def conflitos(dom: pd.DataFrame) -> pd.DataFrame:
    ef7 = j("r8_f5_ef7_decisao.json")
    li = []
    for jan in JANELAS:
        dj = dom[dom["janela"] == jan].iloc[0]
        for esc in ("PPML", "log"):
            d = ef7[jan]["decisao"]["Negra"][esc]
            li.append(dict(checagem="c1", janela=jan, leitura_a=f"EF1: elo dominante de ln(N4_B/N4_N) = {dj['dominante']}",
                           leitura_b=f"EF7 {esc}: maior Shapley do hiato de renda = {d['maior']}",
                           situacao="conflito" if d["maior"] != dj["dominante"] else "consistente",
                           mesma_pergunta=False))
            smb = d["superior_menos_basica"]
            lo, hi = smb - Z * d["ep_superior_menos_basica"], smb + Z * d["ep_superior_menos_basica"]
            basica_maior = hi < 0
            li.append(dict(checagem="c2", janela=jan,
                           leitura_a=f"EF1: τ3 + τ4 ≥ 50% de ln(N4_B/N4_N): {'sim' if dj['H3_ef1'] else 'não'}",
                           leitura_b=f"EF7 {esc}: (τ3 + τ4) − (τ1 + τ2) = {smb:.4f} [{lo:.4f}; {hi:.4f}]",
                           situacao="conflito" if (dj["H3_ef1"] and basica_maior) else "consistente",
                           mesma_pergunta=False))
    ef6 = j("r8_f5_ef6_decisao.json")
    for jan, chave in ((PRINC, "acesso_evasao_principal"), (J16, "acesso_evasao_2016")):
        dj = dom[dom["janela"] == jan].iloc[0]
        a = dj["dominante"] == "τ3"
        b = ef6[chave] == "acesso domina"
        li.append(dict(checagem="c3", janela=jan, leitura_a=f"EF1: dominante = {dj['dominante']}",
                       leitura_b=f"EF6: {ef6[chave]}", situacao="consistente" if a == b else "conflito",
                       mesma_pergunta=True))
    ne = pd.read_csv(A / "r8_f5_ef1_niveis_elos.csv")
    ne = ne[(ne["tipo"] == "elo no tempo") & (ne["comparacao"] == "Branca / Negra")]
    for r in j("r8_f5_ef3_decisao.json")["regra_A"]:
        cl = ne[(ne["janela"] == r["janela"]) & (ne["elo_id"] == "τ1")]["classe"].iloc[0]
        antes = r["s"] is not None and r["s"] <= 9
        li.append(dict(checagem="c4", janela=r["janela"], leitura_a=f"EF1: τ1 {cl}",
                       leitura_b=f"EF3: distorção aparece no {r['serie_aparecimento']}",
                       situacao="consistente" if (cl == "difere") == antes else "conflito", mesma_pergunta=True))
    ef2 = j("r8_f5_ef2_decisao.json")
    for jan in JANELAS:
        cl = ne[(ne["janela"] == jan) & (ne["elo_id"] == "P")]["classe"].iloc[0]
        li.append(dict(checagem="c5", janela=jan, leitura_a=f"EF1: P {cl}",
                       leitura_b="EF2.3: " + ef2["hipoteses"]["H3 (trabalho precede saída)"],
                       situacao="perguntas diferentes", mesma_pergunta=False))
    return pd.DataFrame(li)


def decisao(dom: pd.DataFrame, mp: pd.DataFrame, cf: pd.DataFrame) -> dict:
    dp = dom[dom["janela"] == PRINC].iloc[0]
    linha = mp[(mp["janela"] == PRINC) & (mp["elo"] == dp["dominante"])].iloc[0]
    assoc = linha["classe_evidencia"] in ("associacional", "quase-causal")
    bloqueio = cf[(cf["janela"] == PRINC) & cf["mesma_pergunta"] & (cf["situacao"] == "conflito")]
    if bloqueio.empty and dp["decidido"]:
        h2 = "refutada (elo dominante decidido)"
        h1 = "não refutada" if assoc else "não decidida pela classe"
    elif not dp["decidido"]:
        h2, h1 = "não refutada (empate)", "refutada (empate)"
    else:
        h2 = h1 = "não decidido (conflito sobre o elo dominante)"
    alt = cf[cf["checagem"].isin(["c1", "c2"]) & (cf["situacao"] == "conflito")]
    alt_txt = ("não decidido (conflito em " + ", ".join(sorted({f"{a} {b}" for a, b in zip(alt.checagem, alt.janela)}))
               + ")") if len(alt) else "igual à principal"
    return {"dominante_principal": dp["dominante"], "dominante_decidido": bool(dp["decidido"]),
            "dif_maior_segunda": dp["dif_maior_segunda"], "ic": [dp["dif_ic_inf"], dp["dif_ic_sup"]],
            "classe_linha_dominante": linha["classe_evidencia"], "fator_linha_dominante": linha["fator"],
            "H1": h1, "H2": h2, "conflitos_que_bloqueiam": len(bloqueio), "leitura_alternativa_L7": alt_txt,
            "dominante_por_janela": {r.janela: [r.dominante, bool(r.decidido)] for r in dom.itertuples()}}


# ------------------------------------------------------------------------------------------------- cadeia
def cadeia(mp: pd.DataFrame, cand: pd.DataFrame) -> pd.DataFrame:
    """L9: cadeia de porquês para os elos que diferem, janela principal."""
    li = []
    m = mp[mp["janela"] == PRINC].set_index("elo")
    ef6 = j("r8_f5_ef6_decisao.json")
    ef3 = {r["janela"]: r for r in j("r8_f5_ef3_decisao.json")["regra_A"]}
    onde = {"τ1": ("EF3 parte A", f"distorção aparece no {ef3[PRINC]['serie_aparecimento']} ({ef3[PRINC]['classe']})"),
            "τ2": ("EF3 parte A", f"distorção aparece no {ef3[PRINC]['serie_aparecimento']}; dentro de rede × área × UF no médio: "
                   + cand[(cand.janela == PRINC) & (cand.fonte == 'EF3') & (cand.elo == 'τ2')]["classe"].iloc[0]),
            "τ3": ("EF6", f"{ef6['acesso_evasao_principal']} (s3 = {ef6['s3_principal']:.3f}); segmentação {ef6['segmentacao']}"),
            "τ4": ("EF6", f"evasão: {ef6['evasao_registro']}"),
            "S": ("EF7.1", "hiato dentro do nível maior no superior completo (ver EF7 §10)")}
    for elo in ["τ1", "τ2", "τ3", "τ4", "S"]:
        x = m.loc[elo]
        if elo != "S" and x["classe_ef1"] != "difere":
            continue
        n1 = (f"{x['dif']:.2f} p.p. [{x['dif_ic_inf']:.2f}; {x['dif_ic_sup']:.2f}]" if elo != "S"
              else f"{x['dif']:.2f}% [{x['dif_ic_inf']:.2f}; {x['dif_ic_sup']:.2f}] (PPML); {x['dif_log']:.4f} lp")
        li += [dict(elo=elo, nivel=1, pergunta=f"O elo {elo} difere entre Branca e Negra?", dado=x["fonte_diferenca"],
                    hipotese="difere", refutaria="IC da ln-razão dentro de ±0,05 (EF1) / hiato com IC incluindo 0 (EF7)",
                    resultado=f"{x['classe_ef1']}: {n1}"),
               dict(elo=elo, nivel=2, pergunta="Onde, na trajetória, a diferença do elo se forma?", dado=onde[elo][0],
                    hipotese="regras das fichas de origem", refutaria="ver ficha de origem", resultado=onde[elo][1]),
               dict(elo=elo, nivel=3, pergunta="Com que fator observado a diferença diminui mais?",
                    dado=x["fator_fonte"] or "EF2–EF6",
                    hipotese="algum fator reduz a diferença a menos da metade",
                    refutaria="R da origem com classe 'persiste'/'não suficiente'",
                    resultado=(f"{x['fator']}: R {x['fator_R']:.3f} ({x['fator_classe']}; {x['fator_desfecho']})"
                               if x["fator_fonte"] else f"{x['fator']} — candidatas: {x['candidatas'] or 'nenhuma'}")),
               dict(elo=elo, nivel=4, pergunta="Por que esse fator (ou o resto) difere por raça?", dado="nenhum nesta trilha",
                    hipotese="—", refutaria="—", resultado="limite do dado: " + x["parada_fontes"])]
    return pd.DataFrame(li)


def main() -> None:
    cand = candidatas()
    mp = mapa(cand)
    dom = dominante()
    cf = conflitos(dom)
    dec = decisao(dom, mp, cf)
    cad = cadeia(mp, cand)
    par = parada()
    cand.to_csv(A / "r8_f5_ef8_candidatas.csv", index=False)
    mp.to_csv(A / "r8_f5_ef8_mapa.csv", index=False)
    cf.to_csv(A / "r8_f5_ef8_conflitos.csv", index=False)
    cad.to_csv(A / "r8_f5_ef8_cadeia.csv", index=False)
    par.to_csv(A / "r8_f5_ef8_parada.csv", index=False)
    pd.DataFrame(DADO_NOVO, columns=["fonte", "dado", "pedido"]).to_csv(A / "r8_f5_ef8_dado_novo.csv", index=False)
    (A / "r8_f5_ef8_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1, default=float),
                                              encoding="utf-8")
    print(json.dumps(dec, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
