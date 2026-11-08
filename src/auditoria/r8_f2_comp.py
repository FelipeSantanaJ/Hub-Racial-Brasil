"""Rumo ao 8, fichas R8.2.3 (composição × renda, 2020T3→2021T4) e R8.2.6 (nivelamento por baixo).

Reponderação tipo DFL dentro de cada raça: M*_q = Σ_c s19_c × ȳ_q,c, com s19 a participação da célula em P1 de 2019 e ȳ a média
da célula em q (equivale a ω = s19/s_q). Célula vazia em q usa a média sem região e, se ainda vazia, a média da raça.

Uso: python -m src.auditoria.r8_f2_comp
Saídas em docs/auditoria: r8_f2_composicao.csv, r8_f2_fluxos_queda.csv, r8_f2_persistencia.csv, r8_f2_nivelamento*.csv.
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

from src.auditoria import r8_f2_base as b
from src.auditoria.r8_f2_painel import PARES
from src.inference.multiplicidade import adicionar_fdr
from src.processing.bloco_a import multiplicadores_rao_wu
from src.processing.bloco_integracao import PARES as PARES_H42

N_BOOT = 500
QUANTIS = (0.10, 0.25, 0.50, 0.75, 0.90, 0.99)
CHAVE = ["sexo", "fx", "instr", "regiao"]
RB = {"Branca": ["1"], "Negra": ["2", "4"]}


def _p1(d: pd.DataFrame, chave: list[str]) -> dict:
    """Arrays de P1 por raça, com célula codificada em texto, para DFL."""
    y = d["renda"].to_numpy(float)
    m = d["p1"].to_numpy(bool) & np.isfinite(y)
    out = {}
    cel = d[chave].astype(str).agg("|".join, axis=1).to_numpy(object)
    sem = d[chave[:-1]].astype(str).agg("|".join, axis=1).to_numpy(object)
    uc, mc = multiplicadores_rao_wu(d["UPA"].to_numpy(), d["Estrato"].to_numpy(), N_BOOT, int(d["seed"].iloc[0]))
    for g in RB:
        i = np.flatnonzero(b.dominio(d, g) & m)
        out[g] = {"y": y[i], "w": d["w"].to_numpy(float)[i], "cel": cel[i], "sem": sem[i], "u": uc[i]}
    out["mult"] = mc
    return out


def _preparar(a: dict, base: dict) -> None:
    """Codifica as células de `a` no índice das células da base."""
    for g in RB:
        cats, inv = np.unique(np.concatenate([base[g]["cel"], a[g]["cel"]]), return_inverse=True)
        n = len(base[g]["cel"])
        base[g]["c"], a[g]["c"], a[g]["ncel"], base[g]["ncel"] = inv[:n], inv[n:], len(cats), len(cats)
        scats, sinv = np.unique(np.concatenate([np.array([x.rsplit("|", 1)[0] for x in cats], dtype=object),
                                                a[g]["sem"]]), return_inverse=True)
        a[g]["pai_de_cel"], a[g]["pai"] = sinv[: len(cats)], sinv[len(cats):]
        a[g]["npai"] = len(scats)


def _media_cf(a_g: dict, base_g: dict, wa, wb) -> tuple[float, float]:
    sb = np.bincount(base_g["c"], weights=wb, minlength=base_g["ncel"])
    sb = sb / sb.sum()
    wy = np.bincount(a_g["c"], weights=wa * a_g["y"], minlength=a_g["ncel"])
    wt = np.bincount(a_g["c"], weights=wa, minlength=a_g["ncel"])
    with np.errstate(invalid="ignore", divide="ignore"):
        yc = wy / wt
    vazia = wt <= 0
    pwy = np.bincount(a_g["pai"], weights=wa * a_g["y"], minlength=a_g["npai"])
    pwt = np.bincount(a_g["pai"], weights=wa, minlength=a_g["npai"])
    with np.errstate(invalid="ignore", divide="ignore"):
        yp = pwy / pwt
    media = float((wa * a_g["y"]).sum() / wa.sum())
    yc = np.where(vazia, yp[a_g["pai_de_cel"]], yc)
    yc = np.where(np.isfinite(yc), yc, media)
    return float(np.sum(sb * yc)), float(sb[vazia].sum())


def h_fixa(a: dict, base: dict, ka=None, kb=None) -> float:
    ms = {}
    for g in RB:
        wa = a[g]["w"] if ka is None else a[g]["w"] * a["mult"][a[g]["u"], ka]
        wb = base[g]["w"] if kb is None else base[g]["w"] * base["mult"][base[g]["u"], kb]
        ms[g] = _media_cf(a[g], base[g], wa, wb)[0]
    return 100 * (ms["Branca"] / ms["Negra"] - 1)


def h_obs(a: dict, ka=None) -> float:
    ms = {}
    for g in RB:
        w = a[g]["w"] if ka is None else a[g]["w"] * a["mult"][a[g]["u"], ka]
        ms[g] = np.average(a[g]["y"], weights=w)
    return 100 * (ms["Branca"] / ms["Negra"] - 1)


def _carrega(tris, seed: int, extra: tuple = ()) -> pd.DataFrame:
    d = pd.concat([b.micro(a, t, extra) for a, t in tris], ignore_index=True)
    d["seed"] = seed
    return d


def _posicao(d: pd.DataFrame) -> pd.DataFrame:
    v = d["VD4009"].to_numpy(object)
    d["posicao"] = np.select([np.isin(v, ["01", "03", "05", "07"]), np.isin(v, ["02", "04", "06"]), v == "09"], ["1", "2", "3"], "4")
    return d


def composicao() -> pd.DataFrame:
    d19 = _posicao(_carrega([(2019, t) for t in (1, 2, 3, 4)], 19))
    d203 = _posicao(_carrega([(2020, 3)], 203))
    d204 = _posicao(_carrega([(2020, 4)], 204))
    d214 = _posicao(_carrega([(2021, 4)], 214))
    d19["UF_"], d203["UF_"], d204["UF_"], d214["UF_"] = (x["UF"].astype(str) for x in (d19, d203, d204, d214))
    especs = {
        "principal (sexo×idade×instrução×região; base 2019)": (["sexo", "fx", "instr", "regiao"], d203, d214, d19),
        "+ posição na ocupação": (["sexo", "fx", "instr", "posicao", "regiao"], d203, d214, d19),
        "UF em vez de região": (["sexo", "fx", "instr", "UF_"], d203, d214, d19),
        "janela da rampa 2020T4→2021T4": (["sexo", "fx", "instr", "regiao"], d204, d214, d19),
        "base = 2020T3": (["sexo", "fx", "instr", "regiao"], d203, d214, d203),
    }
    linhas = []
    for nome, (ch, d0, d1, dbase) in especs.items():
        a0, a1 = _p1(d0, ch), _p1(d1, ch)
        base = a0 if dbase is d0 else _p1(dbase, ch)
        base_a = {g: dict(base[g]) for g in RB} | {"mult": base["mult"]}
        _preparar(a0, base_a)
        base_b = {g: dict(base[g]) for g in RB} | {"mult": base["mult"]}
        _preparar(a1, base_b)
        def calc(k0=None, k1=None, kb=None):
            h0, h1 = h_obs(a0, k0), h_obs(a1, k1)
            f0, f1 = h_fixa(a0, base_a, k0, kb), h_fixa(a1, base_b, k1, kb)
            qo, qf = h0 - h1, f0 - f1
            return h0, h1, f0, f1, qo, qf, 100 * (qo - qf) / qo
        pt = calc()
        rep = np.array([calc(k, k, k) for k in range(N_BOOT)])
        ep = rep.std(axis=0, ddof=1)
        vaz = max(_media_cf(a[g], bb[g], a[g]["w"], bb[g]["w"])[1] for a, bb in ((a0, base_a), (a1, base_b)) for g in RB)
        rot = ["H_inicio", "H_fim", "H_fixa_inicio", "H_fixa_fim", "Q_obs", "Q_fixa", "parcela_composicao"]
        ln = {"especificacao": nome, "massa_base_em_celula_vazia_pct": 100 * vaz}
        for r_, v_, e_, c_ in zip(rot, pt, ep, rep.T):
            ln[r_], ln[f"ep_{r_}"], ln[f"p2.5_{r_}"], ln[f"p97.5_{r_}"] = v_, e_, np.percentile(c_, 2.5), np.percentile(c_, 97.5)
        linhas.append(ln)
        print(nome, np.round(pt, 3), flush=True)
    return pd.DataFrame(linhas)


def fluxos_queda() -> pd.DataFrame:
    """Segundo caminho: decomposição de Δ ln(M_B/M_N) em estáveis, entradas e saídas, em 5 pares consecutivos (r0 = r1)."""
    linhas = []
    con = duckdb.connect()
    somas = {}
    reps = []
    for (a, t) in [(2020, 3), (2020, 4), (2021, 1), (2021, 2), (2021, 3)]:
        d = con.execute(f"""SELECT CAST(upa AS BIGINT) upa, CAST(estrato AS BIGINT) estrato, w, r0, y0, y1
            FROM read_parquet('{(PARES / f"{a}_{t}.parquet").as_posix()}') WHERE r0 = r1 AND r0 IN ('1','2','4')""").df()
        u, mult = multiplicadores_rao_wu(d["upa"].to_numpy(), d["estrato"].to_numpy(), 200, a * 10 + t)
        y0, y1 = d["y0"].to_numpy(float), d["y1"].to_numpy(float)
        i0, i1 = np.isfinite(y0), np.isfinite(y1)
        est = i0 & i1
        def parts(w):
            out = {}
            for g, cod in RB.items():
                m = d["r0"].isin(cod).to_numpy(bool)
                M0 = np.average(y0[m & i0], weights=w[m & i0])
                M1 = np.average(y1[m & i1], weights=w[m & i1])
                S0 = np.average(y0[m & est], weights=w[m & est])
                S1 = np.average(y1[m & est], weights=w[m & est])
                out[g] = np.array([np.log(S1 / S0), np.log(M1 / S1), -np.log(M0 / S0), np.log(M1 / M0)])
            return out["Branca"] - out["Negra"], out
        w = d["w"].to_numpy(float)
        dif, por = parts(w)
        somas[(a, t)] = (dif, por)
        reps.append(np.array([parts(w * mult[u, k])[0] for k in range(200)]))
        for g in RB:
            linhas.append({"par": f"{a}T{t}", "grupo": g, "estaveis": por[g][0], "entradas": por[g][1], "saidas": por[g][2], "total": por[g][3]})
        print("fluxos", a, t, np.round(dif, 4), flush=True)
    tot = sum(v[0] for v in somas.values())
    rep = sum(reps)
    for nome, v, e in zip(("estaveis", "entradas", "saidas", "total"), tot, rep.std(axis=0, ddof=1)):
        linhas.append({"par": "soma 2020T3→2021T4", "grupo": "Branca − Negra (lp)", "componente": nome, "valor": v, "ep": e,
                       "ic_inf": v - b.Z95 * e, "ic_sup": v + b.Z95 * e})
    return pd.DataFrame(linhas)


COORTES = {"1950–59": (1950, 1959), "1960–69": (1960, 1969), "1970–79": (1970, 1979), "1980–89": (1980, 1989), "1990–99": (1990, 1999)}


def persistencia() -> pd.DataFrame:
    linhas = []
    dados = {}
    for (a, t) in [(2020, 3), (2021, 4)]:
        d = b.micro(a, t)
        y = d["renda"].to_numpy(float)
        p1 = d["p1"].to_numpy(bool) & np.isfinite(y)
        dados[(a, t)] = dict(y=y, p1=p1, w=d["w"].to_numpy(float), bn=b.dominio(d, "Branca"), nn=b.dominio(d, "Negra"),
                             nasc=a - pd.to_numeric(d["V2009"]).to_numpy(), mult=multiplicadores_rao_wu(d["UPA"].to_numpy(), d["Estrato"].to_numpy(), N_BOOT, a * 10 + t))

    def h(q, k=None, modo="p1", ini=None, fim=None):
        x = dados[q]
        w = x["w"] if k is None else x["w"] * x["mult"][1][x["mult"][0], k]
        c = np.ones(len(w), bool) if ini is None else (x["nasc"] >= ini) & (x["nasc"] <= fim)
        if modo == "p4":
            yy = np.where(x["p1"], x["y"], 0.0)
            return 100 * (np.average(yy[x["bn"] & c], weights=w[x["bn"] & c]) / np.average(yy[x["nn"] & c], weights=w[x["nn"] & c]) - 1)
        mb, mn = x["bn"] & c & x["p1"], x["nn"] & c & x["p1"]
        return 100 * (np.average(x["y"][mb], weights=w[mb]) / np.average(x["y"][mn], weights=w[mn]) - 1)

    q0, q1 = (2020, 3), (2021, 4)
    casos = [("P1", "p1", None, None), ("P4", "p4", None, None)] + [(f"coorte {n}", "p1", *v) for n, v in COORTES.items()]
    for nome, modo, i, f in casos:
        pt0, pt1 = h(q0, None, modo, i, f), h(q1, None, modo, i, f)
        rep = np.array([h(q0, k, modo, i, f) - h(q1, k, modo, i, f) for k in range(N_BOOT)])
        e = rep.std(ddof=1)
        linhas.append({"recorte": nome, "H_2020T3": pt0, "H_2021T4": pt1, "Q": pt0 - pt1, "ep": e, "ic_inf": pt0 - pt1 - b.Z95 * e,
                       "ic_sup": pt0 - pt1 + b.Z95 * e, "p_valor": 2 * stats.norm.sf(abs((pt0 - pt1) / e))})
    return pd.DataFrame(linhas)


def nivelamento() -> tuple[pd.DataFrame, pd.DataFrame]:
    ds = {}
    for (a, t) in [(2020, 3), (2021, 4)]:
        d = b.micro(a, t)
        y = d["renda"].to_numpy(float)
        p1 = d["p1"].to_numpy(bool) & np.isfinite(y)
        u, mult = multiplicadores_rao_wu(d["UPA"].to_numpy(), d["Estrato"].to_numpy(), N_BOOT, a * 100 + t)
        ds[(a, t)] = {g: _ordenado(y, d["w"].to_numpy(float), u, b.dominio(d, g) & p1) for g in RB} | {"mult": mult}

    def medida(q, k=None):
        out = {}
        for g in RB:
            x = ds[q][g]
            w = x["w"] if k is None else x["w"] * ds[q]["mult"][x["u"], k]
            c = np.cumsum(w)
            out[f"M_{g}"] = float((x["y"] * w).sum() / c[-1])
            for pq in QUANTIS:
                out[f"P{int(pq*100)}_{g}"] = float(x["y"][min(np.searchsorted(c, pq * c[-1] - 1e-12), len(x["y"]) - 1)])
        return out

    q0, q1 = (2020, 3), (2021, 4)
    def resumo(k=None):
        a, c = medida(q0, k), medida(q1, k)
        r = {"dM_Branca_pct": 100 * (c["M_Branca"] / a["M_Branca"] - 1), "dM_Negra_pct": 100 * (c["M_Negra"] / a["M_Negra"] - 1)}
        r["dif_dM_pct"] = r["dM_Branca_pct"] - r["dM_Negra_pct"]
        h = lambda mb, mn: 100 * (mb / mn - 1)  # noqa: E731
        h00, h11 = h(a["M_Branca"], a["M_Negra"]), h(c["M_Branca"], c["M_Negra"])
        h10, h01 = h(c["M_Branca"], a["M_Negra"]), h(a["M_Branca"], c["M_Negra"])
        r["shapley_branca_pp"] = 0.5 * ((h00 - h10) + (h01 - h11))
        r["shapley_negra_pp"] = 0.5 * ((h00 - h01) + (h10 - h11))
        r["parcela_branca_pct"] = 100 * r["shapley_branca_pp"] / (h00 - h11)
        for pq in QUANTIS:
            n = f"P{int(pq*100)}"
            r[f"{n}_H_ini"] = h(a[f"{n}_Branca"], a[f"{n}_Negra"])
            r[f"{n}_H_fim"] = h(c[f"{n}_Branca"], c[f"{n}_Negra"])
            r[f"{n}_queda"] = r[f"{n}_H_ini"] - r[f"{n}_H_fim"]
            r[f"{n}_dB_pct"] = 100 * (c[f"{n}_Branca"] / a[f"{n}_Branca"] - 1)
            r[f"{n}_dN_pct"] = 100 * (c[f"{n}_Negra"] / a[f"{n}_Negra"] - 1)
        return r

    pt = resumo()
    rep = pd.DataFrame([resumo(k) for k in range(N_BOOT)])
    t = pd.DataFrame({"estatistica": list(pt), "valor": list(pt.values()), "ep": [rep[c].std(ddof=1) for c in pt]})
    t["ic_inf"], t["ic_sup"] = t["valor"] - b.Z95 * t["ep"], t["valor"] + b.Z95 * t["ep"]
    t["p_valor"] = 2 * stats.norm.sf(np.abs(t["valor"] / t["ep"]))
    return t, _fluxos_ocupacao()


def _ordenado(y, w, u, m):
    i = np.flatnonzero(m)
    i = i[np.argsort(y[i], kind="stable")]
    return {"y": y[i], "w": w[i], "u": u[i]}


def _fluxos_ocupacao() -> pd.DataFrame:
    """P1→fora, fora→P1 (pares R8.2.4) e ocupado→desocupado, informal→formal (pares H4.2) na janela e em 2019."""
    from src.inference import variancia
    con = duckdb.connect()
    linhas = []
    def janela(ano_t):
        return ",".join(f"'{(PARES / f'{a}_{t}.parquet').as_posix()}'" for a, t in ano_t), ",".join(f"'{(PARES_H42 / f'{a}_{t}.parquet').as_posix()}'" for a, t in ano_t)
    per = {"2019": [(2019, t) for t in (1, 2, 3, 4)], "janela 2020T3–2021T3": [(2020, 3), (2020, 4), (2021, 1), (2021, 2), (2021, 3)]}
    res = {}
    for nome, tt in per.items():
        f1, f2 = janela(tt)
        a = con.execute(f"SELECT CAST(upa AS BIGINT) upa, CAST(estrato AS BIGINT) estrato, w, r0, y0, y1 FROM read_parquet([{f1}]) WHERE r0 = r1 AND r0 IN ('1','2','4')").df()
        c = con.execute(f"SELECT CAST(upa AS BIGINT) upa, CAST(estrato AS BIGINT) estrato, w, raca, estado0, estado1 FROM read_parquet([{f2}]) WHERE raca IN ('Branca','Negra')").df()
        a["raca"] = np.where(a["r0"] == "1", "Branca", "Negra")
        i0, i1 = a["y0"].notna().to_numpy(), a["y1"].notna().to_numpy()
        ocup = {"com_carteira", "sem_carteira", "conta_propria", "outro_ocupado"}
        casos = [("P1 → fora de P1", a, i0, 100.0 * ~i1), ("fora de P1 → P1", a, ~i0, 100.0 * i1),
                 ("ocupado → desocupado", c, c["estado0"].isin(ocup).to_numpy(), 100.0 * (c["estado1"] == "desocupado").to_numpy()),
                 ("sem carteira → com carteira", c, (c["estado0"] == "sem_carteira").to_numpy(), 100.0 * (c["estado1"] == "com_carteira").to_numpy()),
                 ("com carteira → sem carteira/conta própria/desocupado", c, (c["estado0"] == "com_carteira").to_numpy(), 100.0 * c["estado1"].isin(["sem_carteira", "conta_propria", "desocupado"]).to_numpy())]
        for rot, dfx, orig, ind in casos:
            w, u, e = dfx["w"].to_numpy(float), dfx["upa"].to_numpy(), dfx["estrato"].to_numpy()
            mb, mn = (dfx["raca"] == "Branca").to_numpy() & orig, (dfx["raca"] == "Negra").to_numpy() & orig
            zb, vb = variancia.influencia_media(ind, w, mb)
            zn, vn = variancia.influencia_media(ind, w, mn)
            ep, _ = variancia.variancia_linearizada(zn - zb, u, e)
            res[(nome, rot)] = (vb, vn, vn - vb, float(np.sqrt(ep)))
            linhas.append({"periodo": nome, "fluxo": rot, "Branca": vb, "Negra": vn, "dif_N_menos_B": vn - vb, "ep_dif": float(np.sqrt(ep))})
    f = pd.DataFrame(linhas)
    f["ic_inf"], f["ic_sup"] = f["dif_N_menos_B"] - b.Z95 * f["ep_dif"], f["dif_N_menos_B"] + b.Z95 * f["ep_dif"]
    jan = f["periodo"] != "2019"
    f.loc[jan, "p_valor"] = 2 * stats.norm.sf(np.abs(f.loc[jan, "dif_N_menos_B"] / f.loc[jan, "ep_dif"]))
    return f


def main() -> None:
    c = composicao()
    c.to_csv(b.SAIDA / "r8_f2_composicao.csv", index=False)
    fq = fluxos_queda()
    fq.to_csv(b.SAIDA / "r8_f2_fluxos_queda.csv", index=False)
    pe = persistencia()
    coortes = pe["recorte"].str.startswith("coorte")
    pe = pd.concat([pe[~coortes], adicionar_fdr(pe[coortes].copy(), None)], ignore_index=True)
    pe.to_csv(b.SAIDA / "r8_f2_persistencia.csv", index=False)
    t, f = nivelamento()
    t.to_csv(b.SAIDA / "r8_f2_nivelamento.csv", index=False)
    f.to_csv(b.SAIDA / "r8_f2_nivelamento_fluxos.csv", index=False)
    pd.set_option("display.width", 240, "display.max_columns", 40, "display.max_rows", 200, "display.max_colwidth", 60)
    cols = ["especificacao", "H_inicio", "H_fim", "H_fixa_inicio", "H_fixa_fim", "Q_obs", "Q_fixa", "parcela_composicao",
            "ep_parcela_composicao", "p2.5_parcela_composicao", "p97.5_parcela_composicao", "massa_base_em_celula_vazia_pct"]
    print(c[cols].round(2).to_string())
    print(fq[fq["par"].str.startswith("soma")].dropna(axis=1, how="all").round(4).to_string())
    print(pe.round(3).to_string())
    print(t.round(3).to_string())
    print(f.round(3).to_string())


if __name__ == "__main__":
    main()
