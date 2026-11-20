"""Agregações raciais do tema Habitação (PNAD Contínua, Visita 1 anual).

Constrói indicadores binários/contínuos de precariedade habitacional a partir das
variáveis S01xxx extraídas por `src/ingestion/extrator_pnadc_visita_anual.py`, e calcula
o hiato racial (recorte 1: Branca/Preta/Parda/Negra/Indígena) e racial×gênero
(recorte 2: 10 grupos) desses indicadores, ano a ano. Inferência design-based
(`tabela_hiatos_significancia`: linearização de Taylor estrato/UPA, domínios; graus de liberdade
de Welch–Satterthwaite com n efetivo só no IC e no p) — ver E1 e HB1 (Rumo ao 8, Fase 6).

Unidade e estimando (HB1, regra 5): nas tabelas de pessoas, cada morador herda o atributo do
domicílio e entra pela PRÓPRIA raça; na tabela `_domicilio`, um registro por domicílio, pela raça
do responsável. `media` = proporção (fração 0–1) do grupo; `hiato_media` = diferença de
proporções grupo − referência, em fração (× 100 = p.p.).

Uso:
    python -m src.processing.agregacoes_habitacao
"""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.inference.saida import salvar_com_inferencia, salvar_tabela

from src.utils import pnadc_core as core

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "data" / "raw" / "pnadc_anual_visita1" / "parquet"
OUT_DIR = REPO_ROOT / "data" / "processed"

# Peso amostral da divulgação ANUAL (distinto do V1028 trimestral usado no resto do
# projeto) — ver docs/PLANO.md, seção Fase 2.5.
PESO = "V1032"

# Limiar de adensamento excessivo (pessoas por cômodo-dormitório). Convenção usada na
# literatura de déficit habitacional brasileira (FGV/FJP): >2 é o limiar mais comum
# para "adensamento excessivo" em domicílios com dormitório(s) — documentado aqui como
# escolha metodológica explícita, não um padrão único e incontestável do IBGE.
LIMIAR_ADENSAMENTO_EXCESSIVO = 2


def carregar_base() -> pd.DataFrame:
    con = duckdb.connect()
    # union_by_name=True: cada ano tem um subconjunto diferente de colunas S01xxx
    # (ver docs/PLANO.md, Fase 2.5 — nome da variável mudou de ano pra ano); sem essa
    # opção o DuckDB exige exatamente o mesmo schema em todos os arquivos do glob.
    df = con.execute(
        f"SELECT * FROM read_parquet('{RAW_DIR.as_posix()}/ano=*/*.parquet', "
        f"hive_partitioning=1, union_by_name=True)"
    ).df()
    return df


def construir_indicadores(df: pd.DataFrame) -> pd.DataFrame:
    """Cria as colunas de indicador habitacional a partir das variáveis S01xxx cruas.

    S01007/S01002/S01017 são a MESMA variável (mesmo código) em todos os 8 anos —
    nenhuma harmonização necessária. S01011/S01012 mudaram de nome (não de sentido, com
    a única exceção documentada abaixo) entre os anos — usa `combine_first` pra juntar
    nome antigo e novo na mesma coluna lógica.
    """
    df = df.copy()

    # --- Esgotamento sanitário adequado: rede geral/pluvial ou fossa séptica ligada à
    # rede. CUIDADO: S01012 (até 2018) e S01012A (2019+) NÃO têm os mesmos códigos —
    # descoberto por uma quebra de nível suspeita (~95% -> ~60%) bem na fronteira exata
    # da troca de variável, que teria passado batido sem checar o dicionário de cada
    # período. S01012 código 1 = "Rede geral, rede pluvial OU fossa ligada à rede" (já
    # junta as duas categorias que só em S01012A viram códigos separados: 1=rede geral,
    # 2=fossa séptica ligada à rede). Ou seja, "adequado" é código 1 no antigo, mas
    # códigos 1 OU 2 no novo — construir o booleano SEPARADO por variável de origem
    # antes de unificar, nunca aplicar a mesma regra de código às duas.
    col_vazia = pd.Series(np.nan, index=df.index)
    s01012 = df.get("S01012", col_vazia)
    s01012a = df.get("S01012A", col_vazia)
    adequado_antigo = s01012 == "1"
    adequado_novo = s01012a.isin(["1", "2"])
    tem_dado = s01012.notna() | s01012a.notna()
    # Universo antigo (até HB1): só quem respondeu o escoadouro, isto é, quem tem banheiro,
    # sanitário ou buraco. Fica como sensibilidade.
    df["esgoto_adequado_com_banheiro"] = np.where(
        tem_dado, (adequado_antigo | adequado_novo).astype(float), np.nan)
    # Principal (HB1, Desvio 62 b, 20/11/2026): todos. "Não aplicável" (vazio) com ausência de
    # banheiro e de sanitário/buraco no ano = 0 (não adequado). Vazio com banheiro ou sanitário
    # declarado continua vazio (falta de resposta, contada no HB1).
    num = lambda c: pd.to_numeric(df.get(c, col_vazia), errors="coerce")  # noqa: E731
    sem_inst_2016 = df["ano"].astype(int).eq(2016) & num("S01011").eq(0)
    sem_inst_novo = (df["ano"].astype(int).ge(2017) & num("S01011A").eq(0)
                     & num("S01011B").fillna(0).eq(0) & ~df.get("S01011C", col_vazia).eq("1"))
    sem_instalacao = (sem_inst_2016 | sem_inst_novo) & ~tem_dado
    df["sem_banheiro_nem_sanitario"] = sem_instalacao.astype(float)
    df["esgoto_adequado"] = np.where(
        tem_dado, (adequado_antigo | adequado_novo).astype(float),
        np.where(sem_instalacao, 0.0, np.nan))

    # --- Água de rede geral de distribuição (idêntico em todos os anos, sem harmonização)
    df["agua_rede_geral"] = np.where(df["S01007"].isna(), np.nan, (df["S01007"] == "1").astype(float))

    # --- Parede de alvenaria (com ou sem revestimento) vs. taipa/madeira/outro
    # (idêntico em todos os anos, sem harmonização). ATENÇÃO (HB1): o código 1 do dicionário é
    # "Alvenaria com revestimento / taipa com revestimento" — o indicador INCLUI taipa revestida,
    # que não é separável; o nome da coluna ficou por compatibilidade, o _meta.json declara.
    df["parede_alvenaria"] = np.where(df["S01002"].isna(), np.nan, df["S01002"].isin(["1", "2"]).astype(float))

    # --- Imóvel próprio (pago ou ainda pagando) vs. alugado/cedido/outra condição
    # (idêntico em todos os anos, sem harmonização)
    df["imovel_proprio"] = np.where(df["S01017"].isna(), np.nan, df["S01017"].isin(["1", "2"]).astype(float))

    # --- Tem banheiro de uso exclusivo dos moradores. S01011 (só 2016) conta
    # "banheiros, sanitários OU buracos para dejeções"; S01011A (2017+) conta só banheiro com
    # chuveiro e vaso, e S01011C (sanitário/buraco) não diz "exclusivo" — não há recodificação
    # de 2017+ que reproduza o conceito de 2016. HB1, Desvio 63 (a), 20/11/2026: a série
    # `tem_banheiro_exclusivo` é só 2017+; 2016 vai para um indicador próprio, fora da série.
    banheiro_2016 = pd.to_numeric(df.get("S01011", col_vazia), errors="coerce")
    banheiro_novo = pd.to_numeric(df.get("S01011A", col_vazia), errors="coerce")
    df["tem_banheiro_exclusivo"] = np.where(banheiro_novo.isna(), np.nan, (banheiro_novo >= 1).astype(float))
    df["tem_banheiro_ou_sanitario_2016"] = np.where(
        banheiro_2016.isna(), np.nan, (banheiro_2016 >= 1).astype(float))

    # --- Adensamento: moradores por cômodo-dormitório. V2001 = pessoas no domicílio,
    # S01006 = cômodos servindo de dormitório (0 tratado como NaN pra evitar divisão por
    # zero — domicílio sem cômodo-dormitório dedicado é caso raro/residual, não um "0"
    # informativo pra essa razão).
    moradores = pd.to_numeric(df["V2001"], errors="coerce")
    dormitorios = pd.to_numeric(df["S01006"], errors="coerce").replace(0, np.nan)
    df["adensamento"] = moradores / dormitorios
    df["adensamento_excessivo"] = np.where(
        df["adensamento"].isna(), np.nan,
        (df["adensamento"] > LIMIAR_ADENSAMENTO_EXCESSIVO).astype(float),
    )

    return df


INDICADORES = [
    "esgoto_adequado", "agua_rede_geral", "parede_alvenaria",
    "imovel_proprio", "tem_banheiro_exclusivo", "adensamento_excessivo",
    # HB1 (20/11/2026): sensibilidade do esgoto (universo antigo) e banheiro de 2016 fora da série
    "esgoto_adequado_com_banheiro", "tem_banheiro_ou_sanitario_2016",
]

# Regra 5 (HB1): unidade, estimando e definição de cada indicador, gravados no _meta.json.
ESTIMANDO = ("media = proporção ponderada (fração 0–1) do grupo; hiato_media = diferença de proporções "
             "grupo − referência, em fração (× 100 = p.p.); EP por linearização de Taylor estrato/UPA")
DEFINICOES = {
    "esgoto_adequado": "rede geral/pluvial ou fossa ligada à rede (S01012 = 1 em 2016–2018; S01012A ∈ {1, 2} em "
                       "2019+), sobre TODOS; sem banheiro nem sanitário/buraco = 0 (Desvio 62 b)",
    "esgoto_adequado_com_banheiro": "mesma regra, só entre quem tem banheiro, sanitário ou buraco (universo até "
                                    "HB1; sensibilidade)",
    "agua_rede_geral": "S01007 = 1 (rede geral de distribuição)",
    "parede_alvenaria": "S01002 ∈ {1, 2}: alvenaria com ou sem revestimento OU TAIPA COM REVESTIMENTO (código 1 "
                        "do IBGE junta as duas)",
    "imovel_proprio": "S01017 ∈ {1, 2} (próprio já pago ou pagando)",
    "tem_banheiro_exclusivo": "S01011A ≥ 1 (banheiro com chuveiro e vaso, uso exclusivo), só 2017+",
    "tem_banheiro_ou_sanitario_2016": "S01011 ≥ 1 (banheiro, sanitário ou buraco de uso exclusivo), só 2016; "
                                      "conceito diferente, fora da série (Desvio 63 a)",
    "adensamento_excessivo": "V2001 ÷ S01006 > 2 moradores por dormitório (S01006 = 0 → vazio)",
}
QUEBRAS = ("sem 2020–2021 (sem Visita 1); esgoto troca S01012 → S01012A em 2019 (harmonizado); "
           "banheiro: 2016 fora da série; 2016–2019 × 2022–2025 atravessa a pandemia")


def hiato_por_ano(df: pd.DataFrame, col_grupo: str, grupo_referencia: str) -> pd.DataFrame:
    """Roda `tabela_hiatos_significancia` pra cada indicador x ano, empilhando o resultado."""
    linhas = []
    for ano, df_ano in df.groupby("ano"):
        for indicador in INDICADORES:
            sub = df_ano.dropna(subset=[indicador, PESO, col_grupo])
            if sub.empty or grupo_referencia not in sub[col_grupo].unique():
                continue
            tabela = core.tabela_hiatos_significancia(
                sub, coluna_valor=indicador, col_grupo=col_grupo,
                grupo_referencia=grupo_referencia, peso=PESO, upa="UPA", estrato="Estrato",
            ).reset_index()
            tabela["ano"] = ano
            tabela["indicador"] = indicador
            linhas.append(tabela)
    return pd.concat(linhas, ignore_index=True)


def _salvar(tabela: pd.DataFrame, destino, familia: list[str], **meta) -> None:
    """Grava com FDR por família e _meta.json (B2/B3 da auditoria). A linha do grupo de
    referência não é um teste (hiato 0, p = 1 por convenção): o p-valor dela vira NaN para
    não entrar no tamanho da família do Benjamini-Hochberg."""
    tabela = tabela.copy()
    tabela.loc[tabela["hiato_media"] == 0, "p_valor"] = np.nan
    salvar_com_inferencia(tabela, destino, familia=familia, estimando=ESTIMANDO,
                          indicadores=DEFINICOES, quebras_de_serie=QUEBRAS, **meta)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Carregando base (8 anos, Visita 1)...")
    df = carregar_base()
    print(f"{len(df):,} linhas carregadas.".replace(",", "."))

    df = construir_indicadores(df)
    # ORDEM IMPORTA: aplicar_recorte2 também escreve uma coluna 'raca_cor' interna (sem
    # agregar Preta+Parda em Negra) além de 'grupo' — se rodasse depois de
    # aplicar_recorte1, sobrescreveria o 'raca_cor' já agregado deste. aplicar_recorte1
    # por último garante que 'raca_cor' final fica agregado (Negra), sem afetar 'grupo'.
    df = core.aplicar_recorte2(df)
    df = core.aplicar_recorte1(df)
    df = core.preparar_niveis_geograficos(df)

    print("Calculando hiato racial (recorte 1: Branca/Preta/Parda/Negra/Indígena)...")
    hiato_racial = hiato_por_ano(df, col_grupo="raca_cor", grupo_referencia="Branca")
    _salvar(hiato_racial, OUT_DIR / "habitacao_hiato_racial.parquet", familia=["ano", "indicador"])

    print("Calculando hiato racial x gênero (recorte 2: 10 grupos)...")
    hiato_genero = hiato_por_ano(df, col_grupo="grupo", grupo_referencia="Homens Brancos")
    _salvar(hiato_genero, OUT_DIR / "habitacao_hiato_racial_genero.parquet", familia=["ano", "indicador"])

    print("Calculando hiato racial por região (pooled, todos os 8 anos)...")
    linhas_regiao = []
    for regiao, df_regiao in df.groupby("regiao", observed=True):
        for indicador in INDICADORES:
            sub = df_regiao.dropna(subset=[indicador, PESO, "raca_cor"])
            if sub.empty:
                continue
            tabela = core.tabela_hiatos_significancia(
                sub, coluna_valor=indicador, col_grupo="raca_cor",
                grupo_referencia="Branca", peso=PESO, upa="UPA", estrato="Estrato",
            ).reset_index()
            tabela["regiao"] = regiao
            tabela["indicador"] = indicador
            linhas_regiao.append(tabela)
    hiato_regiao = pd.concat(linhas_regiao, ignore_index=True)
    _salvar(hiato_regiao, OUT_DIR / "habitacao_hiato_regional.parquet", familia=["regiao", "indicador"],
            agregacao_temporal=("pooled 2016–2019 e 2022–2025: soma de V1032 dos anos (média dos anos ponderada "
                                "pela população); UPA repetida entre anos = mesmo conglomerado; banheiro só 2017+"))

    print("Calculando hiato racial por domicílio (raça do responsável)...")
    dom = df[pd.to_numeric(df["V2005"], errors="coerce") == 1]
    hiato_dom = hiato_por_ano(dom, col_grupo="raca_cor", grupo_referencia="Branca")
    _salvar(hiato_dom, OUT_DIR / "habitacao_hiato_racial_domicilio.parquet", familia=["ano", "indicador"])

    print("\nResumo 2025, recorte racial (Branca = referência):")
    print(
        hiato_racial[hiato_racial["ano"] == 2025]
        .pivot(index="raca_cor", columns="indicador", values="media")
        .round(3)
    )


if __name__ == "__main__":
    main()
