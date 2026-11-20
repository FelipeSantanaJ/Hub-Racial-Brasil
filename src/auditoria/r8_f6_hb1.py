"""Rumo ao 8, Fase 6, ficha HB1: revisão de `agregacoes_habitacao.py` pelas regras 5 e 6.

Lê as tabelas regeneradas (`data/processed/habitacao_*`), as de antes (git, `REV_ANTES`), o microdado da Visita 1
(extração v1) e os replicados (`pnadc_anual_visita1_rep`), e grava em `docs/auditoria/`:

- `r8_f6_hb1_checklist.csv`   — os 9 itens da §3 (passa / falha / não se aplica) e a evidência;
- `r8_f6_hb1_antes_depois.csv` — cada célula (tabela × ano/região × indicador × grupo) antes e depois;
- `r8_f6_hb1_contagens.csv`   — esgoto reclassificado (sem banheiro/sanitário), vazio com instalação,
                                 S01006 = 0 ou vazio, por ano × raça (n e % ponderado);
- `r8_f6_hb1_degraus.csv`     — diferença de pontos nas fronteiras 2018→2019, 2016→2017, 2019→2022 (descritivo);
- `r8_f6_hb1_vintage2025.csv` — 2025 extração v1 (input 20260508) × v2 (20260923), por variável;
- `r8_f6_hb1_replicados.csv`  — EP linearização × EP replicados (Var = Σ(θ_r − θ̂)² ÷ (R − 1), como na Fase 1),
                                 2019 e 2024, esgoto e água, Negra e Branca e hiato; critério razão em [0,90; 1,10].

Uso: python -X utf8 -m src.auditoria.r8_f6_hb1
"""
from __future__ import annotations

import io
import json
import subprocess
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.inference import variancia
from src.processing import agregacoes_habitacao as hab
from src.utils import pnadc_core as core

REPO = Path(__file__).resolve().parents[2]
PROC = REPO / "data" / "processed"
AUD = REPO / "docs" / "auditoria"
REP = REPO / "data" / "raw" / "pnadc_anual_visita1_rep"
V2 = REPO / "data" / "raw" / "pnadc_anual_v2" / "visita1" / "parquet"
REV_ANTES = "fd6608c"  # último commit que gerou as tabelas habitacao_* (9a20f2b no _meta.json)
TABELAS = {"racial": ("habitacao_hiato_racial", ["ano", "indicador", "raca_cor"]),
           "genero": ("habitacao_hiato_racial_genero", ["ano", "indicador", "grupo"]),
           "regional": ("habitacao_hiato_regional", ["regiao", "indicador", "raca_cor"])}
CHAVES = ["UPA", "V1008", "V1014", "V2003"]
COLS_CMP = ["V1032", "V2010", "V2005", "V2001", "S01002", "S01006", "S01007", "S01011A", "S01011B", "S01011C",
            "S01012A", "S01017"]


def _git_parquet(rev: str, nome: str) -> pd.DataFrame:
    b = subprocess.run(["git", "show", f"{rev}:data/processed/{nome}.parquet"], cwd=REPO, capture_output=True,
                       check=True).stdout
    return pd.read_parquet(io.BytesIO(b))


def base() -> pd.DataFrame:
    df = hab.construir_indicadores(hab.carregar_base())
    df = core.aplicar_recorte2(df)
    df = core.aplicar_recorte1(df)
    df["ano"] = df["ano"].astype(int)
    return df


def antes_depois() -> pd.DataFrame:
    linhas = []
    for tab, (nome, chave) in TABELAS.items():
        a = _git_parquet(REV_ANTES, nome)
        d = pd.read_parquet(PROC / f"{nome}.parquet")
        for x in (a, d):
            for c in chave:
                x[c] = x[c].astype(str)
        m = a.merge(d, on=chave, how="outer", suffixes=("_antes", "_depois"), indicator=True)
        m.insert(0, "tabela", tab)
        linhas.append(m[["tabela"] + chave + ["media_antes", "media_depois", "hiato_media_antes",
                                              "hiato_media_depois", "ep_hiato_antes", "ep_hiato_depois",
                                              "publicavel_antes", "publicavel_depois", "_merge"]]
                      .rename(columns={"raca_cor": "grupo_ou_raca", "grupo": "grupo_ou_raca",
                                       "regiao": "ano_ou_regiao", "ano": "ano_ou_regiao"}))
    out = pd.concat(linhas, ignore_index=True)
    out["d_media"] = out["media_depois"] - out["media_antes"]
    out["d_hiato"] = out["hiato_media_depois"] - out["hiato_media_antes"]
    out["d_ep_hiato"] = out["ep_hiato_depois"] - out["ep_hiato_antes"]
    out["situacao"] = out["_merge"].map({"both": "nas duas", "left_only": "só antes", "right_only": "só depois"})
    return out.drop(columns="_merge")


def contagens(df: pd.DataFrame) -> pd.DataFrame:
    s01006 = pd.to_numeric(df["S01006"], errors="coerce")
    tem_dado = df["esgoto_adequado_com_banheiro"].notna()
    df = df.assign(
        reclass_sem_banheiro=(df["sem_banheiro_nem_sanitario"] == 1).astype(float),
        esgoto_vazio_com_instalacao=(df["esgoto_adequado"].isna() & ~tem_dado).astype(float),
        s01006_zero=(s01006 == 0).astype(float), s01006_vazio=s01006.isna().astype(float))
    linhas = []
    for (ano, raca), g in df[df["raca_cor"].isin(["Branca", "Negra"])].groupby(["ano", "raca_cor"], observed=True):
        w = g[hab.PESO].to_numpy(float)
        for c in ["reclass_sem_banheiro", "esgoto_vazio_com_instalacao", "s01006_zero", "s01006_vazio"]:
            y = g[c].to_numpy(float)
            linhas.append({"ano": ano, "raca_cor": raca, "contagem": c, "n": int(y.sum()),
                           "pct_ponderado": 100 * float((w * y).sum() / w.sum())})
    return pd.DataFrame(linhas)


def degraus() -> pd.DataFrame:
    d = pd.read_parquet(PROC / "habitacao_hiato_racial.parquet")
    d = d[d["raca_cor"].isin(["Branca", "Negra"])]
    fronteiras = [(2016, 2017, "tem_banheiro_exclusivo"), (2018, 2019, "esgoto_adequado"),
                  (2018, 2019, "esgoto_adequado_com_banheiro")]
    fronteiras += [(2019, 2022, i) for i in hab.INDICADORES if i != "tem_banheiro_ou_sanitario_2016"]
    linhas = []
    for a0, a1, ind in fronteiras:
        for raca in ["Branca", "Negra"]:
            v = d[(d["indicador"] == ind) & (d["raca_cor"] == raca)].set_index("ano")
            m0 = v["media"].get(a0, np.nan)
            m1 = v["media"].get(a1, np.nan)
            linhas.append({"indicador": ind, "de": a0, "para": a1, "raca_cor": raca, "media_de": m0,
                           "media_para": m1, "diferenca_pp": 100 * (m1 - m0)})
    return pd.DataFrame(linhas)


def vintage2025() -> pd.DataFrame:
    con = duckdb.connect()
    v1 = con.execute(f"SELECT * FROM read_parquet('{(hab.RAW_DIR / 'ano=2025').as_posix()}/*.parquet')").df()
    v2 = con.execute(f"SELECT * FROM read_parquet('{(V2 / 'ano=2025').as_posix()}/*.parquet')").df()
    m = v1.merge(v2, on=CHAVES, how="outer", suffixes=("_v1", "_v2"), indicator=True)
    linhas = [{"variavel": "linhas", "v1": len(v1), "v2": len(v2),
               "so_v1": int((m["_merge"] == "left_only").sum()), "so_v2": int((m["_merge"] == "right_only").sum()),
               "diferentes": np.nan}]
    ambos = m[m["_merge"] == "both"]
    for c in COLS_CMP:
        if f"{c}_v1" not in ambos or f"{c}_v2" not in ambos:
            linhas.append({"variavel": c, "v1": f"{c}_v1" in ambos, "v2": f"{c}_v2" in ambos, "so_v1": np.nan,
                           "so_v2": np.nan, "diferentes": np.nan})
            continue
        # vazio × vazio é igual (a 1ª rodada comparava NaN com NaN como diferente; corrigido 20/11/2026)
        a = ambos[f"{c}_v1"].astype(object).where(ambos[f"{c}_v1"].notna(), "").astype(str).str.strip()
        b = ambos[f"{c}_v2"].astype(object).where(ambos[f"{c}_v2"].notna(), "").astype(str).str.strip()
        if c in ("V1032", "V2001", "S01006", "S01011A", "S01011B"):
            a = pd.to_numeric(a, errors="coerce")
            b = pd.to_numeric(b, errors="coerce")
            dif = ~((a == b) | (a.isna() & b.isna()))
        else:
            dif = a != b
        linhas.append({"variavel": c, "v1": len(ambos), "v2": len(ambos), "so_v1": np.nan, "so_v2": np.nan,
                       "diferentes": int(dif.sum())})
    return pd.DataFrame(linhas)


def replicados(df: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for ano in (2019, 2024):
        caminho = REP / f"ano={ano}" / "replicados.parquet"
        if not caminho.exists():
            linhas.append({"ano": ano, "indicador": "-", "estatistica": "replicados ausentes"})
            continue
        r = pd.read_parquet(caminho)
        x = df[df["ano"] == ano].copy()
        for c in CHAVES:
            x[c] = x[c].astype(str).str.strip()
            r[c] = r[c].astype(str).str.strip()
        x = x.merge(r, on=CHAVES, how="left", suffixes=("", "_rep"), validate="one_to_one")
        sem_par = int(x["V1032001"].isna().sum())
        dif_peso = float(np.nanmax(np.abs(x["V1032"].to_numpy(float) - x["V1032_rep"].to_numpy(float))))
        reps = [f"V1032{i:03d}" for i in range(1, 201)]
        for ind in ("esgoto_adequado", "agua_rede_geral"):
            s = x.dropna(subset=[ind, hab.PESO, "raca_cor"])
            y, w = s[ind].to_numpy(float), s[hab.PESO].to_numpy(float)
            W = s[reps].to_numpy(float)
            u, e = s["UPA"].to_numpy(object), s["Estrato"].to_numpy(object)
            dn = (s["raca_cor"] == "Negra").to_numpy()
            db = (s["raca_cor"] == "Branca").to_numpy()
            lin = variancia.diferenca_medias_design(y, w, u, e, dn, db)

            def theta(pesos, d):
                return (pesos[d] * y[d, None]).sum(axis=0) / pesos[d].sum(axis=0)

            tn_r, tb_r = theta(W, dn), theta(W, db)
            tn, tb = float(theta(w[:, None], dn)[0]), float(theta(w[:, None], db)[0])
            R = W.shape[1]
            for est, t, tr, ep_lin in [("Negra", tn, tn_r, lin["ep_a"]), ("Branca", tb, tb_r, lin["ep_b"]),
                                        ("hiato Negra-Branca", tn - tb, tn_r - tb_r, lin["ep_diferenca"])]:
                ep_rep = float(np.sqrt(np.sum((tr - t) ** 2) / (R - 1)))
                linhas.append({"ano": ano, "indicador": ind, "estatistica": est, "valor": t, "ep_linearizacao": ep_lin,
                               "ep_replicados": ep_rep, "razao": ep_lin / ep_rep,
                               "passa": bool(0.90 <= ep_lin / ep_rep <= 1.10),
                               "linhas_sem_replicado": sem_par, "max_dif_V1032": dif_peso})
    return pd.DataFrame(linhas)


def checklist(cont: pd.DataFrame, ad: pd.DataFrame, rep: pd.DataFrame) -> pd.DataFrame:
    metas = {n: json.loads((PROC / f"{n}.parquet._meta.json").read_text(encoding="utf-8"))
             for n in [v[0] for v in TABELAS.values()] + ["habitacao_hiato_racial_domicilio"]}
    marca = [m["codigo"]["commit"] for m in metas.values()]
    rep_ok = bool(len(rep) and rep.get("passa", pd.Series(dtype=bool)).all() and "valor" in rep)
    muda = ad[(ad["situacao"] == "nas duas") & ((ad["d_media"].abs() > 1e-9) | (ad["d_hiato"].abs() > 1e-9)
                                              | (ad["d_ep_hiato"].abs() > 1e-6))]
    zero = cont[cont["contagem"] == "s01006_zero"]["n"].sum()
    itens = [
        (1, "Unidade e universo declarados", "falha (corrigido)",
         "antes: _meta 'Moradores (pessoas)' sem 'própria raça' e esgoto só entre quem tem banheiro sem dizer; "
         "depois: populacao declara pessoa/própria raça e domicílio/responsável; esgoto sobre todos (Desvio 62 b)"),
        (2, "Estimando do hiato declarado", "falha (corrigido)",
         "antes: _meta sem estimando; parede_alvenaria omitia taipa revestida; depois: 'estimando' e 'indicadores'"),
        (3, "EP design-based", "passa (docstring corrigida)",
         "diferenca_medias_design (Taylor estrato/UPA, covariância); docstring dizia 'Welch'"),
        (4, "Validação do EP (replicados 2019 e 2024)", "passa" if rep_ok else "falha",
         f"{int(rep['passa'].sum()) if 'passa' in rep else 0} de {len(rep)} razões em [0,90; 1,10]"),
        (5, "Harmonização", "falha (corrigido)",
         "esgoto conferia com o dicionário; banheiro 2016 tinha conceito mais largo (Desvio 63 a); "
         "tests/test_habitacao_harmonizacao.py"),
        (6, "Quebras de série", "passa (relatadas)", "r8_f6_hb1_degraus.csv; _meta 'quebras_de_serie'"),
        (7, "Adensamento S01006 = 0", "passa" if zero == 0 else "falha",
         f"S01006 = 0 em {int(zero)} pessoas (Branca/Negra, 8 anos)"),
        (8, "Supressão (publicavel)", "passa", "coluna publicavel presente; uso em gráficos: Desvio 31 (Fase 8)"),
        (9, "Árvore limpa", "passa" if not any(c.endswith("-modificado") for c in marca) else "falha",
         f"commits: {sorted(set(marca))}"),
    ]
    out = pd.DataFrame(itens, columns=["item", "descricao", "resultado", "evidencia"])
    out.attrs["celulas_que_mudam"] = len(muda)
    return out


def main() -> None:
    df = base()
    cont = contagens(df)
    ad = antes_depois()
    rep = replicados(df)
    deg = degraus()
    vin = vintage2025()
    ck = checklist(cont, ad, rep)
    for nome, t in [("checklist", ck), ("antes_depois", ad), ("contagens", cont), ("degraus", deg),
                    ("vintage2025", vin), ("replicados", rep)]:
        t.to_csv(AUD / f"r8_f6_hb1_{nome}.csv", index=False, encoding="utf-8")
    print(ck.to_string(index=False))
    print("células que mudam (nas duas):", ck.attrs["celulas_que_mudam"])
    print(ad["situacao"].value_counts().to_string())
    print(rep.to_string(index=False))
    print(vin.to_string(index=False))


if __name__ == "__main__":
    main()
