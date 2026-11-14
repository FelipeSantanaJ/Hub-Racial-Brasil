"""Funcoes compartilhadas do projeto PNAD Continua.

Cobre recorte racial/genero, geografia, estatistica ponderada (media, erro
padrao design-based, IC, coeficiente de variacao), significancia (teste t Welch),
Gini/Theil ponderados e decomposicoes. O deflator usado em producao e o oficial do IBGE
(src/ingestion/baixar_deflator.py, aplicado na CRIAR_BASE); as funcoes antigas
`carregar_deflator`/`aplicar_deflator` (IPEA, dividiam) foram removidas em 12/10/2026 (E4).
"""



import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from scipy.stats import gaussian_kde

from src.inference import precisao, variancia

COLUNA_PESO = 'V1028'
# V2010/V2007/UF/Capital/RM_RIDE são lidos do layout fixo do IBGE como TEXTO (largura
# fixa "$N.", não numérico) — as chaves destes dicionários são strings de propósito,
# batendo com o dtype real das colunas no parquet extraído por src/ingestion/extrator_pnadc.py.
CODIGOS_RACA = {'1': 'Branca', '2': 'Preta', '3': 'Amarela', '4': 'Parda', '5': 'Indígena', '9': 'Ignorado'}
CODIGOS_SEXO = {'1': 'Homem', '2': 'Mulher'}
ORDEM_RECORTE1 = ['Branca', 'Preta', 'Parda', 'Negra', 'Indígena']
ORDEM_RECORTE3 = ['Preta', 'Parda', 'Negra']
ORDEM_RECORTE2_HOMENS = ['Homens Brancos', 'Homens Pretos', 'Homens Pardos', 'Homens Negros', 'Homens Indígenas']
ORDEM_RECORTE2_MULHERES = ['Mulheres Brancas', 'Mulheres Pretas', 'Mulheres Pardas', 'Mulheres Negras', 'Mulheres Indígenas']
ROTULO_GRUPO_RECORTE2 = {('Homem', 'Branca'): 'Homens Brancos', ('Homem', 'Preta'): 'Homens Pretos', ('Homem', 'Parda'): 'Homens Pardos', ('Homem', 'Negra'): 'Homens Negros', ('Homem', 'Indígena'): 'Homens Indígenas', ('Mulher', 'Branca'): 'Mulheres Brancas', ('Mulher', 'Preta'): 'Mulheres Pretas', ('Mulher', 'Parda'): 'Mulheres Pardas', ('Mulher', 'Negra'): 'Mulheres Negras', ('Mulher', 'Indígena'): 'Mulheres Indígenas'}
REGIAO_POR_UF = {'11': 'Norte', '12': 'Norte', '13': 'Norte', '14': 'Norte', '15': 'Norte', '16': 'Norte', '17': 'Norte', '21': 'Nordeste', '22': 'Nordeste', '23': 'Nordeste', '24': 'Nordeste', '25': 'Nordeste', '26': 'Nordeste', '27': 'Nordeste', '28': 'Nordeste', '29': 'Nordeste', '31': 'Sudeste', '32': 'Sudeste', '33': 'Sudeste', '35': 'Sudeste', '41': 'Sul', '42': 'Sul', '43': 'Sul', '50': 'Centro-Oeste', '51': 'Centro-Oeste', '52': 'Centro-Oeste', '53': 'Centro-Oeste'}
NIVEIS_GEOGRAFICOS = ['brasil', 'regiao', 'uf', 'capital_interior']
CORES_RACA = {'Branca': '#4E79A7', 'Preta': '#E15759', 'Parda': '#F28E2B', 'Negra': '#B07AA1', 'Indígena': '#59A14F', 'Amarela': '#EDC948'}
CORES_GENERO = {'Homem': '#4E79A7', 'Mulher': '#B07AA1'}


def media_ponderada(valores, pesos):
    """Média ponderada, ignorando pares (valor, peso) com NaN em qualquer um dos dois."""
    valores = np.asarray(valores, dtype=float)
    pesos = np.asarray(pesos, dtype=float)
    # remove NaNs onde valores ou pesos não são válidos
    valid = ~np.isnan(valores) & ~np.isnan(pesos) & (pesos > 0)
    if not valid.any():
        return np.nan  # ou 0, dependendo da semântica desejada para grupo vazio
    return np.average(valores[valid], weights=pesos[valid])


def erro_padrao_media_ponderada(valores, pesos, upa=None, estrato=None, dominio=None):
    """Erro padrão *design-based* da média ponderada (linearização de Taylor com
    `Estrato` e `UPA` — ver `src/inference/variancia.py`). Ignora NaNs e pesos ≤ 0.

    `upa` e `estrato` são OBRIGATÓRIOS. Correção de 12/10/2026 (E1 da auditoria Rodada 1):
    a versão anterior calculava `Σ w(x−m)² / (Σw)²`, que trata V1028 como peso de
    FREQUÊNCIA — o EP caía com a escala dos pesos (pesos ×500 → EP ÷22) e ignorava a
    conglomeração por UPA. Ver docs/CHANGELOG_METODOLOGICO.md e
    docs/LIMITACOES_E_METODOLOGIA.md ("Correção de 12/10/2026").
    """
    if upa is None or estrato is None:
        raise ValueError(
            "erro_padrao_media_ponderada exige `upa` e `estrato` (desenho da PNAD Contínua). "
            "A fórmula antiga, só com o peso, foi removida por não ser invariante à escala "
            "dos pesos (E1, docs/auditoria/rodada1.md)."
        )
    return variancia.erro_padrao_media_design(valores, pesos, upa, estrato, dominio=dominio)


def erro_padrao_cluster_bootstrap(df, coluna_valor, peso, cluster_col='UPA', n_boot=200, seed=0):
    """Erro padrão da média ponderada de `coluna_valor`, via bootstrap por CLUSTER (UPA) —
    reamostra UPAs inteiras com reposição e recalcula a média ponderada a cada réplica;
    erro padrão = desvio-padrão das réplicas.

    LEGADO (12/10/2026): ignora o `Estrato` e sorteia n UPAs (não n_h − 1 por estrato).
    Mantido só para reproduzir a checagem histórica; a checagem independente atual é
    `src.inference.variancia.erro_padrao_bootstrap_estrato_upa` (Rao-Wu dentro do estrato).

    Implementação otimizada: em vez de reamostrar linha a linha a cada réplica (caro para
    centenas de milhares de registros), agrega `sum(peso*valor)` e `sum(peso)` por UPA uma
    única vez — cada réplica bootstrap então só soma esses agregados para as UPAs
    sorteadas, o que é matematicamente idêntico a reamostrar as UPAs inteiras e recalcular
    a média ponderada, só que muito mais rápido.
    """
    df = df.dropna(subset=[coluna_valor, peso, cluster_col])
    df = df[df[peso] > 0]
    wx = df[peso] * df[coluna_valor]
    soma_wx = wx.groupby(df[cluster_col], observed=True).sum().to_numpy()
    soma_w = df[peso].groupby(df[cluster_col], observed=True).sum().to_numpy()
    n_clusters = len(soma_w)
    if n_clusters < 2:
        return np.nan

    rng = np.random.default_rng(seed)
    medias_boot = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n_clusters, size=n_clusters)
        medias_boot[i] = soma_wx[idx].sum() / soma_w[idx].sum()
    return float(np.std(medias_boot, ddof=1))


def coeficiente_variacao_ponderado(valores, pesos):
    """Coeficiente de variação ponderado."""
    valores = np.asarray(valores, dtype=float)
    pesos = np.asarray(pesos, dtype=float)
    valid = ~np.isnan(valores) & ~np.isnan(pesos) & (pesos > 0)
    if not valid.any() or len(valores[valid]) == 1:
        return np.nan
    valores = valores[valid]
    pesos = pesos[valid]

    media = np.average(valores, weights=pesos)
    # Variância = sum(w_i * (x_i - mean)^2) / sum(w_i)
    # Desvio padrão = sqrt(Variância)
    desvio_padrao = np.sqrt(np.sum(pesos * (valores - media)**2) / np.sum(pesos))

    if media == 0:
        return np.nan # ou um valor que indique divisão por zero, dependendo do contexto
    return desvio_padrao / media


def intervalo_confianca_media_ponderada(df, coluna_valor, peso=COLUNA_PESO, nivel_confianca=0.95,
                                        upa=None, estrato=None):
    """Calcula o intervalo de confiança para a média ponderada (EP design-based; `upa` e
    `estrato` são nomes de coluna obrigatórios). Retorna uma tupla (inferior, superior).
    """
    if upa is None or estrato is None:
        raise ValueError("intervalo_confianca_media_ponderada exige `upa` e `estrato` (nomes de coluna).")
    media = media_ponderada(df[coluna_valor], df[peso])
    ep = erro_padrao_media_ponderada(df[coluna_valor], df[peso], df[upa], df[estrato])

    if np.isnan(media) or np.isnan(ep):
        return np.nan, np.nan

    # Usar t-distribuição para pequenas amostras, Z para grandes
    # Para n > 30, t-distribuição se aproxima da normal
    n = len(df.dropna(subset=[coluna_valor, peso]))
    if n < 30:
        # Para graus de liberdade, n-1. Se n=1, df=0, t_critical não é definido.
        # Já tratamos n=1 no erro_padrao.
        t_critical = stats.t.ppf((1 + nivel_confianca) / 2, df=n-1)
    else:
        t_critical = stats.norm.ppf((1 + nivel_confianca) / 2)

    margem_erro = t_critical * ep
    return media - margem_erro, media + margem_erro


def aplicar_recorte1(df):
    """Aplica o recorte racial 1: Branca, Preta, Parda, Negra, Indígena.
    'Negra' é a soma de Preta e Parda para análise.
    V2010: 1=Branca, 2=Preta, 3=Amarela, 4=Parda, 5=Indígena, 9=Ignorado
    """
    df['raca_cor'] = df['V2010'].map(CODIGOS_RACA)
    df.loc[df['raca_cor'].isin(['Preta', 'Parda']), 'raca_cor'] = 'Negra'
    df['raca_cor'] = pd.Categorical(df['raca_cor'], categories=ORDEM_RECORTE1, ordered=True)
    return df


def aplicar_recorte2(df):
    """Aplica o recorte de gênero-raça, com Homens Brancos, Mulheres Negras etc.
    V2007: 1=Homem, 2=Mulher
    V2010: 1=Branca, 2=Preta, 3=Amarela, 4=Parda, 5=Indígena, 9=Ignorado
    """
    df['sexo'] = df['V2007'].map(CODIGOS_SEXO)
    df['raca_cor'] = df['V2010'].map(CODIGOS_RACA)
    # Categoriza 'Negra' para fins de agregação antes de criar o grupo final
    df.loc[df['raca_cor'].isin(['Preta', 'Parda']), 'raca_cor_agregada'] = 'Negra'
    df.loc[df['raca_cor'] == 'Branca', 'raca_cor_agregada'] = 'Branca'
    df.loc[df['raca_cor'] == 'Indígena', 'raca_cor_agregada'] = 'Indígena'

    # Cria a coluna de grupo de recorte
    df['grupo'] = df.apply(lambda row: ROTULO_GRUPO_RECORTE2.get((row['sexo'], row['raca_cor_agregada'])), axis=1)

    # Define a ordem para a categoria 'grupo'
    ordem_completa = ORDEM_RECORTE2_HOMENS + ORDEM_RECORTE2_MULHERES
    df['grupo'] = pd.Categorical(df['grupo'], categories=ordem_completa, ordered=True)

    return df.drop(columns=['raca_cor_agregada'])


def aplicar_recorte3(df):
    """Aplica o recorte racial 3: Preta, Parda, Negra. 'Negra' é a soma de Preta e Parda.
    V2010: 1=Branca, 2=Preta, 3=Amarela, 4=Parda, 5=Indígena, 9=Ignorado
    """
    df['raca_cor'] = df['V2010'].map(CODIGOS_RACA)
    df.loc[df['raca_cor'].isin(['Preta', 'Parda']), 'raca_cor'] = 'Negra'
    df = df[df['raca_cor'].isin(ORDEM_RECORTE3)].copy() # Filtra apenas as raças desejadas
    df['raca_cor'] = pd.Categorical(df['raca_cor'], categories=ORDEM_RECORTE3, ordered=True)
    return df


def preparar_niveis_geograficos(df):
    """Adiciona colunas para Região e Capital/Interior com base em UF e Capital.

    `Capital` NÃO é um flag binário: traz o código da UF quando o registro é do
    município da capital daquela UF, e fica em branco (NaN/None) caso contrário.
    Mesma lógica vale para `RM_RIDE` (Região Metropolitana/RIDE).
    """
    df['regiao'] = df['UF'].map(REGIAO_POR_UF)
    df['localizacao'] = np.where(df['Capital'].notna(), 'Capital', 'Interior')
    return df


def tabela_hiatos_significancia(df, coluna_valor, col_grupo, grupo_referencia, peso=COLUNA_PESO,
                                nivel_confianca=0.95, upa=None, estrato=None):
    """Calcula hiatos de média (grupo − referência), seus intervalos de confiança e
    p-valor (teste t). Retorna um DataFrame indexado por grupo.

    Inferência *design-based* (12/10/2026, E1 da auditoria): `upa` e `estrato` são nomes
    de coluna OBRIGATÓRIOS. O DataFrame passado é o universo do cálculo; cada grupo é um
    DOMÍNIO dentro dele (as UPAs sem ninguém do grupo continuam no cálculo com
    contribuição zero) e o EP da diferença inclui a covariância entre as duas médias
    (grupos diferentes dividem UPAs) — ver `src.inference.variancia.diferenca_medias_design`.

    Regra de supressão (R8.3.8): cada linha traz `n_kish` do grupo, `cv_media` (EP ÷ média) e,
    fora da referência, `n_kish_referencia` e `cv_razao` (CV de média_grupo ÷ média_referência,
    linearização conjunta). `publicavel`: referência → n_kish ≥ 30 e cv_media ≤ 30%; demais →
    n_kish ≥ 30 nos dois grupos e cv_razao ≤ 30% (`precisao.publicavel_hiato`).
    """
    if upa is None or estrato is None:
        raise ValueError(
            "tabela_hiatos_significancia exige `upa` e `estrato` (nomes de coluna) para o "
            "erro-padrão design-based (E1, docs/auditoria/rodada1.md)."
        )
    grupos = sorted(df[col_grupo].unique())

    if grupo_referencia not in grupos:
        raise ValueError(f"Grupo de referência '{grupo_referencia}' não encontrado na coluna '{col_grupo}'.")

    y, w = df[coluna_valor].to_numpy(dtype=float), df[peso].to_numpy(dtype=float)
    u, e = df[upa].to_numpy(dtype=object), df[estrato].to_numpy(dtype=object)
    em_ref = (df[col_grupo] == grupo_referencia).to_numpy()
    ep_ref = variancia.erro_padrao_media_design(y, w, u, e, dominio=em_ref)
    valido = ~np.isnan(y) & ~np.isnan(w)
    nk_ref = precisao.n_kish(w[em_ref & valido])

    resultados = []
    for grupo in grupos:
        em_grupo = (df[col_grupo] == grupo).to_numpy()
        n_grupo = int((em_grupo & ~np.isnan(y) & ~np.isnan(w)).sum())
        if grupo == grupo_referencia:
            hiato_media = 0.0
            p_valor = 1.0
            ic_inferior = 0.0
            ic_superior = 0.0
            significativo = False
            ep_media, ep_hiato, df_welch = ep_ref, 0.0, np.nan
            cv_r = np.nan
        else:
            r = variancia.diferenca_medias_design(y, w, u, e, em_grupo, em_ref)
            hiato_media = r["diferenca"]
            ep_media, ep_ref_d, ep_diferenca = r["ep_a"], r["ep_b"], r["ep_diferenca"]
            ep_hiato = ep_diferenca
            n1, n2 = r["n_a"], r["n_b"]
            cv_r = precisao.cv_razao(r["media_a"], r["media_b"], ep_media**2, ep_ref_d**2, r["cov_ab"])

            # Graus de liberdade de Welch-Satterthwaite com o EP da MÉDIA (corrige o E2: a
            # versão antiga dividia ep² por n de novo) e n EFETIVO de desenho
            # (n_ef = s²_w / EP², que já desconta o efeito de desenho), em vez do n bruto.
            n_ef1 = variancia.n_efetivo_desenho(y[em_grupo], w[em_grupo], ep_media)
            n_ef2 = variancia.n_efetivo_desenho(y[em_ref], w[em_ref], ep_ref_d)
            df_welch = variancia.graus_liberdade_welch(ep_media, ep_ref_d, n_ef1, n_ef2)

            # Teste t para diferença de médias
            if ep_diferenca > 0:
                t_stat = hiato_media / ep_diferenca
                if n1 > 1 and n2 > 1 and not np.isnan(df_welch):
                    p_valor = 2 * stats.t.sf(abs(t_stat), df=df_welch)
                else:
                    p_valor = np.nan # Não há dados suficientes para teste t
            else:
                t_stat = np.nan
                p_valor = np.nan

            # Intervalo de confiança da diferença
            if not np.isnan(ep_diferenca) and ep_diferenca > 0:
                if n1 > 1 and n2 > 1 and not np.isnan(df_welch):
                    # Usar t-distribuição para o IC
                    t_critical = stats.t.ppf((1 + nivel_confianca) / 2, df=df_welch)
                else:
                    t_critical = stats.norm.ppf((1 + nivel_confianca) / 2) # Fallback para Z se df_welch não for calculado
                margem_erro = t_critical * ep_diferenca
                ic_inferior = hiato_media - margem_erro
                ic_superior = hiato_media + margem_erro
            else:
                ic_inferior = np.nan
                ic_superior = np.nan

            significativo = p_valor < (1 - nivel_confianca) if not np.isnan(p_valor) else False

        media_g = media_ponderada(df[df[col_grupo] == grupo][coluna_valor], df[df[col_grupo] == grupo][peso])
        nk = precisao.n_kish(w[em_grupo & valido])
        cv_m = ep_media / abs(media_g) if media_g else np.nan
        if grupo == grupo_referencia:
            pub = bool(precisao.publicavel(nk, cv_m))
        else:
            pub = bool(precisao.publicavel_hiato(nk, nk_ref, cv_r))
        resultados.append({
            col_grupo: grupo,
            'media': media_g,
            'hiato_media': hiato_media,
            'p_valor': p_valor,
            'ic_inferior': ic_inferior,
            'ic_superior': ic_superior,
            'significativo': significativo,
            'ep_media': ep_media,
            'ep_hiato': ep_hiato,
            'gl_welch': df_welch,
            'n_amostra': n_grupo,
            'n_kish': nk,
            'cv_media': cv_m,
            'n_kish_referencia': nk_ref,
            'cv_razao': cv_r,
            'publicavel': pub,
        })

    return pd.DataFrame(resultados).set_index(col_grupo)


def quantil_ponderado(valores, pesos, quantil):
    """Quantil ponderado (ex.: quantil=0.9 -> P90) de `valores`, ponderado por `pesos`.
    Pré-condição: sem NaN (filtrar antes de chamar)."""
    valores = np.asarray(valores, dtype=float)
    pesos = np.asarray(pesos, dtype=float)
    ordem = np.argsort(valores)
    cum = np.cumsum(pesos[ordem]) / pesos.sum()
    pos = np.searchsorted(cum, quantil)
    return float(valores[ordem][min(pos, len(valores) - 1)])


def fracao_na_fatia(valores, pesos, q_inf: float, q_sup: float) -> np.ndarray:
    """Fração do peso de cada observação que pertence à fatia [q_inf, q_sup] da distribuição
    acumulada ponderada de `valores` (ex.: topo 10% = (0.9, 1.0); Q2 = (0.25, 0.50)).

    Corrige o heaping nos limiares (R9 da auditoria Rodada 2; decisão de 13/10/2026): com renda
    declarada em valores redondos, um corte `>= limiar` põe TODOS os empatados no limiar de um
    lado só, e a fatia sai com 11–12% em vez de 10%. Aqui cada valor distinto ocupa um bloco
    [C⁻, C⁺] do peso acumulado, e todas as observações desse valor recebem a mesma fração,
    |bloco ∩ fatia| / |bloco|. Logo Σ peso·fração = (q_sup − q_inf)·Σ peso EXATAMENTE, e
    fatias contíguas somam 100%. Sem empates, só a observação que contém o limiar pode
    receber fração entre 0 e 1; todas as outras ficam iguais ao corte simples.

    Pré-condição: sem NaN e pesos > 0 (filtrar antes de chamar)."""
    valores = np.asarray(valores, dtype=float)
    pesos = np.asarray(pesos, dtype=float)
    if not 0.0 <= q_inf <= q_sup <= 1.0:
        raise ValueError("exige 0 <= q_inf <= q_sup <= 1")
    unicos, idx = np.unique(valores, return_inverse=True)
    peso_valor = np.bincount(idx, weights=pesos, minlength=len(unicos))
    total = peso_valor.sum()
    c_sup = np.cumsum(peso_valor)
    c_inf = c_sup - peso_valor
    a, b = q_inf * total, q_sup * total
    sobreposicao = np.clip(np.minimum(c_sup, b) - np.maximum(c_inf, a), 0.0, None)
    fracao = sobreposicao / peso_valor
    # ruído de ponto flutuante do cumsum: 0,9999999999 vira 1 e 1e-13 vira 0
    fracao = np.where(np.isclose(fracao, 1.0, rtol=0, atol=1e-9), 1.0,
                      np.where(np.isclose(fracao, 0.0, rtol=0, atol=1e-9), 0.0, fracao))
    return fracao[idx]


def percentil_ponderado_de_valor(valores, pesos, valor_referencia):
    """Função INVERSA de `quantil_ponderado`: dado um valor de referência (ex.: R$3.000
    de renda), retorna o percentil (0-100) que ele ocupa na distribuição ponderada de
    `valores` — "que % da população (ponderada) ganha até esse valor?". Pré-condição:
    sem NaN (filtrar antes de chamar)."""
    valores = np.asarray(valores, dtype=float)
    pesos = np.asarray(pesos, dtype=float)
    peso_total = pesos.sum()
    peso_abaixo_ou_igual = pesos[valores <= valor_referencia].sum()
    return float(100 * peso_abaixo_ou_igual / peso_total)


def rif_quantil(valores, pesos, quantil):
    """Recentered Influence Function (Firpo-Fortin-Lemieux, 2009) do quantil `quantil`
    (ex.: 0.1, 0.5, 0.9) de `valores`, ponderada por `pesos`.

    RIF(y; q) = q + (quantil - 1{y <= q}) / f_Y(q), onde f_Y(q) é a densidade estimada
    (kernel gaussiano ponderado) no ponto do quantil q. Regredir a RIF em covariáveis
    (WLS) e decompor via Oaxaca-Blinder (ver `decomposicao_oaxaca_blinder`) dá a
    decomposição do hiato NAQUELE PONTO da distribuição, não só na média — permite
    perguntar "o hiato racial é maior no topo ou na base da distribuição de renda?".

    Pré-condição: `valores`/`pesos` sem NaN (filtrar antes de chamar). Retorna
    (array de RIF na mesma ordem de `valores`, valor do quantil, densidade estimada).
    """
    valores = np.asarray(valores, dtype=float)
    pesos = np.asarray(pesos, dtype=float)
    ordem = np.argsort(valores)
    cum = np.cumsum(pesos[ordem]) / pesos.sum()
    pos = np.searchsorted(cum, quantil)
    q = valores[ordem][min(pos, len(valores) - 1)]
    densidade = float(gaussian_kde(valores, weights=pesos)(q)[0])
    rif = q + (quantil - (valores <= q).astype(float)) / densidade
    return rif, q, densidade


def decomposicao_oaxaca_blinder(micro, outcome, controles, peso, col_grupo, grupo_favorecido, grupo_desfavorecido, cluster):
    """Decomposição de Oaxaca-Blinder (twofold) do hiato médio de `outcome` entre
    `grupo_favorecido` e `grupo_desfavorecido`, controlando por `controles` (lista de
    colunas categóricas). `outcome` já deve estar na escala desejada — passar
    log(renda) pra hiato multiplicativo/log-pontos, ou a RIF de um quantil (ver
    `rif_quantil`) pra decompor naquele ponto da distribuição em vez da média.

    Coeficientes de referência = média dos dois grupos (convenção Reimers, 1983) — evita
    a arbitrariedade de usar só um dos dois grupos como "estrutura não-discriminatória"
    (a alternativa clássica de Blinder/Oaxaca original).

    - `parcela_explicada`: quanto do hiato vem de os dois grupos terem características
      (idade/escolaridade/ocupação) diferentes.
    - `parcela_nao_explicada`: quanto sobra mesmo com as MESMAS características — os
      grupos têm retornos (coeficientes) diferentes pra elas: a parte do hiato não associada às
      covariáveis incluídas. NÃO é medida de discriminação (regra R5/D8 do plano),
      não prova direta (outras variáveis não observadas aqui também caem aqui dentro).

    Teste de significância: ajusta também um modelo único (mesmos coeficientes pros
    controles nos dois grupos, só o intercepto de grupo muda) — o coeficiente de
    `col_grupo` nesse modelo restrito já sai com erro-padrão e p-valor prontos, sem
    precisar de bootstrap. É uma versão mais simples (assume retornos iguais aos
    controles) do resíduo "não-explicado" acima — reportar os dois é intencional: um dá
    o tamanho da decomposição completa, o outro dá o teste formal de significância.

    `cluster`: nome da coluna de UPA (Unidade Primária de Amostragem) — os três modelos
    WLS usam `cov_type='cluster'` sobre ela em vez do erro-padrão i.i.d. padrão do
    statsmodels. Ajuste de robustez (ver `docs/PLANO.md`, bloco
    de robustez estatística): sem ele, o peso amostral (V1028) entrava só como peso analítico do
    WLS, sem nada capturar o conglomerado por UPA do desenho amostral complexo da PNAD
    Contínua — os erros-padrão do teste de significância vinham um pouco otimistas
    (mais estreitos que o correto). Os coeficientes (`parcela_explicada`,
    `parcela_nao_explicada`, `residuo_restrito_coef`) não mudam com `cov_type` — só
    `residuo_restrito_erro_padrao`/`residuo_restrito_p_valor`.
    """
    formula_controles = " + ".join(f"C({c})" for c in controles)
    micro = micro.dropna(subset=[outcome, peso, col_grupo, cluster] + controles)
    df_fav = micro[micro[col_grupo] == grupo_favorecido]
    df_desf = micro[micro[col_grupo] == grupo_desfavorecido]

    modelo_fav = smf.wls(f"{outcome} ~ {formula_controles}", data=df_fav, weights=df_fav[peso]).fit(
        cov_type='cluster', cov_kwds={'groups': df_fav[cluster]})
    modelo_desf = smf.wls(f"{outcome} ~ {formula_controles}", data=df_desf, weights=df_desf[peso]).fit(
        cov_type='cluster', cov_kwds={'groups': df_desf[cluster]})

    # Reindexa pro conjunto UNIÃO de colunas dummy (caso alguma categoria não apareça
    # num dos dois grupos) preenchendo com 0 — trata ausência de dados como "grupo não
    # observado nessa categoria", não como erro.
    exog_fav = pd.DataFrame(modelo_fav.model.exog, columns=modelo_fav.model.exog_names, index=df_fav.index)
    exog_desf = pd.DataFrame(modelo_desf.model.exog, columns=modelo_desf.model.exog_names, index=df_desf.index)
    colunas_comuns = exog_fav.columns.union(exog_desf.columns)

    xbar_fav = exog_fav.reindex(columns=colunas_comuns, fill_value=0.0).mul(df_fav[peso], axis=0).sum() / df_fav[peso].sum()
    xbar_desf = exog_desf.reindex(columns=colunas_comuns, fill_value=0.0).mul(df_desf[peso], axis=0).sum() / df_desf[peso].sum()
    beta_fav = modelo_fav.params.reindex(colunas_comuns, fill_value=0.0)
    beta_desf = modelo_desf.params.reindex(colunas_comuns, fill_value=0.0)
    beta_pooled = 0.5 * (beta_fav + beta_desf)

    explicada = float((xbar_fav - xbar_desf) @ beta_pooled)
    nao_explicada = float(xbar_fav @ (beta_fav - beta_pooled) + xbar_desf @ (beta_pooled - beta_desf))
    hiato_total = float(xbar_fav @ beta_fav - xbar_desf @ beta_desf)

    micro_pooled = micro[micro[col_grupo].isin([grupo_favorecido, grupo_desfavorecido])]
    modelo_restrito = smf.wls(
        f"{outcome} ~ C({col_grupo}, Treatment(reference='{grupo_desfavorecido}')) + {formula_controles}",
        data=micro_pooled, weights=micro_pooled[peso],
    ).fit(cov_type='cluster', cov_kwds={'groups': micro_pooled[cluster]})
    nome_coef = next(c for c in modelo_restrito.params.index if col_grupo in c)

    return {
        "hiato_total": hiato_total,
        "parcela_explicada": explicada,
        "parcela_nao_explicada": nao_explicada,
        "pct_explicada": 100 * explicada / hiato_total if hiato_total else np.nan,
        "pct_nao_explicada": 100 * nao_explicada / hiato_total if hiato_total else np.nan,
        "residuo_restrito_coef": float(modelo_restrito.params[nome_coef]),
        "residuo_restrito_erro_padrao": float(modelo_restrito.bse[nome_coef]),
        "residuo_restrito_p_valor": float(modelo_restrito.pvalues[nome_coef]),
        "residuo_restrito_significativo": bool(modelo_restrito.pvalues[nome_coef] < 0.05),
        "n_favorecido": int(len(df_fav)), "n_desfavorecido": int(len(df_desf)),
    }


def calcular_gini_ponderado(valores, pesos):
    """Calcula o coeficiente de Gini ponderado para uma distribuição de valores."""
    df = pd.DataFrame({'valores': valores, 'pesos': pesos}).dropna()
    df = df[df['pesos'] > 0] # Ignora pesos zero ou negativos
    if df.empty or len(df) == 1:
        return np.nan

    df = df.sort_values(by='valores').reset_index(drop=True)
    n = len(df)
    # Soma acumulada dos pesos (para o eixo x da curva de Lorenz)
    pesos_acumulados = df['pesos'].cumsum()
    total_pesos = pesos_acumulados.iloc[-1]
    p = pesos_acumulados / total_pesos

    # Soma acumulada dos valores ponderados (para o eixo y da curva de Lorenz)
    valores_ponderados = df['valores'] * df['pesos']
    valores_ponderados_acumulados = valores_ponderados.cumsum()
    total_valores_ponderados = valores_ponderados_acumulados.iloc[-1]

    # Evitar divisão por zero se todos os valores ponderados forem zero
    if total_valores_ponderados == 0:
        return 0.0 # Todos têm 0 de renda, Gini é 0

    l = valores_ponderados_acumulados / total_valores_ponderados

    # Gini = 1 - 2 * área sob a curva de Lorenz
    # A área sob a curva de Lorenz pode ser calculada usando a soma de trapézios.
    # Para cada ponto (p_i, l_i), o trapézio é (p_i - p_{i-1}) * (l_i + l_{i-1}) / 2
    # A soma total é 0.5 * sum((p_i - p_{i-1}) * (l_i + l_{i-1}))
    # Para o cálculo, adicionamos (0,0) como o primeiro ponto
    p_prev = np.concatenate(([0.], p.values[:-1]))
    l_prev = np.concatenate(([0.], l.values[:-1]))

    # área sob a curva de Lorenz por soma de trapézios
    area_sob_lorenz = np.sum((p - p_prev) * (l + l_prev)) / 2
    return 1 - (2 * area_sob_lorenz)


def gini_ponderado(valores, pesos):
    """Calcula o coeficiente de Gini ponderado para uma distribuição de valores.
    Esta é uma função de wrapper para a calcular_gini_ponderado.
    """
    return calcular_gini_ponderado(valores, pesos)


def gini_ponderado_por_grupo(df, coluna_valor, by, peso=COLUNA_PESO):
    """Gini ponderado calculado separadamente para cada grupo de `by` (não o
    Gini nacional geral) — é isso que o item 4.1 do escopo pede."""
    linhas = []
    for chave, grupo in df.groupby(by, observed=True):
        g = gini_ponderado(grupo[coluna_valor], grupo[peso])
        linha = {"gini": g, "n": len(grupo)}
        if isinstance(chave, tuple):
            for col, val in zip(by, chave):
                linha[col] = val
        else:
            linha[by[0]] = chave
        linhas.append(linha)
    return pd.DataFrame(linhas)


def theil_t(valores, pesos):
    """Índice de Theil T (medida de desigualdade), ponderado — T=0 é igualdade
    perfeita (todo mundo ganha a mesma coisa), quanto maior mais desigual. Só definido
    pra valores > 0: renda zero ou negativa é EXCLUÍDA aqui dentro (log de zero).

    Correção de docstring (12/10/2026, E3): a FUNÇÃO de Gini (`calcular_gini_ponderado`)
    NÃO exclui zeros — com zeros na entrada, Gini e Theil seriam calculados sobre
    populações diferentes. Decisão: a população é definida ANTES, por quem chama (renda > 0;
    em produção `gerar_gini_por_raca` e `gerar_theil_racial` já filtram `renda > 0`, e a
    partir da Fase 2 a população de referência vem de `src/utils/populacao.py`). Diferença
    conceitual que permanece: Gini é sensível ao meio da distribuição; Theil T, ao topo."""
    valores = np.asarray(valores, dtype=float)
    pesos = np.asarray(pesos, dtype=float)
    valid = ~np.isnan(valores) & ~np.isnan(pesos) & (pesos > 0) & (valores > 0)
    if not valid.any():
        return np.nan
    valores, pesos = valores[valid], pesos[valid]
    media = np.average(valores, weights=pesos)
    razao = valores / media
    termo = np.where(razao > 0, razao * np.log(razao), 0.0)
    return float(np.average(termo, weights=pesos))


def decomposicao_theil_entre_dentro(df, coluna_valor, col_grupo, peso=COLUNA_PESO):
    """Decompõe o índice de Theil T total em parcela ENTRE grupos (a desigualdade que
    existiria se todo mundo dentro de cada grupo ganhasse a média do próprio grupo) e
    DENTRO de grupos (o que sobra de desigualdade mesmo dentro do mesmo grupo).
    T_total = T_entre + T_dentro (decomposição exata, não aproximada).

    Retorna (resumo: dict com theil_total/entre/dentro e % de cada parcela, detalhe:
    DataFrame com média/participação populacional/Theil interno de cada grupo).
    """
    d = df[[coluna_valor, col_grupo, peso]].dropna()
    d = d[(d[peso] > 0) & (d[coluna_valor] > 0)]
    media_geral = np.average(d[coluna_valor], weights=d[peso])
    peso_total = d[peso].sum()

    t_entre = 0.0
    t_dentro = 0.0
    linhas = []
    for grupo, sub in d.groupby(col_grupo, observed=True):
        s_g = sub[peso].sum() / peso_total
        media_g = np.average(sub[coluna_valor], weights=sub[peso])
        razao_g = media_g / media_geral
        contrib_entre = s_g * razao_g * np.log(razao_g) if razao_g > 0 else 0.0
        t_g = theil_t(sub[coluna_valor], sub[peso])
        contrib_dentro = s_g * razao_g * (t_g if not np.isnan(t_g) else 0.0)
        t_entre += contrib_entre
        t_dentro += contrib_dentro
        linhas.append({
            col_grupo: grupo, "media": media_g, "participacao_populacao": s_g,
            "theil_dentro_do_grupo": t_g,
        })

    t_total = t_entre + t_dentro
    resumo = {
        "theil_total": t_total, "theil_entre_grupos": t_entre, "theil_dentro_grupos": t_dentro,
        "pct_entre_grupos": 100 * t_entre / t_total if t_total else np.nan,
        "pct_dentro_grupos": 100 * t_dentro / t_total if t_total else np.nan,
    }
    return resumo, pd.DataFrame(linhas)


def paleta_para_categorias(categorias, mapa_cores=CORES_RACA):
    """Retorna a lista de cores na mesma ordem de `categorias`, útil para
    passar direto a matplotlib/plotly (ex.: color=paleta_para_categorias(ORDEM_RECORTE1))."""
    return [mapa_cores.get(c, "#999999") for c in categorias]
