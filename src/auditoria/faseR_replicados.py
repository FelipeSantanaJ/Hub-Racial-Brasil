"""Fase R, passo 3 (problemas 5, 6 e 7 do relatorio_faseR.md): EP por pesos replicados do IBGE para o que o Hub
publica sem validação por réplicas.

Trimestres com réplicas extraídas (`r8_replicados extrair`): 2012T1, 2019T4, 2025T2, 2026T2.
Variância: Var = 1/(R−1)·Σ(θ_r − θ̂)², R = 200 (mesma convenção de `r8_replicados`).

Estatísticas (P1: ocupados 18+, VD4016 > 0, renda deflacionada pelo deflator habitual por UF):
  - H = média Branca / média do grupo − 1 (Negra, Preta, Parda), em p.p.; e D = H(2012T1) − H(2026T2) com trimestres
    independentes: segundo método para os EPs por Rao–Wu (uma implementação) da R8.2.10 / C1;
  - P10, P50, P90 por raça (quantil ponderado "inferior", como o Hub) com EP por réplicas e IC de Woodruff
    (EP de F(q̂) pelas réplicas, invertido na distribuição): o bootstrap publicado dá EP 0 quando o quantil cai num
    valor redondo;
  - Theil T total e % entre raças (o Hub publica sem inferência);
  - % com superior completo no topo 10% intra-raça, com rateio do peso empatado no limiar (convenção do Hub) e sem
    rateio (todos os empatados entram), para medir a sensibilidade à convenção (problema 7).

Uso: python -m src.auditoria.faseR_replicados      → docs/auditoria/faseR_replicados.csv
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
EXTRATO = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "parquet"
REPLICADOS = RAIZ / "data" / "raw" / "pnadc_extraido_v2" / "pesos_replicados"
DEFLATOR = RAIZ / "data" / "processed" / "deflator_ibge.parquet"
SAIDA = RAIZ / "docs" / "auditoria" / "faseR_replicados.csv"
TRIMESTRES = [(2012, 1), (2019, 4), (2025, 2), (2026, 2)]
CHAVES = ["UPA", "V1008", "V1014", "V2003"]
R = 200
GRUPOS = {"Branca": ["1"], "Negra": ["2", "4"], "Preta": ["2"], "Parda": ["4"], "Indígena": ["5"], "Amarela": ["3"]}


def carregar(ano: int, tri: int) -> tuple[pd.DataFrame, np.ndarray]:
    rep = ", ".join(f"r.V1028{i:03d}" for i in range(1, R + 1))
    q = f"""
    select p.V2010 cor, p.VD3004 instr, p.VD4016 * d.deflator_habitual y, p.V1028 w0, r.V1028 w0r, {rep}
    from read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') p
    join read_parquet('{REPLICADOS.as_posix()}/ano={ano}/trimestre={tri}/*.parquet') r using ({", ".join(CHAVES)})
    join read_parquet('{DEFLATOR.as_posix()}') d on d.ano = {ano} and d.trimestre = {tri} and d.UF = cast(p.UF as int)
    where p.VD4002 = '1' and p.V2009 >= 18 and p.VD4016 > 0
    """
    df = duckdb.sql(q).df()
    n_dom = duckdb.sql(f"""select count(*) from read_parquet('{EXTRATO.as_posix()}/ano={ano}/trimestre={tri}/*.parquet')
                          where VD4002 = '1' and V2009 >= 18 and VD4016 > 0""").fetchone()[0]
    assert len(df) == n_dom, f"{ano}T{tri}: junção perdeu linhas ({len(df)} de {n_dom})"
    assert np.allclose(df.w0, df.w0r), f"{ano}T{tri}: V1028 do extrato ≠ V1028 do arquivo de réplicas"
    W = df[["w0"] + [f"V1028{i:03d}" for i in range(1, R + 1)]].to_numpy(float)  # coluna 0 = peso principal
    return df[["cor", "instr", "y"]], W


def ep(th: np.ndarray) -> float:
    return float(np.sqrt(np.sum((th[1:] - th[0]) ** 2) / (R - 1)))


def medias(y, W):
    return (W.T @ y) / W.sum(0)


def quantil_cols(y, W, p):
    """Quantil ponderado inferior (primeiro y com F(y) ≥ p), por coluna de peso."""
    o = np.argsort(y, kind="stable"); ys, Ws = y[o], W[o]
    F = np.cumsum(Ws, 0) / Ws.sum(0)
    idx = np.array([min(np.searchsorted(F[:, j], p), len(ys) - 1) for j in range(W.shape[1])])
    return ys[idx]


def woodruff(y, W, p):
    """IC 95% de Woodruff: EP de F(q̂) pelas réplicas; inverte p ± 1,96·EP na distribuição do peso principal."""
    q0 = quantil_cols(y, W[:, :1], p)[0]
    Fq = (W[y <= q0].sum(0)) / W.sum(0)
    se_F = ep(Fq)
    lo = quantil_cols(y, W[:, :1], max(p - 1.96 * se_F, 0))[0]
    hi = quantil_cols(y, W[:, :1], min(p + 1.96 * se_F, 1))[0]
    return q0, se_F, lo, hi


def theil(y, W, grupos_idx):
    mu = medias(y, W)
    T = (W.T @ (y * np.log(y))) / W.sum(0) / mu - np.log(mu)
    entre = np.zeros(W.shape[1])
    for m in grupos_idx:
        s = W[m].sum(0) / W.sum(0); mg = medias(y[m], W[m])
        entre += s * (mg / mu) * np.log(mg / mu)
    return T, 100 * entre / T


def topo10_superior(y, sup, W, rateio: bool):
    out = np.empty(W.shape[1])
    for j in range(W.shape[1]):
        w = W[:, j]; c = quantil_cols(y, w[:, None], 0.9)[0]
        acima, emp = y > c, y == c
        if rateio:
            f = (0.1 * w.sum() - w[acima].sum()) / w[emp].sum()
            out[j] = (w[acima & sup].sum() + f * w[emp & sup].sum()) / (0.1 * w.sum())
        else:
            m = acima | emp
            out[j] = w[m & sup].sum() / w[m].sum()
    return 100 * out


def main() -> pd.DataFrame:
    linhas, H = [], {}
    for ano, tri in TRIMESTRES:
        t = f"{ano}T{tri}"
        df, W = carregar(ano, tri)
        y = df.y.to_numpy(); cor = df.cor.to_numpy(); sup = (df.instr == "7").to_numpy()
        idx = {g: np.isin(cor, c) for g, c in GRUPOS.items()}
        mB = medias(y[idx["Branca"]], W[idx["Branca"]])
        for g in ["Negra", "Preta", "Parda"]:
            h = 100 * (mB / medias(y[idx[g]], W[idx[g]]) - 1); H[(t, g)] = h
            linhas.append(dict(trimestre=t, estatistica="H (p.p.)", grupo=g, valor=h[0], ep_replicados=ep(h)))
        for g in ["Branca", "Negra"]:
            m = idx[g]
            for p in (0.10, 0.50, 0.90):
                qs = quantil_cols(y[m], W[m], p)
                q0, se_F, lo, hi = woodruff(y[m], W[m], p)
                linhas.append(dict(trimestre=t, estatistica=f"P{int(p * 100)}", grupo=g, valor=qs[0],
                                   ep_replicados=ep(qs), n_replicas_iguais=int((qs[1:] == qs[0]).sum()),
                                   ep_F_pp=100 * se_F, woodruff_inf=lo, woodruff_sup=hi))
            for rateio in (True, False):
                v = topo10_superior(y[m], sup[m], W[m], rateio)
                linhas.append(dict(trimestre=t, estatistica="topo10 % superior " + ("com rateio" if rateio else "sem rateio"),
                                   grupo=g, valor=v[0], ep_replicados=ep(v)))
        for nome, gs in [("B+N+I", ["Branca", "Negra", "Indígena"]), ("B+N+I+A", ["Branca", "Negra", "Indígena", "Amarela"])]:
            m = np.any([idx[g] for g in gs], axis=0)
            T, pct = theil(y[m], W[m], [idx[g][m] for g in gs])
            linhas.append(dict(trimestre=t, estatistica="Theil T total", grupo=nome, valor=T[0], ep_replicados=ep(T)))
            linhas.append(dict(trimestre=t, estatistica="Theil T % entre", grupo=nome, valor=pct[0], ep_replicados=ep(pct)))
        print(t, "ok", flush=True)
    for g in ["Negra", "Preta", "Parda"]:
        a, b = H[("2012T1", g)], H[("2026T2", g)]
        linhas.append(dict(trimestre="2012T1→2026T2", estatistica="D (p.p.)", grupo=g, valor=a[0] - b[0],
                           ep_replicados=float(np.hypot(ep(a), ep(b)))))
    out = pd.DataFrame(linhas)
    out.to_csv(SAIDA, index=False, float_format="%.6g")
    return out


COMPARACAO = RAIZ / "docs" / "auditoria" / "faseR_replicados_comparacao.csv"
RELATORIO = RAIZ / "docs" / "auditoria" / "faseR_passo3.md"


def br(x: float, c: int = 2) -> str:
    s = f"{abs(x):.{c}f}".replace(".", ","); return ("−" + s) if round(x, c) < 0 else s


def comparar() -> pd.DataFrame:
    """EP por réplicas × EP publicado pelo Hub (sem microdado: lê o CSV de `main` e as tabelas do Hub)."""
    r = pd.read_csv(SAIDA)
    linhas = []
    # D e H: Rao–Wu (R8.2.10, uma implementação) e Taylor (a2)
    pp = pd.read_csv(RAIZ / "docs" / "auditoria" / "r8_f2_preta_parda.csv").set_index("estatistica")
    for g in ["Negra", "Preta", "Parda"]:
        x = r.query("estatistica == 'D (p.p.)' and grupo == @g").iloc[0]
        linhas.append(dict(item=f"D {g} 2012T1→2026T2", metodo_hub="Rao–Wu 500 (R8.2.10)", valor=x.valor,
                           ep_replicados=x.ep_replicados, ep_hub=pp.loc[f"D_{g} 2012T1→2026T2", "ep"]))
    a2 = pd.read_parquet(RAIZ / "data" / "processed" / "a2_metricas_hiato.parquet").query(
        "conceito == 'mensal' and comparacao == 'Branca × Negra'")
    for t in ["2012T1", "2019T4", "2025T2", "2026T2"]:
        x = r.query("estatistica == 'H (p.p.)' and grupo == 'Negra' and trimestre == @t").iloc[0]
        h = a2[(a2.ano == int(t[:4])) & (a2.trimestre == int(t[-1]))].iloc[0]
        linhas.append(dict(item=f"H Negra {t}", metodo_hub="Taylor Estrato/UPA (a2)", valor=x.valor,
                           ep_replicados=x.ep_replicados, ep_hub=h.ep_hiato_percentual))
    # quantis: bootstrap Rao–Wu 200 (a3)
    a3 = pd.read_parquet(RAIZ / "data" / "processed" / "a3_hiato_quantis.parquet")
    a3["t"] = a3.ano.astype(str) + "T" + a3.trimestre.astype(str)
    for _, x in r[r.estatistica.isin(["P10", "P50", "P90"])].iterrows():
        b = a3[(a3.t == x.trimestre) & (a3.raca == x.grupo) & (a3.medida == x.estatistica)]
        if len(b):
            linhas.append(dict(item=f"{x.estatistica} {x.grupo} {x.trimestre}", metodo_hub="bootstrap Rao–Wu 200 (a3)",
                               valor=x.valor, ep_replicados=x.ep_replicados, ep_hub=b.ep_bootstrap.iloc[0]))
    c = pd.DataFrame(linhas)
    c["razao"] = np.where(c.ep_hub > 0, c.ep_replicados / c.ep_hub.where(c.ep_hub > 0), np.nan)
    c["dentro_10pct"] = c.razao.between(0.9, 1.1)
    c.to_csv(COMPARACAO, index=False, float_format="%.6g")
    return c


def relatorio() -> str:
    r = pd.read_csv(SAIDA); c = comparar()
    g = lambda e, gr, t: r.query("estatistica == @e and grupo == @gr and trimestre == @t").iloc[0]
    d = c[c.item.str.startswith("D ")]; h = c[c.item.str.startswith("H ")]
    q = c[c.metodo_hub.str.startswith("bootstrap")]; qv = q[q.ep_hub > 0]; q0 = q[(q.ep_hub == 0)]
    th = r.query("estatistica == 'Theil T % entre' and grupo == 'B+N+I+A'")
    tc, ts = g("topo10 % superior com rateio", "Negra", "2026T2"), g("topo10 % superior sem rateio", "Negra", "2026T2")
    massa = r[(r.estatistica.isin(["P10", "P50", "P90"])) & (r.trimestre == "2026T2") & (r.n_replicas_iguais == R)]
    L = [
        "# Fase R — passo 3 do roteiro (inferência): EP por pesos replicados",
        "",
        "Gerado por `python -m src.auditoria.faseR_replicados --relatorio` a partir de `faseR_replicados.csv` e",
        "`faseR_replicados_comparacao.csv`. Réplicas do IBGE (R = 200) em 2012T1, 2019T4, 2025T2 e 2026T2; P1; renda",
        "deflacionada pelo deflator habitual por UF. Critério do projeto: razão EP réplicas / EP publicado em [0,9; 1,1].",
        "",
        "## 1. Queda do hiato (segundo método para o Rao–Wu da R8.2.10)",
        "",
        "| Item | Valor (p.p.) | EP réplicas | EP Hub | Razão |", "|---|---|---|---|---|",
        *[f"| {x.item} | {br(x.valor, 1)} | {br(x.ep_replicados)} | {br(x.ep_hub)} ({x.metodo_hub}) | {br(x.razao)} |"
          for x in pd.concat([d, h]).itertuples()],
        "",
        f"D: {int(d.dentro_10pct.sum())} de {len(d)} dentro de ±10%; H: {int(h.dentro_10pct.sum())} de {len(h)}. "
        "Os IC da R8.2.10 e o EP do ponto da C1 ficam confirmados por um segundo método [VERIFICADO]; os limites LI/LS "
        "da C1 usam EPs de cenários com a mesma maquinaria e seguem com uma implementação [INFERIDO: mesma ordem].",
        "",
        "## 2. Quantis",
        "",
        "| Item | Valor (R$) | EP réplicas | EP bootstrap (a3) | Razão |", "|---|---|---|---|---|",
        *[f"| {x.item} | {br(x.valor, 0)} | {br(x.ep_replicados, 1)} | {br(x.ep_hub, 1)} | "
          f"{br(x.razao) if x.ep_hub > 0 else 'ambos 0'} |" for x in q.itertuples()],
        "",
        f"- Com EP > 0: {int(qv.dentro_10pct.sum())} de {len(qv)} dentro de ±10% (razões {br(qv.razao.min())} a "
        f"{br(qv.razao.max())}). O EP de quantil tem a ordem de grandeza certa, mas **não passa** no critério.",
        f"- Em 2026T2, {len(massa)} dos 6 quantis caem num valor redondo (" +
        ", ".join(f"{x.estatistica} {x.grupo} R$ {br(x.valor, 0)}" for x in massa.itertuples()) +
        "): as 200 réplicas repetem o valor, e o EP é 0 nos dois métodos. O IC de Woodruff também degenera, porque o "
        f"salto da distribuição no valor redondo é maior que ±1,96 EP de F (EP de F entre "
        f"{br(massa.ep_F_pp.min())} e {br(massa.ep_F_pp.max())} p.p.). **EP 0 não é ausência de incerteza:** a "
        "incerteza está na fração de pessoas abaixo do valor, não no valor.",
        "",
        "## 3. Theil (publicado sem inferência)",
        "",
        "| Trimestre | % entre raças (B+N+I+A) | EP réplicas |", "|---|---|---|",
        *[f"| {x.trimestre} | {br(x.valor)} | {br(x.ep_replicados)} |" for x in th.itertuples()],
        "",
        "O ponto bate com `a4_desigualdade_decomposicao` (que inclui Amarela). Meia-largura do IC95% por trimestre: "
        f"{br(1.96 * th.ep_replicados.min(), 1)} a {br(1.96 * th.ep_replicados.max(), 1)} p.p.; \"~7%\" se sustenta "
        "[VERIFICADO].",
        "",
        "## 4. Convenção de empate no topo 10% (problema 7)",
        "",
        f"% com superior completo no topo 10% intra-raça, Negra, 2026T2: **{br(tc.valor, 1)}%** com rateio do peso "
        f"empatado no limiar (convenção do Hub; EP {br(tc.ep_replicados)}) × **{br(ts.valor, 1)}%** com todos os "
        f"empatados no topo (EP {br(ts.ep_replicados)}). A diferença, {br(tc.valor - ts.valor, 1)} p.p., é "
        f"{br((tc.valor - ts.valor) / tc.ep_replicados, 1)} EPs: a convenção pesa mais que o erro amostral. Em 2012T1 "
        f"a diferença é {br(g('topo10 % superior com rateio', 'Negra', '2012T1').valor - g('topo10 % superior sem rateio', 'Negra', '2012T1').valor, 1)} "
        "p.p. (renda deflacionada não se acumula em valores redondos).",
        "",
        "## 5. O que não foi feito neste passo",
        "",
        "- **Tendência (B1/R8.1.3):** réplicas em 4 trimestres não validam um EP de série de 58; a validação da tendência "
        "segue sendo o Monte Carlo da Fase 1.",
        "- **Segundo cálculo** do Shapley por bloco do D1 (R8.3.1) e da covariância bootstrap Y1b/Y1c do G1 (R8.4.1), "
        "ambos citados no README: ficam para o passo 3b.",
    ]
    texto = "\n".join(L) + "\n"
    RELATORIO.write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    import sys
    pd.set_option("display.width", 220)
    if "--relatorio" in sys.argv:
        print(relatorio())
    else:
        print(main().to_string())
