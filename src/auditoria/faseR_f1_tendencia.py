"""Fase R, roteiro F1 (a): erro amostral (de desenho) do coeficiente de tendência do hiato, com a covariância entre
trimestres. Desenho e critérios fixados antes de rodar em `docs/auditoria/faseR_f1_desenho.md` (seção a).

- H_t = 100·(M_B/M_N − 1), P1 (ocupados 18+, VD4016 > 0), renda × deflator habitual da UF; Negra = Preta + Parda.
- Tudo sai de totais por UPA e trimestre (S = Σw·y e W = Σw, por grupo).
- Método D: Taylor conjunto (variável linearizada somada por UPA ao longo dos trimestres; com reposição no Estrato).
- Método D2: Rao–Wu conjunto (um multiplicador por UPA, o mesmo em todos os trimestres), B = 1.000, código próprio.
- Coerência das réplicas do IBGE entre trimestres (correlação dos multiplicadores da mesma UPA).

Uso: python -m src.auditoria.faseR_f1_tendencia   → docs/auditoria/faseR_f1_tendencia.csv e faseR_f1_coerencia.csv
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parents[2]
EXTRATO = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet"
REPLICADOS = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "pesos_replicados"
DEFLATOR = RAIZ / "data" / "processed" / "deflator_ibge.parquet"
AUD = RAIZ / "docs" / "auditoria"
SAIDA = AUD / "faseR_f1_tendencia.csv"
COERENCIA = AUD / "faseR_f1_coerencia.csv"
B, SEMENTE, Z = 1000, 20261127, 1.959963984540054
Z80 = 0.8416212335729143
TRECHOS = {"antes": ((2012, 1), (2020, 4)), "depois": ((2021, 4), (2026, 2))}
MARGEM = 0.5


def trimestres(de=(2012, 1), ate=(2026, 2)) -> list[tuple[int, int]]:
    out, (a, t) = [], de
    while (a, t) <= ate:
        out.append((a, t)); a, t = (a, t + 1) if t < 4 else (a + 1, 1)
    return out


@lru_cache(maxsize=None)
def totais(ano: int, tri: int, deflacionar: bool = True) -> pd.DataFrame:
    """Totais por UPA: S_B, W_B, S_N, W_N (P1; Branca = '1'; Negra = '2','4')."""
    y = "p.VD4016 * d.deflator_habitual" if deflacionar else "p.VD4016"
    return duckdb.sql(f"""
        select p.UPA upa, any_value(p.Estrato) estrato,
               sum(case when p.V2010 = '1' then p.V1028 * {y} else 0 end) S_B,
               sum(case when p.V2010 = '1' then p.V1028 else 0 end) W_B,
               sum(case when p.V2010 in ('2','4') then p.V1028 * {y} else 0 end) S_N,
               sum(case when p.V2010 in ('2','4') then p.V1028 else 0 end) W_N
        from read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') p
        join read_parquet('{DEFLATOR.as_posix()}') d on d.ano = {ano} and d.trimestre = {tri} and d.UF = p.UF
        where p.VD4002 = '1' and p.V2009 >= 18 and p.VD4016 > 0 and p.V2010 in ('1','2','4')
        group by p.UPA order by p.UPA""").df()


def h_de(T: pd.DataFrame) -> float:
    return 100 * ((T.S_B.sum() / T.W_B.sum()) / (T.S_N.sum() / T.W_N.sum()) - 1)


def z_upa(T: pd.DataFrame) -> np.ndarray:
    """Variável linearizada de H por UPA (totais): 100·[(S_B − m_B W_B)/(W_B m_N) − m_B (S_N − m_N W_N)/(W_N m_N²)]."""
    WB, WN = T.W_B.sum(), T.W_N.sum()
    mB, mN = T.S_B.sum() / WB, T.S_N.sum() / WN
    return 100 * ((T.S_B - mB * T.W_B) / (WB * mN) - mB * (T.S_N - mN * T.W_N) / (WN * mN ** 2)).to_numpy()


def painel(qs, c, deflacionar=True) -> pd.DataFrame:
    """z_u = Σ_t c_t z_{u,t} por UPA (UPAs da união dos trimestres) e totais por trimestre em colunas."""
    partes = []
    for (a, t), ct in zip(qs, c):
        T = totais(a, t, deflacionar)
        partes.append(pd.DataFrame({"upa": T.upa, "estrato": T.estrato, "q": f"{a}T{t}", "z": ct * z_upa(T),
                                    "S_B": T.S_B, "W_B": T.W_B, "S_N": T.S_N, "W_N": T.W_N}))
    return pd.concat(partes, ignore_index=True)


def var_taylor(p: pd.DataFrame) -> float:
    zu = p.groupby(["estrato", "upa"], sort=False).z.sum().reset_index()
    g = zu.groupby("estrato").z
    n = g.transform("size")
    dev = (zu.z - g.transform("mean")) ** 2 * n / (n - 1)
    return float(dev[n > 1].sum())


def multiplicadores(upas: pd.DataFrame, rng: np.random.Generator) -> np.ndarray:
    """Rao–Wu (m_h = n_h − 1): matriz B × UPAs; o mesmo multiplicador da UPA vale em todos os trimestres."""
    M = np.ones((B, len(upas)))
    for _, idx in upas.groupby("estrato").indices.items():
        n = len(idx)
        if n < 2:
            continue
        cont = rng.multinomial(n - 1, np.full(n, 1 / n), size=B)
        M[:, idx] = cont * n / (n - 1)
    return M


def boot(p: pd.DataFrame, qs, c, seed=SEMENTE) -> np.ndarray:
    upas = p[["upa", "estrato"]].drop_duplicates("upa").sort_values("upa").reset_index(drop=True)
    pos = pd.Series(np.arange(len(upas)), index=upas.upa)
    M = multiplicadores(upas, np.random.default_rng(seed))
    theta = np.zeros(B)
    for (a, t), ct in zip(qs, c):
        x = p[p.q == f"{a}T{t}"]
        A = np.zeros((len(upas), 4)); A[pos[x.upa].to_numpy()] = x[["S_B", "W_B", "S_N", "W_N"]].to_numpy()
        s = M @ A
        theta += ct * 100 * ((s[:, 0] / s[:, 1]) / (s[:, 2] / s[:, 3]) - 1)
    return theta


def contraste(nome: str, qs, c, deflacionar=True) -> dict:
    p = painel(qs, c, deflacionar)
    theta = sum(ct * h_de(totais(a, t, deflacionar)) for (a, t), ct in zip(qs, c))
    bt = boot(p, qs, c)
    return dict(contraste=nome, n_trimestres=len(qs), valor=theta, ep_D=np.sqrt(var_taylor(p)),
                ep_D2=float(np.std(bt, ddof=1)), n_upas=p.upa.nunique())


def pesos_inclinacao(qs) -> np.ndarray:
    t = np.array([a + (q - 1) / 4 for a, q in qs])
    return (t - t.mean()) / ((t - t.mean()) ** 2).sum()


def coerencia() -> pd.DataFrame:
    def m(a, t):
        return duckdb.sql(f"""select UPA upa, avg(V1028001/V1028) r1, avg(V1028002/V1028) r2, avg(V1028050/V1028) r50
            from read_parquet('{REPLICADOS.as_posix()}/ano={a}/trimestre={t}/*.parquet') where V1028 > 0
            group by UPA""").df().set_index("upa")
    linhas = []
    for (a1, t1), (a2, t2) in [((2025, 2), (2026, 2)), ((2012, 1), (2019, 4)), ((2019, 4), (2025, 2))]:
        j = m(a1, t1).join(m(a2, t2), lsuffix="_a", rsuffix="_b", how="inner")
        e1 = totais(a1, t1)[["upa", "estrato"]].set_index("upa"); e2 = totais(a2, t2)[["upa", "estrato"]].set_index("upa")
        ee = e1.join(e2, lsuffix="_a", rsuffix="_b", how="inner")
        linhas.append(dict(par=f"{a1}T{t1}×{a2}T{t2}", upas_comuns=len(j),
                           **{f"corr_{r}": np.corrcoef(j[f"{r}_a"], j[f"{r}_b"])[0, 1] for r in ("r1", "r2", "r50")},
                           estrato_igual=float((ee.estrato_a == ee.estrato_b).mean())))
    out = pd.DataFrame(linhas); out.to_csv(COERENCIA, index=False, float_format="%.6g")
    return out


def main() -> pd.DataFrame:
    linhas = []
    # A1: série
    pub = pd.read_parquet(RAIZ / "data" / "processed" / "hiato_racial.parquet")
    dif = max(abs(h_de(totais(int(r.ano), int(r.trimestre))) - r.hiato_percentual) for r in pub.itertuples())
    linhas.append(dict(contraste="A1 max |H micro − hiato_racial| (58 tri)", valor=dif))
    # A2: um trimestre (Taylor de H_t) × réplicas do IBGE (faseR_replicados.csv)
    rep = pd.read_csv(AUD / "faseR_replicados.csv").query("estatistica == 'H (p.p.)' and grupo == 'Negra'")
    for x in rep.itertuples():
        a, t = int(x.trimestre[:4]), int(x.trimestre[-1])
        r = contraste(f"H {x.trimestre}", [(a, t)], [1.0]); r["ep_replicas"] = x.ep_replicados
        linhas.append(r)
    # pontas e queda de 2021 (com covariância)
    linhas.append(contraste("D 2012T1→2026T2", [(2012, 1), (2026, 2)], [1.0, -1.0]))
    linhas.append(contraste("queda 2020T3→2021T4", [(2020, 3), (2021, 4)], [1.0, -1.0]))
    # inclinações de trecho
    rz = json.loads((AUD / "r8_quebra_resumo.json").read_text(encoding="utf-8"))["P1 · Branca × Negra · hiato_pct"]
    for e in rz["estabilidade"]:
        qs = trimestres(*TRECHOS[e["trecho"]]); c = pesos_inclinacao(qs)
        r = contraste(f"inclinação {e['trecho']} {e['de']}–{e['ate']}", qs, c)
        q = stats.t.ppf(0.975, e["gl_ewc"])
        ep_ewc = (e["ic_superior"] - e["inclinacao_por_ano"]) / q
        ep_des = max(r["ep_D"], r["ep_D2"])
        meia = max(q * ep_ewc, Z * ep_des)
        r.update(inclinacao_publicada=e["inclinacao_por_ano"], ep_ewc=ep_ewc, gl_ewc=e["gl_ewc"], emd_ewc=e["emd"],
                 ic_cons_inf=r["valor"] - meia, ic_cons_sup=r["valor"] + meia,
                 emd_cons=max(e["emd"], (Z + Z80) * ep_des),
                 estavel_cons=bool(r["valor"] - meia > -MARGEM and r["valor"] + meia < MARGEM))
        linhas.append(r)
    out = pd.DataFrame(linhas)
    out["razao_D2_D"] = out.ep_D2 / out.ep_D
    if "ep_replicas" in out:
        out["razao_rep_D"] = out.ep_replicas / out.ep_D
    out.to_csv(SAIDA, index=False, float_format="%.8g")
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(coerencia().to_string())
    print(main().to_string())
