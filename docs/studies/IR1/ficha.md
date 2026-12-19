# Ficha de pesquisa — `IR1` · O hiato com o topo corrigido pelo Imposto de Renda (PNADC × IRPF)

| Campo | Valor |
|---|---|
| ID no plano | `IR1` (bloco novo, fora do Rumo ao 8; pedido do Felipe em 11/12/2026) |
| Onda | Pós-Rumo ao 8 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-12-11 / 2026-12-11 |
| Estado de publicação | **Bloqueado** (seções 1–9 em rascunho, aguardando aprovação; nada rodado) |
| PR | branch `ir1/f0` |

> Seções 1–9 escritas antes de baixar ou abrir qualquer dado da Receita. Só a estrutura das tabelas foi vista
> (metadados do AC 2024: lista de colunas, nenhum valor). **Ancoragem declarada:** quem escreveu já conhece o
> R8.2.7 (o nível do hiato vai de 65,7 para 52,0 sem o 1% do topo da PNADC; a queda muda pouco) e o relatório da
> SPE/MF de 2025 (1% mais rico com 12,6% da renda na PNADC e 24,5% no IRPF, AC 2023; ~79% de brancos no centil 99
> após a correção).

## 1. Pergunta

Quando o topo da distribuição de renda da PNAD Contínua é corrigido com as declarações do IRPF, quanto mudam
(a) o hiato de renda Branca × Negra e (b) a sua variação entre 2017 e 2024?

## 2. Tipo

`D` (sensibilidade da medida a um erro conhecido de cobertura). **Não** identifica a composição racial do topo
real: o IRPF público não tem raça por centil. O resultado depende de uma suposição sobre a raça de quem falta
no topo da PNADC (seção 9), e a ficha mede o quanto o resultado muda com ela.

## 3. Estimando

Hiato % = (média Branca ÷ média Negra − 1) × 100 e sua variação em p.p., em cada ano-calendário, em duas versões:
**sem correção** (PNADC) e **corrigida** (PNADC reponderada para bater com o IRPF acima de um ponto de junção).

| Medida | Renda | População | Tabela do IRPF usada |
|---|---|---|---|
| **M1 (principal)** | anual, todas as fontes (habitual de todos os trabalhos × 13⅓ se formal, × 12 se não; demais fontes × 12; aposentadoria × 13), como no relatório da SPE | adultos 18+ | Tabela IV (RB3: tributáveis + exclusivos + lucros e dividendos + isentos principais) |
| **M2** | anual, só trabalho, o mais perto do indicador do hub | ocupados 18+ com renda do trabalho > 0 (P1) | Tabela I (RTB: renda tributável, sobretudo salário) |

Anos: **2017, 2019, 2022, 2023, 2024** (2018 fora pelo Desvio IR1-2) (5ª visita da PNADC já no disco). 2020 e 2021 entram só como
sensibilidade (a 5ª visita desses anos foi afetada pela pandemia). Variação principal: **2017 → 2024**.

## 4. População

- **PNADC:** 5ª visita anual, peso `V1032`; M1 = moradores 18+ (inclui renda zero); M2 = P1 em base anual.
- **IRPF:** declarantes do AC, por centil (1–99, o 100 aberto em décimos e o último décimo em décimos),
  "Distribuição da Renda por Centis — estudo ampliado" da Receita. Contribuinte = titular; a renda inclui
  a dos **dependentes** e as declarações conjuntas (coluna 03) somam o casal.
- **Total de controle:** a população 18+ da PNADC no ano. O IRPF cobre o topo dela; abaixo do ponto de
  junção vale a PNADC.
- **Exclusões:** declarações com "valores distorcidos" (a Receita já tira); moradores sem cor declarada ou
  amarelos e indígenas ficam no total e fora do hiato (como no hub).

## 5. Método

- **Correção do topo:** reponderação de Blanchet, Flores e Morgan (2022, *J. Econ. Inequality* 20:119–150),
  a mesma usada pela SPE. Implementação própria em Python (não há pacote oficial em Python; a do artigo é
  publicada pelos autores em outras linguagens). Passos: (1) curva de Pareto generalizada do IRPF por
  interpolação dos centis; (2) ponto de junção = onde a razão de densidades IRPF ÷ PNADC passa a ser > 1 de
  forma estável (regra do artigo); (3) pesos acima dele multiplicados pela razão de densidades e os de baixo
  reescalados para manter a população; (4) acima do maior valor da PNADC, observações sintéticas com renda
  tirada da curva do IRPF (passo de "replace" do artigo) **e raça imputada pela suposição S** (abaixo).
- **Raça de quem falta no topo (S):** a reponderação mantém a composição racial da PNADC **dentro de cada
  nível de renda**. Variações, todas publicadas:
  - **S0 (principal):** composição racial observada na PNADC no mesmo nível de renda (para o topo sintético,
    a dos 0,1% mais ricos da PNADC no ano, empilhados 2017–2024 se n < 100);
  - **S1 / S2:** limites: todos os sintéticos brancos / todos negros;
  - **S3 (opcional, só se o Felipe trouxer o dado):** composição por faixa de renda do painel do IRPF de
    jul/2026, com "não informado" tratado como limite (todo branco / todo negro).
- **Incerteza:** bootstrap Rao-Wu da PNADC (500 réplicas, estrato/UPA), com a correção refeita em cada
  réplica. O IRPF é tratado como sem erro amostral (é censo dos declarantes); o erro de **especificação**
  (ponto de junção, interpolação) entra como sensibilidade, não no IC.
- **Sensibilidades fixadas:** ponto de junção fixo em P90 e P95 da população 18+; interpolação linear
  por partes em vez de Pareto generalizada; sem "replace" (só reponderação); dependentes atribuídos ao
  titular × divididos igualmente.
- **Família FDR:** Δ (corrigido − sem correção) no hiato de cada ano e na variação 2017→2024, por medida
  (M1, M2), BH.
- **Decisão:** "a correção mexe" no nível se q < 0,05 **e** |Δ| ≥ 2 p.p.; na variação, |Δ| ≥ 1 p.p. (mesmo
  limiar do R8.2.7). Pode dar os dois resultados.
- **EMD:** não dá para calcular antes sem rodar (depende do peso que a correção dá ao topo). Calcular na F2,
  com a PNADC sem correção, antes de aplicar a correção, e registrar aqui.
  *Registrado na F2 (11/12/2026, `ir1_f2_emd.json`):* com o hiato **sem correção**, EP do nível de 2,2 a 4,3 p.p.
  (M1) e EP da variação 2017→2024 de 4,9 p.p. (M1) e 5,1 p.p. (M2): EMD (5%, poder 80%) de **12 p.p. no nível e
  14 p.p. na variação**, muito acima dos limiares de 2 e 1 p.p. O Δ da decisão é pareado (mesma amostra, com e sem
  correção) e deve ter EP bem menor; o EP do Δ sai na F3, junto com o Δ.
- **Validações obrigatórias antes de olhar o hiato:** (i) o número de declarantes e a renda total por
  centil batem com os "Grandes Números do IRPF" do mesmo AC (tolerância 0,5%); (ii) a distribuição
  corrigida reproduz a Tabela 1 do relatório da SPE para 2023 (participação do 1%, 0,1%, 50% de baixo;
  tolerância 1 p.p.); (iii) M1 sem correção reproduz a participação do 1% da PNADC na mesma tabela.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNADC anual, 5ª visita | `V2009`, `V2010`, `V1032`, `UPA`, `Estrato`, `VD4019`, `VD4052` *(dicionário da 5ª visita de 2024: "rendimento recebido em todas as fontes", habitual de todos os trabalhos e efetivo de outras fontes)*, componentes de outras fontes, posição na ocupação | 2017–2019, 2022–2024 (2020–21 sensibilidade) | `data/raw/pnadc_f5/visita5`, `data/raw/pnadc_anual_v2/visita5` | público, já no disco |
| IRPF — Distribuição da Renda por Centis (estudo ampliado) | Tabelas I (RTB) e IV (RB3), Brasil: quantidade, limite, soma e média por centil; colunas de rendimento | AC 2017–2024 | `data/raw/externos/receita_irpf/` (a baixar na F1) | público (gov.br/receitafederal) |
| IRPF — Grandes Números | totais por AC (validação i) | AC 2017–2024 | idem | público |
| SPE/MF, Relatório da distribuição pessoal da renda — IRPF 2023 | Tabela 1 (validação ii) | AC 2023 | PDF, só como referência | público |
| Painel IRPF da Receita (Power BI, jul/2026) | declarantes por faixa de renda × raça/cor (campo voluntário) | a confirmar | exportação manual pelo Felipe | público, sem download automático |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **O topo esconde hiato** | M1 corrigido (S0) > sem correção em ≥ 2 p.p. em todos os anos |
| H2 | **O topo muda a tendência** | variação 2017→2024 muda ≥ 1 p.p. com a correção (para qualquer lado) |
| H3 | **A correção não mexe** | |Δ| < 2 p.p. no nível e < 1 p.p. na variação, em S0 |
| H4 | **Tudo depende da raça suposta** | o sinal de Δ (nível ou variação) muda entre S1 e S2 |

## 8. O que refutaria

H1, se algum ano tiver Δ < 2 p.p. em S0. H2, se |Δ variação| < 1 p.p. em S0 **e** nas sensibilidades de
junção. H3, se H1 ou H2 se confirmarem. H4 é refutada se S1 e S2 derem o mesmo sinal. Se as validações (i)–(iii)
falharem, o estudo para e nada além delas é publicado.

## 9. Armadilhas

- **Raça (a principal):** a correção não observa a raça dos ricos que faltam. Se os ricos que não respondem
  à PNADC forem ainda mais brancos que os que respondem, S0 subestima o hiato. Os limites S1/S2 podem ser
  largos demais para dizer algo; isso é um resultado possível e será dito.
- **Unidade:** a PNADC é por pessoa; o IRPF é por declaração, com renda de dependentes e declarações
  conjuntas. Erro de unidade desloca o ponto de junção.
- **Conceito e tempo:** renda anual do IRPF × renda mensal anualizada da PNADC (13º, férias, sazonalidade).
  Lucros e dividendos e ganhos de capital quase não aparecem na PNADC; M1 muda de conceito em relação ao hub.
- **M2 não é o indicador do hub:** RTB inclui aluguel e outras rendas tributáveis; o indicador oficial do hub
  (mensal, trabalho principal, trimestral) **não é corrigido** por este estudo.
- **Período:** 2017–2024 não cobre a queda de 2012–2026 da manchete. A série antiga da Receita (2006–2021)
  pode estender para 2012, mas tem outro desenho de colunas: só com desvio aprovado.
- **Quebras:** 2020–2021 (pandemia, 5ª visita); mudanças de regra do IRPF (limite de obrigatoriedade, faixa
  de isenção de 2023–2024) mudam quem declara e deslocam o ponto de junção.
- **Painel com raça (S3):** campo voluntário, com cerca de metade "não informado" no exemplo do ES;
  quem informa pode ser diferente de quem não informa. Serve só como limite, nunca como composição.
- **Multiplicidade:** 6 anos × 2 medidas × 4 suposições × 4 sensibilidades; a decisão usa só S0 e a FDR
  da seção 5; o resto é descritivo.

## 10. Resultados

Validações: (i) passa em 2021–2024 (IR1-1); (ii) passa contra os números corrigidos da SPE 2023 (IR1-4); (iii)
passa (1% mais rico 12,8% × 12,6%). Junção endógena entre P99,2 e P99,8.

Hiato % (média branca ÷ média negra − 1), S0, com o Δ pareado e o IC95% Rao–Wu (`ir1_f3_hiato.csv`):

| Medida | 2017 | 2019 | 2022 | 2023 | 2024 | Queda 2017→2024 |
|---|---|---|---|---|---|---|
| M1 sem correção | 93,8 | 87,0 | 72,2 | 71,0 | 70,9 | 22,9 |
| M1 corrigido (S0) | 140,7 | 135,2 | 106,8 | 128,3 | 107,5 | 33,3 |
| Δ M1 | +46,9 [35,1; 58,8] | +48,2 [40,9; 55,5] | +34,7 [25,3; 44,0] | +57,3 [43,5; 71,2] | +36,6 [25,0; 48,1] | +10,4 [−5,8; 26,6] |
| Decisão | mexe | mexe | mexe | mexe | mexe | inconclusivo |
| M2 sem correção | 81,1 | 73,4 | 64,1 | 64,2 | 65,6 | 15,5 |
| M2 corrigido (S0) | 93,0 | 85,1 | 73,3 | 70,9 | 71,6 | 21,4 |
| Δ M2 | +11,9 [6,4; 17,4] | +11,7 [7,3; 16,1] | +9,2 [6,1; 12,3] | +6,7 [3,5; 9,9] | +6,0 [3,5; 8,6] | +5,9 [−0,1; 11,9] |
| Decisão | mexe | mexe | mexe | mexe | mexe | inconclusivo |

Leituras:
- H1 confirmada; H2 inconclusiva; H3 refutada; H4 confirmada no nível de M1 (com o topo ausente todo negro, S2,
  o Δ fica negativo de 2019 em diante: −24,3 em 2023) e refutada na variação (S1 +1,9; S2 +14,8). [VERIFICADO]
- O nível "mexe" em todas as sensibilidades com junção (P90, P95, interpolação linear, sem replace, conjuntas
  divididas, replace por posto). Dependentes divididos não têm junção em M2. [VERIFICADO]
- As observações acima do máximo da PNADC são ≤ 0,03% dos adultos e respondem por um quarto a metade do Δ de M1.
  [VERIFICADO]
- A SPE implica cerca de 108% em 2023; o IR1 dá 128% (125,5% com as conjuntas divididas, a unidade da SPE). A
  diferença está na média dos negros, e trocar o modo do replace não a reduz (F4). T6 (§15): com a média de cada raça
  calculada por centésimos de renda, o hiato cai para 115,5% e fecha 10,0 dos 17,5 p.p. (explica em parte); com o
  centésimo 100 em milésimos, 121,0%. O efeito vem do topo corrigido (na PNADC sem correção, o grão quase não muda o
  hiato: 69,8%). Anualização do trabalho formal só no principal (124,8%) e pesos de pretos e pardos da Tabela 4 da
  SPE (125,5%) não explicam. O relatório da SPE diz que os dados "foram estimados por centésimos", sem dizer como
  as médias por raça foram calculadas. O resto da diferença não foi identificado. [VERIFICADO; mecanismo na SPE: HIPÓTESE]
- S3 (Desvio IR1-6, painel do IRPF de 2026): com o "não informado" todo negro (S3b), o Δ de M1 fica entre
  +14,5 e +25,2 p.p. (IC inferior ≥ 8,2) e o de M2 entre +3,1 e +9,7 (IC inferior ≥ 0,3); com ele todo branco (S3a),
  M1 +39,7 a +68,6. O Δ negativo do S2 fica fora do intervalo do painel. Variação 2017→2024: M1 +2,8 a +10,0,
  M2 +4,9 a +6,6, ICs cruzam 0 (exceto M2 S3b, [0,7; 12,5]). Descritivo (`ir1_s3_f2.md`). [VERIFICADO]

| Saída | Arquivo | `se_metodo` | Commit |
|---|---|---|---|
| validação (ii) | `docs/auditoria/ir1_f3_validacao_ii.csv` | — | 6707b13 (PR #18, merge bde11c8) |
| hiato corrigido, Δ, FDR, decisão | `docs/auditoria/ir1_f3_hiato.csv` | Rao-Wu, 500 réplicas, correção refeita em cada uma | 6707b13; atualizado em 8f5c6aa (PR #23, merge bab1589) |
| sensibilidades, junção, θ | `docs/auditoria/ir1_f3_sensibilidades.csv`, `ir1_f3_juncao.csv`, `ir1_f3_theta.csv` | estimativa pontual | 6707b13 (PR #18, merge bde11c8) |
| relatórios | `docs/auditoria/ir1_f1.md` a `ir1_f4.md` | — | 6707b13 (PR #18, merge bde11c8) |
| S3 (Desvio IR1-6) | `docs/auditoria/ir1_s3_f1_composicao.csv`, `ir1_s3_f1_conferencia.csv`, `ir1_s3_f1.md`, `ir1_s3_f2.md` | Rao-Wu, 500 réplicas (F2) | 8f5c6aa (PR #23, merge bab1589) |
| T6 (§15): onde está a diferença com a Fazenda | `docs/auditoria/ir1_t6_spe.csv`, `ir1_t6_spe.md` | estimativa pontual | desenho 2f21e91; resultado no commit da F3 da T6 |

## 11. Afirmações permitidas

> **Proposta em 11/12/2026 (F4); aprovada pelo Felipe em 11/12/2026 ("aprovado a §11"); ressalva trocada pelo S3 em 15/12/2026 ("aprovado a troca da ressalva da §11"); divergência com a Fazenda no começo em 19/12/2026 (T6 da revisão).** Nada disso muda o indicador principal do hub.

- Para 2023, esta correção dá uma diferença cerca de 20 p.p. maior que a implícita nos números publicados pela
  Fazenda (128% contra cerca de 108%). Parte dessa divergência pode vir do jeito de calcular a média de cada raça:
  calculada por centésimos de renda, ela cai para cerca da metade; o resto não foi identificado. Com essa ressalva:
  somando os dados do Imposto de Renda à PNADC, com o método usado pela Fazenda, a renda média anual de adultos
  brancos supera a de adultos negros em 107% a 141% entre 2017 e 2024. Só com a PNADC, a diferença é de 71% a 94%.
  O cálculo supõe que os mais ricos que a pesquisa não alcança têm a composição racial do 0,1% mais rico que ela
  alcança (cerca de 80% a 89% brancos).
- Ressalva obrigatória na mesma tela: o resultado depende da raça suposta para os mais ricos que a pesquisa não
  vê. Com a raça declarada no painel do IRPF de 2026 (metade dos declarantes de renda acima de R$ 1,2 milhão não
  informa), a diferença corrigida fica entre 86% e 119% se todos os que não informaram forem negros, e entre 112%
  e 143% se forem brancos: acima dos 71% a 94% só com a PNADC nos dois casos. Renda anual de todas as fontes,
  adultos de 18 anos ou mais; não é o indicador trimestral do hub.
- Com a correção, não dá para dizer se a queda da diferença entre 2017 e 2024 foi maior ou menor do que a PNADC
  mostra (+10,4 p.p. a mais, IC95% de −5,8 a +26,6).

## 12. Afirmações proibidas

- "O hiato real é X" (a correção depende da raça suposta para quem falta).
- "Os dados da Receita mostram a raça dos mais ricos" (o IRPF público não tem raça por centil).
- Qualquer frase sobre o indicador principal do hub (trimestral, trabalho principal) como se tivesse sido corrigido.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-12-11 | Claude Code | criação (seções 1–9), sem dado aberto |
| 2026-12-11 | Claude Code | F1: dados baixados e conferidos (`docs/auditoria/ir1_f1.md`); validação (i) falha em 2017–2020 e 2018 — Desvios IR1-1 e IR1-2 propostos |
| 2026-12-11 | Claude Code | IR1-1 e IR1-2 aprovados; F2: validação (iii) passa, EMD registrado na §5 (`docs/auditoria/ir1_f2.md`); Desvio IR1-3 proposto |
| 2026-12-11 | Claude Code | IR1-3 aprovado; F3: alvo da validação (ii) inexistente na Tabela 1 da SPE — Desvio IR1-4 proposto antes de rodar |
| 2026-12-11 | Claude Code | IR1-4 e IR1-5 aprovados; F3 feita (`docs/auditoria/ir1_f3.md`): validação (ii) passa; nível "mexe" (M1 +35 a +57 p.p., M2 +6 a +12); queda 2017→2024 inconclusiva; H4 confirmada no nível |
| 2026-12-11 | Claude Code | F4: replace por posto testado (não explica a diferença com a SPE; `docs/auditoria/ir1_f4.md`); §10 preenchida; §11 proposta |
| 2026-12-11 | Claude Code | §11 aprovada pelo Felipe |
| 2026-12-15 | Claude Code | S3: painel do IRPF coletado pela API pública (`ir1_s3_f1.md`); Desvio IR1-6 (a) aprovado; F2 do S3 |
| 2026-12-15 | Claude Code | S3 F2 feita (`ir1_s3_f2.md`); ressalva da §11 trocada, aprovada pelo Felipe |
| 2026-12-19 | Claude Code | T6 F1 da revisão de 17/12 (achados 9 e 23): divergência de ~20 p.p. com a Fazenda no começo da §11 (sai do fim da ressalva); commits na tabela de saídas e linha do S3 |
| 2026-12-19 | Claude Code | T6 F2/F3: §15 rodada (`ir1_t6_spe`); média por raça por centésimos explica em parte a diferença com a Fazenda; §10 e §11 atualizadas |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): `VD4052` lido no dicionário da 5ª visita de 2024 |

## 14. Decisões do Felipe

- 19/12/2026: "aprovado, pode aplicar a F3" — §11: "Parte dessa divergência pode vir do jeito de calcular a média de cada raça: calculada por centésimos de renda, ela cai para cerca da metade; o resto não foi identificado."; §10 com o resultado da §15 no lugar da hipótese "de baixo da junção".
- 19/12/2026: "aprovado, pode buscar o relatório da SPE e aplicar a F1" — §11: a divergência de ~20 p.p. com a Fazenda em 2023 passa a abrir o 1º item (achado 9 da revisão de 17/12); a frase do fim da ressalva sai.
- 15/12/2026: "aprovado a opção (a), pode seguir com a F2" — **Desvio IR1-6** (a). O painel do IRPF com raça/cor só tem o exercício 2026 (AC 2025) e 4 faixas de rendimento total (`docs/auditoria/ir1_s3_f1.md`). O S3 usa, nos sintéticos de **todos os anos** (2017–2024, M1 e M2), a composição fixa da faixa **acima de R$ 1,2 mi**, em dois limites: "não informado" todo branco (S3a) e todo negro (S3b). Descritivo, fora da família FDR, como S1/S2.
- 11/12/2026: "aprovado o IR1-5, pode seguir" — **Desvio IR1-5** aprovado (fixado antes de rodar o bootstrap completo). Em algumas réplicas Rao–Wu de **M2** (0 a 70 de 500, por ano; M1 nenhuma), θ < 1 na última faixa e a regra da junção endógena não acha ponto. Regra: nessas réplicas, usar a junção da estimativa pontual do mesmo ano e medida; publicar quantas réplicas usaram isso e, como conferência, o EP só com as réplicas que tiveram junção própria.

- 11/12/2026: "aprovado a recomendação, pode seguir com a F3" — **Desvio IR1-3** (a): "a correção **não mexe**"
  só se o IC95% do Δ ficar inteiro dentro de ±2 p.p. (nível) ou ±1 p.p. (variação); se o Δ não passar no critério
  de "mexe" e o IC sair dessa faixa, o resultado é **inconclusivo**.
- 11/12/2026: "aprovado o IR1-4, pode rodar o completo" — **Desvio IR1-4** aprovado (proposto e fixado antes de rodar a correção). A Tabela 1 da SPE
  não tem a distribuição combinada: só as linhas PNADC e IRPF, separadas. O combinado aparece só na Figura 13
  (Lorenz, sem números), e o alvo da validação (ii) não existe como foi escrito. Alvo substituto: os números
  **já corrigidos** que a SPE publica para 2023 (§5.2–5.4 do relatório), sem usar as médias por raça, que dariam
  o próprio hiato. Rodar com a unidade da SPE (renda das declarações conjuntas dividida igualmente, nota 8 dela):
  (a) média anual da população adulta R$ 39,1 mil, tolerância ±5%; (b) mediana R$ 18,0 mil, ±5%; (c) % de
  brancos no centil 99 (79,8 [76,5; 82,7]) e no centil 100 (78,6 [73,7; 82,8]) em S0, dentro do IC95% da SPE.
  Passa se (a), (b) e (c) passarem. As médias por raça da SPE só são comparadas depois do hiato, como referência
  externa.

- 11/12/2026: "aprovado as duas recomendações, pode seguir com a F2" — **Desvio IR1-1** (a): tabelas de centis
  usadas em todos os anos; validação (i) só para AC 2021–2024 (antes, centis extraídos em set/2023 e Grandes Números
  de outra data). **Desvio IR1-2** (a): AC 2018 fora do estudo (último 0,001% corrompido na fonte).
- 11/12/2026: "aprovado, pode seguir com a F1" — seções 1–9 aprovadas como redigidas; D1–D4 aprovadas como
  propostas (M1 principal e M2; 2017–2024; S0 principal com S1/S2 como limites e S3 só com exportação manual;
  limiares de 2 p.p. no nível e 1 p.p. na variação).

## 15. Adendo T6 — onde está a diferença com a Fazenda (desenho escrito antes de rodar, 19/12/2026)

Achado 9 da revisão independente de 17/12/2026. Nenhum número deste adendo foi calculado antes de ele ser escrito.

**Passo 0 (feito, só leitura).** Relatório da SPE (IRPF 2023, dez/2025), lido em PDF público: seções 5.1–5.4,
Tabela 4 e notas 6–8 e 13. O que ele diz e o IR1 já segue: PNADC anual, 5ª visita de 2023; renda de todas as fontes
(habitual do trabalho, efetivo das demais); aposentadoria × 13, trabalho formal × 13⅓, seguro-desemprego/defeso × 5,
demais × 12; deflação pelos índices da própria pesquisa; população adulta; equal-split das conjuntas; `bfmcorr` com
junção endógena. O que ele **não** publica: médias por raça só com a PNADC (sem correção). Assim a comparação direta
abaixo da junção não é possível. Uma frase da seção 5.1 abre um caminho: "Os dados foram estimados por centésimos".

**Hipótese principal (H-T6a, grão da média).** A SPE calculou a média de cada raça a partir dos centésimos da
distribuição corrigida, com cada pessoa recebendo a média do seu centésimo: m_r = Σ_c N_rc·μ_c ÷ Σ_c N_rc. Isso dá aos
negros do centésimo 100 a média do centésimo, puxada pelos brancos mais ricos, e eleva a média dos negros. O IR1 usa
a média das pessoas (microdado). A média geral não muda com o grão, o que combina com a média geral já bater
(R$ 38,8 mil × R$ 39,1 mil).

**Hipóteses secundárias, abaixo da junção:**
- (b) trabalho formal: × 13⅓ sobre todos os trabalhos quando o principal é formal (IR1) × só sobre o trabalho
  principal formal (`VD4016`) e × 12 sobre os secundários;
- (c) raça: Negra = preta + parda com pesos da PNADC (IR1) × média de pretos e pardos ponderada pela população da
  Tabela 4 (como a referência de ≈ 108% foi montada; deve dar o mesmo e serve de conferência).
- Não testável e só registrado: reponderação do `bfmcorr` abaixo da junção (calibração por covariáveis, se houver),
  porque o relatório não diz quais opções foram usadas.

**Cálculo.** 2023, M1, S0 com conjuntas divididas (a unidade da SPE; 125,5% no F4). Centésimos da população adulta
pela renda corrigida, com os pesos corrigidos (observações sintéticas incluídas). H-T6a: m_r pela fórmula acima.
Conferência do grão: o mesmo cálculo na PNADC sem correção (o hiato sem correção, 71,0%, também muda com o grão) e
com o centésimo 100 dividido em 10 (milésimos), para mostrar quanto o resultado depende do grão. (b) e (c): hiato
pelo microdado, como no IR1. Só estimativa pontual: o objetivo é localizar a diferença, não um número novo para a §11.

**Regra (fixada aqui).** Um candidato **explica** a diferença se levar o hiato de 2023 para 108 ± 5 (103 a 113) com
a média geral a ±5% de R$ 39,1 mil; **explica em parte** se fechar ao menos metade dos ~17,5 p.p. (125,5 → ≤ 116,7)
sem passar de 103; senão, **não explica**. Se nada explicar, a §11 continua com "a origem não foi identificada". Se
H-T6a explicar, a §11 passa a dizer que a diferença vem do grão da média (a Fazenda calcula por centésimo), com
redação proposta para aprovação; o número principal do IR1 (média das pessoas) não muda.

**Saídas previstas.** `src/auditoria/ir1_t6_spe.py` (lê o que o `ir1_f3_bfm` já monta; sem bootstrap),
`docs/auditoria/ir1_t6_spe.csv` e `ir1_t6_spe.md`; teste com a identidade "média geral igual nos dois grãos".

**Resultado (19/12/2026, `docs/auditoria/ir1_t6_spe.md`).** Base 125,5%. H-T6a: **explica em parte** pela regra
acima (115,5% por centésimos; fecha 10,0 dos 17,5 p.p., 57%); com o centésimo 100 em milésimos,
121,0% (não explica), ou seja, o resultado depende do grão. PNADC sem correção por centésimos: 69,8%. (b) 124,8% e
(c) 125,5%: não explicam. A hipótese anterior ("vem de baixo da junção") fica sem apoio: o que fecha parte da
diferença está no topo corrigido. O número principal do IR1 (média das pessoas) não muda.
