"""Revisão 6, Fase B: recálculo do N6 (razão Branca ÷ Negra dos bens duráveis por pessoa, sem veículos, POF 2017–18)
direto dos .txt oficiais da POF (dentro do zip), com as larguras do programa de leitura do IBGE.

Não importa nada de `src/`. Insumo fixado pela ficha antes de rodar: `docs/auditoria/r8_f3_pof_correspondencia.csv`
(código do inventário → códigos de aquisição). Leitura em `docs/auditoria/revisao6_verificacao.md` (N6):
preço = mediana ponderada (PESO_FINAL) de V8000_DEFLA das aquisições como novo (V9012 = 1) nos quadros 15–18 de
DESPESA_COLETIVA, V8000 ≠ 9999999,99; valor da UC = Σ V9005 × preço, sem automóvel, motocicleta e bicicleta;
por pessoa = valor da UC ÷ moradores da UC; médias por raça (V0405) com PESO_FINAL; razão Branca ÷ Negra.
A mediana ponderada usa a convenção "primeiro valor com peso acumulado ≥ metade" e, como sensibilidade, a média dos
dois valores quando o acumulado bate exatamente a metade (diferença desprezível com pesos contínuos).

Uso: .venv/Scripts/python.exe -I -X utf8 src/auditoria/revisao6_pof.py
Saída: docs/auditoria/revisao6_pof.json
"""
from __future__ import annotations

import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
ZIP = RAIZ / "data/raw/externos/pof_2017_18/Dados_20230713.zip"
CORR = RAIZ / "docs/auditoria/r8_f3_pof_correspondencia.csv"
VEICULOS = {1403001, 1403101, 1403201}   # automóvel, motocicleta, bicicleta (regra literal)

LEIAUTE = {   # larguras e nomes do programa de leitura do IBGE (R), 13/07/2023
    "INVENTARIO": ([2, 4, 1, 9, 2, 1, 2, 2, 7, 2, 2, 4, 1, 14, 14, 10],
                   ["UF", "ESTRATO_POF", "TIPO_SITUACAO_REG", "COD_UPA", "NUM_DOM", "NUM_UC", "QUADRO", "SEQ", "V9001",
                    "V9005", "V9002", "V1404", "V9012", "PESO", "PESO_FINAL", "RENDA_TOTAL"]),
    "DESPESA_COLETIVA": ([2, 4, 1, 9, 2, 1, 2, 2, 7, 2, 4, 10, 2, 2, 1, 10, 1, 12, 10, 10, 1, 1, 2, 14, 14, 10, 5],
                         ["UF", "ESTRATO_POF", "TIPO_SITUACAO_REG", "COD_UPA", "NUM_DOM", "NUM_UC", "QUADRO", "SEQ",
                          "V9001", "V9002", "V9005", "V8000", "V9010", "V9011", "V9012", "V1904", "V1905", "DEFLATOR",
                          "V8000_DEFLA", "V1904_DEFLA", "COD_IMPUT_VALOR", "COD_IMPUT_QUANTIDADE",
                          "FATOR_ANUALIZACAO", "PESO", "PESO_FINAL", "RENDA_TOTAL", "V9004"]),
    "MORADOR": ([2, 4, 1, 9, 2, 1, 2, 2, 1, 2, 2, 4, 3, 1, 1, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                 1, 1, 1, 1, 1, 2, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 2, 14, 14, 10, 1, 20, 20, 20, 20],
                ["UF", "ESTRATO_POF", "TIPO_SITUACAO_REG", "COD_UPA", "NUM_DOM", "NUM_UC", "COD_INFORMANTE",
                 "V0306", "V0401", "V04021", "V04022", "V04023", "V0403", "V0404", "V0405", "V0406", "V0407",
                 "V0408", "V0409", "V0410", "V0411", "V0412", "V0413", "V0414", "V0415", "V0416", "V041711",
                 "V041712", "V041721", "V041722", "V041731", "V041732", "V041741", "V041742", "V0418", "V0419",
                 "V0420", "V0421", "V0422", "V0423", "V0424", "V0425", "V0426", "V0427", "V0428", "V0429",
                 "V0430", "ANOS_ESTUDO", "PESO", "PESO_FINAL", "RENDA_TOTAL", "NIVEL_INSTRUCAO", "RENDA_DISP_PC",
                 "RENDA_MONET_PC", "RENDA_NAO_MONET_PC", "DEDUCAO_PC"]),
}


def ler(nome: str, usar: list[str]) -> pd.DataFrame:
    larg, cols = LEIAUTE[nome]
    with zipfile.ZipFile(ZIP) as z:
        txt = z.read(f"{nome}.txt")
    d = pd.read_fwf(io.BytesIO(txt), widths=larg, names=cols, usecols=usar, dtype=str, na_values=[" "])
    return d


def mediana_ponderada(x, w, media_no_empate=False):
    o = np.argsort(x, kind="stable")
    x, w = np.asarray(x)[o], np.asarray(w)[o]
    c = np.cumsum(w)
    meio = c[-1] / 2
    i = int(np.searchsorted(c, meio))
    if media_no_empate and np.isclose(c[i], meio) and i + 1 < len(x):
        return (x[i] + x[i + 1]) / 2
    return float(x[i])


def main() -> int:
    corr = pd.read_csv(CORR, dtype={"cod_inventario": int})
    desp = ler("DESPESA_COLETIVA", ["COD_UPA", "QUADRO", "V9001", "V8000", "V9012", "V8000_DEFLA", "PESO_FINAL"])
    for c in ["V8000", "V8000_DEFLA", "PESO_FINAL"]:
        desp[c] = pd.to_numeric(desp[c])
    desp["V9001"] = desp["V9001"].astype(int)
    desp = desp[desp["QUADRO"].astype(int).between(15, 18) & (desp["V9012"].str.strip() == "1")
                & (desp["V8000"] != 9999999.99)]
    precos, comp = {}, []
    for _, r in corr.iterrows():
        if r.cod_inventario in VEICULOS:
            continue
        cods = [int(c) for c in str(r.codigos_aquisicao).split()]
        a = desp[desp["V9001"].isin(cods)]
        p = mediana_ponderada(a["V8000_DEFLA"].to_numpy(), a["PESO_FINAL"].to_numpy())
        precos[r.cod_inventario] = p
        comp.append({"bem": r.bem, "n": int(len(a)), "preco_meu": p, "preco_ficha": float(r.preco),
                     "n_ficha": int(r.n_aquisicoes_novo)})
    comp = pd.DataFrame(comp)
    print(comp.to_string(), flush=True)

    inv = ler("INVENTARIO", ["COD_UPA", "NUM_DOM", "NUM_UC", "V9001", "V9005"])
    inv["V9001"] = inv["V9001"].astype(int)
    inv["V9005"] = pd.to_numeric(inv["V9005"])
    inv = inv[inv["V9001"].isin(precos)]
    inv["valor"] = inv["V9005"] * inv["V9001"].map(precos)
    chave = ["COD_UPA", "NUM_DOM", "NUM_UC"]
    uc = inv.groupby(chave)["valor"].sum()

    mor = ler("MORADOR", chave + ["V0405", "PESO_FINAL"])
    mor["PESO_FINAL"] = pd.to_numeric(mor["PESO_FINAL"])
    n_uc = mor.groupby(chave).size().rename("n_mor")
    mor = mor.join(n_uc, on=chave).join(uc, on=chave)
    mor["valor"] = mor["valor"].fillna(0.0)
    mor["pp"] = mor["valor"] / mor["n_mor"]
    raca = mor["V0405"].str.strip()
    w = mor["PESO_FINAL"]
    mb = np.average(mor["pp"][raca == "1"], weights=w[raca == "1"])
    mn = np.average(mor["pp"][raca.isin(["2", "4"])], weights=w[raca.isin(["2", "4"])])
    res = {"n_moradores": int(len(mor)), "media_branca": mb, "media_negra": mn, "N6_razao_sem_veiculos": mb / mn,
           "precos_max_dif_rel": float((comp.preco_meu / comp.preco_ficha - 1).abs().max()),
           "n_aquisicoes_iguais": bool((comp.n == comp.n_ficha).all())}
    for k, v in res.items():
        print(k, v)
    (RAIZ / "docs/auditoria/revisao6_pof.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
