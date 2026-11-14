"""Rumo ao 8, Fase 3, R8.3.7: D4.4 em três escalas: setor, subdistrito, distrito (docs/studies/R8.3.7/ficha.md).

- Funções do D4.4 (`duncan_dentro`, `linha_base` com a mesma semente e 200 réplicas, `renda_bairro`) aplicadas às
  unidades agregadas: brancos e negros somados na unidade; renda média do responsável da unidade = média dos setores
  ponderada por `responsaveis` (só setores com renda > 0).
- Amostras: (i) comum = municípios com ≥ 2 distritos, ≥ 2 subdistritos e ≥ 2 setores (principal); (ii) cada escala
  nos municípios com ≥ 2 unidades dela; (iii) municípios com ≥ 1 milhão de brancos + negros. Exploratória: bairro,
  nos municípios em que todo setor válido tem bairro e há ≥ 2 bairros.
- Regras: H1 se (D − aleat.) no distrito < 50% do do setor (amostra comum), senão H2; H3 se a razão de renda dentro do
  município no distrito ≥ metade da do setor.

Uso:
    python -m src.auditoria.r8_f3_d44
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.auditoria.r8_f3_ppml import SAIDA
from src.ingestion.censo_2022 import ORIGEM, SETORES, _csv
from src.processing.bloco_integracao import duncan_dentro, linha_base, renda_bairro

ESCALAS = {"setor": "CD_SETOR", "subdistrito": "CD_SUBDIST", "distrito": "CD_DIST"}


def setores() -> pd.DataFrame:
    """Setores válidos do D4.4 (cor/raça não suprimida) com distrito, subdistrito e bairro do Agregado Básico."""
    s = pd.read_parquet(SETORES)
    with tempfile.TemporaryDirectory() as tmp:
        geo = pd.read_csv(_csv(ORIGEM / "Agregados_por_setores_basico_BR_20260520.zip", Path(tmp)), sep=";", dtype=str,
                          encoding="latin-1", usecols=["CD_SETOR", "CD_DIST", "CD_SUBDIST", "CD_BAIRRO"])
    s = s.merge(geo, on="CD_SETOR", how="left", validate="1:1")
    s = s[s[["branca", "preta", "parda"]].notna().all(axis=1)].copy()
    s["negra"] = s["preta"] + s["parda"]
    s["CD_BAIRRO"] = s["CD_BAIRRO"].where(~s["CD_BAIRRO"].isin([".", ""]))
    return s.reset_index(drop=True)


def agregar(s: pd.DataFrame, col: str) -> pd.DataFrame:
    if col == "CD_SETOR":
        return s[["CD_MUN", "branca", "negra", "pessoas", "renda_media_resp"]].rename(columns={"renda_media_resp": "renda"})
    r = s["renda_media_resp"]
    ok = np.isfinite(r) & (r > 0) & (s["responsaveis"] > 0)
    s = s.assign(rr=np.where(ok, r * s["responsaveis"], 0.0), wr=np.where(ok, s["responsaveis"], 0.0))
    u = s.groupby(["CD_MUN", col], as_index=False)[["branca", "negra", "pessoas", "rr", "wr"]].sum()
    u["renda"] = u["rr"] / u["wr"].where(u["wr"] > 0)
    return u.drop(columns=["rr", "wr"])


def medir(u: pd.DataFrame) -> dict:
    b, n = u["branca"].to_numpy(float), u["negra"].to_numpy(float)
    mun = pd.factorize(u["CD_MUN"])[0]
    dd, _, _ = duncan_dentro(b, n, mun)
    _, al = linha_base(b, n, mun)
    _, _, razao, razao_d = renda_bairro(b, n, u["renda"].to_numpy(float), mun)
    return {"n_municipios": int(mun.max()) + 1, "n_unidades": len(u), "pessoas_media": float(u["pessoas"].mean()),
            "pessoas_mediana": float(u["pessoas"].median()), "D_dentro": dd, "D_aleatorio": al, "D_menos_aleatorio": dd - al,
            "renda_razao_brasil_pct": razao, "renda_razao_dentro_pct": razao_d}


def main() -> None:
    s = setores()
    n_u = {e: s.groupby("CD_MUN")[c].nunique() for e, c in {**ESCALAS, "bairro": "CD_BAIRRO"}.items()}
    bn_mun = s.groupby("CD_MUN")[["branca", "negra"]].sum().sum(axis=1)
    comum = n_u["setor"].index[(n_u["setor"] >= 2) & (n_u["subdistrito"] >= 2) & (n_u["distrito"] >= 2)]
    milhao = bn_mun.index[bn_mun >= 1e6]
    com_bairro = s.groupby("CD_MUN")["CD_BAIRRO"].apply(lambda x: x.notna().all())
    bairro_ok = n_u["bairro"].index[com_bairro & (n_u["bairro"] >= 2)]
    linhas = []
    for amostra, escalas in (("(i) comum", ESCALAS), ("(ii) cada escala com ≥ 2 unidades", ESCALAS),
                             ("(iii) ≥ 1 milhão de brancos + negros", ESCALAS), ("todos os municípios", {"setor": "CD_SETOR"}),
                             ("exploratória: bairro", {"setor": "CD_SETOR", "bairro": "CD_BAIRRO"})):
        for esc, col in escalas.items():
            if amostra.startswith("(i) "):
                a = s[s["CD_MUN"].isin(comum)]
            elif amostra.startswith("(ii)"):
                a = s[s["CD_MUN"].isin(n_u[esc].index[n_u[esc] >= 2])]
            elif amostra.startswith("(iii)"):
                a = s[s["CD_MUN"].isin(milhao)]
            elif amostra.startswith("explor"):
                a = s[s["CD_MUN"].isin(bairro_ok)]
            else:
                a = s
            linhas.append({"amostra": amostra, "escala": esc, **medir(agregar(a, col))})
            print(linhas[-1], flush=True)
    df = pd.DataFrame(linhas)
    df.to_csv(SAIDA / "r8_f3_d44_escalas.csv", index=False)
    c = df[df["amostra"] == "(i) comum"].set_index("escala")
    q_d = c.loc["distrito", "D_menos_aleatorio"] / c.loc["setor", "D_menos_aleatorio"]
    q_r = c.loc["distrito", "renda_razao_dentro_pct"] / c.loc["setor", "renda_razao_dentro_pct"]
    dec = {"distrito_sobre_setor_D_menos_aleatorio": float(q_d), "H1_H2": "H1" if q_d < 0.5 else "H2",
           "distrito_sobre_setor_renda": float(q_r), "H3": "não refutada" if q_r >= 0.5 else "refutada",
           "n_municipios_comum": int(len(comum))}
    (SAIDA / "r8_f3_d44_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(dec, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
