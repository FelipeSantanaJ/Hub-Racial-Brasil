"""Fase R, passo 3b: segundo cálculo do Shapley por bloco do D1 (R8.3.1), nas escalas log-OLS e PPML.

Independente de `src/processing/bloco_d.py` e de `src/auditoria/r8_f3_ppml.py` (só a especificação é a mesma):
  - amostra: P1 (VD4002 = 1, 18+, VD4016 > 0), V4039 > 0, V2010 ∈ {1, 2, 4, 5}, V2007 ∈ {1, 2}; renda deflacionada pelo
    deflator habitual por UF; janelas 2012 (T1–T4) e 2025T3–2026T2; peso V1028;
  - blocos: idade (faixas de 5 anos), sexo, instrução (VD3004), território (UF, V1022, V1023), ln horas (V4039),
    vínculo (VD4009, VD4012), ocupação (VD4011), atividade (VD4010); faltante = categoria própria;
  - algoritmo diferente: como todo regressor é discreto (horas é inteiro), cada uma das 2⁸ regressões roda sobre
    CÉLULAS (raça × variáveis do subconjunto) com somas de peso; log-OLS por QR (lstsq) nas médias ponderadas de
    ln renda; PPML por Newton nas somas Σw·renda e Σw (escore idêntico ao da regressão por pessoa).

Convenção do Hub (ficha D1): a dummy "serviços domésticos" da atividade (VD4010 = 11) repete "doméstico" da
posição e sai em TODOS os subconjuntos (o doméstico fica no vínculo). Com `--domestico-dividido`, ela fica na
atividade e a regressão resolve a colinearidade quando os dois blocos estão juntos (sensibilidade).

Shapley: φ_b = Σ_{S ⊆ N∖{b}} |S|!(n−|S|−1)!/n! · [β(S) − β(S ∪ {b})], β = coeficiente da raça (log-pontos).

Uso: python -m src.auditoria.faseR_d1_shapley   → docs/auditoria/faseR_d1_shapley.csv (+ comparação com o publicado)
"""
from __future__ import annotations

import itertools
import math
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
EXTRATO = (RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet").as_posix()
DEFLATOR = (RAIZ / "data" / "processed" / "deflator_ibge.parquet").as_posix()
SAIDA = RAIZ / "docs" / "auditoria" / "faseR_d1_shapley.csv"
PUBLICADO = RAIZ / "docs" / "auditoria" / "r8_f3_d1_shapley.csv"
JANELAS = {"2012": [(2012, t) for t in (1, 2, 3, 4)], "2025T3-2026T2": [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]}
BLOCOS = {"idade": ["faixa"], "sexo": ["sexo"], "instrucao": ["instr"], "territorio": ["uf", "urb", "area"],
          "horas": ["horas"], "vinculo": ["pos", "prev"], "ocupacao": ["ocup"], "atividade": ["ativ"]}
ROTULO = {"idade": "Idade (faixas de 5 anos)", "sexo": "Sexo", "instrucao": "Instrução (VD3004)",
          "territorio": "Território (UF, urbano, tipo de área)", "horas": "Horas habituais (ln)",
          "vinculo": "Vínculo (posição, previdência)", "ocupacao": "Ocupação (grupamento VD4011)",
          "atividade": "Atividade (grupamento VD4010)"}
RACAS = ["Negra", "Indígena"]
DOMESTICO_NO_VINCULO = True


def amostra(tris) -> pd.DataFrame:
    f = " or ".join(f"(p.ano = {a} and p.trimestre = {t})" for a, t in tris)
    return duckdb.sql(f"""
      select case when V2010 = '1' then 'Branca' when V2010 in ('2','4') then 'Negra' else 'Indígena' end raca,
        case when V2009 <= 24 then 0 else least(cast(floor((V2009 - 25) / 5) as int) + 1, 9) end faixa,  -- 18–24, 25–29, …, 60–64, 65+
        V2007 sexo, coalesce(VD3004, 'NA') instr, cast(p.UF as varchar) uf, V1022 urb, V1023 area,
        cast(V4039 as int) horas, coalesce(VD4009, 'NA') pos, coalesce(VD4012, 'NA') prev,
        coalesce(VD4011, 'NA') ocup, coalesce(VD4010, 'NA') ativ,
        V1028 w, VD4016 * d.deflator_habitual y
      from read_parquet('{EXTRATO}/**/*.parquet', hive_partitioning = 1) p
      join read_parquet('{DEFLATOR}') d on d.ano = p.ano and d.trimestre = p.trimestre and d.UF = cast(p.UF as int)
      where ({f}) and VD4002 = '1' and V2009 >= 18 and VD4016 > 0 and V4039 > 0
        and V2010 in ('1','2','4','5') and V2007 in ('1','2')""").df()


def celulas(m: pd.DataFrame, vars_: list[str]) -> pd.DataFrame:
    g = m.groupby(["raca", *vars_], observed=True, sort=False)
    c = g.agg(sw=("w", "sum"), swy=("wy", "sum"), swl=("wl", "sum")).reset_index()
    return c


REFERENCIA: dict[str, str] = {}   # categoria mais frequente POR PESSOA (preenchida em `shapley`)


def matriz(c: pd.DataFrame, vars_: list[str]) -> np.ndarray:
    cols = [np.ones(len(c))] + [(c.raca == r).to_numpy(float) for r in RACAS]
    for v in vars_:
        if v == "horas":
            cols.append(np.log(c.horas.to_numpy(float)))
            continue
        cats = pd.Categorical(c[v])
        fora = {"11"} if (v == "ativ" and DOMESTICO_NO_VINCULO) else set()
        # Com "11" fora, a referência deixa de ser neutra: o doméstico entra junto com ela quando o vínculo não está
        # no modelo. A convenção do Hub é a categoria mais frequente por pessoa (contagem não ponderada).
        base = REFERENCIA[v]
        cols += [(c[v] == k).to_numpy(float) for k in cats.categories if k != base and k not in fora]
    return np.column_stack(cols)


def beta_ols(c, X):
    sw = c.sw.to_numpy(); ybar = c.swl.to_numpy() / sw; r = np.sqrt(sw)
    b = np.linalg.lstsq(X * r[:, None], ybar * r, rcond=None)[0]
    return b[1:1 + len(RACAS)]


def beta_ppml(c, X, tol=1e-12, it_max=100):
    sw = c.sw.to_numpy(); swy = c.swy.to_numpy()
    esc = swy.sum() / sw.sum(); swy = swy / esc            # escala: só muda o intercepto
    b = np.zeros(X.shape[1]); b[0] = 0.0
    ll = lambda b_: float(swy @ (X @ b_) - sw @ np.exp(X @ b_))
    atual = ll(b)
    for _ in range(it_max):
        mu = sw * np.exp(X @ b)
        grad = X.T @ (swy - mu)
        H = (X * mu[:, None]).T @ X
        passo = np.linalg.lstsq(H, grad, rcond=None)[0]
        t = 1.0
        while True:
            novo = ll(b + t * passo)
            if novo >= atual - 1e-12 or t < 1e-6:
                break
            t /= 2
        b = b + t * passo; ganho = novo - atual; atual = novo
        if np.max(np.abs(t * passo)) < tol or abs(ganho) < tol * max(1.0, abs(atual)):
            break
    return b[1:1 + len(RACAS)]


def shapley(m: pd.DataFrame) -> dict:
    nomes = list(BLOCOS); n = len(nomes)
    REFERENCIA.clear()
    REFERENCIA.update({v: m[v].value_counts().index[0] for b in nomes for v in BLOCOS[b] if v != "horas"})
    beta = {}
    for k in range(n + 1):
        for S in itertools.combinations(nomes, k):
            vars_ = [v for b in S for v in BLOCOS[b]]
            c = celulas(m, vars_); X = matriz(c, vars_)
            beta[frozenset(S)] = {"log-OLS": beta_ols(c, X), "PPML": beta_ppml(c, X)}
    phi = {}
    for b in nomes:
        resto = [x for x in nomes if x != b]
        acc = {"log-OLS": np.zeros(len(RACAS)), "PPML": np.zeros(len(RACAS))}
        for k in range(n):
            peso = math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n)
            for S in itertools.combinations(resto, k):
                for e in acc:
                    acc[e] += peso * (beta[frozenset(S)][e] - beta[frozenset(S) | {b}][e])
        phi[b] = acc
    return {"phi": phi, "bruto": beta[frozenset()], "completo": beta[frozenset(nomes)], "n": len(m)}


def main() -> pd.DataFrame:
    linhas = []
    for jan, tris in JANELAS.items():
        m = amostra(tris)
        m["wy"] = m.w * m.y; m["wl"] = m.w * np.log(m.y)
        print(jan, "n =", len(m), flush=True)
        r = shapley(m)
        for e in ("log-OLS", "PPML"):
            for i, raca in enumerate(RACAS):
                bruto = r["bruto"][e][i]
                linhas.append(dict(amostra=jan, raca=raca, escala=e, bloco="E0 (bruto)", valor_lp=bruto, n=r["n"]))
                linhas.append(dict(amostra=jan, raca=raca, escala=e, bloco="E8 (completo)", valor_lp=r["completo"][e][i], n=r["n"]))
                for b, acc in r["phi"].items():
                    linhas.append(dict(amostra=jan, raca=raca, escala=e, bloco=ROTULO[b], valor_lp=acc[e][i],
                                       pct_do_bruto=100 * acc[e][i] / bruto, n=r["n"]))
        print(jan, "ok", flush=True)
    out = pd.DataFrame(linhas)
    pub = pd.read_csv(PUBLICADO)[["amostra", "raca", "escala", "bloco", "contribuicao_lp", "pct_do_bruto", "ep"]]
    out = out.merge(pub.rename(columns={"pct_do_bruto": "pct_publicado"}), on=["amostra", "raca", "escala", "bloco"],
                    how="left")
    out["dif_lp"] = out.valor_lp - out.contribuicao_lp
    out.to_csv(SAIDA, index=False, float_format="%.10g")
    return out


if __name__ == "__main__":
    import sys
    pd.set_option("display.width", 220)
    if "--domestico-dividido" in sys.argv:
        DOMESTICO_NO_VINCULO = False
        SAIDA = SAIDA.with_name("faseR_d1_shapley_domestico_dividido.csv")
    print(main().to_string())
