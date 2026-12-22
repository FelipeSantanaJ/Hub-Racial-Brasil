"""Desvio 88 (revisão independente 4, achado 6): valor aleatório da segregação da D3 com 200 permutações.

A principal (`d3_segregacao`, 20 permutações, pré-registrada) não muda. Aqui só o valor aleatório é refeito com 200
permutações, com o mesmo gerador (`default_rng(7)`) e a mesma seleção da `bloco_d_estrutura.segregacao`; o EP do D e do
H é o do bootstrap da tabela principal (não depende das permutações). Antes de calcular, o script confere que com 20
permutações reproduz exatamente o valor aleatório da tabela principal.

Saída: `data/processed/d3_segregacao_200perm.parquet`, com a mudança do excesso entre as janelas e os dois ICs (só
bootstrap; bootstrap + erro de Monte Carlo do valor aleatório). Regra de leitura no Desvio 88 (`docs/rumo8/ESTADO.md`).

Uso: python -m src.auditoria.d3_permutacoes
"""
from __future__ import annotations

import math

import duckdb
import numpy as np
import pandas as pd

from src.inference.saida import salvar_tabela
from src.processing.agregacoes_pnadc import OUTPUT_DIR
from src.processing.bloco_d import JANELAS, _amostra_p1, micro_d
from src.processing.bloco_d_estrutura import indices_segregacao

N_PERM = 200
SAIDA = OUTPUT_DIR / "d3_segregacao_200perm.parquet"
NIVEIS = (("grupamento VD4011", "ocupacao"), ("CBO 4 dígitos (V4010)", "cbo"))


def permutacoes(m: pd.DataFrame, n_perm: int) -> dict[str, dict]:
    """Mesma seleção e mesmo gerador de `bloco_d_estrutura.segregacao`; devolve D, H e as permutações por nível."""
    sel = m["raca"].isin(["Branca", "Negra"]).to_numpy()
    mm = m[sel]
    negra = (mm["raca"] == "Negra").to_numpy(float)
    w = mm["peso"].to_numpy(float)
    rng = np.random.default_rng(7)
    out = {}
    for nivel, col in NIVEIS:
        v = mm[col].astype(str)
        ok = (mm[col].notna() & ~v.isin(["0000", "nan", "None", "0"])).to_numpy()
        cat = pd.factorize(v[ok])[0]
        D, H = indices_segregacao(cat, negra[ok], w[ok])
        perm = np.array([indices_segregacao(cat, rng.permutation(negra[ok]), w[ok]) for _ in range(n_perm)])
        out[nivel] = {"D": D, "H": H, "perm": perm}
    return out


def main() -> None:
    principal = pd.read_parquet(OUTPUT_DIR / "d3_segregacao.parquet")
    con = duckdb.connect()
    con.execute("PRAGMA disable_progress_bar")
    linhas = []
    for janela, tris in JANELAS.items():
        m = _amostra_p1(micro_d(con, tris))
        r20 = permutacoes(m, 20)
        r200 = permutacoes(m, N_PERM)
        for nivel, _ in NIVEIS:
            p = principal[(principal.periodo == janela) & (principal.nivel == nivel)].iloc[0]
            # validação: com 20 permutações, o mesmo valor aleatório da tabela principal
            assert math.isclose(r20[nivel]["perm"][:, 0].mean(), p.duncan_D_aleatorio, rel_tol=0, abs_tol=1e-12), nivel
            assert math.isclose(r20[nivel]["perm"][:, 1].mean(), p.theil_H_aleatorio, rel_tol=0, abs_tol=1e-12), nivel
            pr = r200[nivel]["perm"]
            Dr, Hr = pr[:, 0].mean(), pr[:, 1].mean()
            linhas.append({"periodo": janela, "nivel": nivel, "n_permutacoes": N_PERM,
                           "duncan_D": r200[nivel]["D"], "theil_H": r200[nivel]["H"],
                           "duncan_D_aleatorio": Dr, "theil_H_aleatorio": Hr,
                           "duncan_D_aleatorio_mc_ep": pr[:, 0].std(ddof=1) / math.sqrt(N_PERM),
                           "theil_H_aleatorio_mc_ep": pr[:, 1].std(ddof=1) / math.sqrt(N_PERM),
                           "duncan_D_aleatorio_20": p.duncan_D_aleatorio, "theil_H_aleatorio_20": p.theil_H_aleatorio,
                           "duncan_D_excesso": r200[nivel]["D"] - Dr, "theil_H_excesso": r200[nivel]["H"] - Hr,
                           "duncan_D_ep": p.duncan_D_ep, "theil_H_ep": p.theil_H_ep})
        print(f"{janela}: ok", flush=True)
    df = pd.DataFrame(linhas)
    # mudança do excesso entre as janelas (2012 → recente), por nível e índice
    mud = []
    for nivel, _ in NIVEIS:
        a = df[(df.periodo == "2012") & (df.nivel == nivel)].iloc[0]
        b = df[(df.periodo == "2025T3-2026T2") & (df.nivel == nivel)].iloc[0]
        for ind in ("duncan_D", "theil_H"):
            d = b[f"{ind}_excesso"] - a[f"{ind}_excesso"]
            ep = math.hypot(a[f"{ind}_ep"], b[f"{ind}_ep"])
            ep_mc = math.hypot(ep, a[f"{ind}_aleatorio_mc_ep"], b[f"{ind}_aleatorio_mc_ep"])
            mud.append({"periodo": "mudança 2012 → 2025T3-2026T2", "nivel": nivel, "indice": ind, "n_permutacoes": N_PERM,
                        "mudanca_excesso": d, "ep_bootstrap": ep, "ic_inferior": d - 1.96 * ep, "ic_superior": d + 1.96 * ep,
                        "ep_bootstrap_mais_mc": ep_mc, "ic_inferior_mais_mc": d - 1.96 * ep_mc,
                        "ic_superior_mais_mc": d + 1.96 * ep_mc})
    out = pd.concat([df, pd.DataFrame(mud)], ignore_index=True)
    salvar_tabela(out, SAIDA, se_metodo="bootstrap Rao–Wu do D/H da tabela principal (100 réplicas); MC das permutações",
                  nota="Desvio 88: sensibilidade do valor aleatório da D3.2 com 200 permutações; principal = d3_segregacao")
    print(pd.DataFrame(mud).round(5).to_string())


if __name__ == "__main__":
    main()
