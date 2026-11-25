"""Fase 8 · adendo do Desvio 76 · A6: verificação das marcas das 4 tabelas de extremos.

(1) Colunas que já existiam: idênticas às do parquet anterior (≤ 1e-9 relativo; era 1e-12 no adendo, mais apertado
    que a reprodutibilidade do gerador — Desvio 77, opção a, decisão do Felipe em 25/11/2026).
(2) Verificação independente de 10 linhas (semente 20261125, rodízio entre as 4 tabelas): refaz a fatia no
    microdado e calcula o CV por `variancia.erro_padrao_media_design` (outra implementação, linha a linha) com o
    universo do trimestre (todas as UPAs da `base`), e o n_kish por (Σw)²/Σw². Tolerâncias: CV 1e-6, n_kish 1e-9.

Uso: python -m src.auditoria.r8_f8_d76_a6 <pasta com os parquets anteriores>
Saída: docs/auditoria/r8_f8_d76_a6.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.inference import variancia
from src.processing import agregacoes_pnadc as ag

REPO = Path(__file__).resolve().parents[2]
PROC = REPO / "data" / "processed"
SAIDA = REPO / "docs" / "auditoria" / "r8_f8_d76_a6.json"
TABELAS = {"extremos_distribuicao_racial": "pct_do_extremo", "extremos_renda_racial": "renda_media_extremo",
           "extremos_composicao_racial": "pct_no_extremo", "quartis_multi_racial": "pct_do_quartil"}
SEMENTE = 20261125
TOL_ANTIGAS = 1e-9  # Desvio 77 (a)


def colunas_antigas(antes: Path) -> dict:
    out = {}
    for t in TABELAS:
        velho, novo = pd.read_parquet(antes / f"{t}.parquet"), pd.read_parquet(PROC / f"{t}.parquet")
        cols = list(velho.columns)
        try:
            pd.testing.assert_frame_equal(novo[cols], velho, check_dtype=False, rtol=TOL_ANTIGAS, atol=0)
            ok = True
        except AssertionError:
            ok = False
        out[t] = {"linhas": len(novo), "colunas_antigas_identicas": ok,
                  "colunas_novas": [c for c in novo.columns if c not in cols],
                  "publicaveis": int(novo["publicavel"].sum()), "nao_publicaveis": int((~novo["publicavel"]).sum())}
    return out


def amostra() -> list[tuple[str, pd.Series]]:
    rng = np.random.default_rng(SEMENTE)
    filas = {t: pd.read_parquet(PROC / f"{t}.parquet") for t in TABELAS}
    filas = {t: [d.iloc[i] for i in rng.permutation(len(d))] for t, d in filas.items()}
    escolhidas = []
    while len(escolhidas) < 10:
        for t in TABELAS:
            if len(escolhidas) < 10:
                escolhidas.append((t, filas[t].pop(0)))
    return escolhidas


def _grupo(micro: pd.DataFrame, nome: str) -> pd.DataFrame:
    if " · " in nome:
        raca, sexo = nome.split(" · ")
        return micro[(micro["raca_cor"] == raca) & (micro["sexo"] == sexo)]
    return micro[micro["raca_cor"] == nome]


def fatia_e_y(con, t: str, r: pd.Series) -> tuple[pd.DataFrame, np.ndarray]:
    ano, tri = int(r["ano"]), int(r["trimestre"])
    todos = ag._micro_renda_trimestre(con, ano, tri, incluir_amarela=True)
    micro = todos[todos["raca_cor"] != "Amarela"]
    if t == "quartis_multi_racial":
        g = _grupo(micro, r["grupo"])
        fatia = dict(ag._quartis_ponderados(g))[r["quartil"]]
    else:
        q = 0.9 if r["extremo"] == "topo10" else 0.1
        a, b = (q, 1.0) if r["extremo"] == "topo10" else (0.0, q)
        if t == "extremos_distribuicao_racial":
            g = todos if r["escopo_limiar"] == "brasil" else todos[todos["sexo"] == r["grupo_limiar"]]
        else:
            g = _grupo(micro, r["grupo"])
        fatia = ag._fatia_ponderada(g, a, b)
    if t == "extremos_distribuicao_racial":
        return fatia, (fatia["raca_cor"] == r["raca_cor"]).to_numpy(float)
    if t == "extremos_renda_racial":
        return fatia, fatia["renda_habitual_real"].to_numpy(float)
    if r["dimensao"] == "geracao":
        fatia = fatia[fatia["geracao"].isin(ag._GERACOES_VALIDAS)]
    return fatia, (fatia[r["dimensao"]].astype(str) == str(r["categoria"])).to_numpy(float)


def independente(con) -> list[dict]:
    linhas = []
    for t, r in amostra():
        fatia, y = fatia_e_y(con, t, r)
        univ = con.execute(f"SELECT DISTINCT estrato, upa FROM base WHERE ano = {int(r['ano'])} "
                           f"AND trimestre = {int(r['trimestre'])}").df()
        # UPAs do universo sem ninguém da fatia entram com z = 0 (uma linha fora do domínio cada)
        w = np.concatenate([fatia["peso"].to_numpy(float), np.ones(len(univ))])
        yy = np.concatenate([y, np.zeros(len(univ))])
        upa = np.concatenate([fatia["upa"].astype(str).to_numpy(), univ["upa"].astype(str).to_numpy()])
        est = np.concatenate([fatia["estrato"].astype(str).to_numpy(), univ["estrato"].astype(str).to_numpy()])
        dom = np.concatenate([np.ones(len(fatia), bool), np.zeros(len(univ), bool)])
        media = float(np.sum(w[dom] * yy[dom]) / w[dom].sum())
        ep = variancia.erro_padrao_media_design(yy, w, upa, est, dominio=dom)
        cv = ep / abs(media) if media else np.nan
        nk = float(w[dom].sum() ** 2 / (w[dom] ** 2).sum())
        escala = 1.0 if t == "extremos_renda_racial" else 100.0
        linhas.append({"tabela": t, "linha": {k: (v.item() if hasattr(v, "item") else v) for k, v in r.items()},
                       "valor_indep": escala * media, "cv_indep": cv, "n_kish_indep": nk,
                       "dif_valor_rel": abs(escala * media - r[TABELAS[t]]) / abs(r[TABELAS[t]]),
                       "dif_cv": abs(cv - r["cv"]), "dif_n_kish_rel": abs(nk - r["n_kish"]) / r["n_kish"]})
    return linhas


def main() -> None:
    antes = Path(sys.argv[1])
    con = duckdb.connect()
    con.execute("SET preserve_insertion_order = false")
    con.execute(ag.CRIAR_BASE)
    parte1 = colunas_antigas(antes)
    parte2 = independente(con)
    ok2 = all(x["dif_cv"] <= 1e-6 and x["dif_n_kish_rel"] <= 1e-9 and x["dif_valor_rel"] <= 1e-9 for x in parte2)
    res = {"teste": "A6", "semente": SEMENTE, "tolerancia_colunas_antigas": TOL_ANTIGAS, "tabelas": parte1,
           "colunas_antigas_identicas": all(v["colunas_antigas_identicas"] for v in parte1.values()),
           "independente": {"n": len(parte2), "max_dif_cv": max(x["dif_cv"] for x in parte2),
                            "max_dif_n_kish_rel": max(x["dif_n_kish_rel"] for x in parte2),
                            "max_dif_valor_rel": max(x["dif_valor_rel"] for x in parte2),
                            "tolerancias": {"cv": 1e-6, "n_kish": 1e-9, "valor": 1e-9}, "passou": ok2,
                            "linhas": parte2}}
    res["passou"] = res["colunas_antigas_identicas"] and ok2
    SAIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "independente"} | {
        "independente": {k: v for k, v in res["independente"].items() if k != "linhas"}}, ensure_ascii=False, indent=1))
    if not res["passou"]:
        raise SystemExit("A6 falhou: PARE e reporte")


if __name__ == "__main__":
    main()
