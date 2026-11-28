"""Roteiro 2, R2.2: FLCI de Δ^SD(M) com M > 0 (desenho fixado antes em docs/auditoria/faseR2_r22_desenho.md).

1. Benchmark: exemplo do Medicaid do README do pacote R HonestDiD (mesmo β̂, Σ̂ da F4), M ∈ {0,01; …; 0,05}.
   Concorda se |diferença| ≤ 0,001 em cada borda.
2. G1 (Y1, Y1b, Y1c; média 2016–2019, base 2012): M ∈ {0; 0,5; 1; 1,5; 2} e M de ruptura (bisseção).
   Referência descritiva: maior |segunda diferença| pré (caminho pré com o 0 de 2012).

Uso: python -m src.auditoria.faseR2_r22_flci [--relatorio]   → docs/auditoria/faseR2_r22.csv (+ faseR2_r22.md)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.inference import honestdid as hd

AUD = Path(__file__).resolve().parents[2] / "docs" / "auditoria"
SAIDA = AUD / "faseR2_r22.csv"
RELATORIO = AUD / "faseR2_r22.md"
README_SD = {0.01: (0.0132, 0.0787), 0.02: (0.00286, 0.0907), 0.03: (-0.00714, 0.101), 0.04: (-0.0171, 0.111),
             0.05: (-0.0271, 0.121)}
TOL_BENCH = 0.001
MS = [0.0, 0.5, 1.0, 1.5, 2.0]


def benchmark() -> list[dict]:
    from src.auditoria.faseR_f4_benchmark import dados, twfe
    b, V, anos, _ = twfe(dados())
    n_pre = sum(a < 2013 for a in anos)
    l = np.r_[1.0, 0.0]
    out = []
    for M, (rl, ru) in README_SD.items():
        lo, hi = hd.ic_flci_sd(b, V, n_pre, l, M)
        out.append(dict(parte="benchmark", y="Medicaid", M=M, ic_inf=lo, ic_sup=hi, readme_inf=rl, readme_sup=ru))
    return out


def ruptura(beta, V, n_pre, l, hi=50.0) -> float:
    """Menor M com IC contendo 0 (o IC cresce em M). nan se já contém em M = 0; inf se não contém até `hi`."""
    contem = lambda M: (lambda a: a[0] <= 0 <= a[1])(hd.ic_flci_sd(beta, V, n_pre, l, M))  # noqa: E731
    if contem(0.0):
        return np.nan
    if not contem(hi):
        return np.inf
    a, b = 0.0, hi
    while b - a > 1e-3:
        m = (a + b) / 2
        a, b = (a, m) if contem(m) else (m, b)
    return b


def g1() -> list[dict]:
    from src.auditoria.faseR_f4_honestdid import YS, entrada
    from src.processing import bloco_g as G
    df = G.amostra_principal(G.painel_g1())
    out = []
    for y in YS:
        beta, V, n_pre, l, anos = entrada(df, y)
        cam = np.r_[beta[:n_pre], 0.0]
        sd_pre = float(np.abs(np.diff(cam, 2)).max())
        mr = ruptura(beta, V, n_pre, l)
        for M in MS:
            r = hd.flci_sd(beta, V, n_pre, l, M)
            out.append(dict(parte="G1", y=y, M=M, ic_inf=r["est"] - r["meia"], ic_sup=r["est"] + r["meia"],
                            estimativa=r["est"], sd=r["sd"], vies_max=r["vies"], maior_sd_pre=sd_pre, M_ruptura=mr))
            print(out[-1], flush=True)
    return out


def main() -> pd.DataFrame:
    out = pd.DataFrame(benchmark() + g1())
    out["dif_inf"], out["dif_sup"] = out.ic_inf - out.readme_inf, out.ic_sup - out.readme_sup
    out["inclui_zero"] = (out.ic_inf <= 0) & (0 <= out.ic_sup)
    out.to_csv(SAIDA, index=False, float_format="%.6g")
    return out


# ----------------------------------------------------------------------------------------------------------------- #
def br(x: float, c: int = 1) -> str:
    if not np.isfinite(x):
        return "∞" if x > 0 else "−∞"
    s = f"{abs(x):.{c}f}".replace(".", ",")
    return ("−" + s) if round(x, c) < 0 else s


def numeros(r: pd.DataFrame | None = None) -> dict:
    r = pd.read_csv(SAIDA) if r is None else r
    bm = r[r.parte == "benchmark"]
    g = r[r.parte == "G1"]
    y1 = g[g.y == "Y1"]
    mr, sdp = float(y1.M_ruptura.iloc[0]), float(y1.maior_sd_pre.iloc[0])
    return dict(bench_ok=bool((bm[["dif_inf", "dif_sup"]].abs().max(axis=1) <= TOL_BENCH).all()),
                bench_dif=float(bm[["dif_inf", "dif_sup"]].abs().to_numpy().max()),
                y1_M0=(float(y1[y1.M == 0].ic_inf.iloc[0]), float(y1[y1.M == 0].ic_sup.iloc[0])),
                y1_ruptura=mr, y1_sd_pre=sdp, y1_resiste=bool(np.isfinite(mr) and mr > sdp) or mr == np.inf)


def relatorio() -> str:
    r = pd.read_csv(SAIDA)
    n = numeros(r)
    bm, g = r[r.parte == "benchmark"], r[r.parte == "G1"]
    L = ["# Roteiro 2, R2.2 — FLCI de Δ^SD(M) com M > 0 no G1", "",
         "Gerado por `python -m src.auditoria.faseR2_r22_flci --relatorio` a partir de `faseR2_r22.csv`. Desenho fixado",
         "antes em `faseR2_r22_desenho.md`. Implementação própria (`src/inference/honestdid.py`, `flci_sd`), sem o pacote R.",
         "", "## 1. Benchmark externo (README do pacote, exemplo do Medicaid, l = 1º pós)", "",
         "| M | Python | README do pacote | Diferença máx. |", "|---|---|---|---|"]
    for _, x in bm.iterrows():
        L.append(f"| {br(x.M, 2)} | [{br(x.ic_inf, 4)}; {br(x.ic_sup, 4)}] | [{br(x.readme_inf, 4)}; {br(x.readme_sup, 4)}] | "
                 f"{br(max(abs(x.dif_inf), abs(x.dif_sup)), 4)} |")
    L += ["", f"Critério (fixado antes): |diferença| ≤ {br(TOL_BENCH, 3)} em cada borda → "
          + ("**concorda**" if n["bench_ok"] else "**não concorda**")
          + f" (maior diferença {br(n['bench_dif'], 4)}; o README imprime 3 algarismos). Com M = 0, o FLCI é a forma fechada da F4.",
          "", "## 2. G1, efeito médio de 2016–2019 (base 2012; p.p.)", "",
          "| Δ^SD(M) | Y1 (declarados) | Y1b (limite inferior) | Y1c (limite superior) |", "|---|---|---|---|"]
    for M in MS:
        cel = []
        for y in ["Y1", "Y1b", "Y1c"]:
            x = g[(g.y == y) & (g.M == M)].iloc[0]
            cel.append(f"{br(x.ic_inf)} a {br(x.ic_sup)}" + (" (inclui 0)" if x.inclui_zero else ""))
        L.append(f"| M = {br(M, 1)} | " + " | ".join(cel) + " |")
    lin_r, lin_s = [], []
    for y in ["Y1", "Y1b", "Y1c"]:
        x = g[g.y == y].iloc[0]
        lin_r.append("já em M = 0" if np.isnan(x.M_ruptura) else br(x.M_ruptura, 2))
        lin_s.append(br(x.maior_sd_pre, 2))
    L += [f"| M de ruptura (menor M com IC contendo 0) | {' | '.join(lin_r)} |",
          f"| maior \\|segunda diferença\\| pré (2009–2012) | {' | '.join(lin_s)} |", "",
          "M em p.p. por ano²: o quanto a inclinação da tendência diferencial pode mudar de um ano para o outro.", "",
          "## 3. Leitura (regra fixada no desenho)", "",
          f"- A regra da R8.4.5 §8 (decide com M = 0) não muda: FLCI(0) do Y1 = {br(n['y1_M0'][0])} a {br(n['y1_M0'][1])}, "
          "igual à F4 → H1 segue **não refutada**.",
          (f"- O efeito do Y1 **resiste a curvaturas da tendência até M ≈ {br(n['y1_ruptura'], 2)}**, acima da maior vista antes "
           f"de 2012 ({br(n['y1_sd_pre'], 2)})." if n["y1_resiste"] else
           f"- O efeito do Y1 **não resiste a curvaturas da tendência do tamanho das vistas antes de 2012**: o IC passa a "
           f"incluir 0 com M ≈ {br(n['y1_ruptura'], 2)}, abaixo da maior |segunda diferença| pré ({br(n['y1_sd_pre'], 2)})."),
          "- Descreve, não decide. Com 3 anos pré, a maior segunda diferença pré sai de só duas segundas diferenças, com "
          "erro amostral: é referência, não estimativa de M.",
          "- A conclusão publicada do G1 (contra a base média pré-lei, não é possível afirmar efeito) não fica mais forte; "
          "o README não muda."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    if "--relatorio" not in sys.argv or not SAIDA.exists():
        pd.set_option("display.width", 220)
        print(main().to_string())
    RELATORIO.write_text(relatorio(), encoding="utf-8")
    print(RELATORIO)
