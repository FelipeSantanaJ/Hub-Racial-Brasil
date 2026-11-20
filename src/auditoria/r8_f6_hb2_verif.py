"""Verificação independente do HB2 (§5 da ficha; Desvios 58 (a), 65 (a), 66 (a)).

1. Amostra, por raça do responsável: p_B, p_N e diferença de I1, I2, I7 (Brasil) em DuckDB SQL direto dos CSV
   extraídos (códigos reescritos no SQL), tolerância 1e-9.
2. W de I2 (amostra) por segunda implementação: WLS com efeitos de célula e interação célula × Negra sobre os totais
   do SQL (numpy lstsq), tolerância 1e-9.
3. W_mun de I2 (universo, X = 1 e X = 2) e as 3 parcelas em DuckDB SQL, tolerância 1e-9.
4. Amostra × universo por raça do responsável (I1, I2, I4; B e N; Brasil e UFs; X = 1 e X = 2): tolerância 1 p.p.
   (fontes diferentes; divergência relatada).
5. Por pessoas (própria cor) × SIDRA 6894/7555/9938 (I1, I2, I7; Branca, Preta, Parda; Brasil): tolerância 1 p.p.

Uso: .venv/Scripts/python.exe -X utf8 -m src.auditoria.r8_f6_hb2_verif
"""
from __future__ import annotations

import json
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
CENSO = RAIZ / "data" / "raw" / "externos" / "censo_2022"
AUD = RAIZ / "docs" / "auditoria"
SAIDA = AUD / "r8_f6_verif_hb2.csv"

SQL_DOM = """
with d as (select D0100, cast(D0110 as double) w, D0120, D0140, D0250, D0260, D0190, D0310
           from read_csv('{dom}', delim=';', header=true, all_varchar=true) where D0130 = '01'),
r as (select P0100, any_value(P0210) cor from read_csv('{pes}', delim=';', header=true, all_varchar=true)
      where P0170 = '01' group by P0100),
x as (select d.*, case when r.cor = '1' then 'B' when r.cor in ('2', '4') then 'N' end g
      from d join r on d.D0100 = r.P0100)
select '{uf}' uf, D0140, D0120, g,
  sum(w) filter (where coalesce(trim(D0260), '') <> '') w1, sum(w) filter (where trim(D0260) = '1') y1,
  sum(w) filter (where coalesce(trim(D0250), '') <> '') w2, sum(w) filter (where trim(D0250) in ('1', '2')) y2,
  sum(w) filter (where coalesce(trim(D0190), '') <> '') w7, sum(w) filter (where trim(D0190) in ('1', '2')) y7
from x where g is not null group by all
"""


def totais_sql(tmp: Path) -> pd.DataFrame:
    con = duckdb.connect()
    partes = []
    for zp in sorted((CENSO / "microdados").glob("*.zip")):
        z = zipfile.ZipFile(zp)
        nd = next(n for n in z.namelist() if n.startswith("Domicilios_"))
        npes = next(n for n in z.namelist() if n.startswith("Pessoas_"))
        z.extract(nd, tmp)
        z.extract(npes, tmp)
        partes.append(con.sql(SQL_DOM.format(dom=(tmp / nd).as_posix(), pes=(tmp / npes).as_posix(),
                                             uf=zp.name[:2])).df())
        (tmp / nd).unlink()
        (tmp / npes).unlink()
        print(zp.name, flush=True)
    return pd.concat(partes, ignore_index=True).fillna(0.0)


def w_regressao(t: pd.DataFrame) -> float:
    """WLS em dados colapsados: y_cg = a_c + b_c·[g = N]; b_c = p_N,c − p_B,c; W = Σ s̄_c b_c ÷ Δ."""
    t = t[t.w2 > 0].copy()
    t["cel"] = t.uf + "_" + t.D0140.astype(str) + "_" + t.D0120.astype(str)
    cels = sorted(t.cel.unique())
    ic = {c: i for i, c in enumerate(cels)}
    X = np.zeros((len(t), 2 * len(cels)))
    for r, (c, g) in enumerate(zip(t.cel, t.g)):
        X[r, ic[c]] = 1.0
        if g == "N":
            X[r, len(cels) + ic[c]] = 1.0
    y = (t.y2 / t.w2).to_numpy()
    sw = np.sqrt(t.w2.to_numpy())
    beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    b = beta[len(cels):]
    wN = t[t.g == "N"].groupby("cel").w2.sum().reindex(cels, fill_value=0.0).to_numpy()
    wB = t[t.g == "B"].groupby("cel").w2.sum().reindex(cels, fill_value=0.0).to_numpy()
    b = np.where((wN > 0) & (wB > 0), b, 0.0)
    sbar = (wN / wN.sum() + wB / wB.sum()) / 2
    delta = t[t.g == "N"].y2.sum() / wN.sum() - t[t.g == "B"].y2.sum() / wB.sum()
    return float(np.sum(sbar * b) / delta)


SQL_UNIV = """
with raw as (select a.setor, b.CD_MUN mun, {cols}
             from read_csv('{p2}', delim=';', header=true, all_varchar=true) a
             join bas b on a.setor = b.CD_SETOR),
s as (select mun, {cN} cN, {cB} cB, {yN} yN, {yB} yB from raw),
tot as (select sum(cN) CN, sum(cB) CB, sum(yN) YN, sum(yB) YB from s),
m0 as (select mun, sum(cN) mcN, sum(cB) mcB, sum(yN) myN, sum(yB) myB from s group by mun),
m as (select *, case when mcN > 0 then myN / mcN when mcB > 0 then myB / mcB else 0 end pN,
                case when mcB > 0 then myB / mcB when mcN > 0 then myN / mcN else 0 end pB from m0),
s2 as (select s.*, m.mcN, m.mcB,
              case when cN > 0 then yN / cN when cB > 0 then yB / cB else 0 end pN,
              case when cB > 0 then yB / cB when cN > 0 then yN / cN else 0 end pB
       from s join m using (mun) where m.mcN > 0 and m.mcB > 0),
ms as (select mun, sum((cN / mcN - cB / mcB) * (pN + pB) / 2) e, sum((cN / mcN + cB / mcB) / 2 * (pN - pB)) w
       from s2 group by mun)
select (select YN / CN - YB / CB from tot) delta,
       (select sum((mcN / CN - mcB / CB) * (coalesce(pN, 0) + coalesce(pB, 0)) / 2) from m, tot) entre_mun,
       (select sum((mcN / CN + mcB / CB) / 2 * e) from ms join m using (mun), tot) entre_setor,
       (select sum((mcN / CN + mcB / CB) / 2 * w) from ms join m using (mun), tot) dentro_setor
"""


def w_mun_sql(tmp: Path, v: int) -> dict:
    z = zipfile.ZipFile(CENSO / "Agregados_por_setores_caracteristicas_domicilio2_BR_20250417.zip")
    p2 = tmp / z.namelist()[0]
    if not p2.exists():
        z.extract(z.namelist()[0], tmp)
    zb = zipfile.ZipFile(CENSO / "Agregados_por_setores_basico_BR_20260520.zip")
    bas = pd.read_csv(zb.open(zb.namelist()[0]), sep=";", dtype=str, encoding="latin1",  # noqa: F841 (usado no SQL)
                      usecols=["CD_SETOR", "CD_MUN"])
    cat = [341, 346, 351, 356, 361, 366, 371, 376]

    def c(vv):
        return f"cast(case when V{vv:05d} = 'X' then '{v}' else V{vv:05d} end as double)"
    cols = ", ".join(f"V{b + k:05d}" for b in cat for k in (0, 1, 3))
    cN = " + ".join(c(b + k) for b in cat for k in (1, 3))
    cB = " + ".join(c(b) for b in cat)
    yN = " + ".join(c(b + k) for b in (341, 346) for k in (1, 3))
    yB = " + ".join(c(b) for b in (341, 346))
    r = duckdb.sql(SQL_UNIV.format(cols=cols, p2=p2.as_posix(), cN=cN, cB=cB, yN=yN, yB=yB)).df()
    r = r.iloc[0].to_dict()
    r["W_mun"] = (r["entre_setor"] + r["dentro_setor"]) / r["delta"]
    return r


SIDRA = {"I1": (6894, 1821, 72144, 72129), "I2": (7555, 11558, 46290, 46292), "I7": (9938, 63, 73554, 95826)}
COR_SIDRA = {"1": 2776, "2": 2777, "4": 2779}


def sidra() -> dict:
    out, copia = {}, {}
    for j, (tab, cl, cat, tot) in SIDRA.items():
        url = (f"https://servicodados.ibge.gov.br/api/v3/agregados/{tab}/periodos/2022/variaveis/382"
               f"?localidades=N1[all]&classificacao={cl}[{cat},{tot}]|86[2776,2777,2779]|58[95253]")
        js = json.loads(urllib.request.urlopen(url, timeout=120).read().decode("utf-8"))
        copia[j] = js
        val = {}
        for rr in js[0]["resultados"]:
            ks = {c["id"]: list(c["categoria"])[0] for c in rr["classificacoes"]}
            val[(int(ks[str(cl)]), int(ks["86"]))] = float(rr["series"][0]["serie"]["2022"])
        for cor, cid in COR_SIDRA.items():
            out[(j, cor)] = val[(cat, cid)] / val[(tot, cid)]
    (AUD / "r8_f6_hb2_sidra.json").write_text(json.dumps(copia, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def main() -> None:
    a = pd.read_csv(AUD / "r8_f6_hb2_amostra.csv", dtype={"nivel": str})
    dec = pd.read_csv(AUD / "r8_f6_hb2_universo_decomp.csv")
    u = pd.read_csv(AUD / "r8_f6_hb2_universo.csv", dtype={"nivel": str})
    ps = pd.read_csv(AUD / "r8_f6_hb2_pessoas.csv", dtype={"nivel": str, "cor": str})
    pub = a.set_index(["nivel", "ind", "est"])["valor"]
    lin = []
    tmp = Path(tempfile.mkdtemp(prefix="hb2v_"))
    try:
        t = totais_sql(tmp)
        for j, (wc, yc) in {"I1": ("w1", "y1"), "I2": ("w2", "y2"), "I7": ("w7", "y7")}.items():
            p = {g: t.loc[t.g == g, yc].sum() / t.loc[t.g == g, wc].sum() for g in ("B", "N")}
            for g in ("B", "N"):
                lin.append({"numero": f"{j} {g} Brasil (domicílio, resp.)", "tipo": "pontual",
                            "publicado": pub[("BR", j, g)], "independente": p[g], "tolerancia": 1e-9})
            lin.append({"numero": f"{j} N−B Brasil (domicílio, resp.)", "tipo": "pontual",
                        "publicado": pub[("BR", j, "dif")], "independente": p["N"] - p["B"], "tolerancia": 1e-9})
        lin.append({"numero": "W I2 amostra (regressão com efeitos de célula)", "tipo": "pontual",
                    "publicado": pub[("BR", "I2", "W")], "independente": w_regressao(t), "tolerancia": 1e-9})
        for v in (1, 2):
            r = w_mun_sql(tmp, v)
            d0 = dec[(dec.ind == "I2") & (dec.versao == "responsavel") & (dec.X == v)].iloc[0]
            for k in ("delta", "entre_mun", "entre_setor", "dentro_setor", "W_mun"):
                lin.append({"numero": f"universo I2 X={v} {k} (SQL)", "tipo": "pontual",
                            "publicado": d0[k], "independente": r[k], "tolerancia": 1e-9})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for _, r in u[u.ind.isin(["I1", "I2", "I4"])].iterrows():
        for g in ("B", "N"):
            if (r.nivel, r.ind, g) in pub.index:
                lin.append({"numero": f"amostra×universo {r.ind} {g} {r.nivel} X={r.X}", "tipo": "amostra×universo",
                            "publicado": pub[(r.nivel, r.ind, g)], "independente": r[f"p_{g}"], "tolerancia": 0.01})
    sd = sidra()
    psi = ps[ps.nivel == "BR"].set_index(["ind", "cor"])["p"]
    for (j, cor), v in sd.items():
        lin.append({"numero": f"pessoas {j} cor {cor} Brasil × SIDRA", "tipo": "amostra×universo",
                    "publicado": psi[(j, cor)], "independente": v, "tolerancia": 0.01})
    out = pd.DataFrame(lin)
    out.insert(0, "ficha", "HB2")
    out["dif"] = (out["publicado"] - out["independente"]).abs()
    out["resultado"] = np.where(out["dif"] <= out["tolerancia"], "ok", "DIVERGE")
    out.to_csv(SAIDA, index=False, encoding="utf-8")
    print(out[out.tipo == "pontual"].to_string(index=False))
    x = out[out.tipo == "amostra×universo"]
    print("amostra×universo:", (x.resultado == "ok").sum(), "/", len(x), "| máx dif", x.dif.max())
    print(x.sort_values("dif").tail(8).to_string(index=False))
    print(f"{(out['resultado'] == 'ok').sum()}/{len(out)} ok")


if __name__ == "__main__":
    main()
