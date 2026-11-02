"""Rumo ao 8, tarefa 1.4: registro global de especificações e testes, com BH-FDR em três níveis.

Lê todos os parquets de `data/processed/` com coluna de p-valor e grava:
- `docs/auditoria/registro_especificacoes.csv` — uma linha por (ficha, tabela, coluna de p, família declarada): n de
  especificações, n de testes, p-valores (lista), menor p, BH na família, e quantos sobrevivem em cada nível;
- `docs/auditoria/registro_testes.csv.gz` — uma linha por teste: p, q_familia, q_ficha, q_global, exploratório.

Regras (fixadas antes de rodar, 02/11/2026):
1. **Teste** = um p-valor não nulo numa coluna `p_valor`, `*_p_valor` ou `p_valor_*` (fora as colunas já ajustadas
   `*_bh`/`*_fdr` e as listadas em `IGNORAR`, que duplicam outra coluna ou foram substituídas).
2. **Família declarada** = as colunas de `familia_fdr` do `_meta.json` (lista); texto ou ausente = a tabela × coluna
   de p inteira é uma família. Exceção: `FAMILIA_EFETIVA`, onde o meta não descreve a família que o gerador usou
   (conferido reproduzindo `p_valor_bh`; regra acrescentada depois da 1ª rodada, quando 2 de 67 tabelas não bateram).
3. **Família da ficha** = todos os testes confirmatórios da mesma ficha, de todas as tabelas, especificações e escalas
   (responde ao parecer A, problema 8: "o p ajustado considera as especificações").
4. **Global** = todos os testes confirmatórios do projeto.
5. **Exploratório** (fora do FDR confirmatório, regra 7 do prompt-mestre) = especificação declarada como adicionada
   depois de ver o resultado (`EXPLORATORIO`).
6. **n de especificações** de uma família = nº de combinações distintas das colunas de especificação presentes na
   tabela (`COLS_ESPEC`); 1 se não houver nenhuma.
7. Ficha = prefixo do nome da tabela (`PREFIXOS`) ou, se não houver, a ficha que cita a tabela; sem nenhuma, "—".

Uso:
    python -m src.auditoria.r8_registro
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

REPO_ROOT = Path(__file__).resolve().parents[2]
PROC = REPO_ROOT / "data" / "processed"
ESTUDOS = REPO_ROOT / "docs" / "studies"
SAIDA = REPO_ROOT / "docs" / "auditoria"
ALFA = 0.05

RE_P = re.compile(r"^(?:.*_)?p_valor(?:_[a-z0-9]+)?$")
# meta impreciso: família que o gerador de fato usa (reproduz `p_valor_bh` exatamente)
FAMILIA_EFETIVA = {"b4_apc": ["modelo"], "d4_territorio": ["periodo", "recorte", "especificacao"]}
IGNORAR = {"b1_degraus_hiato": {"p_valor_ewc", "p_valor_simulado"}}  # p_valor = simulado (1.5a); ewc = nominal superado
COLS_ESPEC = ("especificacao", "definicao", "escala", "conceito", "metrica", "modelo", "metodo", "populacao", "cap_rate")
PREFIXOS = [("b1_", "B1"), ("b3_", "B3"), ("b4_", "B4"), ("b5_", "B5"), ("c2_", "C2"), ("c4_", "C4"), ("c5_", "C5"),
            ("c6_", "C6"), ("d2_", "D2"), ("d4_", "D4"), ("d5_", "D5"), ("e1_", "E1"), ("e3_", "E3"), ("e4_", "E4"),
            ("g1_", "G1"), ("h32_", "H3.2"), ("h34_", "H3.4"), ("h3_", "H3"), ("h42_", "H4.2"), ("i1_", "I1"),
            ("s15_", "S1.5")]
# (tabela, coluna, valor): especificação acrescentada depois de ver o resultado
EXPLORATORIO = [("d4_territorio", "especificacao", "condicional (idade, sexo, instrução, território)")]
SINAIS = {
    "C2": "várias especificações e escalas (β3 sem/com controles; I em R$ e em log-pontos; P1 e P4) — ver q_ficha",
    "C4": "amostra restrita a responsável/cônjuge (corresidência difere por raça); 'definicao' = 2 especificações",
    "S1.3": "sem p-valor (limites); dependem de 2 parâmetros arbitrários: limite superior = média do grupo, piso = P10",
    "D4": "coluna '+ território' acrescentada depois da 1ª rodada: exploratória, fora do FDR confirmatório",
}


def _ficha(tabela: str, citacoes: dict[str, list[str]]) -> str:
    for pre, f in PREFIXOS:
        if tabela.startswith(pre):
            return f
    cit = citacoes.get(tabela, [])
    return cit[0] if cit else "—"


def _citacoes(tabelas: list[str]) -> dict[str, list[str]]:
    textos = {p.parent.name: p.read_text(encoding="utf-8") for p in ESTUDOS.glob("*/ficha.md") if p.parent.name != "_modelo"}
    return {t: sorted(f for f, tx in textos.items() if re.search(rf"\b{re.escape(t)}\b", tx)) for t in tabelas}


def _bh(p: pd.Series) -> pd.Series:
    out = pd.Series(np.nan, index=p.index)
    ok = p.notna()
    if ok.any():
        out[ok] = multipletests(p[ok].clip(0, 1), method="fdr_bh")[1]
    return out


def coletar() -> pd.DataFrame:
    arquivos = sorted(PROC.glob("*.parquet"))
    cit = _citacoes([a.stem for a in arquivos])
    testes = []
    for arq in arquivos:
        df = pd.read_parquet(arq)
        cols_p = [c for c in df.columns if RE_P.match(c) and not c.endswith(("_bh", "_fdr")) and c not in IGNORAR.get(arq.stem, set())]
        if not cols_p:
            continue
        meta = json.loads(Path(f"{arq}._meta.json").read_text(encoding="utf-8"))
        fam = FAMILIA_EFETIVA.get(arq.stem, meta.get("familia_fdr"))
        fam_cols = [c for c in fam if c in df.columns] if isinstance(fam, list) else []
        espec = [c for c in COLS_ESPEC if c in df.columns]
        expl = np.zeros(len(df), bool)
        for t, c, v in EXPLORATORIO:
            if t == arq.stem and c in df.columns:
                expl |= (df[c] == v).to_numpy()
        for cp in cols_p:
            ok = df[cp].notna().to_numpy()
            if not ok.any():
                continue
            d = df.loc[ok, fam_cols + [c for c in espec if c not in fam_cols]].astype(str)
            fam_id = d[fam_cols].agg(" | ".join, axis=1) if fam_cols else pd.Series("(tabela inteira)", index=d.index)
            esp_id = d[espec].agg(" | ".join, axis=1) if espec else pd.Series("(única)", index=d.index)
            testes.append(pd.DataFrame({
                "ficha": _ficha(arq.stem, cit), "tabela": arq.stem, "coluna_p": cp,
                "familia_declarada": "+".join(fam_cols) if fam_cols else (fam if isinstance(fam, str) else "(tabela inteira)"),
                "familia_id": fam_id.to_numpy(), "especificacao_id": esp_id.to_numpy(),
                "p": df.loc[ok, cp].astype(float).to_numpy(), "exploratorio": expl[ok]}))
    t = pd.concat(testes, ignore_index=True)
    conf = ~t["exploratorio"]
    t["q_familia"] = t.groupby(["tabela", "coluna_p", "familia_id"], group_keys=False)["p"].apply(_bh)
    t["q_ficha"] = np.nan
    t.loc[conf, "q_ficha"] = t[conf].groupby("ficha", group_keys=False)["p"].apply(_bh)
    t.loc[t["ficha"] == "—", "q_ficha"] = np.nan  # sem ficha: não há família de ficha
    t["q_global"] = np.nan
    t.loc[conf, "q_global"] = _bh(t.loc[conf, "p"])
    return t


def resumir(t: pd.DataFrame) -> pd.DataFrame:
    g = t.groupby(["ficha", "tabela", "coluna_p", "familia_declarada"], sort=True)
    r = g.agg(n_familias=("familia_id", "nunique"), n_especificacoes=("especificacao_id", "nunique"),
              n_testes=("p", "size"), n_exploratorios=("exploratorio", "sum"), menor_p=("p", "min"),
              sig_nominal=("p", lambda s: int((s < ALFA).sum())),
              sig_q_familia=("q_familia", lambda s: int((s < ALFA).sum())),
              sig_q_ficha=("q_ficha", lambda s: int((s < ALFA).sum())),
              sig_q_global=("q_global", lambda s: int((s < ALFA).sum())),
              p_valores=("p", lambda s: ";".join(f"{x:.3g}" for x in s))).reset_index()
    nf = t[t["ficha"] != "—"].groupby("ficha").agg(n_especificacoes_ficha=("especificacao_id", lambda s: s.nunique()),
                                                     n_testes_ficha=("p", "size"))
    r = r.merge(nf, on="ficha", how="left")
    r["sinalizacao"] = r["ficha"].map(SINAIS).fillna("")
    extra = pd.DataFrame([{"ficha": "S1.3", "tabela": "s13_limites_hiato", "coluna_p": "—", "familia_declarada": "não se aplica",
                           "n_familias": 0, "n_especificacoes": np.nan, "n_testes": 0, "sinalizacao": SINAIS["S1.3"]}])
    return pd.concat([r, extra], ignore_index=True)


def main() -> None:
    t = coletar()
    t.to_csv(SAIDA / "registro_testes.csv.gz", index=False, compression="gzip")
    r = resumir(t)
    r.to_csv(SAIDA / "registro_especificacoes.csv", index=False)
    conf = t[~t["exploratorio"]]
    print(f"{len(t)} testes em {t['tabela'].nunique()} tabelas e {t['ficha'].nunique()} fichas ('—' = sem ficha); "
          f"{int(t['exploratorio'].sum())} exploratórios")
    print(f"significativos: nominal {int((conf['p'] < ALFA).sum())}; q_familia {int((conf['q_familia'] < ALFA).sum())}; "
          f"q_ficha {int((conf['q_ficha'] < ALFA).sum())}; q_global {int((conf['q_global'] < ALFA).sum())}")


if __name__ == "__main__":
    main()
