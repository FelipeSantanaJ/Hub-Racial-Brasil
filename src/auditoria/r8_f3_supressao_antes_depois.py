"""R8.3.8: antes/depois da troca da regra de supressão, tabela a tabela do inventário.

Antes = cópia em `data/processed/_legado/pre_supressao_fase3/` (fora do git); depois = `data/processed/`.
- Confere que nenhum valor muda: colunas comuns, exceto `publicavel*`, iguais (float: |dif| ≤ 1e-12 ou
  relativa ≤ 1e-9), com as linhas alinhadas pelas colunas não float.
- Conta células publicáveis antes e depois; as que saem por n_kish < 30, as que saem só pelo CV e as que entram.
  Hiato sem marca antes = publicado (todas as linhas).
- Sensibilidade pré-registrada: nos hiatos, quantas células mudam se o CV fosse EP(H)/|H| em vez do CV da razão
  (H = razão − 1 ⇒ EP(H)/|H| = cv_razao · R / |R − 1|).
- Exploratório: tenta reproduzir as 54 células "Indígena e Amarela × UF" de 2026T2 da Passada A (24 aprovadas, 9
  com n_kish < 30), que não estão em nenhuma tabela publicada (todas cruzam sexo, idade ou instrução).

Saída: docs/auditoria/antes_depois_fase3_supressao.json. Uso:
    .venv\\Scripts\\python.exe -m src.auditoria.r8_f3_supressao_antes_depois
"""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd

from src.auditoria.r8_f3_supressao_inventario import PROC
from src.auditoria.r8_f3_supressao_inventario import SAIDA as INVENTARIO_CSV
from src.inference import precisao
from src.processing.agregacoes_pnadc import DEFLATOR_PATH, PARQUET_GLOB
from src.utils import populacao as pop

ANTES = PROC / "_legado" / "pre_supressao_fase3"
SAIDA = PROC.parents[1] / "docs" / "auditoria" / "antes_depois_fase3_supressao.json"


def _iguais(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    """Colunas comuns (fora `publicavel*`) que diferem além de 1e-9 relativo, com a maior diferença relativa.
    As linhas são alinhadas pelas colunas não float (a ordem do GROUP BY do DuckDB não é fixa)."""
    comuns = [c for c in a.columns if c in b.columns and not c.startswith("publicavel")]
    chaves = [c for c in comuns if not pd.api.types.is_float_dtype(a[c])]
    if chaves:
        a = a.sort_values(chaves, kind="stable").reset_index(drop=True)
        b = b.sort_values(chaves, kind="stable").reset_index(drop=True)
    dif = {}
    for c in comuns:
        x, y = a[c], b[c]
        if pd.api.types.is_float_dtype(x):
            x, y = x.to_numpy(float), y.to_numpy(float)
            if not (np.isnan(x) == np.isnan(y)).all():
                dif[c] = "NaN em posições diferentes"
                continue
            ok = ~np.isnan(x)
            ab = np.abs(x[ok] - y[ok])
            ruim = (ab > 1e-12) & (ab / np.maximum(np.abs(x[ok]), 1e-300) > 1e-9)  # ruído de ponto flutuante passa
            if ruim.any():
                dif[c] = float(ab[ruim].max())
        elif not x.astype(str).equals(y.astype(str)):
            dif[c] = "difere"
    return dif


def _pares(depois: pd.DataFrame) -> list[tuple[str, list[str]]]:
    """(coluna publicavel, colunas n_kish que ela exige)."""
    kish = [c for c in depois.columns if c.startswith("n_kish")]
    pares = [(c, [f"n_kish_{c.removeprefix('publicavel_')}"]) for c in depois.columns
             if c.startswith("publicavel_") and f"n_kish_{c.removeprefix('publicavel_')}" in depois.columns]
    return pares or [("publicavel", kish)]


def comparar(linha: pd.Series) -> dict:
    nome = linha["tabela"]
    antes, depois = pd.read_parquet(ANTES / nome), pd.read_parquet(PROC / nome)
    chaves = [c for c in antes.columns if c in depois.columns and not c.startswith("publicavel")
              and not pd.api.types.is_float_dtype(antes[c])]
    antes = antes.sort_values(chaves, kind="stable").reset_index(drop=True)
    depois = depois.sort_values(chaves, kind="stable").reset_index(drop=True)
    out = {"tabela": nome, "publica": linha["publica"], "n_linhas_antes": len(antes), "n_linhas_depois": len(depois),
           "colunas_novas": sorted(set(depois.columns) - set(antes.columns)),
           "colunas_que_sumiram": sorted(set(antes.columns) - set(depois.columns))}
    out["valores_que_mudaram"] = _iguais(antes, depois) if len(antes) == len(depois) else ["(nº de linhas mudou)"]
    out["marcas"] = {}
    for pub, kish in _pares(depois):
        a = antes[pub].astype(bool) if pub in antes.columns else pd.Series(True, index=antes.index)
        d = depois[pub].astype(bool)
        nk = depois[kish].min(axis=1) if kish else pd.Series(np.nan, index=depois.index)
        sai_kish = a & ~d & (nk < 30)
        out["marcas"][pub] = {"publicaveis_antes": int(a.sum()), "publicaveis_depois": int(d.sum()),
                              "saem_por_n_kish": int(sai_kish.sum()), "saem_so_pelo_cv": int((a & ~d & ~sai_kish).sum()),
                              "entram": int((~a & d).sum()), "publicadas_com_n_kish_menor_30": int((d & (nk < 30)).sum())}
    if "cv_razao" in depois.columns and "hiato_percentual" in depois.columns:
        r = 1 + depois["hiato_percentual"] / 100
        cv_h = depois["cv_razao"] * r / (r - 1).abs()
        alt = precisao.publicavel(depois[[c for c in depois.columns if c.startswith("n_kish")]].min(axis=1), cv_h)
        out["sensibilidade_ep_h_sobre_h"] = {"publicaveis": int(alt.sum()),
                                             "mudam_de_marca": int((alt != depois["publicavel"].to_numpy()).sum())}
    if linha["publica"] == "nível" and {"nivel_geografico", "raca_cor"} <= set(depois.columns):
        pub = _pares(depois)[0][0]
        a = antes[pub].astype(bool)
        g = depois.assign(_a=a.to_numpy(), _d=depois[pub].astype(bool)).groupby(["nivel_geografico", "raca_cor"])
        out["por_nivel_e_raca"] = {f"{k[0]}|{k[1]}": [int(v["_a"].sum()), int(v["_d"].sum())] for k, v in g}
    return out


def passada_a() -> list[dict]:
    """Exploratório: UF × {Indígena, Amarela}, 2026T2, renda habitual do trabalho principal, universo do trimestre.
    Regra antiga (n ≥ 30 e CV ≤ 30%) × n_kish, nas duas populações (18+ e 14+)."""
    con = duckdb.connect()
    res = []
    for rot, defin in (("18+", pop.REFERENCIA), ("14+", pop.REFERENCIA_14MAIS)):
        t = con.execute(f"""
            SELECT m.UF AS uf, CASE m.V2010 WHEN '3' THEN 'Amarela' ELSE 'Indígena' END AS raca,
                   CAST(m.Estrato AS VARCHAR) AS estrato, CAST(m.UPA AS VARCHAR) AS upa,
                   SUM(m.V1028 * m.VD4016 * d.deflator_habitual) AS A, SUM(m.V1028) AS B, SUM(m.V1028 ^ 2) AS B2,
                   COUNT(*) AS n
            FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) m
            JOIN read_parquet('{DEFLATOR_PATH}') d ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
            WHERE m.ano = 2026 AND m.trimestre = 2 AND m.V2010 IN ('3', '5') AND {defin.sql('m')}
            GROUP BY ALL""").df()
        n_h = con.execute(f"""SELECT CAST(Estrato AS VARCHAR) AS estrato, COUNT(DISTINCT UPA) AS n_h
                              FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1)
                              WHERE ano = 2026 AND trimestre = 2 GROUP BY 1""").df()
        c = precisao.cv_de_totais_upa(t, ["uf", "raca"], n_h)
        antiga = precisao.publicavel(c["n"], c["cv"])
        res.append({"populacao": rot, "celulas": len(c), "aprovadas_regra_antiga": int(antiga.sum()),
                    "aprovadas_com_n_kish_menor_30": int((antiga & (c["n_kish"] < 30)).sum()),
                    "aprovadas_regra_nova": int(precisao.publicavel(c["n_kish"], c["cv"]).sum()),
                    "exemplos_n_e_n_kish": c.loc[antiga & (c["n_kish"] < 30), ["uf", "raca", "n", "n_kish"]]
                    .round(1).values.tolist()})
    return res


def consumidores(tabela: str) -> list[dict]:
    """Scripts de gráfico/apresentação que leem a tabela e se o arquivo filtra por `publicavel`."""
    base = tabela.removesuffix(".parquet")
    out = []
    for f in sorted((PROC.parents[1] / "src" / "processing").glob("*.py")):
        if not f.name.startswith(("graficos", "apresentacao")):
            continue
        txt = f.read_text(encoding="utf-8")
        linhas = [i + 1 for i, ln in enumerate(txt.splitlines()) if f'"{tabela}"' in ln or f'"{base}"' in ln]
        if linhas:
            out.append({"arquivo": f.relative_to(PROC.parents[1]).as_posix(), "linhas": linhas,
                        "arquivo_usa_publicavel": "publicavel" in txt})
    return out


def main() -> None:
    inv = pd.read_csv(INVENTARIO_CSV)
    tabelas = [comparar(l) | {"consumidores": consumidores(l["tabela"])} for _, l in inv.iterrows()]
    tot = {k: sum(m[k] for t in tabelas for m in t["marcas"].values())
           for k in ("publicaveis_antes", "publicaveis_depois", "saem_por_n_kish", "saem_so_pelo_cv", "entram",
                     "publicadas_com_n_kish_menor_30")}
    sens = {k: sum(t["sensibilidade_ep_h_sobre_h"][k] for t in tabelas if "sensibilidade_ep_h_sobre_h" in t)
            for k in ("publicaveis", "mudam_de_marca")}
    out = {"total": tot, "sensibilidade_ep_h_sobre_h_hiatos": sens,
           "tabelas_com_valor_mudado": [t["tabela"] for t in tabelas if t["valores_que_mudaram"]],
           "passada_a_exploratorio": passada_a(), "tabelas": tabelas}
    SAIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("total", "sensibilidade_ep_h_sobre_h_hiatos", "tabelas_com_valor_mudado")},
                     ensure_ascii=False))
    for p in out["passada_a_exploratorio"]:
        print({k: v for k, v in p.items() if k != "exemplos_n_e_n_kish"})


if __name__ == "__main__":
    main()
