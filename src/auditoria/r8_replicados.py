"""Rumo ao 8, tarefa 1.1 (ficha `docs/studies/R8.1.1`): EP de Taylor (Estrato/UPA) × EP de pesos replicados do IBGE.

Duas etapas:

1. `extrair` — baixa o zip do trimestre do FTP do IBGE e grava SÓ as chaves de ligação, V1028 e V1028001..V1028200 em
   `data/raw/pnadc_extraido_v2/pesos_replicados/ano=/trimestre=` (o extrator principal pula trimestres já extraídos,
   então não serve aqui; o layout e o download são os dele). Grava `_fonte.json` com SHA-256 do zip e apaga o zip.
2. `comparar` — para as células da ficha (médias e razão Branca/Negra em P1 e P4; secundárias), calcula:
   - θ̂ e EP Taylor pelo código do Hub (`src.inference.variancia`);
   - EP Taylor por uma reimplementação do zero (`_taylor_independente`, sem importar `variancia`);
   - EP replicados por numpy (Var = 1/(R−1)·Σ(θ_r − θ̂)²) e, por caminho distinto, pelas somas em SQL no DuckDB;
   - sensibilidades: escala 1/R e centragem na média das réplicas.

Uso:
    python -m src.auditoria.r8_replicados extrair 2012 1 2019 4 2026 2
    python -m src.auditoria.r8_replicados comparar 2012 1 2019 4 2026 2
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from scipy import stats

from src.ingestion import extrator_pnadc as ext

REPO_ROOT = Path(__file__).resolve().parents[2]
PARQUET = ext.OUTPUT_DIR
REPLICADOS = ext.OUTPUT_DIR_REPLICADOS
DEFLATOR = REPO_ROOT / "data" / "processed" / "deflator_ibge.parquet"
SAIDA = REPO_ROOT / "docs" / "auditoria" / "r8_replicados.csv"
CHAVES = ext.CHAVES_LIGACAO
REP = ext.PESOS_REPLICADOS
R = len(REP)
RACA = {"1": "Branca", "2": "Negra", "4": "Negra", "5": "Indígena", "3": "Amarela"}
Z95 = 1.959963984540054


# ========================================================================================================= #
# 1. extração
# ========================================================================================================= #
def _sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def extrair(ano: int, tri: int) -> dict:
    destino = REPLICADOS / f"ano={ano}" / f"trimestre={tri}"
    if (destino / "_SUCCESS").exists():
        return json.loads((destino / ext.ARQUIVO_FONTE).read_text(encoding="utf-8"))
    ext.RAW_TMP_DIR.mkdir(parents=True, exist_ok=True)
    layout, _ = ext.obter_layout()
    colspecs, nomes, dtypes = ext.montar_colspecs(layout, CHAVES + ["V1028"] + REP)
    url = ext.encontrar_zip_trimestre(ano, tri)
    if url is None:
        raise RuntimeError(f"{ano}T{tri}: zip não encontrado no FTP")
    info = ext.info_remota(url)
    zip_local = ext.baixar_arquivo(url, ext.RAW_TMP_DIR / url.split("/")[-1])
    info["sha256_zip"] = _sha256(zip_local)
    info["tamanho_bytes_local"] = zip_local.stat().st_size
    pasta = ext.RAW_TMP_DIR / f"rep_{ano}_{tri}"
    pasta.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_local) as z:
        z.extractall(pasta)
    txt = next(pasta.glob("*.txt"))
    destino.mkdir(parents=True, exist_ok=True)
    n = 0
    for i, bloco in enumerate(pd.read_fwf(txt, colspecs=colspecs, names=nomes, dtype=dtypes,
                                          chunksize=ext.CHUNKSIZE, encoding="latin-1")):
        for c, t in dtypes.items():
            if t == "float64":
                bloco[c] = pd.to_numeric(bloco[c], errors="coerce")
        pq.write_table(pa.Table.from_pandas(bloco[CHAVES + ["V1028"] + REP], preserve_index=False),
                       destino / f"parte_{i:04d}.parquet", compression="zstd")
        n += len(bloco)
    info["linhas"] = n
    (destino / ext.ARQUIVO_FONTE).write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    (destino / "_SUCCESS").write_text(str(n))
    zip_local.unlink()
    for f in pasta.iterdir():
        f.unlink()
    pasta.rmdir()
    return info


# ========================================================================================================= #
# 2. comparação
# ========================================================================================================= #
def micro(ano: int, tri: int) -> pd.DataFrame:
    """Pessoas 18+ do trimestre com renda real do trabalho principal e os 200 replicados (junção 1:1 testada)."""
    cols = ["UF", "UPA", "Estrato", "V1008", "V1014", "V2003", "V1028", "V2009", "V2010", "VD4002", "VD4016"]
    m = pd.read_parquet(PARQUET / f"ano={ano}" / f"trimestre={tri}", columns=cols)
    rep = pd.read_parquet(REPLICADOS / f"ano={ano}" / f"trimestre={tri}")
    assert not m.duplicated(CHAVES).any() and not rep.duplicated(CHAVES).any(), "chave não é única"
    assert len(m) == len(rep), f"linhas: extrato {len(m)} × replicados {len(rep)}"
    x = m.merge(rep.rename(columns={"V1028": "V1028_zip"}), on=CHAVES, how="inner", validate="1:1")
    assert len(x) == len(m), "linhas sem par na junção"
    assert np.allclose(x["V1028"], x["V1028_zip"], rtol=1e-12, atol=0), "V1028 do extrato ≠ V1028 do zip"
    x = x[x["V2009"] >= 18].reset_index(drop=True)
    d = pd.read_parquet(DEFLATOR)
    d = d[(d["ano"] == ano) & (d["trimestre"] == tri)]
    d = pd.Series(d["deflator_habitual"].to_numpy(), index=d["UF"].astype(str))
    x["renda_p1"] = np.where((x["VD4002"] == "1") & (x["VD4016"] > 0), x["VD4016"] * x["UF"].astype(str).map(d), np.nan)
    x["raca"] = x["V2010"].map(RACA)
    return x


def celulas(x: pd.DataFrame) -> list[dict]:
    """Definição das células: universo (máscara), y e os domínios A (numerador) e B."""
    p1 = x["renda_p1"].notna().to_numpy() & x["raca"].notna().to_numpy()
    todos = np.ones(len(x), bool)
    y1 = x["renda_p1"].fillna(0.0).to_numpy(float)
    raca = x["raca"].to_numpy(object)
    out = []
    for pop, univ in (("P1", p1), ("P4", todos)):
        for g in ("Branca", "Negra") + (("Indígena", "Amarela") if pop == "P1" else ()):
            out.append({"populacao": pop, "celula": f"media_{g}", "tipo": "media", "univ": univ, "a": univ & (raca == g),
                        "principal": g in ("Branca", "Negra")})
        out.append({"populacao": pop, "celula": "razao_Branca/Negra", "tipo": "razao", "univ": univ,
                    "a": univ & (raca == "Branca"), "b": univ & (raca == "Negra"), "principal": True})
        if pop == "P1":
            for g in ("Indígena", "Amarela"):
                out.append({"populacao": pop, "celula": f"razao_Branca/{g}", "tipo": "razao", "univ": univ,
                            "a": univ & (raca == "Branca"), "b": univ & (raca == g), "principal": False})
            out.append({"populacao": pop, "celula": "diferenca_Branca-Negra", "tipo": "diferenca", "univ": univ,
                        "a": univ & (raca == "Branca"), "b": univ & (raca == "Negra"), "principal": False})
    for c in out:
        c["y"] = y1
    return out


def _estatistica(tipo: str, sw_a, swy_a, sw_b=None, swy_b=None):
    ma = swy_a / sw_a
    if tipo == "media":
        return ma
    mb = swy_b / sw_b
    return ma / mb if tipo == "razao" else ma - mb


def ep_hub(x: pd.DataFrame, c: dict) -> tuple[float, float]:
    from src.inference import variancia
    u = c["univ"]
    y, w = c["y"][u], x["V1028"].to_numpy(float)[u]
    upa, est = x["UPA"].to_numpy()[u], x["Estrato"].to_numpy()[u]
    za, ma = variancia.influencia_media(y, w, c["a"][u])
    if c["tipo"] == "media":
        return ma, float(np.sqrt(variancia.variancia_linearizada(za, upa, est)[0]))
    zb, mb = variancia.influencia_media(y, w, c["b"][u])
    if c["tipo"] == "razao":
        return ma / mb, variancia.razao_delta_design(za, zb, ma, mb, upa, est)
    return ma - mb, float(np.sqrt(variancia.variancia_linearizada(za - zb, upa, est)[0]))


def _taylor_independente(x: pd.DataFrame, c: dict) -> float:
    """Linearização escrita do zero: z_i do estimador, totais por UPA, Σ_h n_h/(n_h−1) Σ_j (z_hj − z̄_h)²; estrato com
    uma UPA centrado na média de todos os totais de UPA (mesma política declarada do Hub)."""
    u = c["univ"]
    w = x["V1028"].to_numpy(float)[u]
    y = c["y"][u]
    a = c["a"][u].astype(float)
    ta, sa = (w * a * y).sum(), (w * a).sum()
    ma = ta / sa
    za = w * a * (y - ma) / sa
    if c["tipo"] == "media":
        z = za
    else:
        b = c["b"][u].astype(float)
        sb = (w * b).sum()
        mb = (w * b * y).sum() / sb
        zb = w * b * (y - mb) / sb
        z = (za - (ma / mb) * zb) / mb if c["tipo"] == "razao" else za - zb
    df = pd.DataFrame({"h": x["Estrato"].to_numpy()[u], "j": x["UPA"].to_numpy()[u], "z": z})
    t = df.groupby(["h", "j"], sort=False)["z"].sum().reset_index()
    nh = t.groupby("h")["z"].transform("size").to_numpy()
    mh = t.groupby("h")["z"].transform("mean").to_numpy()
    dev = np.where(nh > 1, t["z"].to_numpy() - mh, t["z"].to_numpy() - t["z"].mean())
    f = np.where(nh > 1, nh / np.maximum(nh - 1, 1), 1.0)
    return float(np.sqrt(np.sum(f * dev ** 2)))


def somas_replicadas_numpy(x: pd.DataFrame, colunas: dict[str, np.ndarray], passo: int = 50_000) -> dict[str, np.ndarray]:
    """Σ_i W_ir · v_i para cada vetor v em `colunas`, r = 0 (V1028) e 1..R, em blocos de linhas (float64)."""
    nomes = list(colunas)
    V = np.column_stack([colunas[k] for k in nomes])
    acc = np.zeros((R + 1, V.shape[1]))
    for i in range(0, len(x), passo):
        W = x[["V1028"] + REP].iloc[i:i + passo].to_numpy(float)
        acc += W.T @ V[i:i + passo]
    return {k: acc[:, j] for j, k in enumerate(nomes)}


def somas_replicadas_sql(x: pd.DataFrame, colunas: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Mesmas somas por SQL (DuckDB): caminho distinto do produto matricial."""
    con = duckdb.connect()
    t = x[["V1028"] + REP].copy()
    nomes = list(colunas)
    for i, k in enumerate(nomes):
        t[f"v{i}"] = colunas[k]
    con.register("t", t)
    out = {}
    for i, k in enumerate(nomes):
        expr = ", ".join(f"SUM({p} * v{i})" for p in ["V1028"] + REP)
        out[k] = np.array(con.execute(f"SELECT {expr} FROM t").fetchone(), dtype=float)
    return out


def comparar(ano: int, tri: int) -> pd.DataFrame:
    x = micro(ano, tri)
    cel = celulas(x)
    colunas = {}
    for c in cel:
        for lado in ("a", "b"):
            if lado in c:
                d = c[lado].astype(float)
                colunas[f"{c['populacao']}_{c['celula']}_{lado}_w"] = d
                colunas[f"{c['populacao']}_{c['celula']}_{lado}_wy"] = d * c["y"]
    s_np = somas_replicadas_numpy(x, colunas)
    s_sql = somas_replicadas_sql(x, colunas)
    linhas = []
    for c in cel:
        chave = f"{c['populacao']}_{c['celula']}"
        res = {}
        for nome, s in (("np", s_np), ("sql", s_sql)):
            args = [s[f"{chave}_a_w"], s[f"{chave}_a_wy"]]
            if "b" in c:
                args += [s[f"{chave}_b_w"], s[f"{chave}_b_wy"]]
            th = _estatistica(c["tipo"], *args)
            res[nome] = (th[0], th[1:])
        th0, thr = res["np"]
        ep_rep = float(np.sqrt(np.sum((thr - th0) ** 2) / (R - 1)))
        ep_rep_sql = float(np.sqrt(np.sum((res["sql"][1] - res["sql"][0]) ** 2) / (R - 1)))
        ep_rep_1r = float(np.sqrt(np.sum((thr - th0) ** 2) / R))
        ep_rep_media = float(np.std(thr, ddof=1))
        th_hub, ep_t = ep_hub(x, c)
        ep_t_ind = _taylor_independente(x, c)
        razao = ep_rep / ep_t
        lo, hi = (razao * np.sqrt(stats.chi2.ppf(q, R - 1) / (R - 1)) for q in (0.025, 0.975))
        linhas.append({"ano": ano, "trimestre": tri, "populacao": c["populacao"], "celula": c["celula"],
                       "principal": c["principal"], "estimativa": th_hub, "estimativa_replicados_r0": th0,
                       "n_dominio": int(c["a"].sum()), "ep_taylor_hub": ep_t, "ep_taylor_independente": ep_t_ind,
                       "ep_replicados": ep_rep, "ep_replicados_sql": ep_rep_sql, "ep_replicados_escala_1_R": ep_rep_1r,
                       "ep_replicados_centro_media": ep_rep_media, "razao_rep_taylor": razao,
                       "razao_ic95_mc_inf": lo, "razao_ic95_mc_sup": hi,
                       "dentro_10pct": bool(0.9 <= razao <= 1.1)})
    return pd.DataFrame(linhas)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("acao", choices=["extrair", "comparar"])
    p.add_argument("trimestres", nargs="+", type=int, help="pares ano tri")
    a = p.parse_args()
    pares = list(zip(a.trimestres[::2], a.trimestres[1::2]))
    if a.acao == "extrair":
        for ano, tri in pares:
            print(f"{ano}T{tri}:", json.dumps(extrair(ano, tri), ensure_ascii=False), flush=True)
    else:
        df = pd.concat([comparar(ano, tri) for ano, tri in pares], ignore_index=True)
        df.to_csv(SAIDA, index=False)
        print(df.to_string())


if __name__ == "__main__":
    main()
