> **SUPERSEDED (13/10/2026).** A produção de conteúdo para Instagram/TikTok foi adiada para 2027 e
> é gerida **fora deste repositório**. Este arquivo é mantido só como histórico: não é o plano
> vigente, e datas, pautas e números aqui podem estar desatualizados. Números de análise valem
> só depois de conferidos contra `data/processed` (ver `docs/auditoria/`).
>
> **Revisão independente de 22/12/2026 (achado 16, tarefa T13):** nenhum número desta tabela deve ser citado sem
> conferir a ficha vigente; vários são de outubro de 2026 (ex.: P01, P07). As pautas que contradizem leituras
> vigentes (P03, P04, P15, P20, P25) estão riscadas, com a referência atual ao lado. Os números vigentes estão no
> `README.md` e nas fichas (`docs/studies`).

# Banco de pautas

Cada pauta parte de um achado já publicado na árvore de análises. A coluna "Origem" diz onde
conferir o número antes de publicar. Período dos números: Brasil, 2026 T2, salvo indicação.

Status de todas as pautas: ⏳ não iniciada (produção a partir de C3, fev/2027).

## Série "O tamanho do hiato"

| ID | Gancho | Achado | Origem |
|---|---|---|---|
| P01 | "Em 14 anos, o hiato de renda caiu. Quanto?" | Hiato Branca vs. Negra de ~76% para ~66% (2012-2026); os 58 trimestres são estatisticamente significativos | `docs/img/hiato_racial_percentual.png`, `renda_por_raca.png` |
| P02 | "Mesmo diploma, mesmo salário?" | Superior completo: Branca R\$8.104 vs. Negra R\$5.701; diferença maior entre homens (~46%) que entre mulheres (~36%) | `renda_por_raca_escolaridade.png` |
| P26 | "A renda negra cresceu mais. A distância diminuiu?" | Negra cresceu mais (em %) que a Branca em 83 de 181 recortes (64 ao contrário), mas a diferença em R\$ aumentou em 81 (corrigido em 22/12/2026; antes "101" e "92", que não batiam com a tabela) | `docs/tabela_crescimento_renda.xlsx` |
| P19 | "Preta e Parda: a diferença dentro da população negra" | O hiato Preta vs. Parda mudou de sinal: hoje Preta ganha ~6% menos | `hiato_preta_parda_percentual.png` |

## Série "É cor ou é outra coisa?"

| ID | Gancho | Achado | Origem |
|---|---|---|---|
| P03 | "É a ocupação ou é a cor da pele?" | ~~Controlando idade, escolaridade e ocupação, o hiato cai de 67% para 24% — mas não some; Oaxaca-Blinder confirma ~22% (p < 0,001)~~ **Superada (22/12/2026):** a decomposição de 3 controles foi substituída pela D1 (`docs/studies/D1/ficha.md`): as características são *associadas* ao hiato; a parte não associada é ~16% da renda média (razão de médias), não medida de discriminação. | `decomposicao_hiato_ocupacional.png`, `oaxaca_blinder_decomposicao.png` |
| P04 | "Piso pegajoso e teto de vidro" | ~~Hiato residual ~31% na base (P10), ~15% na mediana, ~36% no topo (P90)~~ **Superada (22/12/2026):** na D1 a ordem entre base e topo muda com a banda do kernel; o Hub **não** afirma "piso pegajoso" nem "teto de vidro". | `oaxaca_blinder_quantis.png` |
| P11 | "Negros trabalham menos horas?" | Jornada parecida (38,8h vs. 37,7h); hiato por hora (~65%) quase igual ao mensal (67%) | `renda_por_hora.png` |
| P15 | "14 anos depois, a parte que não se explica continua lá" | ~~Parcela não explicada do hiato travada em ~46% desde 2012~~ **Superada (22/12/2026):** "parte que não se explica" e o ~46% são da especificação antiga; a referência é a D1 (parte não associada, sem mudança detectável desde 2012; ver README, Onda 3). | `apr_oaxaca_temporal.png` |
| P10 | "Diploma na mão, ocupação elementar" | Sobre-qualificação de Negra quase o dobro da de Branca | `sobrequalificacao.png` |

## Série "Onde cada um está na distribuição"

| ID | Gancho | Achado | Origem |
|---|---|---|---|
| P05 | "R\$3.000 por mês: meio ou topo?" | R\$3.000 é P57 para Branca e P76 para Negra; os 10% mais pobres ganham R\$1.500 (Branca) e R\$720 (Negra) | `percentil_de_valor_racial.png` |
| P06 | "Quem está no topo 10%?" | Negra é ~56% dos ocupados, 33% do topo 10% e 73% da base 10% | `ext_dist_brasil.png` |
| P18 | "Topo e base, por raça e gênero" | Topo 10%: Homem Branco R\$22.219 vs. Mulher Negra R\$8.710; base 10%: R\$943 vs. R\$378 | `ext_renda_raca_sexo_topo10.png`, `ext_renda_raca_sexo_base10.png` |
| P07 | "O topo negro estudou mais. E aí?" | Superior completo no topo 10% negro: 38% → ~58%; no topo branco, ~83% | `topo10_escolaridade.png` |
| P08 | "Quanto mais rico, maior a distância na escola" | Diferença de Superior completo: ~6 p.p. no Q1, ~32 p.p. no Q4 | `quartis_escolaridade.png` |
| P25 <!-- lint-ok: pauta histórica, superseded (conteúdo adiado para 2027 e fora do repositório) --> | "Desigualdade entre raças ou dentro delas?" | ~~Só ~7% da desigualdade total vem de diferença entre raças; Gini de Branca é maior porque a renda negra é comprimida perto da base — não "situação melhor"~~ **Superada (22/12/2026):** sem "só"; dar Theil T e L e dizer que, com 3–4 grupos, a parcela entre grupos é baixa por construção (ficha A, Desvio 82). | `theil_decomposicao.png`, `gini_por_raca.png` |

## Série "Trabalho"

| ID | Gancho | Achado | Origem |
|---|---|---|---|
| P09 | "No concurso público o hiato é menor" | Hiato ~45-50% no setor público vs. ~58-68% no privado | `hiato_setor_publico_privado.png` |
| P12 | "Carteira assinada, por raça" | Branca 72%, Negra 63%, Indígena 52% | `informalidade_carteira_assinada.png` |
| P14 | "Quem desiste de procurar emprego" | Desalento de Negra e Indígena 2-4× o de Branca | `desalento.png` |
| P23 | "Sair do desemprego rápido nem sempre é boa notícia" | Homens negros saem do desemprego mais rápido (36-38% vs. 33%) por rotatividade em trabalho precário; informal → formal: Indígena a mais baixa (~10,5%) | `docs/ANALISE_RACA_GENERO.md` |

## Série "Gênero e raça juntos"

| ID | Gancho | Achado | Origem |
|---|---|---|---|
| P16 | "Dupla desvantagem: raça + gênero" | Gap Homem Branco ↔ Mulher Negra: raça ~65%, interação ~20%, gênero puro ~15% | `apr_dupla_desvantagem.png` |
| P22 | "O caso da mulher indígena" | Homem Indígena tem o maior efeito-raça isolado; para Mulher Indígena, o termo de interação é o mais negativo | `docs/ANALISE_RACA_GENERO.md` |

## Série "Povos indígenas"

| ID | Gancho | Achado | Origem |
|---|---|---|---|
| P13 | "Alfabetização depois dos 60" | Branca 93%, Negra 80%, Indígena 72% | `alfabetizacao_60mais.png` |
| M02 | "Por que o dado indígena tem mais ressalva" | Amostra de ~2.900 pessoas por trimestre na PNAD; média móvel e agrupamento de trimestres; o Censo (Etapa 2) é a fonte mais robusta | `docs/LIMITACOES_E_METODOLOGIA.md` |

## Série "Políticas públicas"

| ID | Gancho | Achado | Origem |
|---|---|---|---|
| P20 | "As cotas no serviço público mudaram alguma coisa?" | ~~Hiato de renda no setor público encolheu ~2% a mais que no privado após a lei (p = 0,041); Centro-Oeste +5,6% (p = 0,030). Desenho preliminar~~ **Superada (22/12/2026):** os p citados são nominais; nenhum dos 40 testes do desenho sobrevive ao FDR (menor p ajustado 0,072; `docs/ANALISE_CAUSAL_COTAS.md`). Não afirmar efeito. | `causal_eventstudy_hiato_renda.png`, `docs/ANALISE_CAUSAL_COTAS.md` |
| P21 | "Não achei efeito. Isso quer dizer que não há?" | Cotas nas federais (G1): não identificado; o conjunto vai de −19 a +25 p.p. O desenho só detectaria ~9 p.p. entre declarados. Não detectar não é prova de ausência | `onda5_g1_limites.png` |

## Série "Tendência"

| ID | Gancho | Achado | Origem |
|---|---|---|---|
| P17 | "No ritmo atual, quando o hiato fecha?" | Tendência 2012-26 → ~2104; pós-recessão 2016-26 → ~2073 (ilustrativo, com ressalvas) | `apr_convergencia.png` |

## Série "Como ler este dado" (método)

| ID | Gancho | Conteúdo | Origem |
|---|---|---|---|
| M01 | "Como o IBGE mede raça" | Autodeclaração, 5 categorias, Negra = Preta + Parda, Amarela sempre explicitada | `docs/LIMITACOES_E_METODOLOGIA.md` |
| M03 | "O que é 'estatisticamente significativo'" | Teste de Welch e IC, com o hiato como exemplo | `docs/LIMITACOES_E_METODOLOGIA.md` |
| M04 | "Por que valores 'reais' e não nominais" | Deflator oficial do IBGE, preços de 2026 T2 | `docs/PLANO.md` (bloco 1.1) |
| P24 | "Conferimos nossos números com os do IBGE" | Desocupação, informalidade e hiato reproduzidos dentro de ~1-3 p.p. | `apr_validacao_ibge.png` |
| M05 | "Correlação não é causa" | Quebra estrutural (reformas) vs. desenho causal das cotas | `docs/ANALISE_CAUSAL_COTAS.md` |

## Pautas que dependem de etapas futuras (2027)

| ID | Gancho | Depende de |
|---|---|---|
| F01 | "O ABC Paulista que a PNAD não mostra" | Etapa 2 — Censo 2022 |
| F02 | "Terra indígena, etnia e renda" | Etapa 2 — Censo 2022 |
| F03 | "Saneamento: o hiato que não se vê da rua" | Etapa 3 — Habitação |
| F04 | "Atualização: o hiato no último trimestre" | Extensão — atualização trimestral |
