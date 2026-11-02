# Ficha de pesquisa — `R8.1.6` · Reimplementação independente das estatísticas centrais e auditoria do SQL

| Campo | Valor |
|---|---|
| ID no plano | `R8.1.6` (`docs/rumo8/FASE_1_inferencia.md`, tarefa 1.6; lacuna "auditoria do SQL" do anexo A) |
| Onda | Rumo ao 8, Fase 1 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-01 / 2026-11-01 |
| Estado de publicação | **Bloqueado** (pré-registro; aguarda resultado e aprovação do Felipe) |
| PR | `rumo8/fase1` |

> Seções 1–9 escritas **antes** de escrever a reimplementação e **antes de ler** `src/processing/agregacoes_pnadc.py`
> (01/11/2026). Declaração de contaminação: nesta sessão li `src/utils/populacao.py` (a definição de P1, que é a
> especificação documentada), a consulta de `bloco_a.micro_p1` (outro módulo, que repete a junção com o deflator e a
> recodificação de V2010) e os nomes de colunas e `_meta.json` dos parquets-alvo. Não li nenhuma linha de
> `agregacoes_pnadc.py` nem de `sensibilidade_populacao.py` além da docstring de P1–P5 vista por busca.

## 1. Pergunta

Um segundo cálculo, escrito do zero a partir do microdado bruto e da especificação documentada, em outro motor,
reproduz célula a célula as estatísticas centrais que o Hub publica a partir de `agregacoes_pnadc.py`?

## 2. Tipo

`D` (auditoria de cálculo). Não testa hipótese substantiva; uma divergência é defeito até prova em contrário.

## 3. Estimando

Para cada estatística s, trimestre q e célula c: |s_Hub − s_indep| / max(|s_Hub|, 1e-12).

As 15 estatísticas centrais (todos os 58 trimestres, salvo indicação):

| # | Estatística | Parquet do Hub | Coluna(s) |
|---|---|---|---|
| 1 | Renda média P1, Branca | `hiato_racial` | `renda_media_branca` |
| 2 | Renda média P1, Negra | `hiato_racial` | `renda_media_negra` |
| 3 | Hiato absoluto (R$) | `hiato_racial` | `hiato_absoluto` |
| 4 | Hiato % (relativo à média Negra) | `hiato_racial` | `hiato_percentual` |
| 5 | IC 95% do hiato absoluto | `hiato_racial` | `ic_inferior`, `ic_superior` |
| 6 | Theil T total | `theil_racial` | `theil_total` |
| 7 | Theil T entre grupos | `theil_racial` | `theil_entre_grupos` |
| 8 | Theil T dentro | `theil_racial` | `theil_dentro_grupos` |
| 9 | % entre grupos | `theil_racial` | `pct_entre_grupos` |
| 10 | Gini por raça (4 grupos) e n | `gini_por_raca` | `gini`, `n` |
| 11 | Composição das pessoas 18+ por raça × sexo × condição | `composicao_populacao_referencia` | `pct`, `n`, `populacao_18mais` |
| 12 | Renda média nacional por raça (habitual e efetiva, nominal e real) e n | `renda` (linhas `nivel_geografico = 'brasil'`) | `renda_*_media`, `n_renda`, `populacao_estimada` |
| 13 | Médias e hiato % de P2, P3 e P4 | `sensibilidade_hiato_populacao` | `media_a`, `media_b`, `hiato_percentual`, `n_a`, `n_b` |
| 14 | Renda média P1 por raça e sexo | `renda` (brasil, sexo) | `renda_habitual_real_media` |
| 15 | Theil, definição histórica (14+, todos os trabalhos `VD4019`) | — (documentação: 6,67%) | `pct_entre_grupos` (serve à tarefa 1.5e) |

## 4. População

Exatamente como documentado (não como o código faz):
- **P1:** `VD4002 = '1'`, `V2009 >= 18`, `VD4016 > 0`.
- **P2:** ocupados 18+, sem `VD4016` = 0. **P3:** ocupados 18+ com `VD4019 > 0`, renda `VD4019`. **P4:** todas as
  pessoas 18+, não ocupados = 0, renda do trabalho principal.
- **Renda real:** `VD4016 × deflator_habitual` (efetiva: `VD4017 × deflator_efetivo`), deflator do IBGE por
  ano × trimestre × UF (`data/processed/deflator_ibge.parquet`, que é insumo, não saída do SQL).
- **Cor/raça (V2010):** 1 Branca; 2 e 4 Negra; 3 Amarela; 5 Indígena; 9 fora.
- **Peso:** V1028. **Desenho:** Estrato, UPA.

## 5. Método

- **Motor:** Polars (lendo os parquets brutos de `data/raw/pnadc_extraido_v2/parquet` com `pyarrow`/Polars), sem
  DuckDB e sem importar nada de `src/`. Se Polars não puder ser instalado no `.venv`, numpy + pyarrow puros (registro
  em "Desvios").
- **Fórmulas** (escritas a partir das definições, antes de ver o SQL): média ponderada Σwy/Σw; hiato % =
  100·(ȳ_B/ȳ_N − 1); Theil T = Σ w·(y/μ)·ln(y/μ) / Σw; entre = Σ_g s_g·ln(μ_g/μ), s_g = participação do grupo na renda;
  dentro = Σ_g s_g·T_g; grupos = Branca, Negra, Indígena, Amarela; Gini ponderado pela fórmula da área sob a curva de
  Lorenz com pessoas ordenadas por renda; IC do hiato absoluto pela linearização Estrato/UPA (reimplementada,
  covariância entre os dois domínios incluída) com z = 1,96.
- **Tolerância:** 1e-9 relativa nos pontuais; 1e-6 relativa nos EP/IC (regra 3 do prompt-mestre).
- **Ordem obrigatória:** (1) reimplementar e comparar; (2) **só depois** ler `agregacoes_pnadc.py` com o checklist:
  peso (V1028), deflator (habitual × efetivo), filtros de população (VD4002, VD4016 > 0, idade), recodificação de
  V2010, política de UPA única, junção de trimestres, tratamento de missing; (3) explicar cada divergência.
- **Explicação aceita de divergência:** só a que reproduz o valor do Hub até a tolerância com uma mudança
  identificada e nomeada (ex.: outra fórmula de Gini) **e** a classifica como (a) convenção legítima documentada,
  (b) defeito do Hub, ou (c) defeito meu. "Diferença pequena" não é explicação.
- **Família FDR / EMD:** não se aplica (sem teste estatístico).
- **Especificações:** 15 estatísticas; 1 reimplementação.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral v2 | V1028, UPA, Estrato, UF, V2007, V2009, V2010, VD4002, VD4016, VD4017, VD4019 | 2012T1–2026T2 | `data/raw/pnadc_extraido_v2/parquet` | público |
| Deflator IBGE | deflator_habitual, deflator_efetivo | idem | `data/processed/deflator_ibge.parquet` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | O SQL implementa a especificação documentada | todas as células dentro da tolerância |
| H2 | Há divergência de **convenção** (fórmula de Gini, faixa etária de `renda`, arredondamento) | divergência sistemática em uma estatística, reproduzida exatamente por uma convenção nomeada |
| H3 | Há **defeito** de filtro, junção, peso, deflator ou recodificação | divergência em várias estatísticas, concentrada em trimestres/UFs/grupos específicos |
| H4 | O parquet é antigo (gerado de árvore suja, código mudou depois) | divergência que some ao regenerar o parquet com o código atual |

## 8. Critério de decisão e o que refutaria

- H1 não refutada se 100% das células comparadas ficam dentro da tolerância.
- Qualquer célula fora: H1 refutada para aquela estatística; ela fica "**divergente**" até ser explicada pela regra da
  seção 5. Divergência classificada (b) vira correção no Hub (com antes/depois e regeneração); (c) corrijo a
  reimplementação e registro o que errei; (a) documento a convenção na ficha `F`.
- O aceite da tarefa ("bate em todas as células ou cada divergência está explicada") só é marcado com zero células
  "divergentes" sem classificação.

## 9. Armadilhas

- Contaminação parcial (topo desta ficha): li a definição de P1 e uma consulta irmã.
- `renda` tem várias aberturas (geografia, sexo, faixa etária) e regra de supressão: comparo só as linhas cuja
  abertura consigo reconstruir pela documentação; as que não conseguir ficam listadas como "não comparadas", não como
  "batem".
- Peso: V1028 é o peso calibrado trimestral; usar outro (V1027, V1029) daria diferença pequena e sistemática.
- Deflator: habitual × efetivo; mês de referência.
- Parquets `-modificado` (ex.: `composicao_populacao_referencia`, `renda`, `sensibilidade_hiato_populacao`) podem
  divergir por terem sido gerados com código não commitado (H4): nesse caso comparo também contra o parquet
  regenerado na tarefa 1.5.

## 10. Resultados

*(preencher depois de rodar)*

## 11. Afirmações permitidas

- Se H1: "As 15 estatísticas centrais foram recalculadas do microdado por uma segunda implementação independente
  (Polars, sem o SQL do Hub) e coincidem em todos os 58 trimestres (diferença relativa ≤ 1e-9)." [VERIFICADO]

## 12. Afirmações proibidas

- "O SQL foi auditado" para tabelas fora das 15 listadas.
- "Bate" para células não comparadas.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-01 | Claude Code | criação (seções 1–9 antes de rodar e antes de ler o SQL) |

## 14. Decisões do Felipe

*(preenchido só com o que o Felipe disser)*
