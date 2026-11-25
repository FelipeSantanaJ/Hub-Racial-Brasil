"""Gera os datasets agregados da Fase 1 a partir da base extraída da PNAD Contínua.

Cruza Raça/Cor x Gênero x Faixa etária x Geografia (Brasil/Região/UF/São Paulo
capital-interior/RM São Paulo) para três temas: renda, escolaridade e
ocupação/desocupação. Lê o parquet particionado em data/raw/ (fora do git) e grava
datasets pequenos e já tratados em data/processed/ (versionados).

Decisões importantes (ver docs/PLANO.md para o histórico completo):
- `raca_cor` mantém as 6 categorias BRUTAS do IBGE (Branca/Preta/Parda/Amarela/
  Indígena/Ignorado) — não pré-agrega Preta+Parda em "Negra". Isso evita o bug que a
  função `aplicar_recorte1` de src/utils/pnadc_core.py tem (categoria não listada vira
  NaN silenciosamente) e mantém Amarela sempre explicitada. Quem consumir os dados e
  quiser o recorte "Negra" agregado soma Preta+Parda sob demanda.
- V2009 (idade) filtrado para >= 14 anos: as variáveis de mercado de trabalho
  (VD4001/VD4002) só existem para essa população, e as faixas etárias do escopo
  também começam em 14.
- Renda (desde a Onda 1, 13/10/2026): VD4016 (habitual) e VD4017 (efetivo) do TRABALHO
  PRINCIPAL, só na população de referência — ocupados de 18+ com VD4016 > 0
  (`src/utils/populacao.py`). Antes era VD4019/VD4020 (todos os trabalhos) para 14+; esse
  recorte segue disponível como `renda_todos_trabalhos_*`. Saem tanto em valores NOMINAIS (R$ correntes do próprio
  trimestre) quanto REAIS (deflacionados pelo deflator oficial do IBGE — ver
  `src/ingestion/baixar_deflator.py` — a preços do trimestre de referência mais
  recente, hoje 2026 T2). Use as colunas `_real` para qualquer comparação entre
  trimestres diferentes; as `_nominal` só valem para comparar dentro do mesmo
  trimestre.

Uso:
    python -m src.processing.agregacoes_pnadc
"""
from dataclasses import dataclass
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.inference import precisao
from src.inference.saida import salvar_com_inferencia, salvar_tabela
from src.utils import pnadc_core
from src.utils import populacao as pop

# Inferência que NÃO passa pelo EP corrigido no B1 (12/10/2026) — registrada no _meta.json.
SE_METODO_WLS_CLUSTER = "wls_statsmodels_cluster_upa"  # Oaxaca-Blinder (coeficiente restrito)

REPO_ROOT = Path(__file__).resolve().parents[2]
# Extrato v2 desde a Onda 1 (13/10/2026): mesmas linhas do v1 e colunas a mais (V4039, V3002…).
PARQUET_GLOB = str(REPO_ROOT / "data" / "raw" / "pnadc_extraido_v2" / "parquet" / "ano=*" / "trimestre=*" / "*.parquet")
DEFLATOR_PATH = str(REPO_ROOT / "data" / "processed" / "deflator_ibge.parquet")
OUTPUT_DIR = REPO_ROOT / "data" / "processed"

# (nivel_geografico, expressão SQL da coluna "geografia", filtro extra, group-by extra)
NIVEIS_GEOGRAFICOS = [
    ("brasil", "'Brasil'", "TRUE", None),
    ("regiao", "regiao", "TRUE", "regiao"),
    ("uf", "UF", "TRUE", "UF"),
    ("sp_capital_interior", "localizacao", "UF = '35'", "localizacao"),
    ("rm_sp", "CASE WHEN Capital IS NOT NULL THEN 'RM São Paulo - Capital' "
              "ELSE 'RM São Paulo - Demais municípios' END",
     "RM_RIDE = '35'", "CASE WHEN Capital IS NOT NULL THEN 'RM São Paulo - Capital' "
                        "ELSE 'RM São Paulo - Demais municípios' END"),
]

CRIAR_BASE = f"""
CREATE TEMP TABLE base AS
    SELECT
        m.ano, m.trimestre,
        m.UF,
        CASE m.UF
            WHEN '11' THEN 'Norte' WHEN '12' THEN 'Norte' WHEN '13' THEN 'Norte'
            WHEN '14' THEN 'Norte' WHEN '15' THEN 'Norte' WHEN '16' THEN 'Norte'
            WHEN '17' THEN 'Norte'
            WHEN '21' THEN 'Nordeste' WHEN '22' THEN 'Nordeste' WHEN '23' THEN 'Nordeste'
            WHEN '24' THEN 'Nordeste' WHEN '25' THEN 'Nordeste' WHEN '26' THEN 'Nordeste'
            WHEN '27' THEN 'Nordeste' WHEN '28' THEN 'Nordeste' WHEN '29' THEN 'Nordeste'
            WHEN '31' THEN 'Sudeste' WHEN '32' THEN 'Sudeste' WHEN '33' THEN 'Sudeste'
            WHEN '35' THEN 'Sudeste'
            WHEN '41' THEN 'Sul' WHEN '42' THEN 'Sul' WHEN '43' THEN 'Sul'
            WHEN '50' THEN 'Centro-Oeste' WHEN '51' THEN 'Centro-Oeste'
            WHEN '52' THEN 'Centro-Oeste' WHEN '53' THEN 'Centro-Oeste'
        END AS regiao,
        CASE WHEN m.Capital IS NOT NULL THEN 'Capital' ELSE 'Interior' END AS localizacao,
        m.Capital, m.RM_RIDE,
        CASE m.V2010
            WHEN '1' THEN 'Branca' WHEN '2' THEN 'Preta' WHEN '3' THEN 'Amarela'
            WHEN '4' THEN 'Parda' WHEN '5' THEN 'Indígena' WHEN '9' THEN 'Ignorado'
        END AS raca_cor,
        CASE m.V2007 WHEN '1' THEN 'Homem' WHEN '2' THEN 'Mulher' END AS sexo,
        CASE
            WHEN m.V2009 BETWEEN 14 AND 17 THEN '14-17'
            WHEN m.V2009 BETWEEN 18 AND 24 THEN '18-24'
            WHEN m.V2009 BETWEEN 25 AND 39 THEN '25-39'
            WHEN m.V2009 BETWEEN 40 AND 59 THEN '40-59'
            WHEN m.V2009 >= 60 THEN '60+'
        END AS faixa_etaria,
        -- Geração: ano de nascimento APROXIMADO (ano da pesquisa - idade, sem levar em
        -- conta mês de nascimento x mês de entrevista — pode errar por 1 ano perto de
        -- cada fronteira). A PNAD Contínua é um corte transversal repetido, não um
        -- painel longitudinal de décadas — "pessoas de 14-17 anos" em trimestres
        -- diferentes são pessoas DIFERENTES chegando nessa idade, não as mesmas
        -- envelhecendo. Geração agrupa por ano de NASCIMENTO (coorte sintética/pseudo-
        -- painel, método de Deaton 1985) — isso sim segue aproximadamente o mesmo grupo
        -- de pessoas ao longo do tempo, envelhecendo dentro da janela 2012-2026.
        CASE
            WHEN (m.ano - m.V2009) < 1946 THEN 'Geração Silenciosa (antes de 1946)'
            WHEN (m.ano - m.V2009) BETWEEN 1946 AND 1964 THEN 'Baby Boomer (1946-1964)'
            WHEN (m.ano - m.V2009) BETWEEN 1965 AND 1980 THEN 'Geração X (1965-1980)'
            WHEN (m.ano - m.V2009) BETWEEN 1981 AND 1996 THEN 'Millennial (1981-1996)'
            WHEN (m.ano - m.V2009) BETWEEN 1997 AND 2012 THEN 'Geração Z (1997-2012)'
            ELSE 'Geração Alpha (2013+)'
        END AS geracao,
        CASE m.VD3004
            WHEN '1' THEN 'Sem instrução e menos de 1 ano de estudo'
            WHEN '2' THEN 'Fundamental incompleto ou equivalente'
            WHEN '3' THEN 'Fundamental completo ou equivalente'
            WHEN '4' THEN 'Médio incompleto ou equivalente'
            WHEN '5' THEN 'Médio completo ou equivalente'
            WHEN '6' THEN 'Superior incompleto ou equivalente'
            WHEN '7' THEN 'Superior completo'
        END AS nivel_instrucao,
        m.VD4001 AS forca_trabalho,      -- '1' = na força de trabalho, '2' = fora
        m.VD4002 AS condicao_ocupacao,   -- '1' = ocupada, '2' = desocupada
        CASE m.VD4011
            WHEN '01' THEN 'Diretores e gerentes'
            WHEN '02' THEN 'Profissionais das ciências e intelectuais'
            WHEN '03' THEN 'Técnicos e profissionais de nível médio'
            WHEN '04' THEN 'Trabalhadores de apoio administrativo'
            WHEN '05' THEN 'Trabalhadores dos serviços, vendedores do comércio'
            WHEN '06' THEN 'Trabalhadores agropecuários, florestais, da caça e pesca'
            WHEN '07' THEN 'Trabalhadores da construção, artes mecânicas e ofícios'
            WHEN '08' THEN 'Operadores de instalações e máquinas e montadores'
            WHEN '09' THEN 'Ocupações elementares'
            WHEN '10' THEN 'Forças armadas, policiais e bombeiros militares'
            WHEN '11' THEN 'Ocupações maldefinidas'
        END AS grupamento_ocupacional,
        -- deflator do IBGE: MULTIPLICA o nominal para trazer a preços do trimestre
        -- de referência (ver src/ingestion/baixar_deflator.py) — não divide.
{pop.sql_colunas_renda_tabelas()}
{pop.sql_colunas_criar_base()}
        -- carteira assinada (CLT): só definida p/ empregados privados, domésticos e
        -- públicos (VD4009 01–06); NULL p/ militar/estatutário (07: vínculo protegido, mas
        -- não é CLT — até 13/10/2026 contava como TRUE; R19/decisão do Ponto de parada 3),
        -- empregador, conta-própria e familiar auxiliar (o conceito não se aplica).
        -- VD4009 tem 10 categorias e vem ZERO-PADDED ('01'..'10' — mesmo padrão de
        -- VD4011) — checado direto no parquet bruto (values_counts) depois de um bug
        -- em que '1'/'2' sem padding não batia com nada e dava NULL silencioso.
        CASE m.VD4009
            WHEN '01' THEN TRUE WHEN '03' THEN TRUE WHEN '05' THEN TRUE
            WHEN '02' THEN FALSE WHEN '04' THEN FALSE WHEN '06' THEN FALSE
        END AS tem_carteira_assinada,
        -- vínculo do trabalho principal (VD4009; códigos conferidos no dicionário do IBGE)
        CASE m.VD4009
            WHEN '01' THEN 'CLT' WHEN '03' THEN 'CLT' WHEN '05' THEN 'CLT'
            WHEN '02' THEN 'Sem carteira' WHEN '04' THEN 'Sem carteira' WHEN '06' THEN 'Sem carteira'
            WHEN '07' THEN 'Estatutário/militar' WHEN '08' THEN 'Empregador'
            WHEN '09' THEN 'Conta própria' WHEN '10' THEN 'Familiar auxiliar'
        END AS vinculo_trabalho,
        -- setor de trabalho: Público = empregado público (c/ ou s/ carteira) + militar/
        -- estatutário; Privado = empregado privado/doméstico (c/ ou s/ carteira); NULL
        -- p/ empregador, conta-própria e familiar auxiliar (não é "público" nem
        -- "privado" no sentido de posição assalariada).
        CASE m.VD4009
            WHEN '05' THEN 'Público' WHEN '06' THEN 'Público' WHEN '07' THEN 'Público'
            WHEN '01' THEN 'Privado' WHEN '02' THEN 'Privado'
            WHEN '03' THEN 'Privado' WHEN '04' THEN 'Privado'
        END AS setor_trabalho,
        CASE m.VD4012 WHEN '1' THEN TRUE WHEN '2' THEN FALSE END AS contribui_previdencia,
        -- VD4010 tem 12 categorias e vem ZERO-PADDED ('01'..'12') — checado direto no
        -- parquet bruto antes de usar, mesmo padrão de bug já visto em VD4009/VD4011.
        CASE m.VD4010
            WHEN '01' THEN 'Agropecuária, produção florestal, pesca e aquicultura'
            WHEN '02' THEN 'Indústria geral'
            WHEN '03' THEN 'Construção'
            WHEN '04' THEN 'Comércio, reparação de veículos'
            WHEN '05' THEN 'Transporte, armazenagem e correio'
            WHEN '06' THEN 'Alojamento e alimentação'
            WHEN '07' THEN 'Informação, comunicação, financeiro, imobiliário e profissional'
            WHEN '08' THEN 'Administração pública, defesa e seguridade social'
            WHEN '09' THEN 'Educação, saúde humana e serviços sociais'
            WHEN '10' THEN 'Outros serviços'
            WHEN '11' THEN 'Serviços domésticos'
            WHEN '12' THEN 'Atividades mal definidas'
        END AS setor_atividade,
        CASE m.V3001 WHEN '1' THEN TRUE WHEN '2' THEN FALSE END AS alfabetizado,
        -- só definida p/ quem está FORA da força de trabalho (m.VD4001='2')
        CASE m.VD4003 WHEN '1' THEN TRUE WHEN '2' THEN FALSE END AS forca_trabalho_potencial,
        -- só existe o código '1' (demais = não aplicável, já NULL)
        CASE m.VD4005 WHEN '1' THEN TRUE END AS desalentado,
        m.VD4031 AS horas_habituais_todos_trabalhos,
        m.VD4035 AS horas_efetivas_todos_trabalhos,
        -- horas habituais do trabalho principal (V4039, extrato v2), só na população de
        -- referência: denominador da renda por hora desde a Onda 1 (renda e horas do MESMO trabalho)
        CASE WHEN {pop.REFERENCIA.sql("m")} THEN m.V4039 END AS horas_trabalho_principal,
        CASE WHEN {pop.REFERENCIA_14MAIS.sql("m")} THEN m.V4039 END AS horas_trabalho_principal_14mais,
        m.V1028 AS peso,
        -- UPA (Unidade Primária de Amostragem, conglomerado do desenho amostral da PNAD
        -- Contínua) — usada só como cluster de erro-padrão robusto (ver
        -- pnadc_core.decomposicao_oaxaca_blinder e erro_padrao_cluster_bootstrap), nunca
        -- como dimensão de agregação.
        m.UPA AS upa,
        -- Estrato do desenho amostral: junto com a UPA, define a variância design-based
        -- (src/inference/variancia.py; correção E1 de 12/10/2026). Nunca é dimensão de agregação.
        m.Estrato AS estrato,
        -- V1008 (número de seleção do domicílio dentro da UPA), V1016 (número da
        -- entrevista/visita, 1 a 5) e V2003 (número de ordem da pessoa dentro do
        -- domicílio) — chave de ligação do painel rotativo real (ver
        -- gerar_transicoes_painel): (upa, v1008, v2003) identifica o MESMO domicílio +
        -- número de ordem entre trimestres, mas só é a MESMA PESSOA quando v1016 avança
        -- exatamente +1 entre trimestres calendário consecutivos dentro do mesmo ciclo
        -- de 5 visitas (checado empiricamente: UPA/V1008 são reaproveitados por um NOVO
        -- domicílio assim que o ciclo de 5 visitas anterior termina, então v1016=1 de um
        -- ciclo novo nunca "encaixa" como v1016_anterior+1 de um ciclo antigo que tenha
        -- terminado em v1016=5). V2009 (idade) guardada de novo aqui, sem faixa, como
        -- checagem adicional de que é a mesma pessoa (idade não pode cair nem saltar
        -- mais de 1 ano entre trimestres consecutivos).
        m.V1008 AS v1008, m.V1016 AS v1016, m.V2003 AS v2003, m.V2009 AS idade,
        -- V1022 (situação do domicílio) e V1023 (tipo de área) — extraídas desde o
        -- início mas nunca decodificadas neste projeto até agora. V1023 é mais fino
        -- que Capital/RM_RIDE já usados (separa RIDE de RM, e "resto da UF" de
        -- "capital"), mas os dois cobrem geografias parecidas — usar `area` (Urbana/
        -- Rural) como a adição realmente nova; `tipo_area` fica disponível pra quem
        -- quiser cruzar, sem virar dimensão de agregação padrão do projeto.
        CASE m.V1022 WHEN '1' THEN 'Urbana' WHEN '2' THEN 'Rural' END AS area,
        CASE m.V1023
            WHEN '1' THEN 'Capital'
            WHEN '2' THEN 'Região Metropolitana (exceto capital)'
            WHEN '3' THEN 'RIDE (exceto capital)'
            WHEN '4' THEN 'Resto da UF'
        END AS tipo_area
    FROM read_parquet('{PARQUET_GLOB}', hive_partitioning = 1) AS m
    LEFT JOIN read_parquet('{DEFLATOR_PATH}') AS d
        ON m.ano = d.ano AND m.trimestre = d.trimestre AND m.UF = d.UF
    WHERE m.V2009 >= 14
"""


def _agregar_por_geografia(
    con: duckdb.DuckDBPyConnection, select_agregado: str, group_by_extra: str = "",
    incluir_faixa_etaria: bool = True,
) -> pd.DataFrame:
    """Roda uma query por nível geográfico (5 no total) e concatena os resultados.

    Rodar os 5 níveis como UNION ALL numa única query fazia o DuckDB (nesta
    versão/setup) travar por vários minutos, mesmo cada bloco isolado levando
    poucos segundos — 5 execuções separadas + concat em pandas é bem mais rápido
    e robusto na prática (ver docs/PLANO.md).

    `incluir_faixa_etaria=False` colapsa (pondera) essa dimensão em vez de
    agrupar por ela — precisa bater com o que `select_agregado` de fato lista,
    senão a query agrupa por uma coluna que não aparece no SELECT e devolve
    linhas "duplicadas" nas colunas visíveis (uma por faixa etária escondida).
    """
    partes = []
    for nivel, geografia_expr, filtro, group_extra in NIVEIS_GEOGRAFICOS:
        group_cols = "ano, trimestre, raca_cor, sexo"
        if incluir_faixa_etaria:
            group_cols += ", faixa_etaria"
        if group_extra:
            group_cols = f"{group_extra}, {group_cols}"
        if group_by_extra:
            group_cols = f"{group_cols}, {group_by_extra}"
        query = f"""
    SELECT '{nivel}' AS nivel_geografico, {geografia_expr} AS geografia,
           {select_agregado}
    FROM base
    WHERE {filtro}
    GROUP BY {group_cols}"""
        partes.append(con.execute(query).df())
    return pd.concat(partes, ignore_index=True)


# --------------------------------------------------------------------------------------- #
# Precisão e regra de supressão das tabelas de nível (R8; Ponto de parada 3, 13/10/2026)
# --------------------------------------------------------------------------------------- #
@dataclass(frozen=True)
class IndicadorPrecisao:
    """Um indicador publicado numa tabela de nível. `y_sql` é a variável da média/proporção
    (None ⇒ total ponderado, ex.: população); `dominio_sql` é o DENOMINADOR (quem entra no
    cálculo). Gera as colunas `n_<nome>`, `cv_<nome>` e `publicavel_<nome>`."""
    nome: str
    y_sql: str | None
    dominio_sql: str


def _bool_sql(expr: str) -> str:
    return f"CASE WHEN {expr} THEN 1.0 ELSE 0.0 END"


IND_RENDA = IndicadorPrecisao("renda", "renda_habitual_real", "renda_habitual_real IS NOT NULL")
IND_RENDA_EFETIVA = IndicadorPrecisao("renda_efetiva", "renda_efetiva_real", "renda_efetiva_real IS NOT NULL")
# Tabelas com dimensão de faixa etária guardam também a faixa 14–17 (ocupados 14+ com renda do
# trabalho principal > 0); as análises (gráficos, hiatos, decomposições) usam só 18+.
IND_RENDA_14 = IndicadorPrecisao("renda", "renda_14mais_habitual_real", "renda_14mais_habitual_real IS NOT NULL")
IND_RENDA_EFETIVA_14 = IndicadorPrecisao("renda_efetiva", "renda_14mais_efetiva_real",
                                         "renda_14mais_efetiva_real IS NOT NULL")
# Indicadores das tabelas de nível como constantes de módulo (Fase 8, 8.2 i: refatoração pura, para
# `precisao_graficos` usar exatamente os mesmos objetos; antes eram definidos dentro de cada gerar_*).
IND_CARTEIRA = IndicadorPrecisao("carteira", _bool_sql("tem_carteira_assinada"), "tem_carteira_assinada IS NOT NULL")
IND_ESTATUTARIO_MILITAR = IndicadorPrecisao("estatutario_militar", _bool_sql("vinculo_trabalho = 'Estatutário/militar'"),
                                            "vinculo_trabalho IN ('CLT', 'Sem carteira', 'Estatutário/militar')")
IND_PREVIDENCIA = IndicadorPrecisao("previdencia", _bool_sql("contribui_previdencia"), "contribui_previdencia IS NOT NULL")
IND_HORAS = IndicadorPrecisao("horas", "horas_trabalho_principal_14mais", "horas_trabalho_principal_14mais IS NOT NULL")
IND_RENDA_HORA = IndicadorPrecisao("renda_hora", "renda_14mais_habitual_real / (horas_trabalho_principal_14mais * 4.345)",
                                   "renda_14mais_habitual_real IS NOT NULL AND horas_trabalho_principal_14mais > 0")
IND_ALFABETIZADO = IndicadorPrecisao("alfabetizado", _bool_sql("alfabetizado"), "alfabetizado IS NOT NULL")
IND_DESALENTO = IndicadorPrecisao("desalento", _bool_sql("COALESCE(desalentado, FALSE)"), "forca_trabalho = '2'")
IND_FORCA_POTENCIAL = IndicadorPrecisao("forca_potencial", _bool_sql("forca_trabalho_potencial"),
                                        "forca_trabalho_potencial IS NOT NULL")
IND_SOBREQUALIFICADO = IndicadorPrecisao("sobrequalificado", _bool_sql("grupamento_ocupacional = 'Ocupações elementares'"),
                                         "nivel_instrucao = 'Superior completo' AND grupamento_ocupacional IS NOT NULL")
IND_POPULACAO = IndicadorPrecisao("populacao", None, "TRUE")
IND_DESOCUPACAO = IndicadorPrecisao("desocupacao", _bool_sql("condicao_ocupacao = '2'"), "forca_trabalho = '1'")
FILTRO_OCUPACAO_IDENTIFICADA = "grupamento_ocupacional IS NOT NULL"


def sql_ultimos_trimestres(n_trimestres: int) -> str:
    """Predicado dos últimos `n_trimestres` da base (tabelas que agrupam trimestres)."""
    return ("(ano, trimestre) IN (SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base "
            f"ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres}))")


NIVEL_BRASIL = [NIVEIS_GEOGRAFICOS[0]]
RACA_NEGRA_SQL = "CASE WHEN raca_cor IN ('Preta','Parda') THEN 'Negra' ELSE raca_cor END"


def _precisao_celulas(con: duckdb.DuckDBPyConnection, indicadores: list[IndicadorPrecisao],
                      chaves: dict[str, str], niveis=None, por_trimestre: bool = True,
                      filtro: str = "TRUE", trimestres_sql: str | None = None) -> pd.DataFrame:
    """n e CV design-based de cada indicador por célula, sem trazer o microdado ao pandas:
    o DuckDB soma Σw·y, Σw e n por (célula, estrato, UPA) e `precisao.cv_de_totais_upa`
    combina pela fórmula de `variancia_linearizada` (domínio = célula; universo = todas as
    pessoas da base no trimestre, ou nos trimestres agrupados quando `por_trimestre=False`).

    chaves: {nome da coluna na saída: expressão SQL} (além de geografia e ano/trimestre).
    niveis: subconjunto de NIVEIS_GEOGRAFICOS (padrão: todos). trimestres_sql: predicado que
    restringe os trimestres (tabelas agrupadas). Devolve nivel_geografico, geografia,
    [ano, trimestre], chaves, n_<ind>, cv_<ind>."""
    niveis = NIVEIS_GEOGRAFICOS if niveis is None else niveis
    periodo = trimestres_sql or "TRUE"
    if por_trimestre:
        periodos = [(int(a), int(t)) for a, t in con.execute(
            f"SELECT DISTINCT ano, trimestre FROM base WHERE {periodo} ORDER BY 1, 2").fetchall()]
    else:
        periodos = [None]
    sel_chaves = ", ".join(f"{expr} AS {nome}" for nome, expr in chaves.items())
    agregados = ", ".join(
        (f"SUM(peso * ({ind.y_sql})) FILTER (WHERE {ind.dominio_sql}) AS A_{i}, " if ind.y_sql else "")
        + f"SUM(peso) FILTER (WHERE {ind.dominio_sql}) AS B_{i}, "
        + f"SUM(peso * peso) FILTER (WHERE {ind.dominio_sql}) AS B2_{i}, "
        + f"COUNT(*) FILTER (WHERE {ind.dominio_sql}) AS n_{i}"
        for i, ind in enumerate(indicadores))
    partes = []
    for per in periodos:
        cond_per = f"ano = {per[0]} AND trimestre = {per[1]}" if per else periodo
        n_h = con.execute(f"""SELECT estrato, COUNT(DISTINCT upa) AS n_h FROM base
                              WHERE {cond_per} GROUP BY estrato""").df()
        for nivel, geo_expr, filtro_geo, _ in niveis:
            tot = con.execute(f"""
                SELECT {geo_expr} AS geografia, {sel_chaves}, estrato, upa, {agregados}
                FROM base WHERE {cond_per} AND {filtro_geo} AND {filtro}
                GROUP BY ALL""").df()
            if tot.empty:
                continue
            cel_chaves = ["geografia", *chaves]
            res = None
            for i, ind in enumerate(indicadores):
                t = tot[tot[f"n_{i}"] > 0].rename(columns={f"B_{i}": "B", f"B2_{i}": "B2", f"n_{i}": "n"})
                if ind.y_sql:
                    t = t.rename(columns={f"A_{i}": "A"})
                r = precisao.cv_de_totais_upa(t, cel_chaves, n_h, tipo="media" if ind.y_sql else "total")
                r = r[[*cel_chaves, "n", "n_kish", "cv", "peso"]].rename(
                    columns={"n": f"n_{ind.nome}", "n_kish": f"n_kish_{ind.nome}", "cv": f"cv_{ind.nome}",
                             "peso": f"peso_{ind.nome}"})
                res = r if res is None else res.merge(r, on=cel_chaves, how="outer")
            res.insert(0, "nivel_geografico", nivel)
            if per:
                res["ano"], res["trimestre"] = per
            partes.append(res)
    return pd.concat(partes, ignore_index=True)


def _anexar_precisao(df: pd.DataFrame, prec: pd.DataFrame, indicadores: list[IndicadorPrecisao]) -> pd.DataFrame:
    """Junta n/cv/peso à tabela e aplica a regra (`precisao.publicavel`). `peso_<ind>` (Σ pesos
    no denominador do indicador) é o peso para combinar células — NÃO `populacao_estimada`, que
    conta a célula inteira (quem não entra no indicador também). `publicavel` (sem
    sufixo) é o do PRIMEIRO indicador da lista, o principal da tabela. Célula sem ninguém
    no denominador: n = 0, CV indefinido, não publicável. A regra usa o n efetivo de Kish
    (R8.3.8). Nenhum valor é apagado."""
    chaves = [c for c in prec.columns if c in df.columns and not c.startswith(("n_", "cv_", "peso_"))]
    for c in ("ano", "trimestre"):
        if c in chaves:
            prec[c] = prec[c].astype(df[c].dtype)
    out = df.merge(prec, on=chaves, how="left", validate="one_to_one")
    for ind in indicadores:
        out[f"n_{ind.nome}"] = out[f"n_{ind.nome}"].fillna(0).astype("int64")
        out[f"n_kish_{ind.nome}"] = out[f"n_kish_{ind.nome}"].fillna(0.0)
        out[f"peso_{ind.nome}"] = out[f"peso_{ind.nome}"].fillna(0.0)
        out[f"publicavel_{ind.nome}"] = precisao.publicavel(out[f"n_kish_{ind.nome}"], out[f"cv_{ind.nome}"])
    out["publicavel"] = out[f"publicavel_{indicadores[0].nome}"]
    return out


def _chaves(*nomes: str, **exprs: str) -> dict[str, str]:
    return {**{n: n for n in nomes}, **exprs}


def _slug(grupo: str) -> str:
    return grupo.lower().replace("í", "i")


def _supressao_hiato(linha: pd.Series, grupo: str, referencia: str) -> dict:
    """Colunas da regra de supressão (R8.3.8) para uma linha de hiato de
    `tabela_hiatos_significancia`: n_kish dos dois grupos, CV da razão das médias e `publicavel`."""
    return {f"n_kish_{_slug(grupo)}": linha["n_kish"], f"n_kish_{_slug(referencia)}": linha["n_kish_referencia"],
            "cv_razao": linha["cv_razao"], "publicavel": bool(linha["publicavel"])}


def gerar_renda(con: duckdb.DuckDBPyConnection) -> None:
    select_agregado = """
           ano, trimestre, raca_cor, sexo, faixa_etaria,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(renda_14mais_habitual_nominal * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_14mais_habitual_nominal IS NOT NULL), 0)
               AS renda_habitual_nominal_media,
           SUM(renda_14mais_efetiva_nominal * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_14mais_efetiva_nominal IS NOT NULL), 0)
               AS renda_efetiva_nominal_media,
           SUM(renda_14mais_habitual_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_14mais_habitual_real IS NOT NULL), 0)
               AS renda_habitual_real_media,
           SUM(renda_14mais_efetiva_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_14mais_efetiva_real IS NOT NULL), 0)
               AS renda_efetiva_real_media"""
    df = _agregar_por_geografia(con, select_agregado)
    inds = [IND_RENDA_14, IND_RENDA_EFETIVA_14]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria")), inds)
    destino = OUTPUT_DIR / "renda.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"renda.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_renda_por_escolaridade(con: duckdb.DuckDBPyConnection) -> None:
    """Cruza renda com nível de instrução — não existe em renda.parquet (que só tem
    faixa_etaria) nem em escolaridade.parquet (que não tem valores de renda)."""
    select_agregado = """
           ano, trimestre, raca_cor, sexo, nivel_instrucao,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(renda_habitual_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_habitual_real IS NOT NULL), 0)
               AS renda_habitual_real_media,
           SUM(renda_efetiva_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_efetiva_real IS NOT NULL), 0)
               AS renda_efetiva_real_media"""
    df = _agregar_por_geografia(
        con, select_agregado, group_by_extra="nivel_instrucao", incluir_faixa_etaria=False
    )
    df = df[df["nivel_instrucao"].notna()]
    inds = [IND_RENDA, IND_RENDA_EFETIVA]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "nivel_instrucao")), inds)
    destino = OUTPUT_DIR / "renda_por_escolaridade.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"renda_por_escolaridade.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_renda_por_geracao(con: duckdb.DuckDBPyConnection) -> None:
    """Cruza renda com geração (coorte de nascimento sintética — ver comentário em
    CRIAR_BASE). Resolve o viés de "não são as mesmas pessoas" da faixa etária: aqui
    cada geração é (aproximadamente) o MESMO grupo de pessoas nascidas numa janela,
    acompanhado envelhecendo dentro da janela de observação 2012-2026."""
    select_agregado = """
           ano, trimestre, raca_cor, sexo, geracao,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(renda_habitual_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_habitual_real IS NOT NULL), 0)
               AS renda_habitual_real_media"""
    df = _agregar_por_geografia(
        con, select_agregado, group_by_extra="geracao", incluir_faixa_etaria=False
    )
    inds = [IND_RENDA]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "geracao")), inds)
    destino = OUTPUT_DIR / "renda_por_geracao.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"renda_por_geracao.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_hiato_por_geracao(con: duckdb.DuckDBPyConnection) -> None:
    """Hiato Branca vs. Negra, trimestre a trimestre, DENTRO de cada geração — mesmo
    método de `gerar_hiato_racial` (Welch via microdados), mas mantendo a coorte de
    nascimento fixa em vez de misturar coortes diferentes que passam pela mesma faixa
    etária em anos diferentes. Só gerações com amostra suficiente em quase todos os 58
    trimestres entram (Baby Boomer, Geração X, Millennial, Geração Z — todas têm alguma
    parte da coorte com 14+ anos ao longo de toda a janela 2012-2026); Geração
    Silenciosa e Alpha ficam de fora por amostra residual/inexistente."""
    geracoes_com_amostra = [
        "Baby Boomer (1946-1964)", "Geração X (1965-1980)",
        "Millennial (1981-1996)", "Geração Z (1997-2012)",
    ]
    combinacoes = con.execute(f"""
        SELECT DISTINCT ano, trimestre, geracao FROM base
        WHERE geracao IN ({', '.join(f"'{g}'" for g in geracoes_com_amostra)})
        ORDER BY ano, trimestre, geracao
    """).df()

    resultados = []
    for _, row in combinacoes.iterrows():
        ano, trimestre, geracao = int(row["ano"]), int(row["trimestre"]), row["geracao"]
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre} AND geracao = '{geracao}'
              AND raca_cor IN ('Branca', 'Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_habitual_real", "raca_cor", grupo_referencia="Negra", peso="peso", upa="upa", estrato="estrato"
        )
        if "Branca" not in tabela.index:
            continue
        linha_branca = tabela.loc["Branca"]
        media_negra = tabela.loc["Negra", "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre, "geracao": geracao,
            "renda_media_branca": linha_branca["media"], "renda_media_negra": media_negra,
            "hiato_absoluto": linha_branca["hiato_media"],
            "hiato_percentual": 100 * linha_branca["hiato_media"] / media_negra if media_negra else None,
            "p_valor": linha_branca["p_valor"], "significativo": linha_branca["significativo"],
            **_supressao_hiato(linha_branca, "Branca", "Negra"),
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "hiato_por_geracao.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    print(f"hiato_por_geracao.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_decomposicao_hiato_ocupacional(con: duckdb.DuckDBPyConnection, n_trimestres: int = 8) -> None:
    """Decompõe o hiato de renda Branca vs. Negra: quanto sobra depois de controlar por
    faixa etária, depois + escolaridade, depois + ocupação (VD4011/grupamento_ocupacional)?

    Método: padronização direta. Pra cada conjunto de variáveis de controle, calcula a
    média ponderada de Branca e de Negra DENTRO de cada célula (ex.: faixa etária x
    escolaridade x ocupação), descarta células com amostra insuficiente de qualquer um dos
    dois grupos, e agrega de volta usando a distribuição de Negra nas células como peso —
    ou seja, "se Branca tivesse a mesma distribuição de idade/escolaridade/ocupação que
    Negra tem hoje, qual seria a média de Branca?". A diferença entre essa média ajustada e
    a média real de Negra é o hiato que control ainda não explica.

    Só entram pessoas OCUPADAS com ocupação identificada (grupamento_ocupacional não nulo)
    — é o universo em que a pergunta "mesma ocupação, ainda assim ganha menos?" faz sentido.
    Pool de `n_trimestres` mais recentes (não só o último) porque abrir por ocupação deixa
    as células menores.
    """
    micro = con.execute(f"""
        SELECT raca_cor, faixa_etaria, nivel_instrucao, grupamento_ocupacional,
               renda_habitual_real, peso, upa, estrato
        FROM base
        WHERE raca_cor IN ('Branca', 'Preta', 'Parda')
          AND grupamento_ocupacional IS NOT NULL
          AND renda_habitual_real IS NOT NULL
          AND (ano, trimestre) IN (
              SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres})
          )
    """).df()
    micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})

    def media_pond(df, col="renda_habitual_real"):
        return (df[col] * df["peso"]).sum() / df["peso"].sum()

    def gap_padronizado(controles: list[str], n_minimo: int = 30) -> dict:
        if not controles:
            b = micro[micro["raca_cor"] == "Branca"]
            n = micro[micro["raca_cor"] == "Negra"]
            return {
                "controles": "nenhum (hiato bruto)",
                "media_branca_ajustada": media_pond(b),
                "media_negra": media_pond(n),
                "n_branca": len(b), "n_negra": len(n),
                "pct_amostra_negra_incluida": 100.0,
            }

        # Acumula Branca e Negra célula a célula, na mesma passada — só entram células
        # (combinações de `controles`) com amostra mínima dos DOIS grupos.
        soma_pond_branca = soma_peso_negra = soma_pond_negra = 0.0
        n_branca_total = n_negra_total = n_negra_incluida = 0
        for _, grupo in micro.groupby(controles, observed=True):
            gb = grupo[grupo["raca_cor"] == "Branca"]
            gn = grupo[grupo["raca_cor"] == "Negra"]
            n_branca_total += len(gb)
            n_negra_total += len(gn)
            if len(gb) < n_minimo or len(gn) < n_minimo:
                continue
            peso_negra_cel = gn["peso"].sum()
            soma_pond_branca += media_pond(gb) * peso_negra_cel
            soma_pond_negra += (gn["renda_habitual_real"] * gn["peso"]).sum()
            soma_peso_negra += peso_negra_cel
            n_negra_incluida += len(gn)

        return {
            "controles": " + ".join(controles),
            "media_branca_ajustada": soma_pond_branca / soma_peso_negra if soma_peso_negra else None,
            "media_negra": soma_pond_negra / soma_peso_negra if soma_peso_negra else None,
            "n_branca": n_branca_total, "n_negra": n_negra_total,
            "pct_amostra_negra_incluida": 100 * n_negra_incluida / n_negra_total if n_negra_total else 0,
        }

    resultados = []
    # a lista progressiva (nenhum -> +idade -> +escolaridade -> +ocupação) conta uma
    # história de acumulação; "só ocupação" no final é uma comparação ISOLADA à parte
    # (sem idade/escolaridade já controladas) — responde direto "quanto ocupação
    # SOZINHA explica do hiato?", sem misturar com o que idade/escolaridade já
    # explicavam antes dela entrar na conta.
    for controles in [[], ["faixa_etaria"], ["faixa_etaria", "nivel_instrucao"],
                       ["faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"],
                       ["grupamento_ocupacional"]]:
        r = gap_padronizado(controles)
        if r["media_branca_ajustada"] is not None and r["media_negra"] is not None:
            r["hiato_absoluto"] = r["media_branca_ajustada"] - r["media_negra"]
            r["hiato_percentual"] = 100 * r["hiato_absoluto"] / r["media_negra"]
        resultados.append(r)

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "decomposicao_hiato_ocupacional.parquet"
    salvar_tabela(df, destino)
    print(f"decomposicao_hiato_ocupacional.parquet: {len(df)} linhas (controles progressivos)", flush=True)
    print(df[["controles", "hiato_absoluto", "hiato_percentual", "pct_amostra_negra_incluida"]].to_string(index=False), flush=True)


def gerar_decomposicao_oaxaca_blinder(con: duckdb.DuckDBPyConnection, n_trimestres: int = 8) -> None:
    """Versão com teste de significância formal da decomposição do hiato Branca-Negra:
    Oaxaca-Blinder (ver `pnadc_core.decomposicao_oaxaca_blinder`) em log(renda), com os
    mesmos controles progressivos de `gerar_decomposicao_hiato_ocupacional` (que usa
    padronização direta em R$ — mantida por ser mais fácil de explicar em R$/%; esta é
    o complemento estatisticamente testado, com a divisão explícita em parcela
    "explicada" por composição vs. "não-explicada" por diferença de retorno às mesmas
    características).

    Também decompõe a RIF (Recentered Influence Function, Firpo-Fortin-Lemieux 2009) de
    P10/P50/P90 da renda, com o conjunto completo de controles — responde se o hiato
    residual é maior no topo ou na base da distribuição ("teto de vidro" vs. "piso
    pegajoso"). Mesmo universo de `gerar_decomposicao_hiato_ocupacional`: ocupados com
    ocupação identificada, últimos `n_trimestres` agrupados.
    """
    micro = con.execute(f"""
        SELECT raca_cor, faixa_etaria, nivel_instrucao, grupamento_ocupacional,
               renda_referencia_real, peso, upa
        FROM base
        WHERE raca_cor IN ('Branca', 'Preta', 'Parda')
          AND grupamento_ocupacional IS NOT NULL
          AND {pop.filtro_sql()}
          AND (ano, trimestre) IN (
              SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres})
          )
    """).df()
    micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
    micro["log_renda"] = np.log(micro["renda_referencia_real"])

    resultados = []
    # "grupamento_ocupacional" sozinho, no final, é uma comparação ISOLADA (sem idade/
    # escolaridade já controladas) — responde "quanto ocupação SOZINHA explica do
    # hiato, com teste de significância?", à parte da cadeia progressiva acima.
    for controles in [["faixa_etaria"], ["faixa_etaria", "nivel_instrucao"],
                       ["faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"],
                       ["grupamento_ocupacional"]]:
        r = pnadc_core.decomposicao_oaxaca_blinder(
            micro, "log_renda", controles, "peso", "raca_cor", "Branca", "Negra", cluster="upa"
        )
        r["controles"] = " + ".join(controles)
        r["ponto"] = "média"
        resultados.append(r)

    controles_completos = ["faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"]
    for quantil, rotulo in [(0.1, "p10"), (0.5, "p50"), (0.9, "p90")]:
        rif, _, _ = pnadc_core.rif_quantil(micro["log_renda"].values, micro["peso"].values, quantil)
        micro_rif = micro.copy()
        micro_rif["rif"] = rif
        r = pnadc_core.decomposicao_oaxaca_blinder(
            micro_rif, "rif", controles_completos, "peso", "raca_cor", "Branca", "Negra", cluster="upa"
        )
        r["controles"] = " + ".join(controles_completos)
        r["ponto"] = rotulo
        resultados.append(r)

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "decomposicao_oaxaca_blinder.parquet"
    salvar_tabela(df, destino, se_metodo=SE_METODO_WLS_CLUSTER)
    print(f"decomposicao_oaxaca_blinder.parquet: {len(df)} linhas", flush=True)
    print(df[["ponto", "controles", "pct_explicada", "pct_nao_explicada",
              "residuo_restrito_coef", "residuo_restrito_p_valor",
              "residuo_restrito_significativo"]].to_string(index=False), flush=True)


def gerar_decomposicao_oaxaca_blinder_indigena(con: duckdb.DuckDBPyConnection, n_trimestres: int = 8) -> None:
    """Mesmo método de `gerar_decomposicao_oaxaca_blinder` (Oaxaca-Blinder + RIF em
    log(renda), controles progressivos, erro-padrão clusterizado por UPA), mas Branca
    vs. Indígena em vez de Branca vs. Negra — parte do objetivo de tratar os três grupos
    raciais em pé de igualdade metodológica, não só Indígena como nota de rodapé em
    renda bruta.

    Amostra checada antes de escrever esta função: últimos 8 trimestres agrupados dão
    n≈8.550 pessoas indígenas ocupadas com ocupação identificada — de sobra pra uma
    regressão (o `n_minimo=30` só importa pro método de padronização direta por
    célula, não pra uma regressão OLS/WLS de tabela inteira). Mesmo `n_trimestres=8`
    já usado pra Preta/Parda, sem precisar agregar mais."""
    micro = con.execute(f"""
        SELECT raca_cor, faixa_etaria, nivel_instrucao, grupamento_ocupacional,
               renda_referencia_real, peso, upa
        FROM base
        WHERE raca_cor IN ('Branca', 'Indígena')
          AND grupamento_ocupacional IS NOT NULL
          AND {pop.filtro_sql()}
          AND (ano, trimestre) IN (
              SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres})
          )
    """).df()
    micro["log_renda"] = np.log(micro["renda_referencia_real"])

    resultados = []
    for controles in [["faixa_etaria"], ["faixa_etaria", "nivel_instrucao"],
                       ["faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"],
                       ["grupamento_ocupacional"]]:
        r = pnadc_core.decomposicao_oaxaca_blinder(
            micro, "log_renda", controles, "peso", "raca_cor", "Branca", "Indígena", cluster="upa"
        )
        r["controles"] = " + ".join(controles)
        r["ponto"] = "média"
        resultados.append(r)

    controles_completos = ["faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"]
    for quantil, rotulo in [(0.1, "p10"), (0.5, "p50"), (0.9, "p90")]:
        rif, _, _ = pnadc_core.rif_quantil(micro["log_renda"].values, micro["peso"].values, quantil)
        micro_rif = micro.copy()
        micro_rif["rif"] = rif
        r = pnadc_core.decomposicao_oaxaca_blinder(
            micro_rif, "rif", controles_completos, "peso", "raca_cor", "Branca", "Indígena", cluster="upa"
        )
        r["controles"] = " + ".join(controles_completos)
        r["ponto"] = rotulo
        resultados.append(r)

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "decomposicao_oaxaca_blinder_indigena.parquet"
    salvar_tabela(df, destino, se_metodo=SE_METODO_WLS_CLUSTER)
    print(f"decomposicao_oaxaca_blinder_indigena.parquet: {len(df)} linhas", flush=True)
    print(df[["ponto", "controles", "pct_explicada", "pct_nao_explicada",
              "residuo_restrito_coef", "residuo_restrito_p_valor",
              "residuo_restrito_significativo"]].to_string(index=False), flush=True)


def gerar_decomposicao_oaxaca_blinder_preta_parda(con: duckdb.DuckDBPyConnection, n_trimestres: int = 8) -> None:
    """Mesmo método de `gerar_decomposicao_oaxaca_blinder`, mas DENTRO da população
    negra: Preta vs. Parda. Nunca tinha sido decomposto — só existia o hiato bruto de
    média (`hiato_preta_parda.parquet`). Amostra enorme (centenas de milhares por
    trimestre pra cada grupo), nenhuma ressalva necessária.

    Convenção de sinal: `grupo_favorecido="Preta"`, `grupo_desfavorecido="Parda"` — os
    nomes do parâmetro são só rótulos (a decomposição não assume quem ganha mais), mas
    manter Preta como o lado "não-referência" faz `hiato_total` sair na MESMA direção
    (Preta - Parda) que `hiato_preta_parda.parquet` (`grupo_referencia="Parda"`), pra
    não haver duas convenções de sinal diferentes pro mesmo par de grupos."""
    micro = con.execute(f"""
        SELECT raca_cor, faixa_etaria, nivel_instrucao, grupamento_ocupacional,
               renda_referencia_real, peso, upa
        FROM base
        WHERE raca_cor IN ('Preta', 'Parda')
          AND grupamento_ocupacional IS NOT NULL
          AND {pop.filtro_sql()}
          AND (ano, trimestre) IN (
              SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres})
          )
    """).df()
    micro["log_renda"] = np.log(micro["renda_referencia_real"])

    resultados = []
    for controles in [["faixa_etaria"], ["faixa_etaria", "nivel_instrucao"],
                       ["faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"],
                       ["grupamento_ocupacional"]]:
        r = pnadc_core.decomposicao_oaxaca_blinder(
            micro, "log_renda", controles, "peso", "raca_cor", "Preta", "Parda", cluster="upa"
        )
        r["controles"] = " + ".join(controles)
        r["ponto"] = "média"
        resultados.append(r)

    controles_completos = ["faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"]
    for quantil, rotulo in [(0.1, "p10"), (0.5, "p50"), (0.9, "p90")]:
        rif, _, _ = pnadc_core.rif_quantil(micro["log_renda"].values, micro["peso"].values, quantil)
        micro_rif = micro.copy()
        micro_rif["rif"] = rif
        r = pnadc_core.decomposicao_oaxaca_blinder(
            micro_rif, "rif", controles_completos, "peso", "raca_cor", "Preta", "Parda", cluster="upa"
        )
        r["controles"] = " + ".join(controles_completos)
        r["ponto"] = rotulo
        resultados.append(r)

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "decomposicao_oaxaca_blinder_pretaparda.parquet"
    salvar_tabela(df, destino, se_metodo=SE_METODO_WLS_CLUSTER)
    print(f"decomposicao_oaxaca_blinder_pretaparda.parquet: {len(df)} linhas", flush=True)
    print(df[["ponto", "controles", "pct_explicada", "pct_nao_explicada",
              "residuo_restrito_coef", "residuo_restrito_p_valor",
              "residuo_restrito_significativo"]].to_string(index=False), flush=True)


QUARTIS = [("Q1 (25% que menos ganham)", 0.0, 0.25), ("Q2", 0.25, 0.50), ("Q3", 0.50, 0.75),
           ("Q4 (25% que mais ganham)", 0.75, 1.0)]


def _fatia_ponderada(grupo: pd.DataFrame, q_inf: float, q_sup: float,
                     coluna: str = "renda_habitual_real") -> pd.DataFrame:
    """Linhas de `grupo` na fatia [q_inf, q_sup] da distribuição ponderada de `coluna`, com
    `peso` trocado pelo peso EFETIVO na fatia (peso × fração; `pnadc_core.fracao_na_fatia`).
    Quem está empatado no limiar entra com parte do peso, e a fatia soma exatamente
    (q_sup − q_inf) do peso do grupo (R9; decisão de 13/10/2026). Contagens de linhas (`n_*`)
    passam a contar quem tem fração > 0."""
    f = pnadc_core.fracao_na_fatia(grupo[coluna].to_numpy(), grupo["peso"].to_numpy(), q_inf, q_sup)
    fatia = grupo[f > 0].copy()
    fatia["peso"] = fatia["peso"].to_numpy() * f[f > 0]
    return fatia


def _n_upas_trimestre(con: duckdb.DuckDBPyConnection, ano: int, trimestre: int) -> pd.DataFrame:
    """UPAs por estrato no universo do trimestre (o n_h da `precisao.cv_de_totais_upa`)."""
    return con.execute(f"""SELECT estrato, COUNT(DISTINCT upa) AS n_h FROM base
                           WHERE ano = {ano} AND trimestre = {trimestre} GROUP BY estrato""").df()


def _marcas_fatia(sub: pd.DataFrame, n_h: pd.DataFrame, categoria: str | None = None,
                  y: str | None = None) -> pd.DataFrame:
    """Regra R8.3.8 para estimativas numa fatia de renda (Fase 8, adendo do Desvio 76, §4).

    `sub` = as pessoas do denominador, com `peso` já repartido nos empates (R9). Com `categoria`:
    proporção de cada categoria em `sub`; com `y`: média de `y` em `sub`. O limiar da fatia é
    tratado como fixo. Devolve, por categoria (índice; "_" para a média), n_kish (do denominador),
    cv e publicavel."""
    w = sub["peso"].to_numpy(float)
    por_upa = (sub[["estrato", "upa"]].assign(B=w, B2=w * w, n=1)
               .groupby(["estrato", "upa"], sort=False)[["B", "B2", "n"]].sum().reset_index())
    if y is not None:
        a = (sub[["estrato", "upa"]].assign(A=sub[y].to_numpy(float) * w)
             .groupby(["estrato", "upa"], sort=False)["A"].sum().reset_index())
        t = por_upa.merge(a, on=["estrato", "upa"], how="left").assign(cel="_")
    else:
        a = (sub[["estrato", "upa"]].assign(A=w, cel=sub[categoria].astype(str).to_numpy())
             .groupby(["estrato", "upa", "cel"], sort=False)["A"].sum().reset_index())
        cats = pd.DataFrame({"cel": sorted(a["cel"].unique())})
        t = por_upa.merge(cats, how="cross").merge(a, on=["estrato", "upa", "cel"], how="left")
    t["A"] = t["A"].fillna(0.0)
    r = precisao.cv_de_totais_upa(t, ["cel"], n_h, tipo="media", chaves_universo=[]).set_index("cel")
    r["publicavel"] = precisao.publicavel(r["n_kish"], r["cv"])
    return r[["n_kish", "cv", "publicavel"]]


def _marca(marcas: pd.DataFrame, cel: str, n_kish_den: float) -> dict:
    """Colunas de marca de uma linha; categoria ausente da fatia (estimativa 0) não é publicável."""
    if cel in marcas.index:
        m = marcas.loc[cel]
        return {"n_kish": float(m["n_kish"]), "cv": float(m["cv"]), "publicavel": bool(m["publicavel"])}
    return {"n_kish": n_kish_den, "cv": np.nan, "publicavel": False}


def _quartis_ponderados(grupo: pd.DataFrame):
    """(rótulo, fatia) dos 4 quartis, com o peso dos empatados nos limiares repartido."""
    for rotulo, a, b in QUARTIS:
        yield rotulo, _fatia_ponderada(grupo, a, b)


def gerar_perfil_topo10_racial(con: duckdb.DuckDBPyConnection) -> None:
    """Perfil demográfico de quem está no topo 10% de renda DENTRO de cada raça (Branca
    e Negra — Indígena fica de fora, amostra insuficiente pra um quantil confiável por
    trimestre), trimestre a trimestre.

    Importante: não é "top 10% do Brasil" (que seria quase todo Branca, dado o hiato) —
    é "top 10% ENTRE os brancos" vs. "top 10% ENTRE os negros", cada um com o limiar
    (P90) calculado dentro do próprio grupo. Composição por sexo, faixa etária, geração
    e nível de instrução — responde "quem chega ao topo dentro do próprio grupo racial,
    e como essa composição mudou ao longo do tempo?".

    Universo: pessoas ocupadas com renda habitual real > 0 (mesmo escopo da decomposição
    do hiato). Formato longo: uma linha por (trimestre, raça, dimensão, categoria).

    Nota sobre "topo 10%": renda autodeclarada tem "heaping" — concentração forte em
    valores redondos (R$1.000, R$2.000, R$5.000, R$10.000 etc.). Até 13/10/2026 o filtro
    `>= limiar` incluía TODO mundo empatado no P90 e o "topo" capturava 11–12%. Agora o
    peso dos empatados no limiar é repartido (`_fatia_ponderada`; R9) e
    `pct_populacao_capturada` dá 10,0 por construção (fica como checagem).
    """
    dimensoes = ["sexo", "faixa_etaria", "geracao", "nivel_instrucao"]
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()

    resultados = []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, sexo, faixa_etaria, geracao, nivel_instrucao,
                   renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Branca', 'Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL AND renda_habitual_real > 0
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})

        for raca in ("Branca", "Negra"):
            grupo = micro[micro["raca_cor"] == raca]
            if len(grupo) < 100:  # amostra mínima pra um P90 confiável
                continue
            peso_grupo = grupo["peso"].sum()
            limiar = pnadc_core.quantil_ponderado(grupo["renda_habitual_real"], grupo["peso"], 0.9)
            topo = _fatia_ponderada(grupo, 0.9, 1.0)
            peso_topo = topo["peso"].sum()
            if peso_topo == 0:
                continue
            pct_capturado = 100 * peso_topo / peso_grupo
            for dimensao in dimensoes:
                for categoria, sub in topo.groupby(dimensao, observed=True):
                    resultados.append({
                        "ano": ano, "trimestre": trimestre, "raca_cor": raca,
                        "limiar_p90": limiar, "n_topo10": len(topo),
                        "pct_populacao_capturada": pct_capturado,
                        "dimensao": dimensao, "categoria": categoria,
                        "pct_do_topo10": 100 * sub["peso"].sum() / peso_topo,
                    })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "perfil_topo10_racial.parquet"
    salvar_tabela(df, destino)
    print(f"perfil_topo10_racial.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


PERCENTIS_DECIS = [10, 20, 30, 40, 50, 60, 70, 80, 90]
VALORES_REFERENCIA_RENDA = [1000, 1500, 2000, 3000, 5000, 7500, 10000, 15000, 20000]


def gerar_funcao_quantil_racial(con: duckdb.DuckDBPyConnection) -> None:
    """Função quantil da renda (percentil -> R$) e sua INVERSA (R$ -> percentil),
    calculadas DENTRO de cada raça (Branca e Negra — Indígena fica de fora, mesma razão
    de sempre: amostra insuficiente pra deciles confiáveis por trimestre), trimestre a
    trimestre. Complementa `gerar_perfil_quartis_racial` (que olha QUEM está em cada
    fatia — composição demográfica) respondendo em R$ de fato:

    - "Percentil -> R$": os 10% mais pobres entre os negros ganham quanto, comparado
      aos 10% mais pobres entre os brancos? E os 20% mais pobres? E assim por diante,
      até os 90% mais ricos — a função quantil inteira das duas raças, lado a lado.
    - "R$ -> percentil" (inversa): quem ganha R$3.000 está em que posição da
      distribuição de CADA raça? A mesma quantia pode ser mediana pra uma raça e estar
      entre os mais ricos da outra, dado o hiato.

    Universo: ocupados com renda habitual real > 0 (mesmo escopo de sempre — igual à
    decomposição do hiato e ao topo 10%). Gera dois parquets, cada um em formato longo.
    """
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()

    resultado_percentil_para_valor = []
    resultado_valor_para_percentil = []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Branca', 'Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL AND renda_habitual_real > 0
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})

        for raca in ("Branca", "Negra"):
            grupo = micro[micro["raca_cor"] == raca]
            if len(grupo) < 100:
                continue
            valores = grupo["renda_habitual_real"].to_numpy()
            pesos = grupo["peso"].to_numpy()
            for p in PERCENTIS_DECIS:
                valor = pnadc_core.quantil_ponderado(valores, pesos, p / 100)
                resultado_percentil_para_valor.append({
                    "ano": ano, "trimestre": trimestre, "raca_cor": raca,
                    "percentil": p, "renda_no_percentil": valor,
                })
            for valor_ref in VALORES_REFERENCIA_RENDA:
                percentil_correspondente = pnadc_core.percentil_ponderado_de_valor(valores, pesos, valor_ref)
                resultado_valor_para_percentil.append({
                    "ano": ano, "trimestre": trimestre, "raca_cor": raca,
                    "valor_referencia": valor_ref, "percentil_correspondente": percentil_correspondente,
                })

    df1 = pd.DataFrame(resultado_percentil_para_valor)
    destino1 = OUTPUT_DIR / "funcao_quantil_racial.parquet"
    salvar_tabela(df1, destino1)
    print(f"funcao_quantil_racial.parquet: {len(df1):,} linhas".replace(",", "."), flush=True)

    df2 = pd.DataFrame(resultado_valor_para_percentil)
    destino2 = OUTPUT_DIR / "percentil_de_valor_racial.parquet"
    salvar_tabela(df2, destino2)
    print(f"percentil_de_valor_racial.parquet: {len(df2):,} linhas".replace(",", "."), flush=True)


def gerar_perfil_quartis_racial(con: duckdb.DuckDBPyConnection) -> None:
    """Perfil demográfico de cada QUARTIL de renda (Q1 = 25% que menos ganham, ..., Q4 =
    25% que mais ganham) DENTRO de cada raça (Branca e Negra — Indígena fica de fora,
    mesma razão do topo 10%: amostra insuficiente pra 3 quantis confiáveis por
    trimestre), trimestre a trimestre.

    Generaliza `gerar_perfil_topo10_racial` (que só olha o topo 10%, um recorte mais
    estreito — P90, não P75) pros 4 quartis de uma vez — permite comparar a composição
    demográfica de CADA fatia da distribuição de renda entre Negra e Branca, não só quem
    está no topo. Limiares (P25/P50/P75) calculados DENTRO de cada raça separadamente —
    "Q1 de Branca" e "Q1 de Negra" não têm o mesmo intervalo de R$, cada um é "os 25% que
    menos ganham dentro do próprio grupo".

    Universo/dimensões/formato: iguais a `gerar_perfil_topo10_racial`. Mesma repartição do
    peso empatado nos limiares (R9) —
    `pct_populacao_capturada` (peso do quartil / peso do grupo) dá 25,0 por construção.
    """
    dimensoes = ["sexo", "faixa_etaria", "geracao", "nivel_instrucao"]
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()

    resultados = []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, sexo, faixa_etaria, geracao, nivel_instrucao,
                   renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Branca', 'Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL AND renda_habitual_real > 0
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})

        for raca in ("Branca", "Negra"):
            grupo = micro[micro["raca_cor"] == raca].copy()
            if len(grupo) < 200:  # amostra mínima maior — 3 limiares em vez de 1
                continue
            peso_grupo = grupo["peso"].sum()
            for quartil, fatia in _quartis_ponderados(grupo):
                peso_fatia = fatia["peso"].sum()
                if peso_fatia == 0:
                    continue
                pct_capturado = 100 * peso_fatia / peso_grupo
                for dimensao in dimensoes:
                    for categoria, sub in fatia.groupby(dimensao, observed=True):
                        resultados.append({
                            "ano": ano, "trimestre": trimestre, "raca_cor": raca,
                            "quartil": quartil, "n_quartil": len(fatia),
                            "pct_populacao_capturada": pct_capturado,
                            "dimensao": dimensao, "categoria": categoria,
                            "pct_do_quartil": 100 * sub["peso"].sum() / peso_fatia,
                        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "perfil_quartis_racial.parquet"
    salvar_tabela(df, destino)
    print(f"perfil_quartis_racial.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_perfil_topo10_quartis_pretaparda(con: duckdb.DuckDBPyConnection) -> None:
    """Espelha `gerar_perfil_topo10_racial` + `gerar_perfil_quartis_racial`, mas dentro
    de Preta e dentro de Parda SEPARADAMENTE (em vez de somadas em Negra) — limiar P90 /
    P25 / P50 / P75 calculado dentro do próprio grupo Preta e dentro do próprio grupo
    Parda, cada um com seu próprio "topo 10%"/quartis. Amostra grande o bastante (dezenas
    de milhares por trimestre, em qualquer trimestre) pra manter a série trimestral
    inteira nos dois recortes, sem pooling."""
    dimensoes = ["sexo", "faixa_etaria", "geracao", "nivel_instrucao"]
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()

    topo10, quartis = [], []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, sexo, faixa_etaria, geracao, nivel_instrucao,
                   renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL AND renda_habitual_real > 0
        """).df()
        if micro.empty:
            continue

        for raca in ("Preta", "Parda"):
            grupo = micro[micro["raca_cor"] == raca].copy()
            if len(grupo) < 200:
                continue
            peso_grupo = grupo["peso"].sum()

            limiar = pnadc_core.quantil_ponderado(grupo["renda_habitual_real"], grupo["peso"], 0.9)
            topo = _fatia_ponderada(grupo, 0.9, 1.0)
            peso_topo = topo["peso"].sum()
            if peso_topo > 0:
                pct_capturado = 100 * peso_topo / peso_grupo
                for dimensao in dimensoes:
                    for categoria, sub in topo.groupby(dimensao, observed=True):
                        topo10.append({
                            "ano": ano, "trimestre": trimestre, "raca_cor": raca,
                            "limiar_p90": limiar, "n_topo10": len(topo),
                            "pct_populacao_capturada": pct_capturado,
                            "dimensao": dimensao, "categoria": categoria,
                            "pct_do_topo10": 100 * sub["peso"].sum() / peso_topo,
                        })

            for quartil, fatia in _quartis_ponderados(grupo):
                peso_fatia = fatia["peso"].sum()
                if peso_fatia == 0:
                    continue
                pct_capturado = 100 * peso_fatia / peso_grupo
                for dimensao in dimensoes:
                    for categoria, sub in fatia.groupby(dimensao, observed=True):
                        quartis.append({
                            "ano": ano, "trimestre": trimestre, "raca_cor": raca,
                            "quartil": quartil, "n_quartil": len(fatia),
                            "pct_populacao_capturada": pct_capturado,
                            "dimensao": dimensao, "categoria": categoria,
                            "pct_do_quartil": 100 * sub["peso"].sum() / peso_fatia,
                        })

    df_topo10 = pd.DataFrame(topo10)
    destino_topo10 = OUTPUT_DIR / "perfil_topo10_racial_pretaparda.parquet"
    salvar_tabela(df_topo10, destino_topo10)
    print(f"perfil_topo10_racial_pretaparda.parquet: {len(df_topo10):,} linhas".replace(",", "."), flush=True)

    df_quartis = pd.DataFrame(quartis)
    destino_quartis = OUTPUT_DIR / "perfil_quartis_racial_pretaparda.parquet"
    salvar_tabela(df_quartis, destino_quartis)
    print(f"perfil_quartis_racial_pretaparda.parquet: {len(df_quartis):,} linhas".replace(",", "."), flush=True)


def gerar_perfil_topo10_quartis_indigena(con: duckdb.DuckDBPyConnection, n_trimestres: int = 8) -> None:
    """Espelha `gerar_perfil_topo10_racial` + `gerar_perfil_quartis_racial`, mas dentro
    de Indígena — AO CONTRÁRIO das versões Branca/Negra/Preta/Parda (série trimestral
    inteira), aqui só dá pra publicar UMA janela pooled (últimos `n_trimestres`, mesmo
    padrão de `gerar_decomposicao_oaxaca_blinder_indigena`): amostra checada antes de
    escrever esta função — trimestre a trimestre a população indígena ocupada com renda
    fica abaixo do mínimo de 200 usado pro quartil (3 limiares); pooling 8 trimestres dá
    n≈8.550, de sobra pros dois recortes (100 pro P90, 200 pros quartis)."""
    dimensoes = ["sexo", "faixa_etaria", "geracao", "nivel_instrucao"]
    micro = con.execute(f"""
        SELECT sexo, faixa_etaria, geracao, nivel_instrucao, renda_habitual_real, peso, upa, estrato
        FROM base
        WHERE raca_cor = 'Indígena'
          AND renda_habitual_real IS NOT NULL AND renda_habitual_real > 0
          AND (ano, trimestre) IN (
              SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres})
          )
    """).df()
    # pega as LINHAS (ano,trimestre) de fato, não MIN/MAX por coluna separado — o mesmo
    # bug de "MIN(ano)+MIN(trimestre) não formam necessariamente um par real" já
    # documentado em docs/PLANO.md (`_trimestre_mais_recente`).
    janela = con.execute(
        f"SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres}"
    ).df().sort_values(["ano", "trimestre"]).reset_index(drop=True)
    trimestre_inicio = f"{int(janela.iloc[0]['ano'])}T{int(janela.iloc[0]['trimestre'])}"
    trimestre_fim = f"{int(janela.iloc[-1]['ano'])}T{int(janela.iloc[-1]['trimestre'])}"

    topo10, quartis = [], []
    peso_grupo = micro["peso"].sum()

    limiar = pnadc_core.quantil_ponderado(micro["renda_habitual_real"], micro["peso"], 0.9)
    topo = _fatia_ponderada(micro, 0.9, 1.0)
    peso_topo = topo["peso"].sum()
    pct_capturado_topo = 100 * peso_topo / peso_grupo
    for dimensao in dimensoes:
        for categoria, sub in topo.groupby(dimensao, observed=True):
            topo10.append({
                "trimestre_inicio": trimestre_inicio, "trimestre_fim": trimestre_fim,
                "limiar_p90": limiar, "n_topo10": len(topo),
                "pct_populacao_capturada": pct_capturado_topo,
                "dimensao": dimensao, "categoria": categoria,
                "pct_do_topo10": 100 * sub["peso"].sum() / peso_topo,
            })

    for quartil, fatia in _quartis_ponderados(micro):
        peso_fatia = fatia["peso"].sum()
        if peso_fatia == 0:
            continue
        pct_capturado = 100 * peso_fatia / peso_grupo
        for dimensao in dimensoes:
            for categoria, sub in fatia.groupby(dimensao, observed=True):
                quartis.append({
                    "trimestre_inicio": trimestre_inicio, "trimestre_fim": trimestre_fim,
                    "quartil": quartil, "n_quartil": len(fatia),
                    "pct_populacao_capturada": pct_capturado,
                    "dimensao": dimensao, "categoria": categoria,
                    "pct_do_quartil": 100 * sub["peso"].sum() / peso_fatia,
                })

    df_topo10 = pd.DataFrame(topo10)
    destino_topo10 = OUTPUT_DIR / "perfil_topo10_racial_indigena.parquet"
    salvar_tabela(df_topo10, destino_topo10)
    print(f"perfil_topo10_racial_indigena.parquet: {len(df_topo10):,} linhas "
          f"(pooled {trimestre_inicio}-{trimestre_fim})".replace(",", "."), flush=True)

    df_quartis = pd.DataFrame(quartis)
    destino_quartis = OUTPUT_DIR / "perfil_quartis_racial_indigena.parquet"
    salvar_tabela(df_quartis, destino_quartis)
    print(f"perfil_quartis_racial_indigena.parquet: {len(df_quartis):,} linhas "
          f"(pooled {trimestre_inicio}-{trimestre_fim})".replace(",", "."), flush=True)


DIMS_COMPOSICAO_EXTREMO = ["nivel_instrucao", "faixa_etaria", "geracao"]
_GERACOES_VALIDAS = {
    "Baby Boomer (1946-1964)", "Geração X (1965-1980)",
    "Millennial (1981-1996)", "Geração Z (1997-2012)",
}


def _micro_renda_trimestre(con, ano: int, trimestre: int, incluir_amarela: bool = False) -> pd.DataFrame:
    """Ocupados com renda habitual real > 0 no trimestre, com Negra = Preta+Parda
    combinadas e Indígena preservada (e Amarela, se pedido). Colunas demográficas + renda + peso."""
    racas = "'Branca', 'Preta', 'Parda', 'Indígena'" + (", 'Amarela'" if incluir_amarela else "")
    micro = con.execute(f"""
        SELECT raca_cor, sexo, faixa_etaria, geracao, nivel_instrucao,
               renda_habitual_real, peso, upa, estrato
        FROM base
        WHERE ano = {ano} AND trimestre = {trimestre}
          AND raca_cor IN ({racas})
          AND renda_habitual_real IS NOT NULL AND renda_habitual_real > 0
          AND sexo IS NOT NULL
    """).df()
    if not micro.empty:
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
    return micro


def gerar_extremos_racial(con: duckdb.DuckDBPyConnection) -> None:
    """Topo 10% e base 10% de renda sob 3 escopos de LIMIAR — cálculo NOVO, distinto do
    `gerar_perfil_topo10_racial` (que só tem o limiar DENTRO de cada raça):

    - **brasil**: um único P90/P10 pra todo mundo (ocupados, renda real > 0). A "regra
      de ouro" da desigualdade — quem chega ao topo/fica na base do Brasil INTEIRO, e
      qual a composição racial disso.
    - **genero**: P90/P10 calculado separadamente dentro de Homens e dentro de Mulheres
      (tira o efeito do hiato de gênero do limiar).
    - **raca_genero**: P90/P10 dentro de cada raça×gênero (4 células) — usado só pra
      renda em R$ e composição, não pra "distribuição racial" (que seria trivial).

    Gera 3 parquets, todos em formato longo, trimestre a trimestre (2012-2026), Brasil:

    - `extremos_distribuicao_racial.parquet` — de quem são os 10% mais ricos/pobres:
      ano, trimestre, extremo ('topo10'/'base10'), escopo_limiar ('brasil'/'genero'),
      grupo_limiar ('Brasil'/'Homem'/'Mulher'), raca_cor, limiar, pct_do_extremo,
      pct_populacao_capturada.
    - `extremos_renda_racial.parquet` — quanto ganham (R$) os 10% mais ricos/pobres:
      ano, trimestre, extremo, recorte ('raca'/'raca_sexo'), grupo, limiar,
      renda_media_extremo, n_extremo, pct_populacao_capturada.
    - `extremos_composicao_racial.parquet` — distribuição de escolaridade/faixa/geração
      dentro do topo/base: ano, trimestre, extremo, recorte ('raca'/'raca_sexo'),
      grupo, dimensao, categoria, pct_no_extremo.

    Peso dos empatados nos limiares repartido (R9): `pct_populacao_capturada` = 10,0. O escopo
    'brasil' e 'genero' incluem Amarela no universo e na lista de raças (R10; decisão de
    13/10/2026). Ignorado fica SEMPRE fora. Os recortes 'raca'/'raca_sexo' seguem só com Branca
    e Negra (foco do Hub: Branca × Negra e Indígena).
    """
    def _fatia(grupo: pd.DataFrame, extremo: str, q: float):
        limiar = pnadc_core.quantil_ponderado(grupo["renda_habitual_real"], grupo["peso"], q)
        fatia = _fatia_ponderada(grupo, q, 1.0) if extremo == "topo10" else _fatia_ponderada(grupo, 0.0, q)
        return limiar, fatia

    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()
    distrib, renda, comp = [], [], []
    for _, row in trimestres.iterrows():
        ano, tri = int(row["ano"]), int(row["trimestre"])
        micro_todos = _micro_renda_trimestre(con, ano, tri, incluir_amarela=True)
        micro = micro_todos[micro_todos["raca_cor"] != "Amarela"]
        if len(micro) < 200:
            continue
        n_h = _n_upas_trimestre(con, ano, tri)

        for extremo, q in (("topo10", 0.9), ("base10", 0.1)):
            # --- escopo 'brasil': limiar único, universo com Amarela (R10) ---- #
            peso_tot = micro_todos["peso"].sum()
            limiar_br, fatia_br = _fatia(micro_todos, extremo, q)
            peso_fatia = fatia_br["peso"].sum()
            if peso_fatia:
                marcas = _marcas_fatia(fatia_br, n_h, categoria="raca_cor")
                nk_den = precisao.n_kish(fatia_br["peso"])
                for raca in ("Branca", "Negra", "Indígena", "Amarela"):
                    distrib.append({
                        "ano": ano, "trimestre": tri, "extremo": extremo,
                        "escopo_limiar": "brasil", "grupo_limiar": "Brasil", "raca_cor": raca,
                        "limiar": limiar_br,
                        "pct_do_extremo": 100 * fatia_br[fatia_br["raca_cor"] == raca]["peso"].sum() / peso_fatia,
                        "pct_populacao_capturada": 100 * peso_fatia / peso_tot,
                        **_marca(marcas, raca, nk_den),
                    })

            # --- escopo 'genero': limiar dentro de cada gênero ---------------- #
            for sexo in ("Homem", "Mulher"):
                g = micro_todos[micro_todos["sexo"] == sexo]
                if len(g) < 100:
                    continue
                peso_g = g["peso"].sum()
                limiar_s, fatia_s = _fatia(g, extremo, q)
                peso_fs = fatia_s["peso"].sum()
                if not peso_fs:
                    continue
                marcas = _marcas_fatia(fatia_s, n_h, categoria="raca_cor")
                nk_den = precisao.n_kish(fatia_s["peso"])
                for raca in ("Branca", "Negra", "Indígena", "Amarela"):
                    distrib.append({
                        "ano": ano, "trimestre": tri, "extremo": extremo,
                        "escopo_limiar": "genero", "grupo_limiar": sexo, "raca_cor": raca,
                        "limiar": limiar_s,
                        "pct_do_extremo": 100 * fatia_s[fatia_s["raca_cor"] == raca]["peso"].sum() / peso_fs,
                        "pct_populacao_capturada": 100 * peso_fs / peso_g,
                        **_marca(marcas, raca, nk_den),
                    })

            # --- renda em R$ + composição: recorte 'raca' e 'raca_sexo' ------ #
            grupos = [("raca", raca, micro[micro["raca_cor"] == raca]) for raca in ("Branca", "Negra")]
            grupos += [("raca_sexo", f"{raca} · {sexo}",
                        micro[(micro["raca_cor"] == raca) & (micro["sexo"] == sexo)])
                       for raca in ("Branca", "Negra") for sexo in ("Homem", "Mulher")]
            for recorte, nome, g in grupos:
                minimo = 200 if recorte == "raca" else 120
                if len(g) < minimo:
                    continue
                peso_g = g["peso"].sum()
                limiar_g, fatia_g = _fatia(g, extremo, q)
                peso_fg = fatia_g["peso"].sum()
                if not peso_fg:
                    continue
                renda.append({
                    "ano": ano, "trimestre": tri, "extremo": extremo, "recorte": recorte,
                    "grupo": nome, "limiar": limiar_g,
                    "renda_media_extremo": float((fatia_g["renda_habitual_real"] * fatia_g["peso"]).sum() / peso_fg),
                    "n_extremo": len(fatia_g),
                    "pct_populacao_capturada": 100 * peso_fg / peso_g,
                    **_marca(_marcas_fatia(fatia_g, n_h, y="renda_habitual_real"), "_", np.nan),
                })
                for dim in DIMS_COMPOSICAO_EXTREMO:
                    sub = fatia_g
                    if dim == "geracao":
                        sub = sub[sub["geracao"].isin(_GERACOES_VALIDAS)]
                    base_peso = sub["peso"].sum()
                    if not base_peso:
                        continue
                    marcas = _marcas_fatia(sub, n_h, categoria=dim)
                    for cat, s in sub.groupby(dim, observed=True):
                        comp.append({
                            "ano": ano, "trimestre": tri, "extremo": extremo, "recorte": recorte,
                            "grupo": nome, "dimensao": dim, "categoria": cat,
                            "pct_no_extremo": 100 * s["peso"].sum() / base_peso,
                            **_marca(marcas, str(cat), np.nan),
                        })

    for nome, dados in [("extremos_distribuicao_racial", distrib),
                        ("extremos_renda_racial", renda),
                        ("extremos_composicao_racial", comp)]:
        df = pd.DataFrame(dados)
        salvar_tabela(df, OUTPUT_DIR / f"{nome}.parquet")
        print(f"{nome}.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_quartis_multi_racial(con: duckdb.DuckDBPyConnection) -> None:
    """Decomposição por quartil (Q1 = 25% que menos ganham … Q4 = 25% que mais ganham,
    limiares P25/P50/P75) GENERALIZADA pros cruzamentos do escopo — cálculo próprio, distinto
    de `gerar_perfil_quartis_racial` (só recorte por raça):

    - recorte 'raca'      → grupo = raça (Branca/Negra); limiares DENTRO da raça;
      `dimensao` ∈ {sexo, nivel_instrucao, faixa_etaria, geracao} cobre
      "quartil por raça", "…× escolaridade", "…× faixa etária", "…× geração".
    - recorte 'raca_sexo' → grupo = raça×sexo; limiares DENTRO de raça×sexo;
      `dimensao` ∈ {nivel_instrucao, faixa_etaria, geracao} cobre
      "quartil por raça × gênero", "…× escolaridade", "…× faixa etária".

    Formato longo: ano, trimestre, recorte, grupo, quartil, dimensao, categoria,
    pct_do_quartil, pct_populacao_capturada. Brasil, 2012-2026. Mesma repartição do peso
    empatado nos limiares de `gerar_perfil_quartis_racial` (R9).
    """
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()
    resultados = []
    for _, row in trimestres.iterrows():
        ano, tri = int(row["ano"]), int(row["trimestre"])
        micro = _micro_renda_trimestre(con, ano, tri)
        if len(micro) < 200:
            continue
        n_h = _n_upas_trimestre(con, ano, tri)

        grupos = [("raca", raca, ["sexo", "nivel_instrucao", "faixa_etaria", "geracao"],
                   micro[micro["raca_cor"] == raca]) for raca in ("Branca", "Negra")]
        grupos += [("raca_sexo", f"{raca} · {sexo}",
                    ["nivel_instrucao", "faixa_etaria", "geracao"],
                    micro[(micro["raca_cor"] == raca) & (micro["sexo"] == sexo)])
                   for raca in ("Branca", "Negra") for sexo in ("Homem", "Mulher")]

        for recorte, nome, dims, g in grupos:
            if len(g) < (200 if recorte == "raca" else 150):
                continue
            g = g.copy()
            peso_g = g["peso"].sum()
            for quartil, fatia in _quartis_ponderados(g):
                peso_q = fatia["peso"].sum()
                if not peso_q:
                    continue
                for dim in dims:
                    sub = fatia[fatia["geracao"].isin(_GERACOES_VALIDAS)] if dim == "geracao" else fatia
                    base_peso = sub["peso"].sum()
                    if not base_peso:
                        continue
                    marcas = _marcas_fatia(sub, n_h, categoria=dim)
                    for cat, s in sub.groupby(dim, observed=True):
                        resultados.append({
                            "ano": ano, "trimestre": tri, "recorte": recorte, "grupo": nome,
                            "quartil": quartil, "dimensao": dim, "categoria": cat,
                            "pct_do_quartil": 100 * s["peso"].sum() / base_peso,
                            "pct_populacao_capturada": 100 * peso_q / peso_g,
                            **_marca(marcas, str(cat), np.nan),
                        })

    df = pd.DataFrame(resultados)
    salvar_tabela(df, OUTPUT_DIR / "quartis_multi_racial.parquet")
    print(f"quartis_multi_racial.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


COMBOS_HIATO_ARVORE: list[tuple[str, ...]] = [
    (), ("sexo",), ("faixa_etaria",), ("geracao",), ("nivel_instrucao",),
    ("sexo", "faixa_etaria"), ("sexo", "geracao"), ("sexo", "nivel_instrucao"),
    ("sexo", "faixa_etaria", "nivel_instrucao"), ("sexo", "geracao", "nivel_instrucao"),
    # gênero=ambos × geração × escolaridade — fecha o item 11 do deck (a única
    # combinação do dashboard geração×escolaridade×gênero que faltava).
    ("geracao", "nivel_instrucao"),
]


def gerar_hiatos_arvore(con: duckdb.DuckDBPyConnection) -> None:
    """Hiato de renda HISTÓRICO (todos os 58 trimestres), com teste de Welch, para as 10
    combinações de dimensões da árvore do deck × DUAS comparações — Branca vs. Negra E
    Branca vs. Indígena (o deck em árvore mostra as duas linhas em todo
    gráfico de hiato, não só Branca-vs-Negra).

    Um único parquet longo `hiato_arvore.parquet`:
      combo (ex.: '', 'sexo', 'sexo|faixa_etaria|nivel_instrucao'),
      sexo / faixa_etaria / geracao / nivel_instrucao (NULL fora do combo),
      ano, trimestre, comparacao ('Negra' | 'Indígena'),
      renda_media_branca, renda_media_outro, hiato_absoluto, hiato_percentual,
      p_valor, significativo, n_branca, n_outro.

    hiato = média Branca − média (Negra|Indígena); % relativo ao grupo comparado.
    Universo: renda habitual real não-nula (mesma convenção de
    `gerar_hiatos_multidimensionais`). Célula com < 30 de qualquer um dos dois grupos é
    pulada (a linha do gráfico fica com buraco — comum para Indígena em cortes finos).
    """
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()
    gers = "', '".join(GERACOES_COM_AMOSTRA)
    linhas = []
    for _, row in trimestres.iterrows():
        ano, tri = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, sexo, faixa_etaria, geracao, nivel_instrucao,
                   renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {tri}
              AND raca_cor IN ('Branca', 'Preta', 'Parda', 'Indígena')
              AND renda_habitual_real IS NOT NULL AND sexo IS NOT NULL
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})

        for combo in COMBOS_HIATO_ARVORE:
            dims = list(combo)
            grupos = micro.groupby(dims, dropna=True) if dims else [((), micro)]
            for chave, cel in grupos:
                chave = chave if isinstance(chave, tuple) else (chave,)
                if "geracao" in dims and chave[dims.index("geracao")] not in GERACOES_COM_AMOSTRA:
                    continue
                brancos = cel[cel["raca_cor"] == "Branca"]
                if len(brancos) < 30:
                    continue
                for comparacao in ("Negra", "Indígena"):
                    outro = cel[cel["raca_cor"] == comparacao]
                    if len(outro) < 30:
                        continue
                    par = pd.concat([brancos, outro])
                    tab = pnadc_core.tabela_hiatos_significancia(
                        par, "renda_habitual_real", "raca_cor",
                        grupo_referencia=comparacao, peso="peso", upa="upa", estrato="estrato",
                    )
                    if "Branca" not in tab.index or comparacao not in tab.index:
                        continue
                    lb = tab.loc["Branca"]
                    media_outro = tab.loc[comparacao, "media"]
                    reg = dict(zip(dims, chave))
                    reg.update({
                        "combo": "|".join(dims), "ano": ano, "trimestre": tri,
                        "comparacao": comparacao,
                        "renda_media_branca": lb["media"], "renda_media_outro": media_outro,
                        "hiato_absoluto": lb["hiato_media"],
                        "hiato_percentual": 100 * lb["hiato_media"] / media_outro if media_outro else None,
                        "p_valor": lb["p_valor"], "significativo": bool(lb["significativo"]),
                        "n_branca": len(brancos), "n_outro": len(outro),
                        **_supressao_hiato(lb, "Branca", "outro"),
                    })
                    linhas.append(reg)

    df = pd.DataFrame(linhas)
    for c in ("sexo", "faixa_etaria", "geracao", "nivel_instrucao"):
        if c not in df.columns:
            df[c] = pd.NA
    df = salvar_com_inferencia(df, OUTPUT_DIR / "hiato_arvore.parquet", familia=["combo", "ano", "trimestre"])
    n_ns = int((~df["significativo"]).sum()) if not df.empty else 0
    print(f"hiato_arvore.parquet: {len(df):,} linhas ({n_ns} não-significativas)".replace(",", "."), flush=True)


def gerar_hiato_regional(con: duckdb.DuckDBPyConnection) -> None:
    """Hiato Branca vs. Negra por Região, trimestre a trimestre, com teste de
    significância (Welch) — mesmo método de `gerar_hiato_racial`, quebrado por região
    pra ver se a desigualdade regional do Brasil (Norte/Nordeste vs. Sul/Sudeste)
    também aparece no hiato especificamente racial, ou se é uniforme pelo país."""
    combinacoes = con.execute(
        "SELECT DISTINCT ano, trimestre, regiao FROM base WHERE regiao IS NOT NULL "
        "ORDER BY ano, trimestre, regiao"
    ).df()

    resultados = []
    for _, row in combinacoes.iterrows():
        ano, trimestre, regiao = int(row["ano"]), int(row["trimestre"]), row["regiao"]
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre} AND regiao = '{regiao}'
              AND raca_cor IN ('Branca', 'Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_habitual_real", "raca_cor", grupo_referencia="Negra", peso="peso", upa="upa", estrato="estrato"
        )
        if "Branca" not in tabela.index:
            continue
        linha_branca = tabela.loc["Branca"]
        media_negra = tabela.loc["Negra", "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre, "regiao": regiao,
            "renda_media_branca": linha_branca["media"], "renda_media_negra": media_negra,
            "hiato_absoluto": linha_branca["hiato_media"],
            "hiato_percentual": 100 * linha_branca["hiato_media"] / media_negra if media_negra else None,
            "p_valor": linha_branca["p_valor"], "significativo": linha_branca["significativo"],
            **_supressao_hiato(linha_branca, "Branca", "Negra"),
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "hiato_regional.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    print(f"hiato_regional.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_hiato_regional_indigena(con: duckdb.DuckDBPyConnection) -> None:
    """Espelha `gerar_hiato_regional`, mas Branca vs. Indígena por Região (não por UF —
    a amostra indígena por UF individual é inviável na maioria dos estados; por Região
    já é o recorte geográfico mais fino que fecha o `n_minimo`=30 quase sempre). Amostra
    checada antes de escrever esta função: 288 de 290 células (região x trimestre) têm
    n>=30; as 2 exceções (regiões com população indígena residual e trimestre com sorte
    amostral ruim) ficam de fora automaticamente porque `tabela_hiatos_significancia`
    já descarta grupo sem dado suficiente pro teste — não precisou de pooling."""
    combinacoes = con.execute(
        "SELECT DISTINCT ano, trimestre, regiao FROM base WHERE regiao IS NOT NULL "
        "ORDER BY ano, trimestre, regiao"
    ).df()

    resultados = []
    for _, row in combinacoes.iterrows():
        ano, trimestre, regiao = int(row["ano"]), int(row["trimestre"]), row["regiao"]
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre} AND regiao = '{regiao}'
              AND raca_cor IN ('Branca', 'Indígena')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_habitual_real", "raca_cor", grupo_referencia="Indígena", peso="peso", upa="upa", estrato="estrato"
        )
        if "Branca" not in tabela.index:
            continue
        linha_branca = tabela.loc["Branca"]
        media_indigena = tabela.loc["Indígena", "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre, "regiao": regiao,
            "renda_media_branca": linha_branca["media"], "renda_media_indigena": media_indigena,
            "hiato_absoluto": linha_branca["hiato_media"],
            "hiato_percentual": 100 * linha_branca["hiato_media"] / media_indigena if media_indigena else None,
            "p_valor": linha_branca["p_valor"], "significativo": linha_branca["significativo"],
            **_supressao_hiato(linha_branca, "Branca", "Indígena"),
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "hiato_regional_indigena.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    print(f"hiato_regional_indigena.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_hiato_regional_preta_parda(con: duckdb.DuckDBPyConnection) -> None:
    """Espelha `gerar_hiato_regional`, mas Preta vs. Parda por UF (nível mais fino que
    Região — viável porque Parda é ~50% da amostra e Preta tem n mínimo de 277 por UF já
    NUM SÓ trimestre, checado antes de escrever esta função)."""
    combinacoes = con.execute(
        "SELECT DISTINCT ano, trimestre, UF FROM base WHERE UF IS NOT NULL "
        "ORDER BY ano, trimestre, UF"
    ).df()

    resultados = []
    for _, row in combinacoes.iterrows():
        ano, trimestre, uf = int(row["ano"]), int(row["trimestre"]), row["UF"]
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre} AND UF = '{uf}'
              AND raca_cor IN ('Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_habitual_real", "raca_cor", grupo_referencia="Parda", peso="peso", upa="upa", estrato="estrato"
        )
        if "Preta" not in tabela.index:
            continue
        linha_preta = tabela.loc["Preta"]
        media_parda = tabela.loc["Parda", "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre, "UF": uf,
            "renda_media_preta": linha_preta["media"], "renda_media_parda": media_parda,
            "hiato_absoluto": linha_preta["hiato_media"],
            "hiato_percentual": 100 * linha_preta["hiato_media"] / media_parda if media_parda else None,
            "p_valor": linha_preta["p_valor"], "significativo": linha_preta["significativo"],
            **_supressao_hiato(linha_preta, "Preta", "Parda"),
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "hiato_regional_pretaparda.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    print(f"hiato_regional_pretaparda.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_hiato_setor_publico_privado(con: duckdb.DuckDBPyConnection) -> None:
    """Hiato Branca vs. Negra DENTRO do setor Público e DENTRO do setor Privado,
    separadamente, trimestre a trimestre — mesmo método de `gerar_hiato_racial`. Testa
    uma hipótese conhecida na literatura de economia do trabalho brasileira: como
    salário de concurso público segue tabela padronizada (não negociação individual), o
    hiato racial deveria ser menor lá do que no setor privado. Só entram empregados com
    posição classificável como Público/Privado (`setor_trabalho`) — empregador,
    conta-própria e familiar auxiliar ficam de fora (não se aplica)."""
    combinacoes = con.execute(
        "SELECT DISTINCT ano, trimestre, setor_trabalho FROM base WHERE setor_trabalho IS NOT NULL "
        "ORDER BY ano, trimestre, setor_trabalho"
    ).df()

    resultados = []
    for _, row in combinacoes.iterrows():
        ano, trimestre, setor = int(row["ano"]), int(row["trimestre"]), row["setor_trabalho"]
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre} AND setor_trabalho = '{setor}'
              AND raca_cor IN ('Branca', 'Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_habitual_real", "raca_cor", grupo_referencia="Negra", peso="peso", upa="upa", estrato="estrato"
        )
        if "Branca" not in tabela.index:
            continue
        linha_branca = tabela.loc["Branca"]
        media_negra = tabela.loc["Negra", "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre, "setor_trabalho": setor,
            "renda_media_branca": linha_branca["media"], "renda_media_negra": media_negra,
            "hiato_absoluto": linha_branca["hiato_media"],
            "hiato_percentual": 100 * linha_branca["hiato_media"] / media_negra if media_negra else None,
            "p_valor": linha_branca["p_valor"], "significativo": linha_branca["significativo"],
            **_supressao_hiato(linha_branca, "Branca", "Negra"),
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "hiato_setor_publico_privado.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    print(f"hiato_setor_publico_privado.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_indice_segregacao_ocupacional(con: duckdb.DuckDBPyConnection) -> None:
    """Índice de dissimilaridade de Duncan (1955) entre a distribuição ocupacional
    (grupamento_ocupacional/VD4011) de Branca e de Negra, trimestre a trimestre.

    D = 0,5 * soma_i |p_i_branca - p_i_negra|, p_i = fração ponderada do grupo ocupada
    na categoria i. Interpretação: % de um dos grupos que precisaria trocar de
    categoria ocupacional pra igualar a distribuição do outro — mede segregação
    ocupacional em si, independente do efeito disso na renda (já coberto pela
    decomposição do hiato). Indígena fica de fora da série trimestral — amostra
    pequena demais pra uma distribuição de 11 categorias trimestre a trimestre.
    """
    df = con.execute("""
        SELECT ano, trimestre, raca_cor, grupamento_ocupacional, SUM(peso) AS peso
        FROM base
        WHERE raca_cor IN ('Branca', 'Preta', 'Parda') AND grupamento_ocupacional IS NOT NULL
        GROUP BY ano, trimestre, raca_cor, grupamento_ocupacional
    """).df()
    df["raca_cor"] = df["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
    df = df.groupby(["ano", "trimestre", "raca_cor", "grupamento_ocupacional"], as_index=False)["peso"].sum()

    resultados = []
    for (ano, trimestre), grupo in df.groupby(["ano", "trimestre"]):
        pivot = grupo.pivot_table(index="grupamento_ocupacional", columns="raca_cor", values="peso", fill_value=0.0)
        if "Branca" not in pivot.columns or "Negra" not in pivot.columns:
            continue
        p_branca = pivot["Branca"] / pivot["Branca"].sum()
        p_negra = pivot["Negra"] / pivot["Negra"].sum()
        duncan = 0.5 * (p_branca - p_negra).abs().sum()
        resultados.append({"ano": int(ano), "trimestre": int(trimestre), "indice_duncan_branca_negra": duncan})

    resultado_df = pd.DataFrame(resultados).sort_values(["ano", "trimestre"])
    destino = OUTPUT_DIR / "segregacao_ocupacional.parquet"
    salvar_tabela(resultado_df, destino)
    print(f"segregacao_ocupacional.parquet: {len(resultado_df)} linhas", flush=True)
    print(f"  Índice de Duncan Branca-Negra (trimestre mais recente): "
          f"{resultado_df['indice_duncan_branca_negra'].iloc[-1] * 100:.1f}%", flush=True)


def gerar_segregacao_setorial(con: duckdb.DuckDBPyConnection) -> None:
    """Índice de dissimilaridade de Duncan (1955) entre a distribuição por SETOR de
    atividade econômica (setor_atividade/VD4010) de Branca e de Negra, trimestre a
    trimestre — paralelo direto de `gerar_indice_segregacao_ocupacional`, só que por
    setor econômico (agropecuária/indústria/comércio/serviços/administração pública)
    em vez de por cargo/grupamento ocupacional. Mesma fórmula, mesma interpretação, e
    Indígena fica de fora pela mesma razão (amostra pequena demais pra uma distribuição
    de 12 categorias trimestre a trimestre)."""
    df = con.execute("""
        SELECT ano, trimestre, raca_cor, setor_atividade, SUM(peso) AS peso
        FROM base
        WHERE raca_cor IN ('Branca', 'Preta', 'Parda') AND setor_atividade IS NOT NULL
        GROUP BY ano, trimestre, raca_cor, setor_atividade
    """).df()
    df["raca_cor"] = df["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
    df = df.groupby(["ano", "trimestre", "raca_cor", "setor_atividade"], as_index=False)["peso"].sum()

    resultados = []
    for (ano, trimestre), grupo in df.groupby(["ano", "trimestre"]):
        pivot = grupo.pivot_table(index="setor_atividade", columns="raca_cor", values="peso", fill_value=0.0)
        if "Branca" not in pivot.columns or "Negra" not in pivot.columns:
            continue
        p_branca = pivot["Branca"] / pivot["Branca"].sum()
        p_negra = pivot["Negra"] / pivot["Negra"].sum()
        duncan = 0.5 * (p_branca - p_negra).abs().sum()
        resultados.append({"ano": int(ano), "trimestre": int(trimestre), "indice_duncan_branca_negra": duncan})

    resultado_df = pd.DataFrame(resultados).sort_values(["ano", "trimestre"])
    destino = OUTPUT_DIR / "segregacao_setorial.parquet"
    salvar_tabela(resultado_df, destino)
    print(f"segregacao_setorial.parquet: {len(resultado_df)} linhas", flush=True)
    print(f"  Índice de Duncan setorial Branca-Negra (trimestre mais recente): "
          f"{resultado_df['indice_duncan_branca_negra'].iloc[-1] * 100:.1f}%", flush=True)


def gerar_segregacao_ocupacional_preta_parda(con: duckdb.DuckDBPyConnection) -> None:
    """Espelha `gerar_indice_segregacao_ocupacional`, mas Preta vs. Parda (sem
    pré-combinar em Negra) — amostra de ambos os grupos é grande o bastante pra manter
    a série trimestral inteira, sem pooling."""
    df = con.execute("""
        SELECT ano, trimestre, raca_cor, grupamento_ocupacional, SUM(peso) AS peso
        FROM base
        WHERE raca_cor IN ('Preta', 'Parda') AND grupamento_ocupacional IS NOT NULL
        GROUP BY ano, trimestre, raca_cor, grupamento_ocupacional
    """).df()

    resultados = []
    for (ano, trimestre), grupo in df.groupby(["ano", "trimestre"]):
        pivot = grupo.pivot_table(index="grupamento_ocupacional", columns="raca_cor", values="peso", fill_value=0.0)
        if "Preta" not in pivot.columns or "Parda" not in pivot.columns:
            continue
        p_preta = pivot["Preta"] / pivot["Preta"].sum()
        p_parda = pivot["Parda"] / pivot["Parda"].sum()
        duncan = 0.5 * (p_preta - p_parda).abs().sum()
        resultados.append({"ano": int(ano), "trimestre": int(trimestre), "indice_duncan_preta_parda": duncan})

    resultado_df = pd.DataFrame(resultados).sort_values(["ano", "trimestre"])
    destino = OUTPUT_DIR / "segregacao_ocupacional_pretaparda.parquet"
    salvar_tabela(resultado_df, destino)
    print(f"segregacao_ocupacional_pretaparda.parquet: {len(resultado_df)} linhas", flush=True)
    print(f"  Índice de Duncan ocupacional Preta-Parda (trimestre mais recente): "
          f"{resultado_df['indice_duncan_preta_parda'].iloc[-1] * 100:.1f}%", flush=True)


def gerar_segregacao_setorial_preta_parda(con: duckdb.DuckDBPyConnection) -> None:
    """Espelha `gerar_segregacao_setorial`, mas Preta vs. Parda — mesma justificativa de
    amostra de `gerar_segregacao_ocupacional_preta_parda`: série trimestral inteira, sem
    pooling. Branca vs. Indígena NÃO tem uma versão setorial equivalente — ver
    `gerar_indice_segregacao_ocupacional_indigena` pra por quê (12 categorias não fecham
    nem agrupando os 58 trimestres inteiros)."""
    df = con.execute("""
        SELECT ano, trimestre, raca_cor, setor_atividade, SUM(peso) AS peso
        FROM base
        WHERE raca_cor IN ('Preta', 'Parda') AND setor_atividade IS NOT NULL
        GROUP BY ano, trimestre, raca_cor, setor_atividade
    """).df()

    resultados = []
    for (ano, trimestre), grupo in df.groupby(["ano", "trimestre"]):
        pivot = grupo.pivot_table(index="setor_atividade", columns="raca_cor", values="peso", fill_value=0.0)
        if "Preta" not in pivot.columns or "Parda" not in pivot.columns:
            continue
        p_preta = pivot["Preta"] / pivot["Preta"].sum()
        p_parda = pivot["Parda"] / pivot["Parda"].sum()
        duncan = 0.5 * (p_preta - p_parda).abs().sum()
        resultados.append({"ano": int(ano), "trimestre": int(trimestre), "indice_duncan_preta_parda": duncan})

    resultado_df = pd.DataFrame(resultados).sort_values(["ano", "trimestre"])
    destino = OUTPUT_DIR / "segregacao_setorial_pretaparda.parquet"
    salvar_tabela(resultado_df, destino)
    print(f"segregacao_setorial_pretaparda.parquet: {len(resultado_df)} linhas", flush=True)
    print(f"  Índice de Duncan setorial Preta-Parda (trimestre mais recente): "
          f"{resultado_df['indice_duncan_preta_parda'].iloc[-1] * 100:.1f}%", flush=True)


def gerar_indice_segregacao_ocupacional_indigena(con: duckdb.DuckDBPyConnection, n_trimestres: int = 8) -> None:
    """Índice de Duncan Branca vs. Indígena por ocupação (grupamento_ocupacional) — AO
    CONTRÁRIO de `gerar_indice_segregacao_ocupacional` (série trimestral inteira), aqui
    só dá pra publicar UM valor (pooling dos últimos `n_trimestres`, mesma janela default
    já usada em `gerar_decomposicao_oaxaca_blinder_indigena`): amostra checada antes de
    escrever esta função — trimestre a trimestre a distribuição de 11 categorias do
    Indígena fica ruidosa demais (algumas categorias raras ficam com poucas dezenas de
    pessoas SOMANDO os 58 trimestres inteiros, imagina num trimestre só). Pooling de 8
    trimestres dá n≈9.030, 10 das 11 categorias presentes (a 11ª, "Forças armadas,
    policiais e bombeiros militares", é rara mas ainda teria n=66 pooling 8 trimestres —
    na prática pode não aparecer em toda janela; tratada como 0% quando ausente, o que é
    o comportamento correto do índice de Duncan, não um erro).

    NÃO tem par setorial (`setor_atividade` tem 12 categorias e mesmo somando os 58
    trimestres inteiros a menor categoria fica com n=11, abaixo do mínimo de 30 já usado
    no projeto) — documentado como limitação em vez de publicado instável."""
    df = con.execute(f"""
        SELECT raca_cor, grupamento_ocupacional, SUM(peso) AS peso
        FROM base
        WHERE raca_cor IN ('Branca', 'Indígena') AND grupamento_ocupacional IS NOT NULL
          AND (ano, trimestre) IN (
              SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres})
          )
        GROUP BY raca_cor, grupamento_ocupacional
    """).df()
    pivot = df.pivot_table(index="grupamento_ocupacional", columns="raca_cor", values="peso", fill_value=0.0)
    p_branca = pivot["Branca"] / pivot["Branca"].sum()
    p_indigena = pivot["Indígena"] / pivot["Indígena"].sum()
    duncan = 0.5 * (p_branca - p_indigena).abs().sum()

    # pega as LINHAS (ano,trimestre) de fato, não MIN/MAX por coluna separado — mesmo
    # cuidado de `gerar_perfil_topo10_quartis_indigena` (bug de pareamento já visto
    # antes no projeto com `df[["ano","trimestre"]].max()`).
    janela = con.execute(
        f"SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres}"
    ).df().sort_values(["ano", "trimestre"]).reset_index(drop=True)
    trimestre_inicio = f"{int(janela.iloc[0]['ano'])}T{int(janela.iloc[0]['trimestre'])}"
    trimestre_fim = f"{int(janela.iloc[-1]['ano'])}T{int(janela.iloc[-1]['trimestre'])}"
    resultado_df = pd.DataFrame([{
        "n_trimestres_pooled": n_trimestres,
        "trimestre_inicio": trimestre_inicio,
        "trimestre_fim": trimestre_fim,
        "indice_duncan_branca_indigena": duncan,
    }])
    destino = OUTPUT_DIR / "segregacao_ocupacional_indigena.parquet"
    salvar_tabela(resultado_df, destino)
    print(f"segregacao_ocupacional_indigena.parquet: 1 linha (pooled)", flush=True)
    print(f"  Índice de Duncan ocupacional Branca-Indígena ({resultado_df['trimestre_inicio'].iloc[0]}"
          f"-{resultado_df['trimestre_fim'].iloc[0]}, pooled): {duncan * 100:.1f}%", flush=True)


EVENTOS_ESTRUTURAIS = {
    "reforma_trabalhista_2017": (2017, 3),
    "reforma_previdencia_2019": (2019, 4),
    "recessao_2015": (2015, 1),
}


def gerar_quebra_estrutural() -> None:
    """Testa se a trajetória do hiato racial (%) muda de patamar/inclinação ao redor de 3
    eventos candidatos (reforma trabalhista 2017T3, reforma da previdência 2019T4, recessão
    2015T1): teste tipo Chow com data conhecida, y = a + b·t + c·D + d·D·(t − t0).

    Desde a Onda 2 (13/10/2026; R6 da auditoria) o EP é **EWC** (`src/inference/tendencia.py`;
    t com ν = 5 g.l.), não mais OLS i.i.d. — 58 trimestres não são 58 evidências
    independentes. Os 3 eventos formam uma família (BH). Não é busca por quebras
    desconhecidas (Bai-Perron) nem controla eventos concorrentes. Roda DEPOIS de
    `gerar_hiato_racial` (lê o parquet que ela gera).
    """
    from src.inference import multiplicidade, tendencia
    hiato = pd.read_parquet(OUTPUT_DIR / "hiato_racial.parquet").sort_values(["ano", "trimestre"]).reset_index(drop=True)
    resultados = []
    for nome_evento, (ano_evento, trimestre_evento) in EVENTOS_ESTRUTURAIS.items():
        q = tendencia.quebra_ewc(hiato["ano"], hiato["trimestre"], hiato["hiato_percentual"], (ano_evento, trimestre_evento))
        resultados.append({"evento": nome_evento, "ano_evento": ano_evento, "trimestre_evento": trimestre_evento, **q,
                           "coef_mudanca_inclinacao_pp_por_ano": q["coef_mudanca_inclinacao"]})
    df = pd.DataFrame(resultados)
    # p mínimo de patamar e inclinação por evento, Bonferroni ×2 dentro do evento; BH entre eventos
    df["p_valor"] = np.minimum(2 * df[["p_valor_mudanca_patamar", "p_valor_mudanca_inclinacao"]].min(axis=1), 1.0)
    df = multiplicidade.adicionar_fdr(df, None, coluna_p="p_valor")
    df["significativo_a_5pct"] = df["significativo_fdr"]
    destino = OUTPUT_DIR / "quebra_estrutural.parquet"
    salvar_tabela(df, destino, se_metodo=tendencia.METODO, familia_fdr="os 3 eventos (BH); patamar e inclinação "
                  "combinados por Bonferroni dentro do evento")
    print(f"quebra_estrutural.parquet: {len(df)} linhas", flush=True)
    print(df.to_string(index=False), flush=True)


PARES_RITMO_CONVERGENCIA = [
    ("Branca-Negra", "hiato_racial.parquet"),
    ("Branca-Indígena", "hiato_branca_indigena.parquet"),
    ("Preta-Parda", "hiato_preta_parda.parquet"),
]


def gerar_ritmo_convergencia() -> None:
    """Ritmo de convergência do hiato de renda (%) nos TRÊS pares — Branca-Negra,
    Branca-Indígena, Preta-Parda — por tendência linear em cada série publicada.

    Desde a Onda 2 (13/10/2026; R6 da auditoria; estudo B1): EP **EWC** com Newey-West e GLS
    AR(1) ao lado (`src/inference/tendencia.py`). `tendencia_confiavel` = os três IC excluem
    zero (antes: R² ≥ 0,1, critério sem inferência). A versão suavizada de Branca-Indígena
    saiu (a média móvel cria a autocorrelação que o EP ignorava) e o "anos para zerar" saiu
    desta tabela: a projeção condicional, com premissas, é o B6 (`bloco_b`). Inclinação em
    log (% ao ano) só quando a série é toda positiva.
    """
    from src.inference import tendencia
    resultados = []
    for nome_par, arquivo in PARES_RITMO_CONVERGENCIA:
        caminho = OUTPUT_DIR / arquivo
        if not caminho.exists():
            print(f"  aviso: {arquivo} não encontrado, pulando {nome_par}", flush=True)
            continue
        serie = pd.read_parquet(caminho).sort_values(["ano", "trimestre"]).reset_index(drop=True)
        serie = serie.dropna(subset=["hiato_percentual"])
        if len(serie) < 8:
            continue
        t = tendencia.tempo_anos(serie["ano"], serie["trimestre"])
        r = tendencia.tendencia_hac(t, serie["hiato_percentual"])
        linha = {"par": nome_par, "n_trimestres": len(serie), "hiato_percentual_atual": serie["hiato_percentual"].iloc[-1],
                 "inclinacao_pp_por_ano": r["inclinacao_por_ano"], "ic_inferior": r["ic_inferior"],
                 "ic_superior": r["ic_superior"], "ep_ewc": r["ep_ewc"], "p_valor_inclinacao": r["p_valor_ewc"],
                 "ep_newey_west": r["ep_newey_west"], "inclinacao_gls_ar1": r["inclinacao_gls_ar1"],
                 "ep_gls_ar1": r["ep_gls_ar1"], "rho_residuos": r["rho_residuos"], "r2": r["r2"],
                 "ep_iid": r["ep_iid"], "tendencia_confiavel": r["tendencia_confiavel"]}
        if (serie["hiato_percentual"] > 0).all():
            rl = tendencia.tendencia_hac(t, np.log(serie["hiato_percentual"]))
            linha.update({"inclinacao_pct_por_ano_log": 100 * rl["inclinacao_por_ano"],
                          "ic_log_inferior": 100 * rl["ic_inferior"], "ic_log_superior": 100 * rl["ic_superior"],
                          "tendencia_log_confiavel": rl["tendencia_confiavel"]})
        resultados.append(linha)

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "ritmo_convergencia_hiatos.parquet"
    salvar_tabela(df, destino, se_metodo=tendencia.METODO)
    print(f"ritmo_convergencia_hiatos.parquet: {len(df)} linhas", flush=True)
    print(df[["par", "hiato_percentual_atual", "inclinacao_pp_por_ano", "ic_inferior", "ic_superior",
              "tendencia_confiavel"]].to_string(index=False), flush=True)


def gerar_informalidade(con: duckdb.DuckDBPyConnection) -> None:
    """% com carteira assinada, % estatutário/militar e % contribuinte de previdência por
    raça x gênero x faixa etária — ver decodificação de VD4009/VD4012 em
    docs/LIMITACOES_E_METODOLOGIA.md.

    - `pct_com_carteira`: só CLT (VD4009 01, 03, 05) entre os empregados privados, domésticos
      e públicos (01–06). Até 13/10/2026 militar/estatutário (07) contava como "com carteira",
      no numerador e no denominador (R19; decisão do Ponto de parada 3).
    - `pct_estatutario_militar`: militar/estatutário (07) entre todos os empregados (01–07).
    - `pct_contribui_previdencia`: entre TODOS os ocupados (cobre também conta-própria e
      empregador)."""
    select_agregado = """
           ano, trimestre, raca_cor, sexo, faixa_etaria,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(peso) FILTER (WHERE tem_carteira_assinada IS NOT NULL) AS pop_empregados,
           SUM(peso) FILTER (WHERE vinculo_trabalho = 'Estatutário/militar') AS pop_estatutario_militar,
           100.0 * COALESCE(SUM(peso) FILTER (WHERE tem_carteira_assinada), 0)
               / NULLIF(SUM(peso) FILTER (WHERE tem_carteira_assinada IS NOT NULL), 0)
               AS pct_com_carteira,
           100.0 * COALESCE(SUM(peso) FILTER (WHERE vinculo_trabalho = 'Estatutário/militar'), 0)
               / NULLIF(SUM(peso) FILTER (WHERE vinculo_trabalho IN ('CLT', 'Sem carteira', 'Estatutário/militar')), 0)
               AS pct_estatutario_militar,
           100.0 * COALESCE(SUM(peso) FILTER (WHERE contribui_previdencia), 0)
               / NULLIF(SUM(peso) FILTER (WHERE contribui_previdencia IS NOT NULL), 0)
               AS pct_contribui_previdencia"""
    df = _agregar_por_geografia(con, select_agregado)
    inds = [IND_CARTEIRA, IND_ESTATUTARIO_MILITAR, IND_PREVIDENCIA]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria")), inds)
    destino = OUTPUT_DIR / "informalidade.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"informalidade.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_horas_trabalhadas(con: duckdb.DuckDBPyConnection) -> None:
    """Horas habitualmente trabalhadas no trabalho principal (V4039) e uma renda-por-hora
    aproximada (renda habitual mensal do trabalho principal / (horas semanais x 4,345
    semanas/mês)), na população de referência (desde a Onda 1; antes: VD4031 e VD4019,
    todos os trabalhos, 14+) por
    raça x gênero x faixa etária — testa se o hiato de renda diminui quando controlado
    por jornada (relevante sobretudo pro hiato de GÊNERO, historicamente ligado a
    jornada menor por trabalho de cuidado não-remunerado)."""
    select_agregado = """
           ano, trimestre, raca_cor, sexo, faixa_etaria,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(horas_trabalho_principal_14mais * peso)
               / NULLIF(SUM(peso) FILTER (WHERE horas_trabalho_principal_14mais IS NOT NULL), 0)
               AS horas_semanais_media,
           SUM((renda_14mais_habitual_real / NULLIF(horas_trabalho_principal_14mais * 4.345, 0)) * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_14mais_habitual_real IS NOT NULL
                                            AND horas_trabalho_principal_14mais > 0), 0)
               AS renda_por_hora_real_media"""
    df = _agregar_por_geografia(con, select_agregado)
    inds = [IND_HORAS, IND_RENDA_HORA]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria")), inds)
    destino = OUTPUT_DIR / "horas_trabalhadas.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"horas_trabalhadas.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_alfabetizacao(con: duckdb.DuckDBPyConnection) -> None:
    """% alfabetizado (V3001) por raça x gênero x faixa etária, Brasil apenas (célula
    fina demais pra abrir também por geografia com qualidade). Capta analfabetismo
    residual em cohorts mais velhas — complementa nivel_instrucao (que só mostra o
    nível já CONCLUÍDO).

    NÃO inclui frequência escolar. Correção de 13/10/2026 (E11 da auditoria Rodada 2): este
    docstring tratava `V3014` como frequência escolar e concluía, pela cobertura de ~6–8%
    entre 14–17 anos, que o indicador era inviável. `V3014` é "concluiu o curso que
    frequentou" e só se aplica a quem frequentou um curso antes; a cobertura baixa é
    esperada. Frequência escolar é `V3002` ("frequenta escola?"), já extraída no extrato v2
    (E1 do plano de análise usa `V3002`)."""
    query = """
        SELECT 'brasil' AS nivel_geografico, 'Brasil' AS geografia,
               ano, trimestre, raca_cor, sexo, faixa_etaria,
               COUNT(*) AS n_amostra,
               SUM(peso) AS populacao_estimada,
               100.0 * COALESCE(SUM(peso) FILTER (WHERE alfabetizado), 0)
                   / NULLIF(SUM(peso) FILTER (WHERE alfabetizado IS NOT NULL), 0)
                   AS pct_alfabetizado
        FROM base
        GROUP BY ano, trimestre, raca_cor, sexo, faixa_etaria
    """
    df = con.execute(query).df()
    inds = [IND_ALFABETIZADO]
    prec = _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria"), niveis=NIVEL_BRASIL)
    df = _anexar_precisao(df, prec, inds)
    destino = OUTPUT_DIR / "alfabetizacao.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"alfabetizacao.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_desalento_subutilizacao(con: duckdb.DuckDBPyConnection) -> None:
    """Vai além da taxa de desocupação simples (já em ocupacao.parquet): entre quem
    está FORA da força de trabalho, qual % está na 'força de trabalho potencial'
    (queria e poderia trabalhar, mas não é contada como desocupada) e qual % está
    desalentada (desistiu de procurar) — a literatura aponta que isso afeta
    desproporcionalmente a população negra. Por raça x gênero x faixa etária."""
    select_agregado = """
           ano, trimestre, raca_cor, sexo, faixa_etaria,
           SUM(peso) AS populacao_estimada,
           SUM(peso) FILTER (WHERE forca_trabalho = '2') AS pop_fora_forca_trabalho,
           100.0 * COALESCE(SUM(peso) FILTER (WHERE forca_trabalho_potencial), 0)
               / NULLIF(SUM(peso) FILTER (WHERE forca_trabalho_potencial IS NOT NULL), 0)
               AS pct_forca_trabalho_potencial,
           100.0 * COALESCE(SUM(peso) FILTER (WHERE desalentado), 0)
               / NULLIF(SUM(peso) FILTER (WHERE forca_trabalho = '2'), 0)
               AS pct_desalento"""
    df = _agregar_por_geografia(con, select_agregado)
    inds = [IND_DESALENTO, IND_FORCA_POTENCIAL]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria")), inds)
    destino = OUTPUT_DIR / "desalento_subutilizacao.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"desalento_subutilizacao.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_sobrequalificacao(con: duckdb.DuckDBPyConnection) -> None:
    """% de pessoas com Superior completo que estão em 'Ocupações elementares'
    (grupamento_ocupacional/VD4011, categoria 09 — o grupo ISCO major 9, proxy padrão
    de sobre-qualificação/mismatch credencial-ocupação na literatura de economia do
    trabalho) — mesmo diploma, resultado profissional diferente por raça? Por raça x
    gênero, Brasil + geografias."""
    select_agregado = """
           ano, trimestre, raca_cor, sexo,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(peso) FILTER (WHERE nivel_instrucao = 'Superior completo' AND grupamento_ocupacional IS NOT NULL)
               AS pop_superior_completo_ocupado,
           100.0 * COALESCE(SUM(peso) FILTER (WHERE nivel_instrucao = 'Superior completo'
                                        AND grupamento_ocupacional = 'Ocupações elementares'), 0)
               / NULLIF(SUM(peso) FILTER (WHERE nivel_instrucao = 'Superior completo'
                                             AND grupamento_ocupacional IS NOT NULL), 0)
               AS pct_sobrequalificado"""
    df = _agregar_por_geografia(con, select_agregado, incluir_faixa_etaria=False)
    inds = [IND_SOBREQUALIFICADO]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo")), inds)
    destino = OUTPUT_DIR / "sobrequalificacao.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"sobrequalificacao.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_hiato_racial(con: duckdb.DuckDBPyConnection) -> None:
    """Hiato de renda Branca vs. Negra (Preta+Parda), trimestre a trimestre, COM teste
    de significância (Welch) — usa `pnadc_core.tabela_hiatos_significancia`, que precisa
    dos microdados (não das médias já agregadas) pra calcular erro padrão corretamente.
    Roda uma query por trimestre em vez de uma vez só pra manter a tabela intermediária
    pequena na memória do pandas (58 trimestres x algumas centenas de milhares de linhas
    cada seria pesado de concatenar tudo de uma vez)."""
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()

    resultados = []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, renda_referencia_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Branca', 'Preta', 'Parda')
              AND {pop.filtro_sql()}
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})

        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_referencia_real", "raca_cor", grupo_referencia="Negra", peso="peso", upa="upa", estrato="estrato"
        )
        if "Branca" not in tabela.index:
            continue
        linha_branca = tabela.loc["Branca"]
        media_negra = tabela.loc["Negra", "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre,
            "renda_media_branca": linha_branca["media"],
            "renda_media_negra": media_negra,
            "hiato_absoluto": linha_branca["hiato_media"],
            "hiato_percentual": 100 * linha_branca["hiato_media"] / media_negra if media_negra else None,
            "ic_inferior": linha_branca["ic_inferior"],
            "ic_superior": linha_branca["ic_superior"],
            "p_valor": linha_branca["p_valor"],
            "significativo": linha_branca["significativo"],
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "hiato_racial.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    n_nao_significativo = (~df["significativo"]).sum()
    print(f"hiato_racial.parquet: {len(df):,} linhas".replace(",", "."), flush=True)
    if n_nao_significativo:
        print(
            f"  aviso: {n_nao_significativo} trimestre(s) com hiato Branca-Negra "
            "NÃO significativo a 95% (checar antes de destacar no gráfico)", flush=True,
        )


def gerar_hiato_preta_parda(con: duckdb.DuckDBPyConnection) -> None:
    """Espelha `gerar_hiato_racial`, mas DENTRO da população negra: Preta vs. Parda,
    sem combinar as duas (a regra do projeto é nunca pré-combinar Preta+Parda na base —
    só combina na hora de montar 'Negra' pra comparar com Branca/Indígena). Referência é
    Parda (o maior dos dois grupos); o hiato reportado é o quanto Preta ganha a mais/menos
    que Parda."""
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()

    resultados = []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Preta', 'Parda')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue

        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_habitual_real", "raca_cor", grupo_referencia="Parda", peso="peso", upa="upa", estrato="estrato"
        )
        if "Preta" not in tabela.index:
            continue
        linha_preta = tabela.loc["Preta"]
        media_parda = tabela.loc["Parda", "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre,
            "renda_media_preta": linha_preta["media"],
            "renda_media_parda": media_parda,
            "hiato_absoluto": linha_preta["hiato_media"],
            "hiato_percentual": 100 * linha_preta["hiato_media"] / media_parda if media_parda else None,
            "ic_inferior": linha_preta["ic_inferior"],
            "ic_superior": linha_preta["ic_superior"],
            "p_valor": linha_preta["p_valor"],
            "significativo": linha_preta["significativo"],
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "hiato_preta_parda.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    n_nao_significativo = (~df["significativo"]).sum()
    print(f"hiato_preta_parda.parquet: {len(df):,} linhas".replace(",", "."), flush=True)
    if n_nao_significativo:
        print(
            f"  aviso: {n_nao_significativo} trimestre(s) com hiato Preta-Parda "
            "NÃO significativo a 95% (checar antes de destacar no gráfico)", flush=True,
        )


def gerar_hiato_branca_indigena(con: duckdb.DuckDBPyConnection) -> None:
    """Espelha `gerar_hiato_racial`, mas Branca vs. Indígena em vez de Branca vs. Negra —
    trata as TRÊS populações em pé de igualdade (até agora só Negra tinha uma série
    histórica de hiato com teste de significância formal; Indígena só aparecia em
    renda.parquet, descritivamente). Amostra checada antes de escrever esta função: n
    mínimo por trimestre em nível Brasil é 354 (2014 T1) — bem acima do que Welch
    trimestre a trimestre precisa, SEM pooling nenhum."""
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()

    resultados = []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Branca', 'Indígena')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue

        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_habitual_real", "raca_cor", grupo_referencia="Indígena", peso="peso", upa="upa", estrato="estrato"
        )
        if "Branca" not in tabela.index:
            continue
        linha_branca = tabela.loc["Branca"]
        media_indigena = tabela.loc["Indígena", "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre,
            "renda_media_branca": linha_branca["media"],
            "renda_media_indigena": media_indigena,
            "hiato_absoluto": linha_branca["hiato_media"],
            "hiato_percentual": 100 * linha_branca["hiato_media"] / media_indigena if media_indigena else None,
            "ic_inferior": linha_branca["ic_inferior"],
            "ic_superior": linha_branca["ic_superior"],
            "p_valor": linha_branca["p_valor"],
            "significativo": linha_branca["significativo"],
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "hiato_branca_indigena.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    n_nao_significativo = (~df["significativo"]).sum()
    print(f"hiato_branca_indigena.parquet: {len(df):,} linhas".replace(",", "."), flush=True)
    if n_nao_significativo:
        print(
            f"  aviso: {n_nao_significativo} trimestre(s) com hiato Branca-Indígena "
            "NÃO significativo a 95% (checar antes de destacar no gráfico)", flush=True,
        )


# As 11 combinações de dimensões (além de raça sozinha, já coberta por
# gerar_hiato_racial/gerar_hiato_preta_parda acima) da seção "Renda média" do
# PPT — cada uma vira um parquet de hiato com teste de Welch, pro cruzamento raça x
# essas dimensões. Roda num só trimestre (o mais recente) em vez da série histórica
# inteira: gerar Welch por célula pra TODAS as combinações em TODOS os 58 trimestres
# seria caro e a maioria das células já fica fina o bastante com 1 trimestre só quando
# cruza 3 dimensões (sexo x faixa/geração x escolaridade).
DIMENSOES_HIATO_MULTIDIMENSIONAL: list[tuple[str, ...]] = [
    ("sexo",),
    ("faixa_etaria",),
    ("geracao",),
    ("nivel_instrucao",),
    ("sexo", "faixa_etaria"),
    ("sexo", "geracao"),
    ("sexo", "nivel_instrucao"),
    ("faixa_etaria", "nivel_instrucao"),
    ("geracao", "nivel_instrucao"),
    ("sexo", "faixa_etaria", "nivel_instrucao"),
    ("sexo", "geracao", "nivel_instrucao"),
]


def _nome_hiato_multidimensional(dims: tuple[str, ...], sufixo: str) -> str:
    apelidos = {
        "sexo": "genero", "faixa_etaria": "faixa_etaria", "geracao": "geracao",
        "nivel_instrucao": "escolaridade",
    }
    return "hiato_" + "_".join(apelidos[d] for d in dims) + f"_{sufixo}.parquet"


def _gerar_hiato_multidimensional_para_escopo(
    con: duckdb.DuckDBPyConnection, racas_incluidas: list[str], combinar_negra: bool,
    grupo_referencia: str, grupo_nao_referencia: str, sufixo: str,
) -> None:
    """Um único pull de microdados (trimestre mais recente) pro escopo (racas_incluidas
    + se combina Preta/Parda em Negra ou não), reaproveitado pra calcular o hiato de
    TODAS as 11 combinações de dimensões de uma vez (evita 11 queries repetidas no
    DuckDB pra cada escopo)."""
    (ultimo_ano, ultimo_trimestre) = con.execute(
        "SELECT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT 1"
    ).fetchone()
    racas_sql = "', '".join(racas_incluidas)
    micro = con.execute(f"""
        SELECT raca_cor, sexo, faixa_etaria, geracao, nivel_instrucao, renda_habitual_real, peso, upa, estrato
        FROM base
        WHERE ano = {ultimo_ano} AND trimestre = {ultimo_trimestre}
          AND raca_cor IN ('{racas_sql}')
          AND renda_habitual_real IS NOT NULL
    """).df()
    if combinar_negra:
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})

    for dims in DIMENSOES_HIATO_MULTIDIMENSIONAL:
        resultados = []
        for chave, grupo_df in micro.groupby(list(dims), dropna=True):
            chave = chave if isinstance(chave, tuple) else (chave,)
            racas_presentes = set(grupo_df["raca_cor"].unique())
            if grupo_referencia not in racas_presentes or grupo_nao_referencia not in racas_presentes:
                continue
            tabela = pnadc_core.tabela_hiatos_significancia(
                grupo_df, "renda_habitual_real", "raca_cor",
                grupo_referencia=grupo_referencia, peso="peso", upa="upa", estrato="estrato",
            )
            if grupo_nao_referencia not in tabela.index or grupo_referencia not in tabela.index:
                continue
            linha = tabela.loc[grupo_nao_referencia]
            media_ref = tabela.loc[grupo_referencia, "media"]
            linha_resultado = dict(zip(dims, chave))
            linha_resultado.update({
                "ano": ultimo_ano, "trimestre": ultimo_trimestre,
                "n_amostra": len(grupo_df),
                f"renda_media_{grupo_nao_referencia.lower()}": linha["media"],
                f"renda_media_{grupo_referencia.lower()}": media_ref,
                "hiato_absoluto": linha["hiato_media"],
                "hiato_percentual": 100 * linha["hiato_media"] / media_ref if media_ref else None,
                "p_valor": linha["p_valor"],
                "significativo": linha["significativo"],
                **_supressao_hiato(linha, grupo_nao_referencia, grupo_referencia),
            })
            resultados.append(linha_resultado)

        df = pd.DataFrame(resultados)
        nome_arquivo = _nome_hiato_multidimensional(dims, sufixo)
        df = salvar_com_inferencia(df, OUTPUT_DIR / nome_arquivo, familia=None)
        n_nao_significativo = int((~df["significativo"]).sum()) if not df.empty else 0
        aviso = f" ({n_nao_significativo} célula(s) não-significativa(s))" if n_nao_significativo else ""
        print(f"{nome_arquivo}: {len(df):,} linhas".replace(",", ".") + aviso, flush=True)


def gerar_hiatos_multidimensionais(con: duckdb.DuckDBPyConnection) -> None:
    """Gera as 22 combinações de hiato (11 combinações de dimensões x 2 escopos:
    Branca-vs-Negra e Preta-vs-Parda) da seção "Renda média" do PPT, todas com
    teste de Welch — ver `DIMENSOES_HIATO_MULTIDIMENSIONAL` e
    `_gerar_hiato_multidimensional_para_escopo`."""
    _gerar_hiato_multidimensional_para_escopo(
        con, racas_incluidas=["Branca", "Preta", "Parda"], combinar_negra=True,
        grupo_referencia="Negra", grupo_nao_referencia="Branca", sufixo="todas",
    )
    _gerar_hiato_multidimensional_para_escopo(
        con, racas_incluidas=["Preta", "Parda"], combinar_negra=False,
        grupo_referencia="Parda", grupo_nao_referencia="Preta", sufixo="pretaparda",
    )


FAIXAS_ETARIAS_ORDEM = ["14-17", "18-24", "25-39", "40-59", "60+"]
NIVEIS_INSTRUCAO_ORDEM = [
    "Sem instrução e menos de 1 ano de estudo",
    "Fundamental incompleto ou equivalente",
    "Fundamental completo ou equivalente",
    "Médio incompleto ou equivalente",
    "Médio completo ou equivalente",
    "Superior incompleto ou equivalente",
    "Superior completo",
]
GERACOES_COM_AMOSTRA = [
    "Baby Boomer (1946-1964)", "Geração X (1965-1980)",
    "Millennial (1981-1996)", "Geração Z (1997-2012)",
]


def gerar_hiato_historico_por_categoria(
    con: duckdb.DuckDBPyConnection, col_dim: str, categorias: list[str], racas_incluidas: list[str],
    combinar_negra: bool, grupo_referencia: str, grupo_nao_referencia: str, nome_saida: str,
) -> None:
    """Generaliza `gerar_hiato_por_geracao`: hiato trimestre a trimestre (todos os 58),
    COM teste de Welch, DENTRO de cada categoria de `col_dim` — dá série histórica pras
    aberturas (gênero, faixa etária, escolaridade) que antes só tinham o snapshot do
    trimestre mais recente em `gerar_hiatos_multidimensionais`. `combinar_negra=True`
    compara Branca vs. Negra (Preta+Parda combinadas); `False` compara Preta vs. Parda
    sem combinar."""
    racas_sql = "', '".join(racas_incluidas)
    categorias_sql = "', '".join(categorias)
    combinacoes = con.execute(f"""
        SELECT DISTINCT ano, trimestre, {col_dim} FROM base
        WHERE {col_dim} IN ('{categorias_sql}')
        ORDER BY ano, trimestre, {col_dim}
    """).df()

    resultados = []
    for _, row in combinacoes.iterrows():
        ano, trimestre, categoria = int(row["ano"]), int(row["trimestre"]), row[col_dim]
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre} AND {col_dim} = '{categoria}'
              AND raca_cor IN ('{racas_sql}')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        if combinar_negra:
            micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        racas_presentes = set(micro["raca_cor"].unique())
        if grupo_referencia not in racas_presentes or grupo_nao_referencia not in racas_presentes:
            continue
        tabela = pnadc_core.tabela_hiatos_significancia(
            micro, "renda_habitual_real", "raca_cor", grupo_referencia=grupo_referencia, peso="peso", upa="upa", estrato="estrato"
        )
        if grupo_nao_referencia not in tabela.index:
            continue
        linha = tabela.loc[grupo_nao_referencia]
        media_ref = tabela.loc[grupo_referencia, "media"]
        resultados.append({
            "ano": ano, "trimestre": trimestre, col_dim: categoria,
            f"renda_media_{grupo_nao_referencia.lower()}": linha["media"],
            f"renda_media_{grupo_referencia.lower()}": media_ref,
            "hiato_absoluto": linha["hiato_media"],
            "hiato_percentual": 100 * linha["hiato_media"] / media_ref if media_ref else None,
            "p_valor": linha["p_valor"], "significativo": linha["significativo"],
            **_supressao_hiato(linha, grupo_nao_referencia, grupo_referencia),
        })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / nome_saida
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"])
    print(f"{nome_saida}: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_hiatos_historicos_por_categoria(con: duckdb.DuckDBPyConnection) -> None:
    """Roda `gerar_hiato_historico_por_categoria` pras 3 dimensões (gênero, faixa
    etária, escolaridade) x 2 escopos, mais geração (só Preta/Parda — a versão Branca
    vs. Negra já existe em `hiato_por_geracao.parquet`, gerada por
    `gerar_hiato_por_geracao`)."""
    gerar_hiato_historico_por_categoria(
        con, "sexo", ["Homem", "Mulher"], ["Branca", "Preta", "Parda"], True,
        "Negra", "Branca", "hiato_genero_historico_todas.parquet",
    )
    gerar_hiato_historico_por_categoria(
        con, "sexo", ["Homem", "Mulher"], ["Preta", "Parda"], False,
        "Parda", "Preta", "hiato_genero_historico_pretaparda.parquet",
    )
    gerar_hiato_historico_por_categoria(
        con, "faixa_etaria", FAIXAS_ETARIAS_ORDEM, ["Branca", "Preta", "Parda"], True,
        "Negra", "Branca", "hiato_faixa_etaria_historico_todas.parquet",
    )
    gerar_hiato_historico_por_categoria(
        con, "faixa_etaria", FAIXAS_ETARIAS_ORDEM, ["Preta", "Parda"], False,
        "Parda", "Preta", "hiato_faixa_etaria_historico_pretaparda.parquet",
    )
    gerar_hiato_historico_por_categoria(
        con, "nivel_instrucao", NIVEIS_INSTRUCAO_ORDEM, ["Branca", "Preta", "Parda"], True,
        "Negra", "Branca", "hiato_escolaridade_historico_todas.parquet",
    )
    gerar_hiato_historico_por_categoria(
        con, "nivel_instrucao", NIVEIS_INSTRUCAO_ORDEM, ["Preta", "Parda"], False,
        "Parda", "Preta", "hiato_escolaridade_historico_pretaparda.parquet",
    )
    gerar_hiato_historico_por_categoria(
        con, "geracao", GERACOES_COM_AMOSTRA, ["Preta", "Parda"], False,
        "Parda", "Preta", "hiato_geracao_historico_pretaparda.parquet",
    )


def gerar_gini_por_raca(con: duckdb.DuckDBPyConnection) -> None:
    """Coeficiente de Gini ponderado da renda habitual real, calculado DENTRO de cada
    raça — usa `pnadc_core.gini_ponderado_por_grupo`, função já portada do notebook
    original mas nunca chamada até agora. Pergunta diferente do hiato ENTRE raças: aqui
    é sobre desigualdade DENTRO de cada grupo — a distribuição de renda entre os
    próprios negros está ficando mais ou menos desigual ao longo do tempo, e o mesmo
    pra brancos? Indígena entra com a mesma ressalva de amostra pequena de sempre."""
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()

    resultados = []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, renda_referencia_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Branca', 'Preta', 'Parda', 'Indígena', 'Amarela')
              AND {pop.filtro_sql()}
        """).df()
        if micro.empty:
            continue
        # Amarela entra desde a Onda 1 (A4; decisão do Ponto de parada 2); Ignorado fica fora
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        gini = pnadc_core.gini_ponderado_por_grupo(micro, "renda_referencia_real", by=["raca_cor"], peso="peso")
        gini["ano"] = ano
        gini["trimestre"] = trimestre
        resultados.append(gini)

    df = pd.concat(resultados, ignore_index=True)
    destino = OUTPUT_DIR / "gini_por_raca.parquet"
    salvar_tabela(df, destino)
    print(f"gini_por_raca.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_theil_racial(con: duckdb.DuckDBPyConnection, n_trimestres: int | None = None) -> None:
    """Decompõe a desigualdade TOTAL de renda (índice de Theil T) em quanto vem de
    diferença ENTRE raças (Branca/Negra/Indígena/Amarela; Amarela desde a Onda 1) vs. quanto vem de desigualdade DENTRO
    de cada raça — usa `pnadc_core.decomposicao_theil_entre_dentro` (nova, validada com
    dado sintético antes de rodar aqui). Complementa o Gini por raça acima: aquele mede
    desigualdade dentro de cada grupo isoladamente; este mede que FATIA da desigualdade
    total do Brasil o próprio recorte racial explica — e como essa fatia muda ao longo
    do tempo. `n_trimestres=None` roda todos os 58; passar um número menor pra teste
    rápido."""
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()
    if n_trimestres:
        trimestres = trimestres.tail(n_trimestres)

    resultados = []
    for _, row in trimestres.iterrows():
        ano, trimestre = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, renda_referencia_real, peso, upa, estrato
            FROM base
            WHERE ano = {ano} AND trimestre = {trimestre}
              AND raca_cor IN ('Branca', 'Preta', 'Parda', 'Indígena', 'Amarela')
              AND {pop.filtro_sql()}
        """).df()
        if micro.empty:
            continue
        # Amarela entra desde a Onda 1 (A4; decisão do Ponto de parada 2); Ignorado fica fora
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        resumo, _ = pnadc_core.decomposicao_theil_entre_dentro(micro, "renda_referencia_real", "raca_cor", "peso")
        resumo["ano"] = ano
        resumo["trimestre"] = trimestre
        resultados.append(resumo)

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / "theil_racial.parquet"
    salvar_tabela(df, destino)
    print(f"theil_racial.parquet: {len(df):,} linhas".replace(",", "."), flush=True)
    print(f"  Trimestre mais recente: {df['pct_entre_grupos'].iloc[-1]:.1f}% da desigualdade "
          f"total vem de diferenças ENTRE raças, {df['pct_dentro_grupos'].iloc[-1]:.1f}% de "
          "dentro de cada raça", flush=True)


def gerar_renda_multidimensional_faixa(con: duckdb.DuckDBPyConnection, n_trimestres: int = 8) -> None:
    """Cruza renda com raça x sexo x faixa_etaria x nivel_instrucao x
    grupamento_ocupacional — estende `gerar_renda_completa` adicionando ocupação, pra
    fechar as combinações raça×faixa_etaria×ocupação e raça×faixa_etaria×escolaridade
    que ainda não tinham gráfico próprio (só apareciam embutidas no heatmap de 4
    dimensões, sem ocupação). Só ocupados com ocupação identificada (universo em que
    "ocupação" faz sentido), últimos `n_trimestres` agrupados — abrir mais uma dimensão
    de 11 categorias deixaria as células por trimestre pequenas demais (mesmo padrão de
    `gerar_decomposicao_hiato_ocupacional`/`gerar_decomposicao_oaxaca_blinder`). Brasil
    apenas — já são 5 dimensões, abrir também por geografia deixaria a maioria das
    células com amostra residual."""
    select_agregado = f"""
           raca_cor, sexo, faixa_etaria, nivel_instrucao, grupamento_ocupacional,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(renda_14mais_habitual_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_14mais_habitual_real IS NOT NULL), 0)
               AS renda_habitual_real_media"""
    query = f"""
        SELECT {select_agregado}
        FROM base
        WHERE grupamento_ocupacional IS NOT NULL
          AND (ano, trimestre) IN (
              SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres})
          )
        GROUP BY raca_cor, sexo, faixa_etaria, nivel_instrucao, grupamento_ocupacional"""
    df = con.execute(query).df()
    df = df[df["nivel_instrucao"].notna()]
    inds = [IND_RENDA_14]
    ultimos = ("(ano, trimestre) IN (SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base "
               f"ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres}))")
    prec = _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"),
                             niveis=NIVEL_BRASIL, por_trimestre=False,
                             filtro="grupamento_ocupacional IS NOT NULL", trimestres_sql=ultimos)
    df = _anexar_precisao(df, prec.drop(columns=["nivel_geografico", "geografia"]), inds)
    destino = OUTPUT_DIR / "renda_multidimensional_faixa.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"renda_multidimensional_faixa.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_renda_multidimensional_geracao(con: duckdb.DuckDBPyConnection, n_trimestres: int = 8) -> None:
    """Igual a `gerar_renda_multidimensional_faixa`, mas com geração no lugar de faixa
    etária — fecha raça×geração×ocupação e raça×geração×escolaridade, além de
    raça×gênero×geração e raça×gênero×ocupação (todas derivadas colapsando as
    dimensões que sobram desta mesma tabela, ver `graficos_fase1.py`)."""
    select_agregado = f"""
           raca_cor, sexo, geracao, nivel_instrucao, grupamento_ocupacional,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(renda_habitual_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_habitual_real IS NOT NULL), 0)
               AS renda_habitual_real_media"""
    query = f"""
        SELECT {select_agregado}
        FROM base
        WHERE grupamento_ocupacional IS NOT NULL
          AND (ano, trimestre) IN (
              SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres})
          )
        GROUP BY raca_cor, sexo, geracao, nivel_instrucao, grupamento_ocupacional"""
    df = con.execute(query).df()
    df = df[df["nivel_instrucao"].notna()]
    inds = [IND_RENDA]
    ultimos = ("(ano, trimestre) IN (SELECT ano, trimestre FROM (SELECT DISTINCT ano, trimestre FROM base "
               f"ORDER BY ano DESC, trimestre DESC LIMIT {n_trimestres}))")
    prec = _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "geracao", "nivel_instrucao", "grupamento_ocupacional"),
                             niveis=NIVEL_BRASIL, por_trimestre=False,
                             filtro="grupamento_ocupacional IS NOT NULL", trimestres_sql=ultimos)
    df = _anexar_precisao(df, prec.drop(columns=["nivel_geografico", "geografia"]), inds)
    destino = OUTPUT_DIR / "renda_multidimensional_geracao.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"renda_multidimensional_geracao.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_renda_completa(con: duckdb.DuckDBPyConnection) -> None:
    """Cruza renda com raça x sexo x faixa_etaria x nivel_instrucao TODAS AO MESMO TEMPO
    — o cruzamento mais fino do escopo. Só Brasil (as outras 4 dimensões já multiplicam
    bastante as combinações; abrir também por geografia deixaria a maioria das células
    com amostra residual)."""
    select_agregado = """
           ano, trimestre, raca_cor, sexo, faixa_etaria, nivel_instrucao,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(renda_14mais_habitual_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_14mais_habitual_real IS NOT NULL), 0)
               AS renda_habitual_real_media"""
    query = f"""
        SELECT 'brasil' AS nivel_geografico, 'Brasil' AS geografia, {select_agregado}
        FROM base
        GROUP BY ano, trimestre, raca_cor, sexo, faixa_etaria, nivel_instrucao"""
    df = con.execute(query).df()
    df = df[df["nivel_instrucao"].notna()]
    inds = [IND_RENDA_14]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria", "nivel_instrucao"), niveis=NIVEL_BRASIL), inds)
    destino = OUTPUT_DIR / "renda_completa.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"renda_completa.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_renda_completa_geracao(con: duckdb.DuckDBPyConnection) -> None:
    """Espelha `gerar_renda_completa`, trocando faixa_etaria por geracao — cruzamento
    raça x sexo x geração x nível de instrução, universo amplo (sem restrição de
    ocupação), Brasil, série histórica completa. Preenche a lacuna que
    `renda_multidimensional_geracao.parquet` deixa (aquele é só últimos 8 trimestres e
    só ocupados, porque também cruza com ocupação — aqui não precisamos de ocupação)."""
    select_agregado = """
           ano, trimestre, raca_cor, sexo, geracao, nivel_instrucao,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada,
           SUM(renda_habitual_real * peso)
               / NULLIF(SUM(peso) FILTER (WHERE renda_habitual_real IS NOT NULL), 0)
               AS renda_habitual_real_media"""
    query = f"""
        SELECT 'brasil' AS nivel_geografico, 'Brasil' AS geografia, {select_agregado}
        FROM base
        GROUP BY ano, trimestre, raca_cor, sexo, geracao, nivel_instrucao"""
    df = con.execute(query).df()
    df = df[df["nivel_instrucao"].notna()]
    inds = [IND_RENDA]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "geracao", "nivel_instrucao"), niveis=NIVEL_BRASIL), inds)
    destino = OUTPUT_DIR / "renda_completa_geracao.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"renda_completa_geracao.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_escolaridade(con: duckdb.DuckDBPyConnection) -> None:
    select_agregado = """
           ano, trimestre, raca_cor, sexo, faixa_etaria, nivel_instrucao,
           COUNT(*) AS n_amostra,
           SUM(peso) AS populacao_estimada"""
    df = _agregar_por_geografia(con, select_agregado, group_by_extra="nivel_instrucao")
    df = df[df["nivel_instrucao"].notna()]
    inds = [IND_POPULACAO]
    prec = _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria", "nivel_instrucao"))
    df = _anexar_precisao(df, prec, inds)
    destino = OUTPUT_DIR / "escolaridade.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"escolaridade.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_ocupacao(con: duckdb.DuckDBPyConnection) -> None:
    select_agregado = """
           ano, trimestre, raca_cor, sexo, faixa_etaria,
           COUNT(*) AS n_amostra,
           SUM(peso) FILTER (WHERE forca_trabalho = '1') AS pop_forca_trabalho,
           SUM(peso) FILTER (WHERE condicao_ocupacao = '1') AS pop_ocupados,
           SUM(peso) FILTER (WHERE condicao_ocupacao = '2') AS pop_desocupados,
           100.0 * COALESCE(SUM(peso) FILTER (WHERE condicao_ocupacao = '2'), 0)
               / NULLIF(SUM(peso) FILTER (WHERE forca_trabalho = '1'), 0)
               AS taxa_desocupacao_pct"""
    df = _agregar_por_geografia(con, select_agregado)
    inds = [IND_DESOCUPACAO]
    df = _anexar_precisao(df, _precisao_celulas(con, inds, _chaves("raca_cor", "sexo", "faixa_etaria")), inds)
    destino = OUTPUT_DIR / "ocupacao.parquet"
    salvar_tabela(df, destino, regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"ocupacao.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


# ===================================================================== #
# Aprofundamentos
# ===================================================================== #
SALARIO_MINIMO_NOMINAL = {
    2012: 622, 2013: 678, 2014: 724, 2015: 788, 2016: 880, 2017: 937, 2018: 954,
    2019: 998, 2020: 1045, 2021: 1100, 2022: 1212, 2023: 1320, 2024: 1412,
    # 2026: R$ 1.621 — no microdado, 12,7% de quem tem renda declara exatamente R$ 1.621 em 2026T2
    # (0,06% em R$ 1.630, o valor "anunciado" usado até 13/10/2026). Valor confirmado pelo Felipe em 13/10/2026.
    2025: 1518, 2026: 1621,
}


def gerar_hiato_capital_interior(con: duckdb.DuckDBPyConnection) -> None:
    """Hiato Branca vs. Negra por localização (Capital / Interior), trimestre a
    trimestre, com Welch — mesmo método de `gerar_hiato_regional`. Responde se a
    desigualdade racial de renda é mais um fenômeno das capitais ou do interior."""
    combos = con.execute(
        "SELECT DISTINCT ano, trimestre, localizacao FROM base WHERE localizacao IS NOT NULL "
        "ORDER BY ano, trimestre, localizacao"
    ).df()
    res = []
    for _, row in combos.iterrows():
        ano, tri, loc = int(row["ano"]), int(row["trimestre"]), row["localizacao"]
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato FROM base
            WHERE ano={ano} AND trimestre={tri} AND localizacao='{loc}'
              AND raca_cor IN ('Branca','Preta','Parda') AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        tab = pnadc_core.tabela_hiatos_significancia(micro, "renda_habitual_real", "raca_cor",
                                                    grupo_referencia="Negra", peso="peso", upa="upa", estrato="estrato")
        if "Branca" not in tab.index:
            continue
        lb, mn = tab.loc["Branca"], tab.loc["Negra", "media"]
        res.append({"ano": ano, "trimestre": tri, "localizacao": loc,
                    "renda_media_branca": lb["media"], "renda_media_negra": mn,
                    "hiato_absoluto": lb["hiato_media"],
                    "hiato_percentual": 100 * lb["hiato_media"] / mn if mn else None,
                    "p_valor": lb["p_valor"], "significativo": lb["significativo"],
                    **_supressao_hiato(lb, "Branca", "Negra")})
    df = pd.DataFrame(res)
    df = salvar_com_inferencia(df, OUTPUT_DIR / "hiato_capital_interior.parquet", familia=["ano", "trimestre"])
    print(f"hiato_capital_interior.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_desocupacao_por_escolaridade(con: duckdb.DuckDBPyConnection) -> None:
    """Taxa de desocupação por raça × nível de instrução, trimestre a trimestre, Brasil.
    Responde: mais diploma fecha o gap de EMPREGO como (parcialmente) fecha o de salário?
    Universo: pessoas na força de trabalho (forca_trabalho='1'); desocupada = condicao
    de ocupação '2'."""
    df = con.execute(f"""
        SELECT ano, trimestre,
               CASE WHEN raca_cor IN ('Preta','Parda') THEN 'Negra' ELSE raca_cor END AS raca_cor,
               nivel_instrucao,
               COALESCE(SUM(peso) FILTER (WHERE condicao_ocupacao='2'), 0) AS pop_desocupados,  -- Desvio 75 (a)
               SUM(peso) AS pop_forca,
               COUNT(*) AS n_amostra
        FROM base
        WHERE forca_trabalho='1' AND nivel_instrucao IS NOT NULL
          AND raca_cor IN ('Branca','Preta','Parda','Indígena')
        GROUP BY 1,2,3,4
    """).df()
    df["taxa_desocupacao_pct"] = 100 * df["pop_desocupados"] / df["pop_forca"]
    inds = [IND_DESOCUPACAO]
    prec = _precisao_celulas(
        con, inds, _chaves("nivel_instrucao", raca_cor=RACA_NEGRA_SQL), niveis=NIVEL_BRASIL,
        filtro="nivel_instrucao IS NOT NULL AND raca_cor IN ('Branca','Preta','Parda','Indígena')")
    df = _anexar_precisao(df, prec.drop(columns=["nivel_geografico", "geografia"]), inds)
    salvar_tabela(df, OUTPUT_DIR / "desocupacao_por_escolaridade.parquet", regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"desocupacao_por_escolaridade.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_hiato_formal_informal(con: duckdb.DuckDBPyConnection) -> None:
    """Renda média e hiato Branca vs. Negra DENTRO do setor formal e DENTRO do informal,
    trimestre a trimestre, Brasil. Formal = contribui para a previdência (proxy padrão de
    formalidade que vale para todos os ocupados, não só empregados). Welch em cada
    (trimestre × setor)."""
    combos = con.execute("""
        SELECT DISTINCT ano, trimestre,
               CASE WHEN contribui_previdencia THEN 'Formal' ELSE 'Informal' END AS setor
        FROM base WHERE contribui_previdencia IS NOT NULL AND renda_habitual_real IS NOT NULL
        ORDER BY ano, trimestre, setor
    """).df()
    res = []
    for _, row in combos.iterrows():
        ano, tri, setor = int(row["ano"]), int(row["trimestre"]), row["setor"]
        flag = "TRUE" if setor == "Formal" else "FALSE"
        micro = con.execute(f"""
            SELECT raca_cor, renda_habitual_real, peso, upa, estrato FROM base
            WHERE ano={ano} AND trimestre={tri} AND contribui_previdencia={flag}
              AND raca_cor IN ('Branca','Preta','Parda') AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        tab = pnadc_core.tabela_hiatos_significancia(micro, "renda_habitual_real", "raca_cor",
                                                    grupo_referencia="Negra", peso="peso", upa="upa", estrato="estrato")
        if "Branca" not in tab.index:
            continue
        lb, mn = tab.loc["Branca"], tab.loc["Negra", "media"]
        res.append({"ano": ano, "trimestre": tri, "setor": setor,
                    "renda_media_branca": lb["media"], "renda_media_negra": mn,
                    "hiato_absoluto": lb["hiato_media"],
                    "hiato_percentual": 100 * lb["hiato_media"] / mn if mn else None,
                    "p_valor": lb["p_valor"], "significativo": lb["significativo"],
                    **_supressao_hiato(lb, "Branca", "Negra")})
    df = pd.DataFrame(res)
    df = salvar_com_inferencia(df, OUTPUT_DIR / "hiato_formal_informal.parquet", familia=["ano", "trimestre"])
    print(f"hiato_formal_informal.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_faixas_salario_minimo(con: duckdb.DuckDBPyConnection) -> None:
    """% da população ocupada (com renda > 0) ganhando até 1, até 2 e acima de 3
    salários mínimos, por raça, trimestre a trimestre, Brasil. Usa renda HABITUAL
    NOMINAL comparada ao salário mínimo NOMINAL do ano (`SALARIO_MINIMO_NOMINAL`)."""
    linhas = []
    for ano, sm in SALARIO_MINIMO_NOMINAL.items():
        d = con.execute(f"""
            SELECT trimestre,
                   CASE WHEN raca_cor IN ('Preta','Parda') THEN 'Negra' ELSE raca_cor END AS raca_cor,
                   SUM(peso) AS pop,
                   -- Desvio 75 (a): 0, não NULL, quando ninguém da célula está na faixa
                   COALESCE(SUM(peso) FILTER (WHERE renda_habitual_nominal <= {sm}), 0) AS ate_1sm,
                   COALESCE(SUM(peso) FILTER (WHERE renda_habitual_nominal <= {2 * sm}), 0) AS ate_2sm,
                   COALESCE(SUM(peso) FILTER (WHERE renda_habitual_nominal > {3 * sm}), 0) AS acima_3sm
            FROM base
            WHERE ano={ano} AND renda_habitual_nominal IS NOT NULL AND renda_habitual_nominal > 0
              AND raca_cor IN ('Branca','Preta','Parda','Indígena')
            GROUP BY 1,2
        """).df()
        d["ano"] = ano
        d["salario_minimo"] = sm
        linhas.append(d)
    df = pd.concat(linhas, ignore_index=True)
    for c in ("ate_1sm", "ate_2sm", "acima_3sm"):
        df[f"pct_{c}"] = 100 * df[c] / df["pop"]
    sm = "CASE ano " + " ".join(f"WHEN {a} THEN {v}" for a, v in SALARIO_MINIMO_NOMINAL.items()) + " END"
    dom = "renda_habitual_nominal IS NOT NULL AND renda_habitual_nominal > 0"
    inds = [IndicadorPrecisao("ate_1sm", _bool_sql(f"renda_habitual_nominal <= {sm}"), dom),
            IndicadorPrecisao("ate_2sm", _bool_sql(f"renda_habitual_nominal <= 2 * {sm}"), dom),
            IndicadorPrecisao("acima_3sm", _bool_sql(f"renda_habitual_nominal > 3 * {sm}"), dom)]
    prec = _precisao_celulas(
        con, inds, _chaves(raca_cor=RACA_NEGRA_SQL), niveis=NIVEL_BRASIL,
        filtro="raca_cor IN ('Branca','Preta','Parda','Indígena')",
        trimestres_sql=f"ano IN ({', '.join(str(a) for a in SALARIO_MINIMO_NOMINAL)})")
    df = _anexar_precisao(df, prec.drop(columns=["nivel_geografico", "geografia"]), inds)
    salvar_tabela(df, OUTPUT_DIR / "faixas_salario_minimo.parquet", regra_supressao=precisao.REGRA_SUPRESSAO)
    print(f"faixas_salario_minimo.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_oaxaca_blinder_temporal(con: duckdb.DuckDBPyConnection) -> None:
    """Oaxaca-Blinder (log-renda, controles faixa etária + escolaridade + ocupação) e
    RIF de P10/P50/P90 — a MESMA decomposição de `gerar_decomposicao_oaxaca_blinder`,
    mas rodada UMA VEZ POR ANO (todos os trimestres do ano agrupados), 2012→2026.
    Responde: a parcela NÃO-explicada (mesma composição, retorno diferente — parte do hiato
    não associada às covariáveis incluídas; não é medida de discriminação) está caindo
    conforme a escolaridade de negros sobe, ou fica travada?
    """
    controles = ["faixa_etaria", "nivel_instrucao", "grupamento_ocupacional"]
    anos = [r[0] for r in con.execute("SELECT DISTINCT ano FROM base ORDER BY ano").fetchall()]
    res = []
    for ano in anos:
        micro = con.execute(f"""
            SELECT raca_cor, faixa_etaria, nivel_instrucao, grupamento_ocupacional,
                   renda_habitual_real, peso, upa
            FROM base
            WHERE ano={ano} AND raca_cor IN ('Branca','Preta','Parda')
              AND grupamento_ocupacional IS NOT NULL
              AND renda_habitual_real IS NOT NULL AND renda_habitual_real > 0
        """).df()
        if len(micro) < 2000:
            continue
        micro["raca_cor"] = micro["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})
        micro["log_renda"] = np.log(micro["renda_habitual_real"])
        r = pnadc_core.decomposicao_oaxaca_blinder(
            micro, "log_renda", controles, "peso", "raca_cor", "Branca", "Negra", cluster="upa")
        r.update({"ano": ano, "ponto": "média"})
        res.append(r)
        for q, rot in [(0.1, "p10"), (0.5, "p50"), (0.9, "p90")]:
            rif, _, _ = pnadc_core.rif_quantil(micro["log_renda"].values, micro["peso"].values, q)
            m2 = micro.copy()
            m2["rif"] = rif
            r2 = pnadc_core.decomposicao_oaxaca_blinder(
                m2, "rif", controles, "peso", "raca_cor", "Branca", "Negra", cluster="upa")
            r2.update({"ano": ano, "ponto": rot})
            res.append(r2)
    df = pd.DataFrame(res)
    salvar_tabela(df, OUTPUT_DIR / "oaxaca_blinder_temporal.parquet", se_metodo=SE_METODO_WLS_CLUSTER)
    print(f"oaxaca_blinder_temporal.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def gerar_dupla_desvantagem(con: duckdb.DuckDBPyConnection) -> None:
    """Decomposição 2×2 do gap de renda entre o grupo mais favorecido (Homem Branco) e o
    menos favorecido (Mulher Negra), trimestre a trimestre, Brasil:

        gap_total = HB − MN
                  = (HB − HN)          efeito RAÇA (entre homens)
                  + (HB − MB)          efeito GÊNERO (entre brancos)
                  − (HB − HN − MB + MN)  termo de INTERAÇÃO (o "extra" de ser as duas coisas)

    Médias ponderadas por peso; Welch no gap_total (HB vs. MN)."""
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()
    res = []
    for _, row in trimestres.iterrows():
        ano, tri = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT CASE WHEN raca_cor IN ('Preta','Parda') THEN 'Negra' ELSE raca_cor END AS raca_cor,
                   sexo, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano={ano} AND trimestre={tri} AND sexo IS NOT NULL
              AND raca_cor IN ('Branca','Preta','Parda') AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue

        def m(raca, sx):
            g = micro[(micro["raca_cor"] == raca) & (micro["sexo"] == sx)]
            return pnadc_core.media_ponderada(g["renda_habitual_real"], g["peso"]) if len(g) else np.nan

        hb, hn, mb, mn = m("Branca", "Homem"), m("Negra", "Homem"), m("Branca", "Mulher"), m("Negra", "Mulher")
        if any(pd.isna(x) for x in (hb, hn, mb, mn)):
            continue
        micro["grp"] = micro["raca_cor"] + " · " + micro["sexo"]
        par = micro[micro["grp"].isin(["Branca · Homem", "Negra · Mulher"])]
        tab = pnadc_core.tabela_hiatos_significancia(par, "renda_habitual_real", "grp",
                                                    grupo_referencia="Negra · Mulher", peso="peso", upa="upa", estrato="estrato")
        p_val = tab.loc["Branca · Homem", "p_valor"] if "Branca · Homem" in tab.index else np.nan
        res.append({
            "ano": ano, "trimestre": tri,
            "renda_hb": hb, "renda_hn": hn, "renda_mb": mb, "renda_mn": mn,
            "gap_total": hb - mn, "efeito_raca": hb - hn, "efeito_genero": hb - mb,
            "interacao": -(hb - hn - mb + mn), "p_valor_gap_total": p_val,
        })
    df = pd.DataFrame(res)
    df = salvar_com_inferencia(df, OUTPUT_DIR / "dupla_desvantagem.parquet", familia=["ano", "trimestre"],
                               coluna_p="p_valor_gap_total")
    print(f"dupla_desvantagem.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


COMBOS_RACA_GENERO = [
    ("Mulher", "Branca"), ("Homem", "Negra"), ("Mulher", "Negra"),
    ("Homem", "Indígena"), ("Mulher", "Indígena"),
    ("Homem", "Preta"), ("Mulher", "Preta"), ("Homem", "Parda"), ("Mulher", "Parda"),
]


def decompor_raca_genero(micro: pd.DataFrame, sexo_t: str, raca_t: str, coluna_renda: str,
                         peso: str = "peso", n_minimo: int = 30) -> dict | None:
    """Decomposição ANOVA de 2 fatores do hiato entre Homem Branco (HB) e o grupo-alvo
    (sexo_t, raca_t), sobre um microdado com colunas `raca_cor`, `sexo`, renda e peso:

        gap_total     = HB − Y(sexo_t, raca_t)
        efeito_raca   = HB − Y(Homem, raca_t)
        efeito_genero = HB − Y(sexo_t, Branca)      ← Branca do MESMO sexo do alvo (E6)
        interacao     = gap_total − efeito_raca − efeito_genero

    Logo gap_total = efeito_raca + efeito_genero + interacao. Devolve None se alguma das
    células usadas tiver menos de `n_minimo` observações."""
    def media(raca, sx):
        g = micro[(micro["raca_cor"] == raca) & (micro["sexo"] == sx)]
        return pnadc_core.media_ponderada(g[coluna_renda], g[peso]) if len(g) >= n_minimo else np.nan

    hb = media("Branca", "Homem")
    h_t = media(raca_t, "Homem")
    b_t = media("Branca", sexo_t)
    y_t = media(raca_t, sexo_t)
    if any(pd.isna(x) for x in (hb, h_t, b_t, y_t)):
        return None
    gap_total = hb - y_t
    efeito_raca = hb - h_t
    efeito_genero = hb - b_t
    return {"renda_homem_branco": hb, "renda_alvo": y_t, "gap_total": gap_total,
            "efeito_raca": efeito_raca, "efeito_genero": efeito_genero,
            "interacao": gap_total - efeito_raca - efeito_genero}


def gerar_decomposicao_raca_genero(con: duckdb.DuckDBPyConnection) -> None:
    """Generaliza `gerar_dupla_desvantagem` (que só cobria Homem Branco vs. Mulher
    Negra) pras NOVE combinações, todas vs. Homem Branco (referência): as cinco
    de três grupos raciais (Mulher Branca, Homem Negro, Mulher Negra, Homem Indígena,
    Mulher Indígena) + as quatro repetindo a mesma decomposição separando Negra em
    Preta e Parda (Homem Preto, Mulher Preta, Homem Pardo, Mulher Pardo).

    Mesma fórmula ANOVA de 2 fatores de `gerar_dupla_desvantagem`, generalizada pro
    grupo-alvo (sexo_t, raca_t) qualquer, com HB = renda(Homem, Branca):
        gap_total     = HB − Y(sexo_t, raca_t)
        efeito_raca   = HB − Y(Homem, raca_t)      (raça sozinha, sexo=Homem fixo)
        efeito_genero = HB − Y(sexo_t, Branca)      (gênero sozinho, raça=Branca fixa)
        interacao     = gap_total − efeito_raca − efeito_genero

    Quando sexo_t=Homem (Homem Negro/Preto/Pardo/Indígena), efeito_genero e interação
    saem 0 por construção — é só o efeito de raça puro contra a referência. Até 13/10/2026
    o código usava sempre Mulher Branca no termo de gênero e dava efeito_genero = R$ 1.258 e
    interacao = −R$ 1.258 nessas linhas (E6 da auditoria Rodada 2); o cálculo agora está em
    `decompor_raca_genero`, coberto por teste.

    Amostra checada antes de escrever esta função: mesmo Indígena x sexo, Brasil,
    trimestre a trimestre, tem n mínimo de 136 (min histórico, 2012-2026) — série
    trimestral inteira sem pooling, igual às outras combinações (que têm amostra bem
    maior). `n_minimo=30` por célula é só uma rede de segurança, não deveria descartar
    nada na prática."""
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()
    n_minimo = 30

    res = []
    for _, row in trimestres.iterrows():
        ano, tri = int(row["ano"]), int(row["trimestre"])
        micro = con.execute(f"""
            SELECT raca_cor, sexo, renda_habitual_real, peso, upa, estrato
            FROM base
            WHERE ano={ano} AND trimestre={tri} AND sexo IS NOT NULL
              AND raca_cor IN ('Branca','Preta','Parda','Indígena')
              AND renda_habitual_real IS NOT NULL
        """).df()
        if micro.empty:
            continue
        micro_negra = micro.copy()
        micro_negra["raca_cor"] = micro_negra["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"})

        for sexo_t, raca_t in COMBOS_RACA_GENERO:
            base_df = micro_negra if raca_t == "Negra" else micro
            dec = decompor_raca_genero(base_df, sexo_t, raca_t, "renda_habitual_real", n_minimo=n_minimo)
            if dec is None:
                continue
            hb, y_t = dec["renda_homem_branco"], dec["renda_alvo"]
            gap_total, efeito_raca = dec["gap_total"], dec["efeito_raca"]
            efeito_genero, interacao = dec["efeito_genero"], dec["interacao"]

            base_df = base_df.copy()
            base_df["grp"] = base_df["raca_cor"] + " · " + base_df["sexo"]
            rotulo_alvo = f"{raca_t} · {sexo_t}"
            par = base_df[base_df["grp"].isin(["Branca · Homem", rotulo_alvo])]
            tab = pnadc_core.tabela_hiatos_significancia(
                par, "renda_habitual_real", "grp", grupo_referencia=rotulo_alvo, peso="peso", upa="upa", estrato="estrato"
            )
            p_val = tab.loc["Branca · Homem", "p_valor"] if "Branca · Homem" in tab.index else np.nan

            res.append({
                "ano": ano, "trimestre": tri, "combinacao": f"{sexo_t} {raca_t}",
                "sexo": sexo_t, "raca_cor": raca_t,
                "renda_homem_branco": hb, "renda_alvo": y_t,
                "gap_total": gap_total, "efeito_raca": efeito_raca,
                "efeito_genero": efeito_genero, "interacao": interacao,
                "p_valor_gap_total": p_val,
            })

    df = pd.DataFrame(res)
    destino = OUTPUT_DIR / "decomposicao_raca_genero.parquet"
    df = salvar_com_inferencia(df, destino, familia=["ano", "trimestre"], coluna_p="p_valor_gap_total")
    print(f"decomposicao_raca_genero.parquet: {len(df):,} linhas".replace(",", "."), flush=True)


def _tabela_transicao(con, condicao_t0: str, coluna_evento_t1: str, nome_saida: str, n_minimo: int = 30) -> None:
    """Motor comum das duas taxas de transição do painel rotativo real (ver
    `gerar_transicoes_painel` pro contexto completo da ligação UPA/V1008/V1016/V2003).

    Pareia CADA par de trimestres CALENDÁRIO CONSECUTIVOS (57 pares nos 58 trimestres
    disponíveis) via `base b0 JOIN base b1 ON (upa, v1008, v2003) AND sexo igual AND
    v1016 avança exatamente +1 AND idade não varia mais que 1 ano` — as duas últimas
    condições são checagens de robustez (confirmar que é a MESMA pessoa, não um número
    de ordem reaproveitado por outra pessoa no mesmo domicílio; ver comentário em
    CRIAR_BASE). Filtra em `condicao_t0` (a população de partida: desocupados, ou
    empregados informais) e calcula a taxa ponderada de atingir `coluna_evento_t1` no
    trimestre seguinte, POOLED nos 57 pares inteiros (não trimestre a trimestre — amostra
    de transição é bem menor que amostra de nível, span do painel real força agregar o
    período inteiro pra ter n suficiente, sobretudo pra Indígena).

    Publica por raça (Branca, Negra, Indígena, Preta, Parda) x sexo, Brasil apenas (sem
    UF/Região — abrir mais uma dimensão geográfica deixaria a maioria das células,
    principalmente Indígena, abaixo do `n_minimo`)."""
    trimestres = con.execute("SELECT DISTINCT ano, trimestre FROM base ORDER BY ano, trimestre").df()
    pares_trimestre = list(zip(trimestres["ano"].astype(int), trimestres["trimestre"].astype(int)))

    partes = []
    for (a0, t0), (a1, t1) in zip(pares_trimestre[:-1], pares_trimestre[1:]):
        q = f"""
            SELECT b0.raca_cor, b0.sexo, b0.peso, b0.upa, b0.estrato,
                   ({coluna_evento_t1}) AS evento
            FROM (SELECT * FROM base WHERE ano={a0} AND trimestre={t0}) b0
            JOIN (SELECT * FROM base WHERE ano={a1} AND trimestre={t1}) b1
              ON b0.upa = b1.upa AND b0.v1008 = b1.v1008 AND b0.v2003 = b1.v2003
             AND b0.sexo = b1.sexo
             AND TRY_CAST(b1.v1016 AS INT) = TRY_CAST(b0.v1016 AS INT) + 1
             AND ABS(b1.idade - b0.idade) <= 1
            WHERE {condicao_t0} AND b0.raca_cor IN ('Branca', 'Preta', 'Parda', 'Indígena')
              AND b0.sexo IS NOT NULL
        """
        partes.append(con.execute(q).df())

    pareado = pd.concat(partes, ignore_index=True)
    pareado["evento"] = pareado["evento"].astype(float)

    resultados = []
    versoes = [pareado, pareado.assign(raca_cor=pareado["raca_cor"].replace({"Preta": "Negra", "Parda": "Negra"}))]
    racas_por_versao = [("Branca", "Preta", "Parda", "Indígena"), ("Negra",)]
    for versao, racas in zip(versoes, racas_por_versao):
        for raca in racas:
            for sexo in ("Homem", "Mulher"):
                cel = versao[(versao["raca_cor"] == raca) & (versao["sexo"] == sexo)]
                if len(cel) < n_minimo:
                    resultados.append({
                        "raca_cor": raca, "sexo": sexo, "n_amostra": len(cel),
                        "taxa": None, "ic_inferior": None, "ic_superior": None,
                    })
                    continue
                taxa = pnadc_core.media_ponderada(cel["evento"], cel["peso"])
                ic_inf, ic_sup = pnadc_core.intervalo_confianca_media_ponderada(
                    cel, "evento", peso="peso", upa="upa", estrato="estrato")
                resultados.append({
                    "raca_cor": raca, "sexo": sexo, "n_amostra": len(cel),
                    "taxa": 100 * taxa, "ic_inferior": 100 * ic_inf, "ic_superior": 100 * ic_sup,
                })

    df = pd.DataFrame(resultados)
    destino = OUTPUT_DIR / nome_saida
    df = salvar_com_inferencia(df, destino, familia=None)
    n_vazio = df["taxa"].isna().sum()
    print(f"{nome_saida}: {len(df)} linhas ({len(pareado):,} pessoas pareadas na população de base)"
          .replace(",", "."), flush=True)
    if n_vazio:
        print(f"  aviso: {n_vazio} célula(s) raça x sexo abaixo do n_minimo={n_minimo}, "
              "deixadas em branco (não publicadas)", flush=True)
    print(df.to_string(index=False), flush=True)


def gerar_transicoes_painel(con: duckdb.DuckDBPyConnection) -> None:
    """Painel rotativo REAL da PNAD Contínua (não a coorte sintética de `geracao`):
    liga a MESMA pessoa entre trimestres consecutivos via (UPA, V1008, V2003) + V1016
    avançando exatamente +1 + sexo/idade consistentes (ver `_tabela_transicao` pro
    método completo de pareamento). Mede duas transições clássicas da literatura de
    mercado de trabalho, por raça x gênero:

    1. Desemprego -> emprego: entre quem estava desocupado (na força de trabalho, sem
       ocupação) num trimestre, qual % está ocupado no trimestre seguinte?
    2. Informal -> formal: entre quem estava empregado SEM carteira assinada (posição
       classificável — exclui empregador/conta-própria/familiar auxiliar, onde o
       conceito não se aplica), qual % está COM carteira assinada no trimestre seguinte?

    Amostra checada empiricamente antes de escrever esta função (taxa de match geral
    ~68% das pessoas-trimestre da base, dentro do esperado dado que cada ciclo de painel
    dura só 5 visitas): mesmo Indígena, pooled nos 57 pares de trimestres inteiros,
    chega a n~1.450-1.650 desocupados pareados e n~3.900-4.150 informais pareados por
    sexo — de sobra pro `n_minimo`=30. Por isso as taxas saem POOLED no período inteiro
    (2012-2026), Brasil apenas, não trimestre a trimestre nem por UF/Região — abrir
    qualquer uma dessas dimensões deixaria as células, sobretudo de Indígena, abaixo do
    mínimo (ver docs/LIMITACOES_E_METODOLOGIA.md)."""
    _tabela_transicao(
        con,
        condicao_t0="b0.forca_trabalho = '1' AND b0.condicao_ocupacao = '2'",
        coluna_evento_t1="CASE WHEN b1.condicao_ocupacao = '1' THEN 1 ELSE 0 END",
        nome_saida="transicao_desemprego_emprego.parquet",
    )
    _tabela_transicao(
        con,
        condicao_t0="b0.tem_carteira_assinada = FALSE",
        # "formal" em t1 = CLT ou estatutário/militar (mesmo sentido de antes de 13/10/2026,
        # quando tem_carteira_assinada ainda contava o código 07 como TRUE)
        coluna_evento_t1="CASE WHEN b1.vinculo_trabalho IN ('CLT', 'Estatutário/militar') THEN 1 ELSE 0 END",
        nome_saida="transicao_informal_formal.parquet",
    )


def main(argv: list[str] | None = None) -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--apenas", nargs="+", metavar="GERADOR",
                    help="roda só estes gerar_* (nome sem o prefixo, ex.: informalidade ocupacao)")
    args = ap.parse_args(argv)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("PRAGMA disable_progress_bar")
    print("Materializando base (leitura única dos 58 trimestres)...", flush=True)
    con.execute(CRIAR_BASE)
    n_base = con.execute("SELECT COUNT(*) FROM base").fetchone()[0]
    print(f"base: {n_base:,} linhas (pessoas de 14+ anos)".replace(",", "."), flush=True)
    if args.apenas:
        for nome in args.apenas:
            gerar = globals()[f"gerar_{nome}"]
            gerar(con) if "con" in gerar.__code__.co_varnames[:gerar.__code__.co_argcount] else gerar()
        return
    gerar_renda(con)
    gerar_escolaridade(con)
    gerar_renda_por_escolaridade(con)
    gerar_renda_por_geracao(con)
    gerar_renda_completa(con)
    gerar_renda_completa_geracao(con)
    gerar_renda_multidimensional_faixa(con)
    gerar_renda_multidimensional_geracao(con)
    gerar_hiato_racial(con)
    gerar_hiato_preta_parda(con)
    gerar_hiato_branca_indigena(con)
    gerar_hiatos_multidimensionais(con)
    gerar_hiatos_arvore(con)
    gerar_hiatos_historicos_por_categoria(con)
    gerar_hiato_por_geracao(con)
    gerar_gini_por_raca(con)
    gerar_theil_racial(con)
    gerar_quebra_estrutural()
    gerar_ritmo_convergencia()
    gerar_hiato_regional(con)
    gerar_hiato_regional_indigena(con)
    gerar_hiato_regional_preta_parda(con)
    gerar_hiato_setor_publico_privado(con)
    gerar_decomposicao_hiato_ocupacional(con)
    gerar_hiato_capital_interior(con)
    gerar_desocupacao_por_escolaridade(con)
    gerar_hiato_formal_informal(con)
    gerar_faixas_salario_minimo(con)
    gerar_oaxaca_blinder_temporal(con)
    gerar_dupla_desvantagem(con)
    gerar_decomposicao_raca_genero(con)
    gerar_decomposicao_oaxaca_blinder(con)
    gerar_decomposicao_oaxaca_blinder_indigena(con)
    gerar_decomposicao_oaxaca_blinder_preta_parda(con)
    gerar_perfil_topo10_racial(con)
    gerar_perfil_quartis_racial(con)
    gerar_perfil_topo10_quartis_pretaparda(con)
    gerar_perfil_topo10_quartis_indigena(con)
    gerar_extremos_racial(con)
    gerar_quartis_multi_racial(con)
    gerar_funcao_quantil_racial(con)
    gerar_indice_segregacao_ocupacional(con)
    gerar_segregacao_setorial(con)
    gerar_segregacao_ocupacional_preta_parda(con)
    gerar_segregacao_setorial_preta_parda(con)
    gerar_indice_segregacao_ocupacional_indigena(con)
    gerar_ocupacao(con)
    gerar_informalidade(con)
    gerar_horas_trabalhadas(con)
    gerar_alfabetizacao(con)
    gerar_desalento_subutilizacao(con)
    gerar_sobrequalificacao(con)
    gerar_transicoes_painel(con)


if __name__ == "__main__":
    main()
