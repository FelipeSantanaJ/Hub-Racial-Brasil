"""Compara a reimplementação (r8_out/) com os parquets do Hub, célula a célula.

Uso: python -I -X utf8 r8_comparar.py <dir_parquets_hub> <dir_reimpl> <saida_csv>
"""
import sys
from pathlib import Path

import polars as pl

HUB, IND, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
TOL_P, TOL_EP = 1e-9, 1e-6

ALVOS = [  # (estatística, arquivo hub, arquivo indep, chaves, colunas, filtro hub)
    ("1-5 hiato P1", "hiato_racial", "hiato", ["ano", "trimestre"],
     ["renda_media_branca", "renda_media_negra", "hiato_absoluto", "hiato_percentual", "ic_inferior", "ic_superior"], None),
    ("6-9 Theil", "theil_racial", "theil", ["ano", "trimestre"],
     ["theil_total", "theil_entre_grupos", "theil_dentro_grupos", "pct_entre_grupos"], None),
    ("10 Gini", "gini_por_raca", "gini", ["ano", "trimestre", "raca_cor"], ["gini", "n"], None),
    ("11 composição", "composicao_populacao_referencia", "comp", ["ano", "trimestre", "raca", "sexo", "condicao"],
     ["pct", "n", "populacao_18mais"], None),
    ("12/14 renda brasil", "renda", "renda", ["ano", "trimestre", "raca_cor", "sexo", "faixa_etaria"],
     ["n_amostra", "populacao_estimada", "n_renda", "peso_renda", "renda_habitual_nominal_media",
      "renda_habitual_real_media", "renda_efetiva_nominal_media", "renda_efetiva_real_media"],
     pl.col("nivel_geografico") == "brasil"),
    ("13 P1-P4", "sensibilidade_hiato_populacao", "sens", ["ano", "trimestre", "comparacao", "populacao"],
     ["media_a", "media_b", "hiato_percentual", "n_a", "n_b"], None),
]

linhas = []
for est, fh, fi, ch, cols, filtro in ALVOS:
    h = pl.read_parquet(HUB / f"{fh}.parquet")
    if filtro is not None:
        h = h.filter(filtro)
    i = pl.read_parquet(IND / f"{fi}.parquet")
    h = h.with_columns([pl.col(c).cast(pl.Int64) for c in ("ano", "trimestre")])
    j = h.select(ch + cols).join(i.select(ch + cols), on=ch, how="full", suffix="_ind", coalesce=True)
    so_hub = j.filter(pl.col(cols[0] + "_ind").is_null() & pl.col(cols[0]).is_not_null()).height
    so_ind = j.filter(pl.col(cols[0]).is_null() & pl.col(cols[0] + "_ind").is_not_null()).height
    for c in cols:
        tol = TOL_EP if c.startswith("ic_") else TOL_P
        a, b = j[c].cast(pl.Float64), j[c + "_ind"].cast(pl.Float64)
        ok = a.is_not_null() & b.is_not_null()
        rel = ((a - b).abs() / pl.Series([max(abs(x), 1e-12) if x is not None else None for x in a.to_list()]))
        rel = rel.filter(ok)
        fora = int((rel > tol).sum())
        pior = j.filter(ok).with_columns(_r=rel).sort("_r", descending=True).head(1)
        linhas.append({"estatistica": est, "tabela": fh, "coluna": c, "n_celulas": int(ok.sum()), "max_dif_rel": float(rel.max()),
                       "tolerancia": tol, "fora_da_tolerancia": fora, "so_no_hub": so_hub, "so_na_reimpl": so_ind,
                       "pior_celula": str({k: pior[k][0] for k in ch}) if pior.height else ""})
r = pl.DataFrame(linhas)
r.write_csv(OUT)
pl.Config.set_tbl_rows(100); pl.Config.set_tbl_width_chars(220); pl.Config.set_fmt_str_lengths(60)
print(r.select("estatistica", "coluna", "n_celulas", "max_dif_rel", "fora_da_tolerancia", "so_no_hub", "so_na_reimpl", "pior_celula"))
