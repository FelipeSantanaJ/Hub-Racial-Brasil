"""Fase 6 (Rumo ao 8): verificação independente de SA0 e VI0 (regra 3).

Escrita à parte de r8_f6_qualidade.py: lê só o parquet de 2022 de cada fonte, classifica causa por expressão regular
sobre `CAUSABAS` e idade por comparação de texto, e a PNS por `pandas.read_fwf` com colspecs montadas do dicionário
.xls (não do input SAS usado no principal). Saída: docs/auditoria/r8_f6_verif_qualidade.csv.

Uso: .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_qualidade_verif
"""
from __future__ import annotations

import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DS = RAIZ / "data" / "raw" / "externos" / "datasus"
AUD = RAIZ / "docs" / "auditoria"
TOL = 1e-9

SIM22 = (DS / "sim" / "parquet_f6" / "sim_2022.parquet").as_posix()
SN22 = (DS / "sinasc" / "parquet_f6" / "sinasc_2022.parquet").as_posix()

# expressões regulares sobre os 3 primeiros caracteres da causa básica
RE = {
    "circulatorias": r"^I\d\d",
    "neoplasias": r"^(C\d\d|D[0-3]\d|D4[0-8])",
    "externas": r"^(V0[1-9]|V[1-9]\d|W\d\d|X\d\d|Y[0-8]\d|Y9[0-8])",
    "infecciosas": r"^[AB]\d\d",
    "respiratorias": r"^J\d\d",
    "endocrinas": r"^(E[0-8]\d|E90)",
    "mal definidas": r"^R\d\d",
    "homicidio": r"^(X8[5-9]|X9\d|Y0\d|Y3[56])",
    "intervencao legal Y35": r"^Y35",
    "indeterminada Y10-Y34": r"^(Y1\d|Y2\d|Y3[0-4])",
}


def pct_sim(where: str) -> float:
    return duckdb.sql(f"""select 100.0 * count(*) filter (where not regexp_matches(coalesce(RACACOR, ''), '^\\s*[1-5]\\s*$'))
                          / count(*) from read_parquet('{SIM22}') where substr(DTOBITO, 5, 4) = '2022' and ({where})""").fetchone()[0]


def main() -> None:
    pub = pd.read_csv(AUD / "r8_f6_q_completude.csv", dtype={"uf": str})
    br = pub[(pub["uf"] == "BR") & (pub["ano"] == 2022)].set_index(["fonte", "recorte"])["pct_ignorado"]
    v = []

    def reg(ficha, nome, p, i, tol=TOL):
        d = abs(p - i)
        v.append({"ficha": ficha, "numero": nome, "publicado": p, "independente": i, "dif": d, "tolerancia": tol,
                  "resultado": "ok" if d <= tol else "FALHA"})

    reg("SA0", "SIM 2022 todas, % ignorado", br[("SIM", "todas")], pct_sim("true"))
    reg("SA0", "SIM 2022 <1 ano, % ignorado", br[("SIM", "<1 ano")],
        pct_sim("regexp_matches(trim(IDADE), '^[0-3]\\d\\d$')"))
    reg("SA0", "SIM 2022 materno, % ignorado", br[("SIM", "materno")],
        pct_sim("regexp_matches(CAUSABAS, '^(O[0-8]\\d|O9[0-5]|O9[89])') and trim(SEXO) = '2' "
                "and trim(IDADE) >= '410' and trim(IDADE) <= '449' and length(trim(IDADE)) = 3"))
    for k in ("circulatorias", "neoplasias", "externas", "infecciosas", "respiratorias", "endocrinas",
              "mal definidas"):
        reg("SA0", f"SIM 2022 {k}, % ignorado", br[("SIM", k)], pct_sim(f"regexp_matches(CAUSABAS, '{RE[k]}')"))
    for col, rec in (("RACACORMAE", "mae"), ("RACACOR", "recem-nascido")):
        i = duckdb.sql(f"""select 100.0 * avg(case when regexp_matches(coalesce({col}, ''), '^\\s*[1-5]\\s*$') then 0 else 1 end)
                           from read_parquet('{SN22}') where substr(DTNASC, 5, 4) = '2022'""").fetchone()[0]
        reg("SA0", f"SINASC 2022 {rec}, % ignorado", br[("SINASC", rec)], i)
    for k in ("homicidio", "intervencao legal Y35", "indeterminada Y10-Y34"):
        reg("VI0", f"SIM 2022 {k}, % ignorado", br[("SIM", k)], pct_sim(f"regexp_matches(CAUSABAS, '{RE[k]}')"))

    peso = pd.read_csv(AUD / "r8_f6_q_vi0_peso_indeterminada.csv", dtype={"uf": str})
    p22 = peso[(peso["uf"] == "BR") & (peso["ano"] == 2022)]["peso_indet"].iloc[0]
    h, ind = duckdb.sql(f"""select count(*) filter (where regexp_matches(CAUSABAS, '{RE['homicidio']}')),
                                   count(*) filter (where regexp_matches(CAUSABAS, '{RE['indeterminada Y10-Y34']}'))
                            from read_parquet('{SIM22}') where substr(DTOBITO, 5, 4) = '2022'""").fetchone()
    reg("VI0", "peso da indeterminada 2022, Brasil", p22, ind / (h + ind))
    esc = pd.read_csv(AUD / "r8_f6_q_vi0_esc.csv", dtype={"uf": str})
    e22 = esc[(esc["uf"] == "BR") & (esc["ano"] == 2022)]["pct_esc_ign"].iloc[0]
    reg("VI0", "ESC ignorada, homicídio 15-29, 2022", e22,
        duckdb.sql(f"""select 100.0 * avg(case when regexp_matches(coalesce(ESC, ''), '^\\s*[1-5]\\s*$') then 0 else 1 end)
                       from read_parquet('{SIM22}') where substr(DTOBITO, 5, 4) = '2022'
                       and regexp_matches(CAUSABAS, '{RE['homicidio']}')
                       and regexp_matches(trim(IDADE), '^4(1[5-9]|2\\d)$')""").fetchone()[0])
    # EF5 R2: % raça ignorada nos homicídios 15–29 por UF, 2022
    ef5 = pd.read_csv(AUD / "r8_f5_ef5_r2_uf.csv", dtype={"uf": str})
    hb = pub[(pub["recorte"] == "homicidio 15-29") & (pub["ano"] == 2022) & (pub["uf"] != "BR")]
    m = hb.merge(ef5, on="uf")
    reg("VI0", f"homicídio 15-29 2022, % ignorada × EF5 R2 (máx. |dif| em {len(m)} UFs)", 0.0,
        float((m["pct_ignorado"] - m["pct_raca_ignorada_hom"]).abs().max()))

    # tendência: inclinação de MQO por numpy.polyfit (principal usou fórmula própria), SIM todas, extremos
    t = pd.read_csv(AUD / "r8_f6_q_tendencia.csv")
    s = pub[(pub["uf"] == "BR") & (pub["fonte"] == "SIM") & (pub["recorte"] == "todas")].sort_values("ano")
    N = s["n_preta"] + s["n_parda"]
    for k, y in (("r_n_max", (N + s["n_ign"]) / s["n_branca"]), ("r_b_max", N / (s["n_branca"] + s["n_ign"]))):
        reg("SA0", f"inclinação {k}, SIM todas", t[(t.fonte == "SIM") & (t.recorte == "todas")][f"incl_{k}"].iloc[0],
            float(np.polyfit(s["ano"].to_numpy(float), y.to_numpy(float), 1)[0]))

    # PNS 2019: leitor independente (colspecs do dicionário .xls; pandas.read_fwf)
    pq = pd.read_csv(AUD / "r8_f6_q_pns.csv")
    zdic = zipfile.ZipFile(next((RAIZ / "data/raw/externos/pns/2019").glob("Dicionario_e_input_*.zip")))
    nxls = next(n for n in zdic.namelist() if n.lower().endswith(".xls"))
    dic = pd.read_excel(zdic.open(nxls), header=None)
    pos = {}
    for _, r in dic.iterrows():
        nome = str(r[2]).strip()
        if nome in ("C009", "M001", "V00291", "V00281") and nome not in pos:
            pos[nome] = (int(r[0]) - 1, int(r[0]) - 1 + int(r[1]))
    zd = zipfile.ZipFile(next((RAIZ / "data/raw/externos/pns/2019").glob("PNS_*.zip")))
    ntxt = next(n for n in zd.namelist() if n.lower().endswith(".txt"))
    nomes = list(pos)
    d = pd.read_fwf(zd.open(ntxt), colspecs=[pos[n] for n in nomes], names=nomes, dtype=str, encoding="latin-1")
    w = pd.to_numeric(d["V00291"], errors="coerce")
    sel = (d["M001"].str.strip() == "1") & w.notna()
    ign = ~d["C009"].fillna("").str.strip().isin(list("12345"))
    reg("SA0", "PNS 2019 morador selecionado, % ignorado ponderado",
        pq[(pq.ano == 2019) & (pq.universo == "morador selecionado")]["pct_ign_ponderado"].iloc[0],
        float(100 * (w[sel] * ign[sel]).sum() / w[sel].sum()))
    w2 = pd.to_numeric(d["V00281"], errors="coerce")
    reg("SA0", "PNS 2019 todos os moradores, % ignorado ponderado",
        pq[(pq.ano == 2019) & (pq.universo == "todos os moradores")]["pct_ign_ponderado"].iloc[0],
        float(100 * (w2[w2.notna()] * ign[w2.notna()]).sum() / w2[w2.notna()].sum()))

    out = pd.DataFrame(v)
    out.to_csv(AUD / "r8_f6_verif_qualidade.csv", index=False)
    print(out.to_string())
    print(f"{(out.resultado == 'ok').sum()}/{len(out)} ok")


if __name__ == "__main__":
    main()
