"""Rumo ao 8, Fase 3, R8.3.6: H3.4 validado pelo inventário de bens duráveis da POF 2017–2018
(docs/studies/R8.3.6/ficha.md).

- Preço p_i de cada bem do inventário (quadro 14) = mediana ponderada (`PESO_FINAL`) de `V8000_DEFLA` das aquisições
  do mesmo bem como **novo** (`V9012` = 1): quadros 15–18 de `DESPESA_COLETIVA` (Desvio 25) e, para veículos,
  quadro 51 de `DESPESA_INDIVIDUAL` (Desvio 30). Valor ignorado (`V8000` = 9999999.99) sai.
- Correspondência inventário → aquisição em `CORRESP`, gravada em `r8_f3_pof_correspondencia.csv` antes de qualquer
  razão (passo `--correspondencia`).
- Valor da UC = Σ V9005 × p_i (principal, preço de novo); sensibilidade: depreciação geométrica de 15% a.a. pela
  idade (2018 − `V1404`), piso de 10% do preço; sensibilidade do Desvio 30: sem veículos (regra literal).
- Por pessoa: valor da UC ÷ moradores da UC, atribuído a cada morador; razão das médias Branca ÷ Negra (e ÷ Indígena)
  com EP por método delta linearizado (estrato/UPA).

Uso:
    python -m src.auditoria.r8_f3_pof --correspondencia
    python -m src.auditoria.r8_f3_pof
"""
from __future__ import annotations

import argparse
import io
import json
import zipfile

import numpy as np
import pandas as pd

from src.auditoria.r8_f3_ppml import SAIDA, Z95
from src.inference import variancia
from src.ingestion.externos_educacao import DESTINO as PQ
from src.ingestion.externos_educacao import EXT
from src.processing.bloco_integracao import _media_z

POF = EXT / "pof_2017_18"
ANO_POF, DEPREC, PISO = 2018, 0.15, 0.10
LIMITES = (1.7, 2.3)
VEICULOS = ("1403001", "1403101", "1403201")

# inventário (quadro 14) → códigos de aquisição; "tipo": exata | agregada (vários códigos do mesmo bem) |
# aproximada (o cadastro não distingue o que o inventário distingue, ou o contrário)
CORRESP = {
    "1400101": (["1600101", "1502101"], "agregada", "fogão a gás + fogão elétrico"),
    "1400201": (["1501801"], "exata", ""),
    "1400301": (["1501701"], "aproximada", "cadastro não distingue 1 e 2 portas; mesmo preço"),
    "1400401": (["1501701"], "aproximada", "cadastro não distingue 1 e 2 portas; mesmo preço"),
    "1400501": (["1501501", "1501502"], "agregada", "chuveiro + ducha elétrica"),
    "1400601": (["1600501"], "exata", "filtro não elétrico; 1508101 'filtro elétrico' é ambíguo e fica fora"),
    "1400701": (["1504901"], "exata", ""),
    "1400801": (["1503501"], "exata", "máquina de lavar pratos"),
    "1400901": (["1502201"], "exata", ""),
    "1401001": (["1502301"], "exata", ""),
    "1401101": (["1502601"], "exata", ""),
    "1401201": (["1501901"], "exata", ""),
    "1401301": (["1500101"], "exata", ""),
    "1401401": (["1500201"], "exata", ""),
    "1401501": (["1500501", "1500502", "1500503", "1500504", "1500505"], "agregada", "equipamento/aparelho/conjunto de som"),
    "1401601": (["1500601"], "exata", ""),
    "1401701": (["1500401"], "exata", ""),
    "1401801": (["1503001"], "exata", "receptor (1503002) é peça e fica fora"),
    "1401901": (["1500701", "1500702", "1500801", "1500802"], "agregada", "microcomputador, computador, notebook, laptop"),
    "1402001": (["1500901"], "exata", ""),
    "1402101": (["1501301"], "exata", ""),
    "1402201": (["1501201", "1501401"], "agregada", "ventilador + circulador"),
    "1402301": (["1701701", "1701702"], "aproximada", "cama/cama box (quarto de adulto); cadastro não distingue casal"),
    "1402401": (["1702601"], "aproximada", "cama (quarto infantil); cadastro não distingue solteiro"),
    "1402501": (["1701601", "1701602", "1701603", "1701604", "1701605", "1702501", "1702502", "1702503", "1702504",
                 "1702505"], "agregada", "armário/guarda-roupa de quarto adulto e infantil"),
    "1402601": (["1703801"], "exata", ""),
    "1402701": (["1703701", "1703901"], "aproximada", "mesa com cadeiras + mesa (copa e cozinha); cadeira avulsa fora"),
    "1402801": (["1700301", "1700302", "1700303"], "agregada", "sofá, sofá-cama"),
    "1402901": (["1700401", "1701101"], "aproximada", "poltrona + cadeira (sala), por unidade"),
    "1403001": (["5100101", "5100201", "5100202", "5100301", "5100401"], "agregada",
                "quadro 51 (Desvio 30): passeio/utilitário, nacional/importado, kombi"),
    "1403101": (["5100501"], "exata", "quadro 51 (Desvio 30)"),
    "1403201": (["5100601"], "exata", "quadro 51 (Desvio 30); bicicleta elétrica fora"),
}

DC_W = [2, 4, 1, 9, 2, 1, 2, 2, 7, 2, 4, 10, 2, 2, 1, 10, 1, 12, 10, 10, 1, 1, 2, 14, 14, 10, 5]
DC_N = ["UF", "ESTRATO_POF", "TIPO_SITUACAO_REG", "COD_UPA", "NUM_DOM", "NUM_UC", "QUADRO", "SEQ", "V9001", "V9002",
        "V9005", "V8000", "V9010", "V9011", "V9012", "V1904", "V1905", "DEFLATOR", "V8000_DEFLA", "V1904_DEFLA",
        "COD_IMPUT_VALOR", "COD_IMPUT_QUANTIDADE", "FATOR_ANUALIZACAO", "PESO", "PESO_FINAL", "RENDA_TOTAL", "V9004"]
DI_W = [2, 4, 1, 9, 2, 1, 2, 2, 2, 7, 2, 10, 2, 2, 1, 1, 1, 12, 10, 1, 2, 14, 14, 10, 5]
DI_N = ["UF", "ESTRATO_POF", "TIPO_SITUACAO_REG", "COD_UPA", "NUM_DOM", "NUM_UC", "COD_INFORMANTE", "QUADRO", "SEQ",
        "V9001", "V9002", "V8000", "V9010", "V9011", "V9012", "V4104", "V4105", "DEFLATOR", "V8000_DEFLA",
        "COD_IMPUT_VALOR", "FATOR_ANUALIZACAO", "PESO", "PESO_FINAL", "RENDA_TOTAL", "V9004"]


def _fwf_quadros(membro: str, larg: list[int], nomes: list[str], quadros: set[str]) -> pd.DataFrame:
    """Lê só as linhas dos quadros pedidos (filtro pela posição do QUADRO antes do parse)."""
    ini = sum(larg[:nomes.index("QUADRO")])
    with zipfile.ZipFile(POF / "Dados_20230713.zip") as z, z.open(membro) as fh:
        linhas = [ln for ln in io.TextIOWrapper(fh, encoding="latin-1") if ln[ini:ini + 2] in quadros]
    return pd.read_fwf(io.StringIO("".join(linhas)), widths=larg, names=nomes, dtype=str)


def aquisicoes() -> pd.DataFrame:
    """Aquisições de bens duráveis como novo, com valor válido (quadros 15–18 e 51)."""
    dc = _fwf_quadros("DESPESA_COLETIVA.txt", DC_W, DC_N, {"15", "16", "17", "18"})
    di = _fwf_quadros("DESPESA_INDIVIDUAL.txt", DI_W, DI_N, {"51"})
    a = pd.concat([dc[["QUADRO", "V9001", "V9012", "V8000", "V8000_DEFLA", "PESO_FINAL"]],
                   di[["QUADRO", "V9001", "V9012", "V8000", "V8000_DEFLA", "PESO_FINAL"]]], ignore_index=True)
    for c in ("V8000", "V8000_DEFLA", "PESO_FINAL"):
        a[c] = pd.to_numeric(a[c], errors="coerce")
    a = a[(a["V9012"] == "1") & (a["V8000"] < 9_999_999) & a["V8000_DEFLA"].notna()]
    return a.reset_index(drop=True)


def _cadastro() -> pd.Series:
    with zipfile.ZipFile(POF / "Documentacao_20230713.zip") as z, z.open("Cadastro de Produtos.xls") as fh:
        cad = pd.read_excel(io.BytesIO(fh.read()), header=0, dtype=str)
    cad.columns = ["QUADRO", "cod", "desc"]
    return cad.set_index("cod")["desc"].str.strip()


def correspondencia(a: pd.DataFrame) -> pd.DataFrame:
    nomes, n = _cadastro(), a.groupby("V9001").size()
    return pd.DataFrame([{"cod_inventario": k, "bem": nomes[k], "tipo": tipo, "codigos_aquisicao": " ".join(cods),
                          "nomes_aquisicao": "; ".join(nomes[c] for c in cods),
                          "n_aquisicoes_novo": int(sum(n.get(c, 0) for c in cods)), "nota": nota}
                         for k, (cods, tipo, nota) in CORRESP.items()])


def precos(a: pd.DataFrame) -> pd.Series:
    """Mediana ponderada (inverted_cdf, PESO_FINAL) de V8000_DEFLA por bem do inventário."""
    p = {}
    for k, (cods, _, _) in CORRESP.items():
        x = a[a["V9001"].isin(cods)]
        p[k] = float(np.quantile(x["V8000_DEFLA"], 0.5, method="inverted_cdf", weights=x["PESO_FINAL"])) \
            if len(x) else np.nan
    return pd.Series(p, name="preco")


def base(p: pd.Series) -> pd.DataFrame:
    """Morador × valor do estoque da UC por pessoa, nas três especificações."""
    inv = pd.read_parquet(PQ / "pof_inventario.parquet")
    inv["q"] = pd.to_numeric(inv["V9005"])
    idade = (ANO_POF - pd.to_numeric(inv["V1404"])).clip(lower=0)
    inv["p"] = inv["V9001"].map(p)
    fator = np.maximum((1 - DEPREC) ** idade, PISO)
    inv["novo"] = inv["q"] * inv["p"]
    inv["depreciado"] = inv["novo"] * fator
    inv["sem_veiculos"] = np.where(inv["V9001"].isin(VEICULOS), 0.0, inv["novo"])
    chave = ["COD_UPA", "NUM_DOM", "NUM_UC"]
    uc = inv.groupby(chave, as_index=False)[["novo", "depreciado", "sem_veiculos"]].sum(min_count=1)
    m = pd.read_parquet(PQ / "pof_morador.parquet")
    m = m.merge(uc, on=chave, how="left")
    m["moradores"] = m.groupby(chave)["COD_UPA"].transform("size")
    for c in ("novo", "depreciado", "sem_veiculos"):
        m[c] = m[c].fillna(0.0) / m["moradores"]
    m["raca"] = m["V0405"].map({"1": "Branca", "2": "Negra", "4": "Negra", "5": "Indígena"})
    m["w"] = pd.to_numeric(m["PESO_FINAL"])
    return m[m["raca"].notna()].reset_index(drop=True)


def razoes(m: pd.DataFrame) -> pd.DataFrame:
    w, upa, est, raca = m["w"].to_numpy(float), m["COD_UPA"].to_numpy(), m["ESTRATO_POF"].to_numpy(), m["raca"].to_numpy(object)
    linhas = []
    for esp, col in (("principal: preço de novo", "novo"), ("sensibilidade: depreciação 15% a.a., piso 10%", "depreciado"),
                     ("sensibilidade (Desvio 30): sem veículos", "sem_veiculos")):
        y = m[col].to_numpy(float)
        zs, ms = {}, {}
        for r in ("Branca", "Negra", "Indígena"):
            d = raca == r
            zs[r], ms[r] = _media_z(y, w, d)
            linhas.append({"especificacao": esp, "grupo": r, "medida": "valor médio do estoque por pessoa (R$ jan/2018)",
                           "estimativa": ms[r], "ep": variancia.variancia_linearizada(zs[r], upa, est)[0] ** 0.5,
                           "n": int(d.sum())})
        for r in ("Negra", "Indígena"):
            ep = variancia.razao_delta_design(zs["Branca"], zs[r], ms["Branca"], ms[r], upa, est)
            linhas.append({"especificacao": esp, "grupo": f"Branca ÷ {r}", "medida": "razão das médias",
                           "estimativa": ms["Branca"] / ms[r], "ep": ep})
    df = pd.DataFrame(linhas)
    df["ic_inferior"], df["ic_superior"] = df["estimativa"] - Z95 * df["ep"], df["estimativa"] + Z95 * df["ep"]
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--correspondencia", action="store_true", help="só grava a correspondência (antes de rodar)")
    args = ap.parse_args()
    a = aquisicoes()
    corr = correspondencia(a)
    corr.to_csv(SAIDA / "r8_f3_pof_correspondencia.csv", index=False)
    print(corr[["cod_inventario", "bem", "tipo", "n_aquisicoes_novo"]].to_string(index=False))
    if args.correspondencia:
        return
    p = precos(a)
    corr.assign(preco=corr["cod_inventario"].map(p)).to_csv(SAIDA / "r8_f3_pof_correspondencia.csv", index=False)
    m = base(p)
    inv = pd.read_parquet(PQ / "pof_inventario.parquet", columns=["V9001"])
    sem_preco = inv["V9001"].map(p).isna()
    df = razoes(m)
    df.to_csv(SAIDA / "r8_f3_pof_razoes.csv", index=False)
    pr = df[(df["especificacao"].str.startswith("principal")) & (df["grupo"] == "Branca ÷ Negra")].iloc[0]
    dentro = LIMITES[0] <= pr["estimativa"] <= LIMITES[1]
    lado = "H1" if dentro else ("H2" if pr["estimativa"] < LIMITES[0] else "H3")
    dec = {"razao_principal": float(pr["estimativa"]), "ep": float(pr["ep"]),
           "ic": [float(pr["ic_inferior"]), float(pr["ic_superior"])], "limites": list(LIMITES),
           "resultado": "convergente (H1)" if dentro else f"H1 refutada → {lado}",
           "itens_sem_preco_pct": float(100 * sem_preco.mean()), "bens_sem_preco": sorted(p[p.isna()].index)}
    (SAIDA / "r8_f3_pof_decisao.json").write_text(json.dumps(dec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(df.to_string(index=False))
    print(json.dumps(dec, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
