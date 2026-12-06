"""Fase R, roteiro F4: HonestDiD (Rambachan–Roth) no event study do G1 (ficha R8.4.5, §1–9 fixadas em 14/11/2026).

Entrada: δ̂ (2009–2023, base 2012) e Σ̂ CR1 de `bloco_g.event_study` na amostra principal, para Y1, Y1b e Y1c.
Alvo: média dos δ de 2016–2019 (base 2012, a do pacote R). Restrições:
  Δ^SD(M), M ∈ {0; 0,5; 1; 1,5; 2} (M = 0 em forma fechada, = FLCI; M > 0 por ARP condicional-híbrido);
  Δ^RM(M̄), M̄ ∈ {0; 0,25; 0,5; 1; 1,5; 2} (R8.4.5 + o M̄ = 0 pedido na F4), ARP condicional-híbrido.
IC: grade grossa de θ (61 pontos) e bisseção nas bordas de cada trecho aceito (tolerância 1e-3 da largura da grade).
Regra (R8.4.5 §8): H1 ("o efeito resiste a uma pré-tendência linear") refutada se o IC de Δ^SD(0) para Y1 incluir 0.

Uso: python -m src.auditoria.faseR_f4_honestdid   → docs/auditoria/faseR_f4_honestdid.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.inference import honestdid as hd
from src.processing import bloco_g as G

AUD = Path(__file__).resolve().parents[2] / "docs" / "auditoria"
SAIDA = AUD / "faseR_f4_honestdid.csv"
YS = ["Y1", "Y1b", "Y1c"]
ALVO = [2016, 2017, 2018, 2019]
MS_SD = [0.0, 0.5, 1.0, 1.5, 2.0]
MS_RM = [0.0, 0.25, 0.5, 1.0, 1.5, 2.0]   # 0 pedido na F4; resto da R8.4.5


def entrada(df: pd.DataFrame, y: str):
    r = G.event_study(df, y)
    anos = r["anos"]
    pre = [a for a in anos if a < G.BASE]
    pos = [a for a in anos if a > G.BASE]
    assert anos == pre + pos, "δ fora de ordem"
    l = np.array([0.25 if a in ALVO else 0.0 for a in pos])
    return r["delta"], r["V"], len(pre), l, anos


def intervalo(aceita, lo, hi, n=61, tol=1e-3) -> tuple[float, float]:
    """Envoltória do conjunto aceito: grade grossa e bisseção nas bordas (a borda externa de cada trecho)."""
    for _ in range(7):
        g = np.linspace(lo, hi, n)
        ok = np.array([aceita(t) for t in g])
        if not ok.any():
            return np.nan, np.nan
        i, j = np.flatnonzero(ok)[[0, -1]]
        if i > 0 and j < n - 1:
            break
        c, w = (lo + hi) / 2, (hi - lo)          # encostou: alarga 2× em torno do centro
        lo, hi = c - w, c + w
    else:
        return (-np.inf if i == 0 else g[i]), (np.inf if j == n - 1 else g[j])
    passo = (hi - lo) / (n - 1)

    def borda(dentro, fora):
        while abs(fora - dentro) > tol * passo:
            m = (dentro + fora) / 2
            dentro, fora = (m, fora) if aceita(m) else (dentro, m)
        return dentro
    return borda(g[i], g[i - 1]), borda(g[j], g[j + 1])


def roda_y(df, y, n_sim=1000) -> list[dict]:
    beta, V, n_pre, l, anos = entrada(df, y)
    est = float(l @ beta[n_pre:])
    ep = float(np.sqrt(l @ V[n_pre:, n_pre:] @ l))
    difs = np.diff(np.r_[beta[:n_pre], 0.0])
    dmax = float(np.abs(difs).max())
    k = float(l @ np.arange(1, len(l) + 1))
    linhas = [dict(y=y, restricao="nenhuma (tendências paralelas)", M=np.nan, ic_inf=est - hd.Z95 * ep,
                   ic_sup=est + hd.Z95 * ep, estimativa=est, ep=ep)]
    e0, s0, a0, b0 = hd.ic_sd0(beta, V, n_pre, l)
    linhas.append(dict(y=y, restricao="SD", M=0.0, ic_inf=a0, ic_sup=b0, estimativa=e0, ep=s0, metodo="forma fechada (FLCI)"))
    # Δ^SD com M > 0: o pacote usa FLCI (otimização cônica), não implementado aqui; o ARP é ineficiente sob SD
    # (rodada de 28/11: IC do Y1 de −24 a 91 com M = 0). Só M = 0, que é a regra da R8.4.5.
    for mb in MS_RM:
        if mb == 0:   # Δ^RM(0) = tendências paralelas exatas após a referência: o IC original (o pacote não reporta M̄ = 0;
            linhas.append(dict(y=y, restricao="RM", M=0.0, ic_inf=est - hd.Z95 * ep, ic_sup=est + hd.Z95 * ep,
                               metodo="IC original (Δ^RM(0))"))   # o ARP degenera aqui, ver faseR_f4.md)
            continue
        comps = []
        for A, d in hd.poliedros_rm(n_pre, len(l), mb):
            m0 = hd._momentos(beta, V, A, d, l, n_pre, 0.0)
            cv = hd._cv_lf(m0, 0.005, n_sim, np.random.default_rng(2))
            comps.append((A, d, cv))
        aceita = lambda t: any(not hd.rejeita(beta, V, A, d, l, n_pre, t, cv_lf=cv) for A, d, cv in comps)  # noqa: E731
        meia = 6 * ep + 1.5 * mb * dmax * k + 1e-9
        lo, hi = intervalo(aceita, est - meia, est + meia)
        linhas.append(dict(y=y, restricao="RM", M=mb, ic_inf=lo, ic_sup=hi, metodo="ARP C-LF (união)"))
        print(y, "RM", mb, round(lo, 3), round(hi, 3), flush=True)
    for x in linhas:
        x.update(maior_var_pre=dmax, inclui_zero=bool(x["ic_inf"] <= 0 <= x["ic_sup"]) if np.isfinite(x["ic_inf"]) else np.nan)
    return linhas


def main(ys=YS) -> pd.DataFrame:
    df = G.amostra_principal(G.painel_g1())
    out = pd.DataFrame([x for y in ys for x in roda_y(df, y)])
    out.to_csv(SAIDA, index=False, float_format="%.6g")
    return out




# ----------------------------------------------------------------------------------------------------------------- #
RELATORIO = AUD / "faseR_f4.md"


def br(x: float, c: int = 1) -> str:
    if not np.isfinite(x):
        return "∞" if x > 0 else "−∞"
    s = f"{abs(x):.{c}f}".replace(".", ","); return ("−" + s) if round(x, c) < 0 else s


def ruptura(r: pd.DataFrame, y: str) -> str:
    x = r[(r.y == y) & (r.restricao == "RM")].sort_values("M")
    inc = x[x.inclui_zero == True]  # noqa: E712
    return "já em M̄ = 0" if len(inc) and inc.M.iloc[0] == 0 else (f"entre {br(x[x.M < inc.M.iloc[0]].M.max(), 2)} e "
                                                                   f"{br(inc.M.iloc[0], 2)}" if len(inc) else "acima de 2")


def relatorio() -> str:
    r = pd.read_csv(SAIDA); b = pd.read_csv(AUD / "faseR_f4_benchmark.csv")
    rm = b[b.restricao == "RM"]; larg = rm.readme_ub - rm.readme_lb
    rel = float((np.maximum(rm.dif_lb.abs(), rm.dif_ub.abs()) / larg).max())
    sd = r[(r.restricao == "SD") & (r.y == "Y1")].iloc[0]
    L = [
        "# Fase R, roteiro F4 — HonestDiD (Rambachan–Roth) no G1",
        "",
        "Gerado por `python -m src.auditoria.faseR_f4_honestdid --relatorio` a partir de `faseR_f4_honestdid.csv` e",
        "`faseR_f4_benchmark.csv`. Método fixado na ficha R8.4.5 (14/11/2026); implementação própria em Python",
        "(`src/inference/honestdid.py`), sem o pacote R.",
        "",
        "## 1. Validação",
        "",
        "**(a) Casos com solução conhecida** (`tests/test_honestdid.py`): sem ruído, o IC de Δ^RM(M̄) converge para o",
        "conjunto identificado analítico (M̄ = 0; 0,5; 1); Δ^SD(0) em forma fechada é exatamente não viesado e igual ao ARP",
        "sem ruído; tamanho sob H0 no caminho de produção (híbrido C-LF) ≤ 8,5% em 200 réplicas (Desvio 84; antes, só o",
        "teste condicional, ≤ 15% em 60). O benchmark do Medicaid é recalculado do código no teste, a partir de β̂ e V",
        "versionados (`faseR_f4_benchmark_entrada.csv`).",
        "",
        "**(b) Benchmark externo** — exemplo do Medicaid do README do pacote R (`ehec_data.dta`, TWFE com EF de estado e",
        f"ano, cluster por estado; n = {int(b.n.iloc[0])}, {int(b.G.iloc[0])} estados; l = 1º período pós):",
        "",
        "| Restrição | M / M̄ | Método | Python | README do pacote | Diferença máx. |", "|---|---|---|---|---|---|",
        *[f"| {x.restricao} | {br(x.M, 2)} | {x.metodo} | [{br(x.lb, 4)}; {br(x.ub, 4)}] | [{br(x.readme_lb, 4)}; "
          f"{br(x.readme_ub, 4)}] | {br(max(abs(x.dif_lb), abs(x.dif_ub)), 4)} |" for x in b.itertuples()],
        "",
        f"Δ^SD(0) bate na 4ª casa. Δ^RM: o IC em Python é sempre um pouco **mais largo** (até {br(100 * rel, 0)}% da",
        "largura do pacote), a diferença cai com M̄, e o M̄ de ruptura é o mesmo (2). O critério de concordância",
        "(≤ 10% da largura e mesma ruptura) foi fixado depois de ver M̄ = 0,5 e 1 [declarado].",
        "",
        "**(c) Limitação achada (28/11/2026):** com M̄ = 0 (e M̄ pequeno), as restrições pós viram (quase) igualdades, a",
        "estatística ARP fica censurada em 0 e o teste condicional degenera (IC infinito em caso sintético; o híbrido cai no",
        "1º estágio). Por isso: M̄ = 0 é reportado pelo IC original (Δ^RM(0) = tendências paralelas exatas após 2012; o",
        "pacote também começa em M̄ = 0,5 no README), e os IC com M̄ pequeno são **conservadores** (no Y1c, o de M̄ = 0,25",
        "sai mais largo que o de M̄ = 0,5). Δ^SD com M > 0 não foi feito: o pacote usa FLCI (otimização cônica), não",
        "implementado; o ARP sob suavidade é ineficiente (Y1, M = 0: −24 a 91 pelo ARP × 4,8 a 33,5 pelo FLCI).",
        "",
        "## 2. G1, efeito médio de 2016–2019 (base 2012; p.p.)",
        "",
        "| Restrição | Y1 (declarados) | Y1b (limite inferior) | Y1c (limite superior) |", "|---|---|---|---|",
    ]
    rot = [("nenhuma (tendências paralelas)", np.nan, "tendências paralelas (IC original)"),
           ("SD", 0.0, "Δ^SD(0): tendência linear (FLCI)")] + [("RM", m, f"Δ^RM(M̄ = {br(m, 2)})") for m in MS_RM if m > 0]
    for res, m, nome in rot:
        cel = []
        for y in YS:
            x = r[(r.y == y) & (r.restricao == res) & ((r.M == m) if np.isfinite(m) else r.M.isna())].iloc[0]
            cel.append(f"{br(x.ic_inf)} a {br(x.ic_sup)}" + (" (inclui 0)" if x.inclui_zero else ""))
        L.append(f"| {nome} | " + " | ".join(cel) + " |")
    L += [
        "",
        f"Maior variação pré (|δ_t+1 − δ_t|, 2009–2012), a referência do Δ^RM: Y1 {br(r[r.y == 'Y1'].maior_var_pre.iloc[0])}, "
        f"Y1b {br(r[r.y == 'Y1b'].maior_var_pre.iloc[0])}, Y1c {br(r[r.y == 'Y1c'].maior_var_pre.iloc[0])} p.p.",
        "",
        "## 3. Regra da R8.4.5 e leitura",
        "",
        f"- **§8 (decide):** IC de Δ^SD(0) para Y1 = {br(sd.ic_inf)} a {br(sd.ic_sup)} → "
        + ("**H1 refutada**" if sd.inclui_zero else "**H1 não refutada**: o efeito do Y1 resiste a uma pré-tendência linear")
        + ". Armadilha da §9: com 3 anos pré, a extrapolação depende de 2012; a pré-tendência desce até 2012, e a reta "
        "projeta o contrafactual para baixo (efeito maior).",
        f"- **Δ^RM (descreve):** o IC passa a incluir 0 com M̄ {ruptura(r, 'Y1')} (Y1), {ruptura(r, 'Y1b')} (Y1b) e "
        f"{ruptura(r, 'Y1c')} (Y1c). É propriedade da restrição, não manchete: o viés admitido cresce com o horizonte "
        "(2016–2019 está a 4–7 anos de 2012) e com a incerteza da maior variação pré; e os IC com M̄ pequeno são "
        "conservadores (1c).",
        "- Nada disso muda a conclusão publicada do G1 (contra a base média pré-lei, o conjunto inclui 0 e não é possível "
        "afirmar efeito): com Y1b, nem tendências paralelas exatas excluem 0.",
        "",
    ]
    texto = "\n".join(L) + "\n"
    RELATORIO.write_text(texto, encoding="utf-8")
    return texto


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    if "--relatorio" in sys.argv:
        print(relatorio())
    else:
        print(main(sys.argv[1:] or YS).to_string())
