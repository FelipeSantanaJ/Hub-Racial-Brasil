"""T10 (revisão independente de 17/12, achado 21): quanto da amostra fica fixo no Rao–Wu.

`bloco_a.multiplicadores_rao_wu` (e `variancia.erro_padrao_bootstrap_estrato_upa`) deixam com multiplicador 1 as UPAs
de estratos com uma só UPA: esses estratos não contribuem para a variância. Aqui se mede, por trimestre, quantos
estratos e UPAs estão nessa situação e qual a fração do peso (V1028) de todas as pessoas e de P1 (ocupados 18+,
VD4016 > 0) que eles carregam.

Uso: python -m src.auditoria.t10_estratos_upa_unica   → docs/auditoria/t10_estratos_upa_unica.csv
"""
from __future__ import annotations

import duckdb
import pandas as pd

from src.auditoria.faseR_f1_tendencia import AUD, EXTRATO, trimestres

SAIDA = AUD / "t10_estratos_upa_unica.csv"


def um_trimestre(ano: int, tri: int) -> dict:
    r = duckdb.sql(f"""
        with p as (
            select Estrato, UPA, V1028 w,
                   (VD4002 = '1' and V2009 >= 18 and VD4016 > 0) p1
            from read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet')),
        e as (select Estrato, count(distinct UPA) n_upas from p group by Estrato)
        select count(*) filter (where e.n_upas = 1) estratos_1upa, count(*) estratos,
               (select sum(e2.n_upas) from e e2 where e2.n_upas = 1) upas_1upa,
               (select sum(e2.n_upas) from e e2) upas,
               (select sum(p.w) from p join e e3 using (Estrato) where e3.n_upas = 1) w_1upa,
               (select sum(w) from p) w_total,
               (select sum(p.w) from p join e e4 using (Estrato) where e4.n_upas = 1 and p.p1) w_p1_1upa,
               (select sum(w) from p where p1) w_p1
        from e""").df().iloc[0]
    f = lambda x: 0.0 if pd.isna(x) else float(x)  # noqa: E731
    return {"ano": ano, "trimestre": tri, "estratos": int(r.estratos), "estratos_1upa": int(r.estratos_1upa),
            "upas": int(r.upas), "upas_1upa": int(f(r.upas_1upa)),
            "pct_peso_pessoas": 100 * f(r.w_1upa) / float(r.w_total),
            "pct_peso_p1": 100 * f(r.w_p1_1upa) / float(r.w_p1)}


def main() -> pd.DataFrame:
    df = pd.DataFrame([um_trimestre(*q) for q in trimestres()])
    df.to_csv(SAIDA, index=False)
    return df


if __name__ == "__main__":
    d = main()
    print(d.describe().loc[["min", "50%", "max"], ["estratos", "estratos_1upa", "upas_1upa", "pct_peso_pessoas", "pct_peso_p1"]])
