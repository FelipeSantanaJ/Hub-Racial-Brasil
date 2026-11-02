"""Rumo ao 8, tarefa 1.6 (ficha docs/studies/R8.1.6): reimplementação independente das estatísticas centrais.

Polars + numpy, a partir do microdado bruto e da especificação documentada. NÃO importa nada de `src/` e foi escrita
sem ler `src/processing/agregacoes_pnadc.py`. Grava um parquet longo por estatística em <saida>/.

Roda num venv separado só com polars, numpy e scipy (o `.venv` do projeto não tem polars; a separação faz parte da
independência). Uso, de fora do repositório e sem -m:
    python -I -X utf8 src/auditoria/r8_reimpl.py <raiz_do_repo> <saida>
Depois: `r8_comparar.py data/processed <saida> docs/auditoria/r8_reimpl_comparacao.csv`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import polars as pl

RAIZ = Path(sys.argv[1])
SAIDA = Path(sys.argv[2])
SAIDA.mkdir(parents=True, exist_ok=True)
BRUTO = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet"
DEFLATOR = pl.read_parquet(RAIZ / "data" / "processed" / "deflator_ibge.parquet").with_columns(
    pl.col("ano").cast(pl.Int64), pl.col("trimestre").cast(pl.Int64), pl.col("UF").cast(pl.Utf8))
Z = 1.96
COLS = ["UF", "UPA", "Estrato", "V1028", "V2007", "V2009", "V2010", "VD4002", "VD4005", "VD4016", "VD4017", "VD4019"]

RACA4 = {"1": "Branca", "2": "Negra", "4": "Negra", "3": "Amarela", "5": "Indígena"}
RACA6 = {"1": "Branca", "2": "Preta", "4": "Parda", "3": "Amarela", "5": "Indígena", "9": "Ignorado"}


def trimestres() -> list[tuple[int, int]]:
    out = []
    for da in sorted(BRUTO.glob("ano=*")):
        for dt in sorted(da.glob("trimestre=*")):
            out.append((int(da.name.split("=")[1]), int(dt.name.split("=")[1])))
    return out


def carregar(ano: int, tri: int) -> pl.DataFrame:
    d = pl.read_parquet(BRUTO / f"ano={ano}" / f"trimestre={tri}" / "*.parquet", columns=COLS)
    defl = DEFLATOR.filter((pl.col("ano") == ano) & (pl.col("trimestre") == tri)).select("UF", "deflator_habitual", "deflator_efetivo")
    d = d.join(defl, on="UF", how="left")
    assert d["deflator_habitual"].null_count() == 0, f"deflator ausente {ano}T{tri}"
    return d.with_columns(
        idade=pl.col("V2009"),
        w=pl.col("V1028"),
        ocup=(pl.col("VD4002") == "1").fill_null(False),  # VD4002 nulo = fora da força (correção 02/11: P4)
        raca4=pl.col("V2010").replace_strict(RACA4, default=None),
        raca6=pl.col("V2010").replace_strict(RACA6, default=None),
        sexo=pl.col("V2007").replace_strict({"1": "Homem", "2": "Mulher"}, default=None),
    ).with_columns(
        p1=pl.col("ocup") & (pl.col("idade") >= 18) & (pl.col("VD4016") > 0),
        y=pl.col("VD4016") * pl.col("deflator_habitual"),
    )


def media(d: pl.DataFrame, y: str = "y") -> float:
    return float((d["w"] * d[y]).sum() / d["w"].sum())


def ep_dif_medias(full: pl.DataFrame, dom_a: pl.Expr, dom_b: pl.Expr, y: str = "y") -> float:
    """EP linearizado (Estrato/UPA, com reposição) de ȳ_A − ȳ_B; desenho completo do trimestre; UPA única no estrato
    contribui 0."""
    f = full.with_columns(a=dom_a.fill_null(False), b=dom_b.fill_null(False))
    wa = float(f.filter("a")["w"].sum())
    wb = float(f.filter("b")["w"].sum())
    ma = float((f.filter("a")["w"] * f.filter("a")[y]).sum()) / wa
    mb = float((f.filter("b")["w"] * f.filter("b")[y]).sum()) / wb
    f = f.with_columns(
        z=pl.when(pl.col("a")).then(pl.col("w") * (pl.col(y) - ma) / wa).otherwise(0.0)
        - pl.when(pl.col("b")).then(pl.col("w") * (pl.col(y) - mb) / wb).otherwise(0.0))
    u = f.group_by("Estrato", "UPA").agg(pl.col("z").sum())
    s = u.group_by("Estrato").agg(n=pl.len(), zbar=pl.col("z").mean(), z=pl.col("z"))
    u = u.join(s.select("Estrato", "n", "zbar"), on="Estrato")
    u = u.filter(pl.col("n") > 1).with_columns(c=(pl.col("n") / (pl.col("n") - 1)) * (pl.col("z") - pl.col("zbar")) ** 2)
    return float(np.sqrt(u["c"].sum()))


def theil(d: pl.DataFrame, grupo: str, y: str = "y") -> dict:
    w, v = d["w"].to_numpy(), d[y].to_numpy()
    mu = (w * v).sum() / w.sum()
    total = (w * (v / mu) * np.log(v / mu)).sum() / w.sum()
    entre = dentro = 0.0
    Y = (w * v).sum()
    for _, g in d.group_by(grupo):
        wg, vg = g["w"].to_numpy(), g[y].to_numpy()
        mug = (wg * vg).sum() / wg.sum()
        sg = (wg * vg).sum() / Y
        tg = (wg * (vg / mug) * np.log(vg / mug)).sum() / wg.sum()
        entre += sg * np.log(mug / mu)
        dentro += sg * tg
    return {"theil_total": total, "theil_entre_grupos": entre, "theil_dentro_grupos": dentro,
            "pct_entre_grupos": 100 * entre / total}


def gini(w: np.ndarray, v: np.ndarray) -> float:
    o = np.argsort(v, kind="mergesort")
    w, v = w[o], v[o]
    p = np.concatenate([[0], np.cumsum(w) / w.sum()])
    L = np.concatenate([[0], np.cumsum(w * v) / (w * v).sum()])
    return float(1 - np.sum((p[1:] - p[:-1]) * (L[1:] + L[:-1])))


def faixa(idade: pl.Expr) -> pl.Expr:
    return (pl.when(idade < 18).then(pl.lit("14-17")).when(idade < 25).then(pl.lit("18-24"))
            .when(idade < 40).then(pl.lit("25-39")).when(idade < 60).then(pl.lit("40-59")).otherwise(pl.lit("60+")))


def um_trimestre(ano: int, tri: int) -> dict[str, list[dict]]:
    full = carregar(ano, tri)
    o: dict[str, list[dict]] = {k: [] for k in ("hiato", "theil", "gini", "comp", "renda", "sens", "theil_hist")}
    k = {"ano": ano, "trimestre": tri}
    p1 = full.filter("p1")
    # 1–5 hiato P1 Branca × Negra
    b, n = p1.filter(pl.col("raca4") == "Branca"), p1.filter(pl.col("raca4") == "Negra")
    mb, mn = media(b), media(n)
    ep = ep_dif_medias(full, pl.col("p1") & (pl.col("raca4") == "Branca"), pl.col("p1") & (pl.col("raca4") == "Negra"))
    o["hiato"].append({**k, "renda_media_branca": mb, "renda_media_negra": mn, "hiato_absoluto": mb - mn,
                       "hiato_percentual": 100 * (mb / mn - 1), "ic_inferior": mb - mn - Z * ep, "ic_superior": mb - mn + Z * ep})
    # 6–9 Theil P1, 4 grupos
    p14 = p1.filter(pl.col("raca4").is_not_null())
    o["theil"].append({**k, **theil(p14, "raca4")})
    # 10 Gini por raça
    for g, d in p14.group_by("raca4"):
        o["gini"].append({**k, "raca_cor": g[0], "gini": gini(d["w"].to_numpy(), d["y"].to_numpy()), "n": d.height})
    # 11 composição 18+
    a18 = full.filter((pl.col("idade") >= 18) & pl.col("raca4").is_not_null()).with_columns(
        condicao=pl.when(pl.col("p1")).then(pl.lit("a_populacao_referencia"))
        .when(pl.col("ocup")).then(pl.lit("b_ocupado_sem_renda_principal"))
        .when(pl.col("VD4002") == "2").then(pl.lit("c_desocupado"))
        .when(pl.col("VD4005") == "1").then(pl.lit("d1_fora_desalentado"))
        .otherwise(pl.lit("d2_fora_da_forca_outros")))
    for sx in ("Homem", "Mulher", "Total"):
        d = a18 if sx == "Total" else a18.filter(pl.col("sexo") == sx)
        tot = d.group_by("raca4").agg(pop=pl.col("w").sum())
        c = d.group_by("raca4", "condicao").agg(wc=pl.col("w").sum(), n=pl.len()).join(tot, on="raca4")
        for r in c.iter_rows(named=True):
            o["comp"].append({**k, "raca": r["raca4"], "sexo": sx, "condicao": r["condicao"],
                              "pct": 100 * r["wc"] / r["pop"], "n": r["n"], "populacao_18mais": r["pop"]})
    # 12/14 renda (brasil × raça6 × sexo × faixa), 14+
    a14 = full.filter((pl.col("idade") >= 14) & pl.col("sexo").is_not_null()).with_columns(faixa_etaria=faixa(pl.col("idade")))
    a14 = a14.with_columns(r14=pl.col("ocup") & (pl.col("VD4016") > 0))
    g = a14.group_by("raca6", "sexo", "faixa_etaria").agg(
        n_amostra=pl.len(), populacao_estimada=pl.col("w").sum(),
        n_renda=pl.col("r14").sum(), peso_renda=pl.col("w").filter("r14").sum(),
        renda_habitual_nominal_media=(pl.col("w") * pl.col("VD4016")).filter("r14").sum() / pl.col("w").filter("r14").sum(),
        renda_habitual_real_media=(pl.col("w") * pl.col("y")).filter("r14").sum() / pl.col("w").filter("r14").sum(),
        renda_efetiva_nominal_media=(pl.col("w") * pl.col("VD4017")).filter(pl.col("r14") & pl.col("VD4017").is_not_null()).sum()
        / pl.col("w").filter(pl.col("r14") & pl.col("VD4017").is_not_null()).sum(),
        renda_efetiva_real_media=(pl.col("w") * pl.col("VD4017") * pl.col("deflator_efetivo")).filter(pl.col("r14") & pl.col("VD4017").is_not_null()).sum()
        / pl.col("w").filter(pl.col("r14") & pl.col("VD4017").is_not_null()).sum(),
    )
    o["renda"] += [{**k, **r} for r in g.rename({"raca6": "raca_cor"}).iter_rows(named=True)]
    # 13 sensibilidade P1–P4 (18+)
    a18b = full.filter(pl.col("idade") >= 18).with_columns(
        y2=pl.when(pl.col("ocup")).then(pl.col("VD4016").fill_null(0) * pl.col("deflator_habitual")),
        y3=pl.when(pl.col("ocup") & (pl.col("VD4019") > 0)).then(pl.col("VD4019") * pl.col("deflator_habitual")),
        y4=pl.col("VD4016").fill_null(0) * pl.col("deflator_habitual") * pl.col("ocup").cast(pl.Float64),
        y1=pl.when(pl.col("p1")).then(pl.col("y")))
    comps = {"Branca × Negra": ("Branca", "Negra", None), "Branca × Indígena": ("Branca", "Indígena", None),
             "Branca × Negra, homens": ("Branca", "Negra", "Homem"), "Branca × Negra, mulheres": ("Branca", "Negra", "Mulher")}
    for nome, (ga, gb, sx) in comps.items():
        d = a18b if sx is None else a18b.filter(pl.col("sexo") == sx)
        for P, col in (("P1", "y1"), ("P2", "y2"), ("P3", "y3"), ("P4", "y4")):
            da = d.filter((pl.col("raca4") == ga) & pl.col(col).is_not_null())
            db = d.filter((pl.col("raca4") == gb) & pl.col(col).is_not_null())
            ma, mb2 = media(da, col), media(db, col)
            o["sens"].append({**k, "comparacao": nome, "populacao": P, "media_a": ma, "media_b": mb2,
                              "hiato_percentual": 100 * (ma / mb2 - 1), "n_a": da.height, "n_b": db.height})
    # 15 Theil histórico: 14+, ocupados com VD4019 > 0, renda de todos os trabalhos (nominal e real)
    h = full.filter((pl.col("idade") >= 14) & pl.col("ocup") & (pl.col("VD4019") > 0) & pl.col("raca4").is_not_null())
    for conc, expr in (("nominal", pl.col("VD4019")), ("real", pl.col("VD4019") * pl.col("deflator_habitual"))):
        o["theil_hist"].append({**k, "conceito": conc, **theil(h.with_columns(yh=expr), "raca4", "yh")})
    return o


def main() -> None:
    acc: dict[str, list[dict]] = {}
    for ano, tri in trimestres():
        for kk, v in um_trimestre(ano, tri).items():
            acc.setdefault(kk, []).extend(v)
        print(f"{ano}T{tri}", flush=True)
    for kk, v in acc.items():
        pl.DataFrame(v).write_parquet(SAIDA / f"{kk}.parquet")


if __name__ == "__main__":
    main()
