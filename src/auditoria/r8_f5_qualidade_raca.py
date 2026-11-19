"""Fase 5 (Rumo ao 8): qualidade do campo cor/raça ANTES de qualquer resultado (aceite da Fase 5; EF3 §5, EF5 Passo 0).

Mede só completude (% sem declaração), nenhuma taxa por raça:
- Censo Escolar 2019–2024 (por escola): QT_MAT_BAS_ND ÷ QT_MAT_BAS por ano × UF × rede (TP_DEPENDENCIA) × localização.
- SIM 2015–2024: % de óbitos com RACACOR ignorada (9) ou em branco, residentes de 15–29 anos (IDADE 415–429) e
  todas as idades, por UF de residência × ano.
- SINASC 2015–2024: % de nascidos vivos com RACACORMAE ignorada ou em branco, mães de 15–19 e todas, por UF × ano.
- PNADC (Trimestre 2 e Visita 5): % V2010 = 9 (ignorado), por ano.

Regra pré-registrada (EF5 §3): UF-ano com > 10% ignorado sai das taxas do SIM/SINASC; se > 1/3 das UFs de 2022 sair,
R1(a) e R2 ficam "não avaliáveis por qualidade do campo raça". Aqui só se marca; nada é excluído de tabela alguma.

Saídas: docs/auditoria/r8_f5_qualidade_raca_{censo_escolar,sim,sinasc,pnadc}.csv e r8_f5_qualidade_raca.md.
Uso: python -m src.auditoria.r8_f5_qualidade_raca
"""
import io
import zipfile
from pathlib import Path

import duckdb
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
INEP = RAIZ / "data" / "raw" / "externos" / "inep"
DATASUS = RAIZ / "data" / "raw" / "externos" / "datasus"
PNADC = RAIZ / "data" / "raw" / "pnadc_f5"
SAIDA = RAIZ / "docs" / "auditoria"
LIMIAR = 10.0
COLS_CE = ["CO_UF", "SG_UF", "TP_DEPENDENCIA", "TP_LOCALIZACAO", "TP_SITUACAO_FUNCIONAMENTO", "QT_MAT_BAS",
           "QT_MAT_BAS_ND", "QT_MAT_BAS_BRANCA", "QT_MAT_BAS_PRETA", "QT_MAT_BAS_PARDA", "QT_MAT_BAS_AMARELA",
           "QT_MAT_BAS_INDIGENA"]
REDE = {1: "federal", 2: "estadual", 3: "municipal", 4: "privada"}


def censo_escolar() -> pd.DataFrame:
    partes = []
    for ano in range(2019, 2025):
        z = zipfile.ZipFile(INEP / f"microdados_censo_escolar_{ano}.zip")
        nome = next(n for n in z.namelist() if n.lower().endswith(f"microdados_ed_basica_{ano}.csv"))
        df = pd.read_csv(io.TextIOWrapper(z.open(nome), encoding="latin-1"), sep=";", usecols=COLS_CE,
                         low_memory=False)
        df["ano"] = ano
        partes.append(df)
    d = pd.concat(partes, ignore_index=True)
    d = d[d["QT_MAT_BAS"].fillna(0) > 0]
    d["rede"] = d["TP_DEPENDENCIA"].map(REDE)
    d["area"] = d["TP_LOCALIZACAO"].map({1: "urbana", 2: "rural"})
    soma_rc = d[["QT_MAT_BAS_ND", "QT_MAT_BAS_BRANCA", "QT_MAT_BAS_PRETA", "QT_MAT_BAS_PARDA", "QT_MAT_BAS_AMARELA",
                 "QT_MAT_BAS_INDIGENA"]].sum(axis=1)
    d["fecha"] = (soma_rc == d["QT_MAT_BAS"])
    d["nd_total"] = (d["QT_MAT_BAS_ND"] == d["QT_MAT_BAS"])  # escola com 100% das matrículas sem declaração
    decl = 1 - d["QT_MAT_BAS_ND"] / d["QT_MAT_BAS"]
    d["decl50"] = decl >= 0.5  # filtro principal do EF3 (B)
    d["decl80"] = decl >= 0.8  # sensibilidade do EF3 (B)
    linhas = []
    for chaves in (["ano"], ["ano", "rede"], ["ano", "area"], ["ano", "SG_UF"], ["ano", "SG_UF", "rede"]):
        g = d.groupby(chaves, dropna=False).agg(escolas=("QT_MAT_BAS", "size"), mat=("QT_MAT_BAS", "sum"),
                                                nd=("QT_MAT_BAS_ND", "sum"), fecha=("fecha", "mean"),
                                                esc_nd_100=("nd_total", "mean"), decl50=("decl50", "mean"),
                                                decl80=("decl80", "mean")).reset_index()
        g["nivel"] = "+".join(chaves)
        linhas.append(g)
    out = pd.concat(linhas, ignore_index=True)
    out["pct_nd"] = 100 * out["nd"] / out["mat"]
    out["pct_escolas_100nd"] = 100 * out.pop("esc_nd_100")
    out["pct_escolas_soma_fecha"] = 100 * out.pop("fecha")
    out["pct_escolas_decl50"] = 100 * out.pop("decl50")
    out["pct_escolas_decl80"] = 100 * out.pop("decl80")
    return out


def _uf(col: str) -> str:
    return f"substr({col}, 1, 2)"


def sim() -> pd.DataFrame:
    arqs = sorted((DATASUS / "sim" / "parquet").glob("sim_*.parquet"))
    if not arqs:
        return pd.DataFrame()
    q = f"""
    with b as (
      select cast(substr(DTOBITO, 5, 4) as int) as ano, {_uf('CODMUNRES')} as uf,
             try_cast(IDADE as int) as idade, coalesce(trim(RACACOR), '') as rc
      from read_parquet({[str(a) for a in arqs]}))
    select ano, uf, faixa, count(*) as obitos,
           100.0 * avg(case when rc in ('', '9') then 1 else 0 end) as pct_ignorado
    from (select *, 'todas' as faixa from b union all
          select *, '15-29' as faixa from b where idade between 415 and 429)
    group by grouping sets ((ano, faixa, uf), (ano, faixa))
    order by faixa, ano, uf"""
    return duckdb.sql(q).df()


def sinasc() -> pd.DataFrame:
    arqs = sorted((DATASUS / "sinasc" / "parquet").glob("sinasc_*.parquet"))
    if not arqs:
        return pd.DataFrame()
    q = f"""
    with b as (
      select cast(substr(DTNASC, 5, 4) as int) as ano, {_uf('CODMUNRES')} as uf,
             try_cast(IDADEMAE as int) as idm, coalesce(trim(RACACORMAE), '') as rc
      from read_parquet({[str(a) for a in arqs]}))
    select ano, uf, faixa, count(*) as nascidos,
           100.0 * avg(case when rc in ('', '9') then 1 else 0 end) as pct_ignorado
    from (select *, 'todas' as faixa from b union all
          select *, 'mae 15-19' as faixa from b where idm between 15 and 19)
    group by grouping sets ((ano, faixa, uf), (ano, faixa))
    order by faixa, ano, uf"""
    return duckdb.sql(q).df()


def pnadc() -> pd.DataFrame:
    linhas = []
    for mod in ("trimestre2", "visita5"):
        for p in sorted((PNADC / mod / "parquet").glob("ano=*")):
            if not (p / "_SUCCESS").exists():
                continue
            r = duckdb.sql(f"select count(*) n, 100.0*avg(case when V2010 = 9 or V2010 is null then 1 else 0 end) pct "
                           f"from read_parquet('{p.as_posix()}/*.parquet')").fetchone()
            linhas.append({"modulo": mod, "ano": int(p.name[4:]), "pessoas": r[0], "pct_ignorado": r[1]})
    return pd.DataFrame(linhas)


def marcar(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df["acima_10pct"] = df["pct_ignorado"] > LIMIAR
    return df


def f2(x: float, casas: int = 2) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def mil(n: float) -> str:
    return f"{n:,.0f}".replace(",", ".")


def md(ce, so, sn, pn) -> str:
    L = ["# Fase 5 — qualidade do campo cor/raça (antes de qualquer resultado)", "",
         "Gerado por `src/auditoria/r8_f5_qualidade_raca.py`. Só completude; nenhuma taxa por raça.", ""]
    L += ["## Censo Escolar (matrículas da Educação Básica, por escola)", "",
          "| Ano | Escolas | Matrículas | % sem declaração | % escolas 100% sem declaração | % escolas em que as categorias somam o total |",
          "|---|---|---|---|---|---|"]
    for r in ce[ce.nivel == "ano"].itertuples():
        L.append(f"| {r.ano} | {mil(r.escolas)} | {mil(r.mat)} | {f2(r.pct_nd)} | {f2(r.pct_escolas_100nd)} | "
                 f"{f2(r.pct_escolas_soma_fecha)} |")
    L += ["", "Por rede (% sem declaração):", "", "| Ano | " + " | ".join(REDE.values()) + " |",
          "|---" * 5 + "|"]
    t = ce[ce.nivel == "ano+rede"].pivot(index="ano", columns="rede", values="pct_nd")
    for ano, r in t.iterrows():
        L.append(f"| {ano} | " + " | ".join(f2(r[v]) for v in REDE.values()) + " |")
    L += ["", "Filtros do EF3 (B), % das escolas com matrícula que passam (≥ 50% declaradas = principal; ≥ 80% = "
          "sensibilidade):", "", "| Ano | Rede | ≥ 50% | ≥ 80% |", "|---|---|---|---|"]
    for r in ce[ce.nivel.isin(["ano", "ano+rede"])].sort_values(["ano", "nivel"]).itertuples():
        rede = r.rede if isinstance(r.rede, str) else "todas"
        L.append(f"| {r.ano} | {rede} | {f2(r.pct_escolas_decl50)} | {f2(r.pct_escolas_decl80)} |")
    uf = ce[(ce.nivel == "ano+SG_UF") & (ce.ano == 2024)]
    L += ["", f"2024 por UF: % sem declaração de {f2(uf.pct_nd.min())}% ({uf.loc[uf.pct_nd.idxmin(), 'SG_UF']}) a "
          f"{f2(uf.pct_nd.max())}% ({uf.loc[uf.pct_nd.idxmax(), 'SG_UF']}); tabela completa no CSV. (O limiar de 10% "
          "por UF-ano é regra do EF5 para SIM/SINASC, não se aplica aqui.)"]
    for nome, d, faixa in (("SIM (óbitos de residentes)", so, "15-29"), ("SINASC (raça da mãe)", sn, "mae 15-19")):
        L += ["", f"## {nome}", ""]
        if d.empty:
            L.append("(ainda não processado)")
            continue
        L += ["| Ano | Brasil, todas (%) | Brasil, " + faixa + " (%) | UFs > 10% (" + faixa + ") |", "|---|---|---|---|"]
        for ano in sorted(d.ano.dropna().unique()):
            br = d[(d.ano == ano) & d.uf.isna()].set_index("faixa")["pct_ignorado"]
            ufs = d[(d.ano == ano) & d.uf.notna() & (d.faixa == faixa)]
            acima = ufs[ufs.acima_10pct].uf.tolist()
            L.append(f"| {ano} | {f2(br.get('todas', float('nan')))} | {f2(br.get(faixa, float('nan')))} | "
                     f"{len(acima)} de {len(ufs)}{(': ' + ', '.join(acima)) if acima else ''} |")
        u22 = d[(d.ano == 2022) & d.uf.notna() & (d.faixa == faixa)]
        if len(u22):
            n = int(u22.acima_10pct.sum())
            L.append("")
            L.append(f"Regra do EF5 (2022): {n} de {len(u22)} UFs acima de 10%; "
                     + ("**mais de 1/3: R1(a)/R2 não avaliáveis**" if n > len(u22) / 3 else "abaixo de 1/3 (avaliável)."))
    L += ["", "## PNADC (V2010 = 9 ou ausente)", "", "| Módulo | Ano | Pessoas | % ignorado |", "|---|---|---|---|"]
    for r in pn.itertuples():
        L.append(f"| {r.modulo} | {r.ano} | {mil(r.pessoas)} | {f2(r.pct_ignorado, 3)} |")
    return "\n".join(L) + "\n"


def main() -> None:
    ce = censo_escolar()
    so, sn, pn = marcar(sim()), marcar(sinasc()), pnadc()
    ce.to_csv(SAIDA / "r8_f5_qualidade_raca_censo_escolar.csv", index=False)
    for nome, d in (("sim", so), ("sinasc", sn), ("pnadc", pn)):
        if not d.empty:
            d.to_csv(SAIDA / f"r8_f5_qualidade_raca_{nome}.csv", index=False)
    (SAIDA / "r8_f5_qualidade_raca.md").write_text(md(ce, so, sn, pn), encoding="utf-8")
    print((SAIDA / "r8_f5_qualidade_raca.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
