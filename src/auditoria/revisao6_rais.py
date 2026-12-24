"""Revisão 6, Fase B: recálculo do N7 (hiato na RAIS 2019 e 2022) direto dos .7z oficiais do PDET.

Não importa nada de `src/` e não usa os parquet derivados pelo Hub: descompacta cada .7z em fluxo (7-Zip, `-so`) e lê
só as colunas necessárias. Leitura (FR3 §3–4): vínculos com "Vínculo Ativo 31/12" = 1, "Idade" ≥ 18, "Vl Remun
Dezembro Nom" > 0 e "Raça Cor" Branca (2), Preta (4) ou Parda (8) [códigos do leiaute da RAIS]; média simples por
vínculo; H = 100 (M_B/M_N − 1).

Uso: .venv/Scripts/python.exe -I -X utf8 src/auditoria/revisao6_rais.py
Saída: docs/auditoria/revisao6_rais.json
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
SETE = r"C:\Program Files\7-Zip\7z.exe"
COLS = ["Vínculo Ativo 31/12", "Idade", "Raça Cor", "Vl Remun Dezembro Nom"]


def agrega(arq: Path) -> pd.DataFrame:
    p = subprocess.Popen([SETE, "e", "-so", str(arq)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    soma = []
    for ch in pd.read_csv(p.stdout, sep=";", encoding="latin1", usecols=COLS, dtype=str, chunksize=2_000_000):
        ativo = ch["Vínculo Ativo 31/12"].str.strip() == "1"
        idade = pd.to_numeric(ch["Idade"].str.strip(), errors="coerce")
        rem = pd.to_numeric(ch["Vl Remun Dezembro Nom"].str.strip().str.replace(",", ".", regex=False), errors="coerce")
        raca = pd.to_numeric(ch["Raça Cor"].str.strip(), errors="coerce")
        m = ativo & (idade >= 18) & (rem > 0)
        g = pd.DataFrame({"raca": raca[m], "rem": rem[m]}).groupby("raca")["rem"].agg(["sum", "count"])
        soma.append(g)
        # contagem de ativos 18+ (com e sem remuneração) por raça, para a % sem raça
    p.wait()
    return pd.concat(soma).groupby(level=0).sum()


def main() -> int:
    res = {}
    for ano in (2019, 2022):
        partes = []
        for arq in sorted((RAIZ / "data/raw/externos/rais" / str(ano)).glob("*.7z")):
            a = agrega(arq)
            partes.append(a)
            print(ano, arq.name, int(a["count"].sum()), flush=True)
        t = pd.concat(partes).groupby(level=0).sum()
        mb = t.loc[2, "sum"] / t.loc[2, "count"]
        nn = t.loc[[4, 8]].sum()
        mn = nn["sum"] / nn["count"]
        res[str(ano)] = {"H": 100 * (mb / mn - 1), "n_por_raca": {str(int(k)): int(v) for k, v in t["count"].items()},
                         "pct_sem_raca_entre_validos": 100 * t["count"].drop([2, 4, 8, 1, 6], errors="ignore").sum()
                         / t["count"].sum()}
        print(ano, res[str(ano)], flush=True)
    res["N7_delta_2022_menos_2019"] = res["2022"]["H"] - res["2019"]["H"]
    print("N7", res["N7_delta_2022_menos_2019"])
    (RAIZ / "docs/auditoria/revisao6_rais.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
