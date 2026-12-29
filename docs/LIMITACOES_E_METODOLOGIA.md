# Limitações e Notas Metodológicas

Documento de referência sobre como os dados deste datahub foram construídos e o que eles
não conseguem responder. Atualizar sempre que uma nova limitação for descoberta (ver
`docs/PLANO.md` para o contexto de cada bloco de análise).

## Fonte

PNAD Contínua Trimestral (IBGE), microdados baixados diretamente do FTP público do IBGE
(`src/ingestion/extrator_pnadc.py`), cobrindo 2012 T1 até o trimestre mais recente
disponível. Cerca de 30 milhões de registros pessoa-trimestre no total.

## Recorte racial

A variável `V2010` (Cor ou raça) tem 6 categorias no questionário do IBGE: Branca, Preta,
Amarela, Parda, Indígena, Ignorado. `data/processed/*.parquet` mantém essas 6 categorias
**separadas** (não pré-soma Preta+Parda em "Negra") — isso evita perder informação e evita
um bug real encontrado na validação dos recortes (ver `docs/PLANO.md`, bloco 1.1). Quando a análise
usa o recorte "Negra" (Preta+Parda), isso é somado sob demanda a partir dos dados brutos.

**Amarela e Ignorado nunca são descartados silenciosamente**, mesmo quando o foco central da
análise é Branca/Negra/Indígena — mas ambos têm amostra pequena (Amarela ~0,4% da amostra,
Ignorado ~0,01%), então qualquer leitura sobre eles precisa de mais cautela estatística.

## Amostra pequena para população Indígena

Autodeclaração indígena é ~0,6% da amostra da PNAD Contínua (ex.: ~2.900 registros em 521 mil
no trimestre mais recente, antes de qualquer segmentação por UF, gênero ou faixa etária).
Cruzamentos mais finos (ex.: mulheres indígenas de 60+ anos numa UF específica) podem ter
poucas dezenas de observações — a estimativa ainda é calculada, mas o intervalo de confiança
é largo. Quando isso importar para uma conclusão, checar `publicavel` (regra de supressão,
seção seguinte) antes de destacar o número; `n_amostra` conta todas as pessoas da célula, não
só o denominador do indicador. O Censo Demográfico 2022 tem quesito e cobertura dedicados à população indígena
(incl. terras indígenas) e deve ser tratado como fonte mais robusta para esse recorte
especificamente. *Atualizado em 29/12/2026:* desde a Onda 6 ele é a referência do Hub para a renda indígena, só por UF
([R8.2.9](studies/R8.2.9/ficha.md), [I1](studies/I1/ficha.md)); a PNAD Contínua deixou de ser usada para isso.

## Regra de supressão: n efetivo de Kish < 30 ou CV do estimando > 30% não se publica

Decisão do Ponto de parada 3 (13/10/2026; R8 da auditoria Rodada 2). Está no código desde
13/10/2026 e **vale nos parquets desde a regeneração da Onda 1** (13/10/2026). As tabelas também
gravam `peso_<ind>` (Σ pesos de quem entra no indicador), o peso certo para combinar células.

- **Regra** (desde 14/11/2026, [R8.3.8](studies/R8.3.8/ficha.md)). Uma estimativa de célula é publicável só se tiver
  n efetivo de Kish ≥ 30 no denominador e CV ≤ 30% no estimando publicado; nos hiatos, CV da razão das duas médias e
  n_kish ≥ 30 nos dois grupos. Estimativa zero, ou CV indefinido (n < 2), não é publicável.
- **n do denominador.** `n_amostra = COUNT(*)` conta todas as pessoas da célula, inclusive quem
  não entra no cálculo (ex.: na renda média, quem não tem renda). Por isso cada indicador ganha
  o seu `n_<ind>`: `n_renda` (quem tem renda), `n_carteira` (empregados), `n_desocupacao` (força
  de trabalho), `n_desalento` (fora da força) etc.
- **CV.** Erro-padrão design-based (linearização de Taylor com Estrato e UPA,
  `src/inference/variancia.py`) dividido pela estimativa. Nas agregações em SQL, o DuckDB soma
  Σw·y e Σw por (célula, estrato, UPA) e `src/inference/precisao.py` combina pela mesma fórmula,
  com a célula como domínio: as UPAs do estrato sem ninguém da célula entram com zero. Em
  2026T2, a validação contra o cálculo sobre o microdado deu diferença relativa máxima de
  2×10⁻¹⁵ em 120 células (`docs/auditoria/validacao_cv.json`).
- **Colunas.** Cada tabela de nível ganha `n_<ind>`, `cv_<ind>` e `publicavel_<ind>` para cada
  indicador, e `publicavel` (o do indicador principal). **Nenhum valor é apagado**: a marca diz
  o que pode ser destacado. A regra também fica no `_meta.json` (campo `regra_supressao`).
- **Gráficos** (desde 25/11/2026, Fase 8 do Rumo ao 8). A regra é aplicada ao **ponto plotado**,
  não só à célula da tabela: quando o gráfico agrega células (média de UFs, de faixas, de
  trimestres), n_kish e CV são recalculados no microdado para o agregado; razões de duas médias
  usam a variável linearizada e exigem n_kish ≥ 30 nos dois termos. Ponto não publicável sai do
  gráfico, com nota no rodapé. Método em `docs/auditoria/r8_f8_precisao_graficos_desenho.md` e
  no adendo `r8_f8_precisao_graficos_adendo_d76.md`; contagens e testes em
  `docs/auditoria/r8_f8_precisao_graficos_testes.json`. Nas tabelas de extremos (`extremos_*`,
  `quartis_multi_racial`) o limiar do grupo (P90, P10, quartis) é tratado como fixo no cálculo do
  CV, como nas linhas de décimo do T4 [INFERIDO]: a incerteza do próprio limiar não entra, e o
  CV desses pontos tende a ser subestimado.
- **Renda indígena** (critério C5): nenhum gráfico usa a PNADC para renda indígena; o I1 mostra
  Branca × Indígena só pelo Censo 2022. Indicadores sem renda (escolaridade, desocupação etc.)
  seguem com Indígena. Desenho em `docs/auditoria/r8_f8_c5_graficos_desenho.md`.
- **Tabelas cobertas:** `renda`, `renda_por_escolaridade`, `renda_por_geracao`,
  `renda_completa`, `renda_completa_geracao`, `renda_multidimensional_faixa`/`_geracao`,
  `escolaridade` (CV do total ponderado), `ocupacao`, `desocupacao_por_escolaridade`,
  `informalidade`, `horas_trabalhadas`, `alfabetizacao`, `desalento_subutilizacao`,
  `sobrequalificacao` e `faixas_salario_minimo`. As tabelas de hiato já trazem IC e p-valor;
  `hiato_arvore` segue a regra geral (`publicavel`).
- **Ordem de grandeza** (`renda`, 2026T2, renda habitual real): passam na regra 78,9% das
  células do nível Brasil, 64,6% das regionais, 53,2% das de UF e 46,6% das da RM de SP.

## Geografia: São Paulo sim, ABC Paulista não

- **Brasil, Grandes Regiões, UFs**: sempre disponíveis.
- **Município de São Paulo**: identificável via `UF='35'` + `Capital` não-nula. `Capital`
  **não é** um flag binário — traz o código da UF quando o registro é do município da
  capital daquela UF, e fica em branco caso contrário (mesma lógica vale para `RM_RIDE`).
- **Municípios do ABC Paulista individualmente**: **não são identificáveis** na PNAD
  Contínua pública, por confidencialidade — o IBGE só libera o código de Região
  Metropolitana/RIDE (`RM_RIDE`), sem código de município dentro dela. O mais granular
  possível é "RM São Paulo - Demais municípios" (`RM_RIDE='35'` e `Capital` nula; rótulo até
  13/10/2026: "Não-capital (proxy ABC Paulista)", trocado porque a categoria tem os 38 municípios
  da RM fora a capital, não só o ABC — R18), que mistura
  Santo André/São Bernardo/São Caetano/Diadema/Mauá/Ribeirão Pires/Rio Grande da Serra com
  outras cidades da Grande São Paulo (ex.: Guarulhos, Osasco). Um recorte por município
  específico do ABC só é possível com o Censo Demográfico, que tem código de município (não feito no Hub até
  29/12/2026).

## Renda: nominal vs. real, e o que cada uma serve

`data/processed/renda.parquet` traz `renda_{habitual,efetiva}_{nominal,real}_media`.

- **Nominal**: R$ correntes do próprio trimestre. Só é válido comparar raças/grupos **dentro
  do mesmo trimestre** — nunca comparar nominal entre trimestres diferentes (um R$1.000 de
  2012 e um R$1.000 de 2026 não valem o mesmo).
- **Real**: deflacionado pelo deflator oficial do IBGE (`src/ingestion/baixar_deflator.py`,
  ver `docs/PLANO.md` para os detalhes de onde ele vem e como foi validado), a preços do
  trimestre de referência mais recente (hoje, 2026 T2). **Use sempre esta coluna** para
  qualquer comparação que atravesse mais de um trimestre.
- **Deflator por UF × nacional (Fase R, F1, 27/11/2026):** o deflator é por UF. Um deflator nacional é um número só
  por trimestre e cancela no hiato % do trimestre (o hiato fica igual ao nominal), mas muda a comparação entre
  trimestres: a queda 2012T1→2026T2 é 8,1 p.p. com deflator nacional e 8,6 com o por UF; a de 2021 (2020T3→2021T4),
  13,4 e 13,9. A diferença (~0,5 p.p.) é pequena, mas não é ruído amostral (z de −6 a −10, amostra pareada)
  ([faseR_f1](auditoria/faseR_f1.md)).
- **Erro amostral das tendências (Fase R, F1):** o EP de tendência por EWC usa só o desvio da série em torno da reta.
  Como a mesma amostra (UPAs e domicílios) é visitada por até cinco trimestres, os erros amostrais de trimestres
  vizinhos se repetem, e o erro amostral da inclinação, medido por Taylor e Rao–Wu **conjuntos** entre trimestres, é
  4,2 vezes (2012–2020) e 3,4 vezes (2021T4–2026T2) o EP da EWC. A regra da R8.1.3 passa a usar o maior dos dois;
  "estável de 2012 a 2020" deixou de valer. As réplicas do IBGE não servem para isso: são sorteadas de forma
  independente a cada trimestre ([faseR_f1](auditoria/faseR_f1.md)).
- **Desde a Onda 1 (13/10/2026)**, renda vem de `VD4016` (habitual) e `VD4017` (efetivo), do
  **trabalho principal**, e só para a **população de referência**: ocupados de 18+ anos com `VD4016`
  > 0 (`src/utils/populacao.py`). As tabelas **com** faixa etária (`renda`, `renda_completa`, `renda_multidimensional_faixa`,
  `horas_trabalhadas`) trazem também a faixa 14–17 (ocupados de 14+ com renda do trabalho principal),
  que **fica fora das análises** (hiatos, decomposições, gráficos): ao combinar células, os gráficos
  ignoram 14–17. As tabelas **sem** faixa etária (por escolaridade, por geração, faixas de salário mínimo)
  usam só 18+. Antes era `VD4019`/`VD4020`
  (todos os trabalhos) para 14+, recorte que segue disponível na base como `renda_todos_trabalhos_*`
  (sensibilidade P3). Quanto o hiato muda com outras populações (todos os adultos; renda domiciliar
  per capita): `docs/studies/S1/ficha.md`.
- **Para combinar células** (ex.: Preta + Parda, sexos juntos), ponderar pela coluna `peso_renda`
  (Σ pesos de quem tem renda na célula), **não** por `populacao_estimada` (a célula inteira). Até a
  Onda 1 os gráficos usavam `populacao_estimada` e superestimavam o hiato % em 4,3 p.p. em média.

## Salário mínimo de 2026

`SALARIO_MINIMO_NOMINAL[2026]` = **R$ 1.621** desde 13/10/2026 (antes, R$ 1.630, "valor anunciado", nunca
verificado). Evidência interna: em 2026T2, 12,7% das pessoas com renda do trabalho principal declaram exatamente
R$ 1.621, contra 0,06% em R$ 1.630 (o mesmo padrão de R$ 1.518 em 2025). Valor **confirmado pelo Felipe em 13/10/2026**. Afeta
`faixas_salario_minimo` (2026: até −0,4 p.p.).

## Rupturas e mudanças conhecidas que afetam comparabilidade histórica

- **Pandemia de COVID-19 (2020-2021)**: a coleta presencial foi substituída por telefone
  durante boa parte desse período, o que reduziu a taxa de resposta e o tamanho da amostra —
  visível diretamente nos nossos próprios dados: a contagem de registros por trimestre caiu
  de ~550 mil (2019) para um mínimo de ~320 mil (2021 T1), só voltando à faixa histórica em
  2022-2023 (ver `_resumo_extracao.csv` gerado pelo extrator). Qualquer análise
  que cruze esse período precisa citar essa quebra explicitamente, não só mostrar a linha do
  tempo sem comentário.
- **Recalibração de pesos pós-Censo 2022 — checado, sem salto visível**: a hipótese era de
  que o IBGE tivesse revisado as projeções populacionais pós-Censo 2022 de forma
  descontínua, gerando um "degrau" na população total estimada (`SUM(V1028)`) em algum
  trimestre. Checamos isso diretamente: a população estimada cresce de forma
  suave e contínua em toda a série (2012 T1: 196,7 milhões → 2026 T2: 213,5 milhões), com a
  taxa de crescimento trimestral desacelerando gradualmente (~0,21% em 2012 para ~0,09% em
  2026) — sem nenhum salto abrupto visível, inclusive no período pós-2022. Ou o IBGE já
  suaviza essas revisões retroativamente em vez de aplicar um degrau, ou o efeito aparece em
  outra dimensão (ex.: composição por idade/UF, não no nível agregado nacional) — não
  confirmamos qual das duas. Mantido como ponto de atenção para quando a análise for
  desagregada por sub-população, mas não é uma quebra visível no nível mais agregado.
- **Reforma trabalhista (2017) e da previdência (2019)**: candidatas a pontos de inflexão em
  indicadores de mercado de trabalho (informalidade, taxa de ocupação) — vale checar se
  aparecem como quebras visíveis nas séries de `ocupacao.parquet` ao montar as visualizações
  da Etapa 1.
- **Recessão de 2015-2016**: candidata a período de piora aguda em renda/ocupação,
  possivelmente com efeito desigual entre raças — checado no bloco de quebra estrutural.

## Variável corrigida: VD4011A → VD4011 (grupamento ocupacional)

`VD4011A` nunca existiu com esse nome exato em nenhum trimestre da série — o nome correto no
layout do IBGE é `VD4011` (sem "A"), 11 categorias (diretores/gerentes, profissionais de
nível superior, técnicos, apoio administrativo, serviços/comércio, agropecuária,
construção/ofícios, operadores de máquinas, ocupações elementares, forças armadas/policiais,
maldefinidas). Corrigido no extrator e a série histórica completa foi **reextraída** (58
trimestres) para trazer essa coluna — usada na decomposição do hiato racial por ocupação
(ver `docs/PLANO.md`, bloco "Decomposição do hiato").

## Aprofundamento estatístico: Oaxaca-Blinder, RIF, segregação, quebra estrutural

> **Onda 3 (20/10/2026):** a decomposição de referência é a do [D1](studies/D1/ficha.md) (`src/processing/bloco_d.py`:
> E0–E8, Gelbach com EP que inclui a incerteza de β, Shapley, RIF-OB com três bandas, Oster e Cinelli-Hazlett). O que
> segue descreve a implementação antiga (`pnadc_core.decomposicao_oaxaca_blinder`, 3 controles), mantida para
> comparação. Armadilha nova: "serviços domésticos" (`VD4010` = 11) é idêntico a "doméstico" (`VD4009` 03/04) —
> com os dois na mesma regressão, contribuições por bloco ficam indeterminadas.

- **Decomposição de Oaxaca-Blinder** (`pnadc_core.decomposicao_oaxaca_blinder`): os pesos
  amostrais (V1028) entram como pesos analíticos da regressão WLS (statsmodels). Na versão
  inicial, o erro-padrão do teste de significância (`residuo_restrito_erro_padrao`) vinha
  de `cov_type` i.i.d. padrão, sem capturar o conglomerado por UPA do desenho amostral
  complexo da PNAD Contínua — corrigido para `cov_type='cluster'` sobre a UPA nos três
  modelos WLS (ver seção "Hardening" abaixo para o antes/depois). Ainda não é o desenho
  completo: o Estrato não entra no `cov_type='cluster'` (e os pesos replicados existem nos
  microdados, mas não estão extraídos; ver a correção de 12/10/2026 logo abaixo).
- **Correção de 12/10/2026 — erro-padrão dos hiatos** (`pnadc_core.tabela_hiatos_significancia`,
  `gerar_hiato_racial` e toda a família `hiato_*`; E1 da auditoria, `docs/auditoria/rodada1.md`).
  A explicação anterior ("causa identificada, não é bug", citada abaixo como histórico)
  **estava errada**. A diferença de 54–90× entre o EP de produção e o bootstrap por UPA era
  sobretudo um **erro de fórmula**:
  - **Causa dominante: a potência do peso.** O EP antigo era `Σ w(x−m)² / (Σw)²`, que trata
    V1028 (pessoas representadas, média ~400) como peso de FREQUÊNCIA, isto é, como se cada
    registro fossem centenas de observações independentes. O resultado muda com a escala dos
    pesos: com os mesmos dados sintéticos (n = 100.000), pesos constantes 1, 10 e 500 dão EP
    9,67, 3,06 e 0,43. Nos dados reais (hiato Branca–Negra), corrigir só o peso, tratando cada
    pessoa como sua própria UPA, já multiplica o EP por **28,6×** (2012T1: R$ 1,07 → R$ 30,54)
    e **30,1×** (2026T2: R$ 1,12 → R$ 33,81): a ordem de grandeza de √média(V1028) ≈ 19–21,
    ampliada pela variabilidade dos pesos.
  - **Resíduo: conglomeração por UPA.** Usar o desenho completo (Estrato + UPA) multiplica o EP
    por mais **1,73×** (2012T1, → R$ 52,97) e **1,54×** (2026T2, → R$ 52,21). A auditoria
    estimou esse resíduo em ~2,7× a partir dos agregados; medido nos microdados, é menor. A
    diferença vem do bootstrap antigo, que ignorava o Estrato e tratava as médias Branca e
    Negra como independentes (ele dá EP ~13% maior que o desenho completo).
  - **Método atual:** linearização de Taylor com Estrato e UPA (`src/inference/variancia.py`),
    médias de grupo como domínios e covariância entre as duas médias incluída na diferença
    (correlação de 0,08 a 0,42 entre trimestres; ignorá-la aumentaria o EP em 2–16%). Validação
    independente: bootstrap de Rao-Wu dentro do estrato (1.000 réplicas). Nos 58 trimestres, a
    razão linearização/bootstrap tem mediana **1,005** (mín. 0,944; máx. 1,047)
    (`data/processed/checagem_robustez_hiato_racial.parquet`).
  - **O que se mantém:** a conclusão de que o hiato nacional Branca–Negra é significativo nos 58
    trimestres **se mantém**: estatística z entre **18,8** e **36,6** (mediana 27,7) sob o EP
    corrigido (17,8 a 36,8 sob o bootstrap). O que **muda** são os ICs (cerca de 57× mais largos,
    mediana da série) e as flags de significância de células finas; ver
    `docs/auditoria/antes_depois.md`.
  - Estratos com uma única UPA (até 6 por trimestre): centrados na média geral dos totais de
    UPA (equivalente ao `survey.lonely.psu = "adjust"` do R, *a confirmar*), nunca descartados.
  - Pesos replicados (`V1028001`–`V1028200`) existem nos microdados do IBGE, mas não estão
    extraídos (decisão de 12/10/2026); a frase antiga "réplicas de estratificação por Estrato,
    que a PNAD Contínua pública não distribui" também estava errada.

  Texto anterior, mantido como histórico (incorreto):

  > - **Hiato histórico por Welch** (`pnadc_core.tabela_hiatos_significancia`, usada em
  > `gerar_hiato_racial` e toda a família de hiatos): mesma limitação do Oaxaca-Blinder acima
  > (só peso analítico, sem UPA), mas sem um `cov_type='cluster'` pronto pra usar — o teste de
  > Welch aqui é calculado à mão, não via regressão. Checagem de robustez feita
  > via `pnadc_core.erro_padrao_cluster_bootstrap` (bootstrap por cluster, 200 réplicas)
  > rodada sobre os 58 trimestres de `hiato_racial.parquet`
  > (`src/processing/checagem_robustez_hiato.py` →
  > `data/processed/checagem_robustez_hiato_racial.parquet`): o erro-padrão bootstrap ficou
  > **54×-90× maior** (média 67×) que o erro-padrão em produção — bem mais dramático que a
  > inflação de 2-3× vista no Oaxaca-Blinder. Causa identificada (não é bug): renda tem cauda
  > MUITO pesada (ex.: 2012 T1, Branca — mediana R\$2.089, máximo R\$328.247) e o bootstrap por
  > cluster reamostra a UPA inteira como bloco; quando uma UPA isolada concentra 1-2 pessoas com
  > renda extrema (achado real e conferido no microdado bruto — não um artefato do pipeline),
  > ela entra/sai do bootstrap de forma binária a cada réplica, inflando a variância muito mais
  > do que a fórmula fechada (que nunca trata UPA como bloco) ou do que um erro-padrão
  > clusterizado de regressão (que pesa a CONTRIBUIÇÃO de cada observação ao score do modelo,
  > não o valor bruto — bem menos sensível a um único outlier). **Apesar disso, os 58
  > trimestres continuam significativos** mesmo sob esse erro-padrão muito mais conservador —
  > o hiato (~R\$1.750-2.040) segue de longe maior que o erro-padrão bootstrap (~R\$55-90).
  > Não substitui `tabela_hiatos_significancia` em produção, só confirma que a conclusão de
  > significância resiste a um método de erro-padrão bem mais rigoroso.
- **RIF por quantil** (`pnadc_core.rif_quantil`, Firpo-Fortin-Lemieux 2009): a densidade no
  ponto do quantil é estimada por kernel gaussiano ponderado sobre a distribuição CONJUNTA
  (Branca+Negra), não separadamente por grupo — é assim que a definição de RIF garante que a
  média da RIF recupera o quantil da distribuição de referência correta.
- **Teste de quebra estrutural** (`agregacoes_pnadc.gerar_quebra_estrutural`): é um teste de
  Chow simplificado — uma quebra conhecida a priori (a data do evento), testada isoladamente
  na série inteira (58 pontos trimestrais). Desde a Onda 2 o EP é EWC (`src/inference/tendencia.py`) e os
  3 eventos são corrigidos por BH. NÃO é uma busca por múltiplas quebras
  desconhecidas (ex.: Bai-Perron) e não controla por outros eventos concorrentes no mesmo
  período (ex.: a pandemia caiu perto da reforma da previdência) — tratar como evidência de
  correlação temporal, não de causalidade.
- **Índice de segregação de Duncan**: só calculado para Branca vs. Negra na série trimestral
  — Indígena fica de fora (amostra pequena demais pra uma distribuição de 11 categorias
  ocupacionais trimestre a trimestre).

## Novas variáveis: informalidade, horas, alfabetização, desalento

Decodificação (ver `data/raw/pnadc_extraido/_tmp/dicionario/` pro dicionário completo do
IBGE):

- **VD4009** (posição na ocupação, detalhada) → `tem_carteira_assinada` e `vinculo_trabalho`.
  **Mudança de definição em 13/10/2026 (R19; vale desde a regeneração da Onda 1):**
  `tem_carteira_assinada` = `TRUE` só para CLT (empregado privado, doméstico ou público COM
  carteira: 01, 03, 05); `FALSE` para os mesmos SEM carteira (02, 04, 06); `NULL` para
  militar/servidor estatutário (07), empregador, conta-própria e familiar auxiliar. Antes, 07
  contava como `TRUE`, no numerador e no denominador. `vinculo_trabalho` traz as seis categorias:
  CLT, Sem carteira, Estatutário/militar, Empregador, Conta própria, Familiar auxiliar.
  Em `informalidade.parquet`:
  - `pct_com_carteira` = CLT ÷ empregados 01–06;
  - `pct_estatutario_militar` = 07 ÷ empregados 01–07.
  **Os números publicados caem:** em 2026T2, Branca/Negra/Indígena passam de 75,4/66,5/53,1% para
  71,7/63,0/48,3%, e a queda média na série é de 3,6 p.p. (Branca), 3,9 p.p. (Negra) e 5,0 p.p.
  (Indígena). `transicao_informal_formal` mantém o sentido: "formal" em t1 = CLT ou
  estatutário/militar.
- **VD4012** (contribuição previdenciária) → `contribui_previdencia`: cobre TODOS os
  ocupados, inclusive conta-própria/empregador — é o indicador mais amplo de proteção
  social, complementar a `tem_carteira_assinada`.
- **V3001** (alfabetização): pergunta feita para toda a população 14+, sem a ambiguidade de
  "sem instrução" (não é código de não-resposta). **Correção de 13/10/2026 (E11):** este trecho
  dizia que **V3014** era "frequência escolar atual". `V3014` é "concluiu o curso que
  frequentou?" e só se aplica a quem frequentou um curso antes; daí a cobertura baixa entre
  14–17 anos, que fez a frequência escolar ser descartada por engano. Frequência escolar é
  `V3002` ("frequenta escola ou creche?"), já extraída no extrato v2 e usada no E1 do plano.
- **VD4003** (força de trabalho potencial) e **VD4005** (desalento): só têm valor definido
  para quem está FORA da força de trabalho (VD4001='2') — dentro da força de trabalho o
  conceito não se aplica e a coluna vem NULL, por desenho.
- **Horas trabalhadas → renda por hora**: `renda_por_hora_real_media` é uma aproximação
  (renda habitual mensal ÷ (horas semanais habituais × 4,345 semanas/mês)), calculada pessoa
  a pessoa e depois ponderada — não é uma medida oficial do IBGE, é derivada aqui.

## Moradia e deslocamento no arquivo trimestral

*Atualizado em 29/12/2026:* o texto abaixo, de outubro, descreve o arquivo trimestral regular. Moradia foi analisada
depois com a Visita 1 da PNAD Contínua ([HB1](studies/HB1/ficha.md)) e com a amostra do Censo 2022
([HB2](studies/HB2/ficha.md)). Deslocamento para o trabalho continua fora do Hub.

Características de domicílio (água, esgoto, tipo de domicílio etc.) só existem no bloco
"Visita 1" da PNAD Contínua — uma sub-amostra menor (1/5 dos domicílios, só na primeira
entrevista do painel rotativo), que exigiria uma extração SEPARADA da que já temos (o
arquivo trimestral regular não traz essas colunas). Mobilidade/deslocamento para o trabalho
não é coletado na PNAD Contínua regular. Ambos ficam para o Censo Demográfico (Etapa 2) e os módulos anuais da PNAD (Etapa 3), que
tem os dois blocos.

## Geração (coorte de nascimento sintética), "topo 10%" e os 4 quartis

- **Geração**: `ano_nascimento_aprox = ano da pesquisa - V2009` (idade) — aproximado, não
  considera mês de nascimento x mês de entrevista, pode errar por 1 ano perto de cada
  fronteira. Fronteiras usadas (convenção internacional/brasileira comum): Geração
  Silenciosa (antes de 1946), Baby Boomer (1946-1964), Geração X (1965-1980), Millennial
  (1981-1996), Geração Z (1997-2012), Geração Alpha (2013+, nunca aparece de fato no recorte
  14+ anos desta base — o mais jovem possível seria alguém que completasse 14 anos em 2027,
  fora da nossa janela de dados). É uma **coorte sintética** (Deaton, 1985): cada trimestre
  ainda traz pessoas diferentes dentro da mesma geração, só o grupo de nascimento se mantém
  fixo — não é o mesmo que acompanhar os mesmos indivíduos ano a ano (a PNAD Contínua tem um
  painel rotativo real de até 5 entrevistas/15 meses, mas isso não alcança décadas).
- **"Topo 10%" por raça**: `pnadc_core.quantil_ponderado` calcula o P90 ponderado dentro de
  Branca e dentro de Negra SEPARADAMENTE (não um corte único pro Brasil). Renda autodeclarada
  tem heaping forte (checado direto no parquet bruto — ex.: no trimestre mais recente, 3,1%
  de Branca declara EXATAMENTE R$10.000 e 3,4% de Negra declara EXATAMENTE R$5.000) — quando
  o P90 cai bem em cima de um valor populoso desses, o filtro `>= limiar` inclui todo mundo
  empatado ali, capturando mais que 10% de fato (checado manualmente: ~11,5% de Branca,
  ~12,8% de Negra no trimestre mais recente). A coluna `pct_populacao_capturada` em
  `perfil_topo10_racial.parquet` registra o valor real capturado a cada trimestre.
  **Correção de 13/10/2026 (R9; vale desde a regeneração da Onda 1):** o peso de quem está
  empatado no limiar passa a ser repartido proporcionalmente entre as fatias
  (`pnadc_core.fracao_na_fatia`), e cada fatia soma exatamente 10% ou 25%. Prévia 2026T2: Superior
  completo no topo 10% Negra vai de 56,9% para 61,4%, e no topo 10% Branca de 83,0% para 84,3%.
  **Fase R (26/11/2026), por pesos replicados (P1):** em 2026T2, 60,7% com rateio × 57,3% sem rateio (EP 0,76 p.p.):
  a convenção muda o número em 4,4 EPs; em 2012T1, 0,0 p.p. Os quantis que caem num valor redondo (P10 Branca
  R$ 1.500, P90 Branca R$ 10.000, P50 Negra R$ 2.000, P90 Negra R$ 5.000 em 2026T2) têm EP zero por construção, no
  bootstrap e nas réplicas; a incerteza fica na fração abaixo do valor ([faseR_passo3](auditoria/faseR_passo3.md)).
- **4 quartis por raça** (`perfil_quartis_racial.parquet`): generaliza o "topo 10%" acima —
  em vez de só o P90, calcula P25/P50/P75 dentro de cada raça e classifica cada pessoa em
  Q1-Q4. O topo 10% é o recorte mais estreito; os 4 quartis cobrem a distribuição inteira. Mesma ressalva de heaping do P90 vale aqui: cada quartil
  deveria capturar ~25% da população do grupo, mas pode desviar um pouco (checado no
  trimestre mais recente: entre 22% e 31% conforme quartil/raça). Com a correção de
  13/10/2026, cada quartil dá 25,0% (`pct_populacao_capturada` fica como checagem).

## Gini/Theil por raça, setor econômico e sobre-qualificação

- **Gini por raça**: `pnadc_core.gini_ponderado_por_grupo`, já existente (portada do
  notebook original), calcula o Gini DENTRO de cada raça — não confundir com o hiato ENTRE
  raças. Um Gini mais baixo dentro de um grupo não indica "situação melhor" — pode
  simplesmente refletir uma distribuição mais comprimida perto da base (é o caso de Negra
  vs. Branca aqui: Negra tem Gini mais baixo, mas renda média bem menor).
- **Theil T, decomposição entre/dentro**: `pnadc_core.decomposicao_theil_entre_dentro`
  (nova) usa a fórmula clássica de decomposição exata (T_total = T_entre + T_dentro, com
  T_entre = Σ_g s_g·ln(μ_g/μ) e T_dentro = Σ_g s_g·T_g, onde s_g é a participação do grupo
  na RENDA total, não na população — correção de 02/11/2026; a reimplementação independente
  do Rumo ao 8, tarefa 1.6, bate com o parquet até 1e-14 com essa fórmula). Validada com 3 casos
  sintéticos antes de usar em dados reais: grupos com distribuições idênticas →
  T_entre ≈ 0; grupos com médias diferentes mas variância interna zero → T_entre = 100% do
  total; um único grupo → decomposição bate exatamente com o `theil_t` calculado direto.
  **Duas definições circularam (Rumo ao 8, tarefa 1.5e, 02/11/2026); vale a primeira:**

  | Definição | População | Renda | Grupos | % entre raças, 2026T2 |
  |---|---|---|---|---|
  | **Atual (vale)** — `theil_racial.parquet` | P1: ocupados 18+ com `VD4016` > 0 | habitual do trabalho principal (`VD4016`), real | Branca, Negra, Indígena, Amarela | **6,96%** (6,9641) |
  | Histórica (até a Onda 1; citada como 6,67%) | ocupados 14+ com `VD4019` > 0 | habitual de todos os trabalhos (`VD4019`) | Branca, Negra, Indígena | 6,67% (6,6719) |

  As duas diferem em três pontos (idade mínima, variável de renda, Amarela no total); só a
  inclusão de Amarela soma ~0,1 p.p. Números recalculados do microdado pela reimplementação
  independente da tarefa 1.6 (Polars), não copiados. Deflator não altera a fração em 2026T2
  (trimestre de referência do deflator). Use 6,96% e diga "P1, com Amarela".
  Achado (2026 T2): ~7% da desigualdade total vem de diferença ENTRE raças, ~93% é DENTRO —
  isso é um resultado esperado na literatura de decomposição de desigualdade (recortes
  demográficos amplos como raça/gênero tipicamente explicam uma fatia pequena da
  desigualdade total, mesmo quando o hiato entre os grupos é grande e significativo) — não
  é evidência de que a diferença racial "não importa".
- **`setor_atividade` (VD4010)**: 12 categorias, vem ZERO-PADDED (`'01'`..`'12'`) no layout
  do IBGE — checado direto no parquet bruto (`value_counts()`) ANTES de escrever o `CASE`,
  já que os dois bugs anteriores (VD4009, também zero-padded) ensinaram a desconfiar por
  padrão. Estava extraído desde o início (junto com VD4011) mas nunca tinha sido decodificado.
- **`setor_trabalho`** (derivado de VD4009): `'Público'` = empregado público c/ ou s/
  carteira + militar/servidor estatutário (códigos `'05'`,`'06'`,`'07'`); `'Privado'` =
  empregado privado ou doméstico c/ ou s/ carteira (`'01'`-`'04'`); `NULL` p/ empregador,
  conta-própria e familiar auxiliar (não é uma posição assalariada "pública" nem "privada").
- **Sobre-qualificação**: proxy = ter Superior completo E estar em "Ocupações elementares"
  (grupamento_ocupacional categoria 09, VD4011 — corresponde ao ISCO major group 9, o proxy
  padrão de mismatch credencial-ocupação na literatura). É um proxy conservador — não
  captura sobre-qualificação em ocupações intermediárias (ex.: alguém com mestrado
  trabalhando em apoio administrativo também seria "sobrequalificado" em um sentido mais
  amplo, mas não entra nesse indicador). Indígena tem amostra pequena aqui (poucas pessoas
  com Superior completo nesse grupo) — a série fica ruidosa mesmo com média móvel centrada de 4
  trimestres, ler com cautela.

## Matriz de combinações raça × A × B e "só ocupação" isolada

- **`renda_multidimensional_faixa.parquet`** e **`renda_multidimensional_geracao.parquet`**:
  raça × sexo × [faixa_etaria ou geracao] × nivel_instrucao × grupamento_ocupacional, Brasil
  apenas, últimos 8 trimestres agrupados (mesma razão de sempre: ocupação tem 11 categorias,
  célula por trimestre isolado ficaria pequena demais). Toda combinação raça×A×B usada nos
  heatmaps novos é derivada dessas duas tabelas, colapsando (média ponderada, via
  `_combinar_negra`/`_media_ponderada_por_grupo`) as dimensões que sobram.
- **Combinação deliberadamente NÃO feita: raça × faixa etária × geração.** As duas variáveis
  descrevem a MESMA coisa (idade) de formas diferentes — faixa etária é a idade atual da
  pessoa, geração é o ano de nascimento aproximado. Cruzá-las geraria células
  minúsculas/instáveis sem adicionar informação além do que "raça × faixa etária" e "raça ×
  geração" (cada uma já existente separadamente) já mostram.
- **"Só ocupação" como controle isolado** (`decomposicao_hiato_ocupacional.parquet` e
  `decomposicao_oaxaca_blinder.parquet`, controles=`grupamento_ocupacional` sem mais nada):
  diferente da cadeia progressiva (que mostra o efeito MARGINAL de ocupação depois de
  idade+escolaridade já estarem no modelo), esta linha isola o efeito de ocupação sozinha.
  Resultado: hiato bruto 67,0% → 33,4% controlando só por ocupação (padronização direta);
  40,4% associados à ocupação via Oaxaca-Blinder (p<0,001) — em ambos os métodos, a ocupação sozinha
  está associada a quase tanto do hiato quanto idade+escolaridade juntas (associação, não explicação: a ocupação é,
  em boa parte, mediadora; revisão de 22/12/2026, achado 2).

## Nota técnica: tipos de variável no layout do IBGE

Várias variáveis que parecem numéricas na verdade são **texto** no layout de largura fixa do
IBGE (formato `$N.`), incluindo `V2010` (raça), `V2007` (sexo), `UF`, `Capital`, `RM_RIDE`.
Isso já causou um bug real (ver `docs/PLANO.md`, bloco 1.1) — qualquer código novo que compare
essas colunas com valores literais precisa usar strings (`'1'`, `'35'`), não inteiros.
`V2009` (idade) e as variáveis de renda (`VD4016/17/19/20`) são numéricas de verdade.

## Seção "Renda média" do PPT: hiato multidimensional com Welch

- **Snapshot de 1 trimestre, não série histórica.** As 22 combinações de hiato que cruzam
  dimensões (gênero, faixa etária/geração, escolaridade — ver
  `agregacoes_pnadc.gerar_hiatos_multidimensionais`) usam só o trimestre mais recente, não
  os 58 trimestres inteiros como `hiato_racial.parquet`/`hiato_preta_parda.parquet` (esses
  dois, a combinação "Raça" sozinha, seguem sendo série histórica completa). Rodar Welch por
  célula em 58 trimestres pras combinações de 3 dimensões (até 70 células cada) seria caro e
  a maioria das células já fica fina o bastante com 1 trimestre só — não valia o custo extra
  pra um gráfico que já é, por natureza, um corte fino.
- **Preta vs. Parda: referência é Parda.** `gerar_hiato_preta_parda` e a família
  multidimensional usam Parda como grupo de referência (é o maior dos dois grupos) e reportam
  o hiato de Preta em relação a ela — sinal negativo significa Preta ganha MENOS que Parda.
  Achado novo: esse sinal **mudou ao longo da série histórica** — Preta chegou a ganhar mais
  que Parda em vários trimestres até ~2015, mas hoje ganha consistentemente menos (-6% no
  trimestre mais recente, ver `hiato_preta_parda_percentual.png`).
- **Categorias residuais excluídas do cálculo da escala de cor.** Os heatmaps de hiato
  restringem os dados às categorias que aparecem nos eixos (`METADADOS_DIM_HIATO[...]["ordem"]`)
  ANTES de calcular o limite da escala divergente — sem isso, uma célula de amostra mínima
  fora do que é mostrado (ex.: Geração Silenciosa/Alpha, quase sem observações) ainda entrava
  no `.abs().max()` e esticava a escala, lavando o contraste do resto do mapa.
- **Universo de dados nem sempre idêntico entre "Todas as raças" e "Apenas negros" do mesmo
  cruzamento.** Pra Raça×Faixa Etária×Escolaridade e Raça×Geração×Escolaridade, a versão
  "Todas as raças" reaproveita `renda_multidimensional_faixa/geracao.parquet` (últimos 8
  trimestres, só ocupados — porque também cruza com ocupação em outros gráficos da mesma
  tabela), enquanto a versão "Apenas negros" usa as tabelas novas de universo amplo
  (`renda_completa.parquet`/`renda_completa_geracao.parquet`, sem restrição de ocupação,
  trimestre mais recente). Os valores dos dois escopos não são estritamente comparáveis
  célula a célula por causa dessa diferença de universo — cada um é internamente consistente,
  mas não foram construídos com a mesma base exata.

## Limiares de topo 10% / base 10% / quartis — escopos (deck em árvore)

O deck em árvore tem, além do topo10%/quartis com limiar **dentro de cada raça** (já
documentado acima, `gerar_perfil_topo10_racial`/`gerar_perfil_quartis_racial`), um bloco
novo (`gerar_extremos_racial`/`gerar_quartis_multi_racial` → `extremos_*`/`quartis_multi_racial`)
com o limiar calculado em **três escopos diferentes** — é cálculo novo, não recorte do que
já existia:

- **`brasil`**: um único P90/P10 (ou P25/P50/P75) sobre TODOS os ocupados com renda real
  > 0, sem separar por grupo. Responde "quem chega ao topo / fica na base do Brasil
  inteiro?" — e aí sim a composição racial é informativa (Negra é ~56% dos ocupados mas
  ~33% do topo 10% e ~73% da base 10% no trimestre mais recente). É o oposto do limiar
  dentro-da-raça, que por construção põe 10% de cada raça no seu próprio topo.
- **`genero`**: P90/P10 calculado separadamente dentro de Homens e dentro de Mulheres —
  tira o efeito do hiato de gênero do limiar antes de olhar a composição racial do decil.
- **`raca_genero`**: P90/P10 dentro de cada uma das 4 células raça×gênero — usado só para
  renda em R$ e composição demográfica do decil (a "distribuição racial" nesse escopo
  seria trivial, 100% da própria raça).

Universo: ocupados com `renda_habitual_real > 0` (mesmo escopo da decomposição do hiato e
do topo10% dentro-da-raça). Amostra mínima antes de calcular um quantil: 200 (escopo com 3
limiares), 100-150 nas células raça×gênero. Vale a **mesma ressalva de heaping** já
documentada para o topo10% dentro-da-raça — renda autodeclarada concentra em valores
redondos, e o filtro `>= limiar` capturava um pouco mais que 10%/25% exatos. Desde 13/10/2026
(Onda 1), o peso empatado é repartido e `pct_populacao_capturada` dá 10,0/25,0.
Os escopos `brasil` e `genero` passam a incluir **Amarela** no universo e nas raças reportadas (R10): na prévia de
2026T2, Amarela é 1,45% do topo 10% nacional e a participação Branca cai de 68,2% para 67,3%.
Ignorado continua fora.

`gerar_quartis_multi_racial` generaliza `gerar_perfil_quartis_racial` para os recortes
`raca` (limiar dentro da raça; dimensões sexo/escolaridade/faixa/geração) e `raca_sexo`
(limiar dentro de raça×gênero; escolaridade/faixa/geração) — cobre os 7 cruzamentos de
quartil do deck em árvore.

## Múltiplas comparações

*Reescrito em 29/12/2026. A versão de 12/10/2026 desta seção dizia que nenhum teste usava correção para múltiplas
comparações; isso deixou de valer na auditoria e está no histórico do git.*

- **Tabelas.** Toda tabela gravada com p-valor por `src/inference/saida.py` traz `p_valor_bh` e `significativo_fdr`
  (Benjamini–Hochberg dentro de cada família de testes; `src/inference/multiplicidade.py`). As tabelas descritivas
  anteriores às fichas, que não têm família própria, entram num BH global ([Desvio 14](DESVIOS.md)). A coluna
  `significativo` repete `significativo_nominal` (p < 0,05 sem correção) e fica por compatibilidade.
- **Gráficos e deck da árvore.** Desde 29/12/2026 o código dos gráficos de hiato (`graficos_arvore`,
  `graficos_fase1`) marca o asterisco pelo p ajustado (`p_valor_bh`); antes era o nominal
  ([revisao6_diagnostico](auditoria/revisao6_diagnostico.md), m1). A contagem do que muda por imagem está em
  [revisao6_f2_asteriscos.json](auditoria/revisao6_f2_asteriscos.json). Imagens e decks (árvore e Fase 1)
  regenerados em 29/12/2026 com essa regra.
- **O que continua valendo do texto antigo.** Nos hiatos de renda grandes, a correção quase não muda nada, porque os
  p-valores são muito pequenos. Onde ela pesa é nos cortes com pouca amostra (Indígena, células finas), que já trazem
  ressalva de amostra.

## Duas aproximações do erro-padrão, medidas (revisão 6, dez/2026)

- **Graus de liberdade de Welch.** As tabelas de hiato usam no t crítico o gl de Welch com n efetivo, não os gl do
  desenho (UPAs − estratos do domínio). Em 2026T2, nas 12 células Branca × Negra e Branca × Indígena do Brasil e das
  regiões, usar o menor dos dois deixaria a meia-largura do IC no máximo 0,04% maior; nas células indígenas o gl de
  Welch já é o menor. Células mais finas (cruzamentos da árvore) não foram medidas
  ([revisao6_f2_m11_m12.csv](auditoria/revisao6_f2_m11_m12.csv)).
- **Universo da variância.** A variância de domínio é calculada só sobre as pessoas com renda; UPAs sem nenhuma delas
  saem (15 em 2012T1 e 6 em 2026T2). Com todas as pessoas de 14+ no cálculo, o EP da diferença de médias Branca −
  Negra muda, no máximo, na ordem de 2e-06 (relativo) nos dois trimestres da manchete (mesmo arquivo).

## Aprofundamento raça×gênero: Branca-Indígena e Preta-Parda em pé de igualdade

Ver [ANALISE_RACA_GENERO.md](ANALISE_RACA_GENERO.md) pros achados completos. Limitações de
amostra novas encontradas ao levar o toolkit pesado (Oaxaca-Blinder, segregação de Duncan,
hiato regional, topo10/quartis) pros pares Branca-Indígena e Preta-Parda:

- **Segregação setorial (VD4010) Branca-Indígena: não publicada.** Mesmo agrupando os 58
  trimestres inteiros, a menor categoria de `setor_atividade` (12 categorias) fica com
  n=11 — abaixo do `n_minimo`=30 já usado no projeto. Diferente da segregação
  ocupacional (11 categorias, pooling de 8 trimestres já fecha com folga, menor categoria
  n=66), aqui nem o pooling máximo resolve — deixado como lacuna documentada, não forçado.
- **Indígena: pooled snapshot em vez de série trimestral, em três lugares novos.**
  Segregação ocupacional Branca-Indígena (`segregacao_ocupacional_indigena.parquet`) e
  topo10%/quartis dentro de Indígena (`perfil_topo10_racial_indigena.parquet`,
  `perfil_quartis_racial_indigena.parquet`) só publicam UMA janela (últimos 8 trimestres,
  mesmo padrão já usado em `gerar_decomposicao_oaxaca_blinder_indigena` e
  `renda_multidimensional_faixa/geracao`), não uma série histórica — checado antes de
  escrever cada função que a amostra trimestre a trimestre não fecha (11 categorias
  ocupacionais ou 3 limiares de quartil precisam de mais gente por corte do que ~750-1.100
  pessoas indígenas/trimestre entregam isoladamente).
- **Boa notícia, checada empiricamente antes de decidir onde agrupar**: nem toda análise
  envolvendo Indígena precisou de pooling. Hiato regional Branca-Indígena por Região
  (`hiato_regional_indigena.parquet`) e a decomposição raça×gênero
  (`decomposicao_raca_genero.parquet`) rodam trimestre a trimestre sem nenhum
  agrupamento — a amostra de Indígena só fica pequena demais quando o corte abre uma
  dimensão categórica FINA (11-12 categorias de ocupação/setor, ou 3 limiares de
  quantil), não em recortes de 2 a 5 categorias (região, sexo).
- **Oaxaca-Blinder Preta-Parda: "% do hiato explicado" sai instável, não é bug.** O hiato
  bruto médio Preta-Parda é pequeno (~-5,8% no trimestre mais recente) — dividir
  parcela-explicada/não-explicada por um `hiato_total` perto de zero produz percentuais
  que variam de -191% a +345% conforme o conjunto de controles
  (`decomposicao_oaxaca_blinder_pretaparda.parquet`). O coeficiente residual em
  log-pontos (não dividido por nada) é a leitura confiável nesse caso — e ele revela um
  padrão real: não-significativo na média (p=0,449), mas significativo e com SINAIS
  OPOSTOS nos extremos da distribuição (positivo no P10, negativo no P90) — ver
  ANALISE_RACA_GENERO.md. Ao reportar Oaxaca-Blinder pra qualquer par com hiato bruto
  pequeno, preferir o coeficiente em log-pontos à porcentagem-do-hiato.
- **Painel rotativo real (`gerar_transicoes_painel`)**: liga a MESMA pessoa entre
  trimestres calendário consecutivos via (UPA, V1008, V2003) — mas essa chave só é
  válida quando `V1016` (número da entrevista) avança exatamente +1 entre os dois
  trimestres. Checado empiricamente antes de implementar (traçando um domicílio real ao
  longo de vários anos): UPA/V1008 são REAPROVEITADOS por um domicílio novo assim que o
  ciclo de 5 entrevistas anterior termina, então essa condição sozinha já evita a maior
  parte dos falsos pareamentos entre pessoas diferentes que passaram pelo mesmo número de
  ordem em ciclos diferentes. Ainda assim, adicionamos duas checagens de robustez
  (sexo idêntico e idade variando no máximo 1 ano entre os dois trimestres) pra descartar
  o caso mais raro de troca de residente DENTRO do mesmo ciclo de 5 entrevistas (ex.:
  alguém muda de domicílio e outra pessoa assume o mesmo número de ordem). Taxa de match
  geral ~68% das pessoas-trimestre da base — compatível com o desenho (cada ciclo dura só
  5 visitas, quem está na 5ª visita não tem continuação). Publicado só POOLED no período
  inteiro (2012-2026), Brasil apenas — mesmo Indígena, que era a preocupação central de
  amostra, chega a n~1.450-1.650 (desemprego→emprego) e n~3.900-4.150 (informal→formal)
  pareados por sexo, mas isso só fecha agregando os 57 pares de trimestres inteiros; uma
  série trimestral ou um corte por UF deixaria a maioria das células abaixo do mínimo.
- **Bug real encontrado e corrigido durante a construção de `gerar_ritmo_convergencia`**:
  a primeira versão do cálculo de "anos pra zerar" só checava se a inclinação da
  tendência era negativa, sem considerar o sinal do NÍVEL atual do hiato. Isso é
  suficiente quando o hiato é positivo (caso Branca-Negra/Branca-Indígena), mas quebra
  quando o hiato já é negativo (caso Preta-Parda, onde Preta já ganha menos que Parda):
  nível negativo + inclinação negativa significa o hiato está ficando MAIS negativo
  (divergindo), não convergindo — a versão com bug teria devolvido "-16,7 anos pra
  zerar", um número sem sentido. Corrigido para exigir que nível e inclinação tenham
  SINAIS OPOSTOS antes de calcular qualquer projeção (a condição real de "aproximando de
  zero"). Mesma classe de bug (comparar/combinar duas quantidades com sinal sem checar
  consistência de sinal primeiro) vale a pena ter em mente em qualquer métrica futura que
  combine nível + tendência.

## Leis de Cotas como variação exógena (desenho exploratório)

> **Atualização (22/12/2026, revisão independente 4, achado 1).** Esta seção e a seguinte são de 12/10/2026. Os
> números vigentes, sempre com o p ajustado por Benjamini-Hochberg na mesma frase, estão em
> [ANALISE_CAUSAL_COTAS.md](ANALISE_CAUSAL_COTAS.md): nenhum teste de DiD do Desenho B sobrevive ao FDR. Não afirmar
> efeito das cotas a partir deste texto.

Ver [ANALISE_CAUSAL_COTAS.md](ANALISE_CAUSAL_COTAS.md) pro desenho completo e os
resultados. Diferente de todo o resto do projeto (descritivo/correlacional, mesmo quando
estatisticamente rigoroso), esta é a primeira tentativa de um desenho causal, que ficou
exploratória — as limitações abaixo são específicas dela.

- **RDD não é possível com este dado.** A PNAD Contínua não tem nota de vestibular nem
  identifica instituição de ensino — o desenho de regressão descontínua que a literatura
  padrão usa pra medir o efeito causal das cotas raciais no Brasil (Mello 2022;
  Francis-Tan & Tannuri-Pianto) não pode ser replicado aqui. O desenho usado
  (diff-in-diff por coorte de exposição, nível agregado) troca identificação fina por
  cobertura nacional/histórica — ver a seção 3 de ANALISE_CAUSAL_COTAS.md.
- **Bug real encontrado na primeira versão do Desenho A**: `ano_exposicao =
  ano_nascimento + 18` e `exposto = ano_exposicao >= ano_lei` implica um limiar sobre
  `ano_nascimento` de `ano_lei - 18` — a primeira versão do código comparou
  `ano_nascimento` direto contra o ANO DA LEI (2012) sem essa conversão. Como as coortes
  do painel (nascidos 1983-2001) são todas anteriores a 2012, a dummy "pós-lei" saía
  constante em zero pra todo mundo — a regressão soltou aviso de matriz de design
  deficiente em posto (rank-deficient) e o coeficiente saiu zerado, SEM lançar exceção
  nenhuma. Só percebido inspecionando o número produzido (0,0 exato, não um valor
  plausível), não pelo aviso do statsmodels sozinho — regra geral deste projeto: sempre olhar o NÚMERO, "rodou sem erro" não é suficiente.
- **Event-study sobre dado agregado tem grau de liberdade residual ZERO.** A primeira
  versão do Desenho B rodou uma regressão totalmente saturada (uma dummy por trimestre
  relativo × setor) em cima de um painel já agregado a UMA linha por (trimestre, setor)
  — com exatamente 2 observações por célula da interação completa, o modelo satura
  (R²=1, todo grau de liberdade consumido) e o erro padrão sai indefinido (aviso de
  "divide by zero" do statsmodels). Corrigido reestruturando em dois níveis: a CURVA
  ponto a ponto calculada em forma fechada (diferença de médias ponderadas + soma de
  variâncias em quadratura, sobre o MICRODADO, que tem milhares de pessoas por célula) e
  o RESUMO (tendência pré-lei + DiD global, um coeficiente só) como regressão de verdade
  sobre o microdado, com erro-padrão clusterizado por UPA. Lição geral: rodar uma
  regressão com uma dummy por período só tem erro-padrão válido se cada célula
  período×grupo tiver replicação de verdade (várias pessoas), nunca sobre uma série já
  reduzida a uma média por célula.
- **Bug de escala encontrado no outcome de participação do Desenho B**: a primeira
  versão construiu o outcome de participação como uma dummy 0/1 (fração), mas os
  gráficos/textos já assumiam "pontos percentuais" — os números saíam 100x menores do
  que o rótulo dizia (ex.: eixo do gráfico mostrando "-0,0012" quando deveria mostrar
  "-0,12"). Pego numa inspeção visual do gráfico gerado (a escala do eixo não batia com
  o que o subtítulo prometia), não durante a checagem dos números da regressão — reforça
  o hábito já estabelecido no projeto de olhar o PNG renderizado, não só a tabela.
- **Limitação de esfera de governo no Desenho B, documentada sem tentar contornar**:
  `setor_trabalho` (derivado de VD4009) não distingue federal de estadual/municipal — só
  o federal foi atingido pela Lei 12.990/2014. O grupo "Público" do desenho mistura
  observações tratadas (federal) com nunca-tratadas (estadual/municipal), diluindo
  qualquer efeito estimado na direção de zero. `setor_atividade`/VD4010 tem uma categoria
  de administração pública, mas também não separa esfera de governo — não existe uma
  variável já extraída que resolva isso; registrado como limitação real, não contornado
  com uma aproximação que os dados não sustentam.
- **Múltiplas comparações**: a primeira versão não corrigia. Desde a auditoria Rodada 2 (E9) o
  Desenho B aplica Benjamini-Hochberg, e o único resultado com p nominal baixo (o hiato de
  renda dentro do setor público) não sobrevive ao ajuste — valores em
  [ANALISE_CAUSAL_COTAS.md](ANALISE_CAUSAL_COTAS.md), seção 2.

## Heterogeneidade geográfica no desenho causal exploratório

Ver seção 3 de [ANALISE_CAUSAL_COTAS.md](ANALISE_CAUSAL_COTAS.md) pro detalhe completo.

- **`V1022`/`V1023` decodificadas em `CRIAR_BASE` pela primeira vez** (`area`,
  `tipo_area`) — extraídas desde o início do projeto (`src/ingestion/extrator_pnadc.py`)
  mas nunca usadas em nenhuma função até agora. `V1022`: Urbana/Rural. `V1023`: Capital /
  Região Metropolitana (exceto capital) / RIDE (exceto capital) / Resto da UF — mais fino
  que `Capital`/`RM_RIDE` já usados, mas cobre geografia parecida; só `area` virou
  dimensão nova de fato usada, `tipo_area` fica disponível sem ser padrão do projeto.
- **Amostra por estrato geográfico, checada antes de rodar**: Negra fecha `n_minimo` em
  toda Região, nas duas áreas e no Distrito Federal isoladamente, nos dois desenhos
  causais. Indígena só fecha em Região Norte (as outras 4 regiões chegam a n=1 por
  trimestre no Desenho B, n=7 por coorte no Desenho A) e em área Urbana (Rural chega a
  n=8 por trimestre no Desenho B, n=25 por coorte no Desenho A, abaixo do mínimo de 30)
  — testado como Norte vs. Resto do Brasil (2 categorias, não 5) e só Urbana; Indígena no
  Distrito Federal não roda de jeito nenhum (n mínimo 1 por trimestre) — nem tentado.
- **Identificação falha em pontos geográficos específicos que o nível nacional não
  revelava**: tendências paralelas pré-lei rejeitadas (p<0,05) em alguns estratos dos dois
  desenhos (lista e valores vigentes em [ANALISE_CAUSAL_COTAS.md](ANALISE_CAUSAL_COTAS.md),
  seção 3). Reportado como está — "identificação não se sustenta aqui" nesses pontos.
- **A hipótese do Distrito Federal (usá-lo como aproximação de "federal puro" pra
  contornar parcialmente a limitação de esfera de governo) NÃO se confirmou** — o
  coeficiente no DF saiu praticamente zero, e o do Centro-Oeste inteiro (que contém o DF)
  teve p nominal baixo que não sobrevive ao ajuste de Benjamini-Hochberg (valores em
  [ANALISE_CAUSAL_COTAS.md](ANALISE_CAUSAL_COTAS.md), seção 3). Não é efeito regional
  detectado, e o teste não resolveu a limitação de esfera de governo — documentado, não
  escondido por não confirmar a hipótese que motivou o teste.
