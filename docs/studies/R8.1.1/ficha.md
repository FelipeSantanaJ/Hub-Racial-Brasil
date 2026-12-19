# Ficha de pesquisa — `R8.1.1` · O EP de Taylor (Estrato/UPA) bate com o EP de pesos replicados do IBGE?

| Campo | Valor |
|---|---|
| ID no plano | `R8.1.1` (`docs/rumo8/FASE_1_inferencia.md`, tarefa 1.1; problema 6 do anexo A) |
| Onda | Rumo ao 8, Fase 1 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-01 / 2026-11-01 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase1` |

> Seções 1–9 escritas **antes** de extrair os replicados e de calcular qualquer EP por replicados (01/11/2026).

## 1. Pergunta

O erro-padrão por linearização de Taylor com Estrato/UPA (`src/inference/variancia.py`, usado em todo o Hub) fica
dentro de ±10% do erro-padrão calculado com os 200 pesos replicados que o IBGE publica (V1028001–V1028200), nas
células principais da manchete?

## 2. Tipo

`D` (validação de método). Não há efeito a estimar: compara-se dois estimadores de variância do mesmo estimador
pontual. Não permite concluir que algum dos dois é "o verdadeiro"; só se concordam no tamanho que importa para os ICs.

## 3. Estimando

Para cada célula c e trimestre q: **razão R_cq = EP_replicados / EP_Taylor**.

Células principais (as que decidem):

| # | Célula | População |
|---|---|---|
| 1 | Renda média, Branca | P1 |
| 2 | Renda média, Negra | P1 |
| 3 | Razão de médias Branca/Negra (= hiato % / 100 + 1; o EP do hiato % é 100 × EP da razão) | P1 |
| 4 | Renda média, Branca | P4 |
| 5 | Renda média, Negra | P4 |
| 6 | Razão de médias Branca/Negra | P4 |

Secundárias (reportadas, fora da regra): média e razão de Indígena e Amarela em P1; diferença em R$ Branca − Negra
em P1; ln(razão) (mesma razão de EP que a célula 3, por construção do método delta — serve de conferência).

Renda: `VD4016` × deflator habitual (R$ do último trimestre do deflator). Média = média aritmética ponderada (V1028).

## 4. População

- **P1:** ocupados 18+ com `VD4016` > 0 (`populacao.REFERENCIA`).
- **P4:** todas as pessoas 18+; não ocupados e ocupados sem `VD4016` entram com renda 0.
- Cor/raça: V2010 1 = Branca; 2 ou 4 = Negra; 5 = Indígena; 3 = Amarela; 9 (ignorado) fora.
- **Trimestres:** 2012T1 e 2026T2 (os extremos da manchete C1) e 2019T4 (o último antes de 2020, exigido pela
  tarefa). Os três foram escolhidos antes de ver qualquer replicado.

## 5. Método

- **EP Taylor:** exatamente o do Hub (`variancia.influencia_media` + `variancia_linearizada` + `razao_delta_design`,
  política `centrar_media_geral`), com o universo que o Hub usa em produção para P1 (a amostra de P1 do trimestre,
  como em `bloco_a.micro_p1`) e para P4 (todos os 18+ do trimestre).
- **EP replicados:** θ_r calculado com o peso V1028r no lugar de V1028, r = 1…200;
  Var = (1/(R−1)) · Σ_r (θ_r − θ̂)², centrado na estimativa com V1028 (`mse = TRUE`).
  Escala 1/(R−1) é a convenção de `survey::svrepdesign(type = "bootstrap")` usada pelo pacote `PNADcIBGE`
  (conferido no código: `PNADcIBGE::pnadc_design` usa `svrepdesign(type = "bootstrap", mse = TRUE)` com os 200 pesos V1028001–V1028200, e o `survey` fixa `scale = 1/(R−1)` nesse tipo). Sensibilidade obrigatória ao lado: escala 1/R e centragem na
  média das réplicas. A diferença entre 1/(R−1) e 1/R é ×0,9975 no EP — não pode mudar a decisão sozinha.
- **Verificação independente (regra 3):** (a) EP replicados por duas implementações distintas — numpy matricial e
  agregação SQL em DuckDB —, tolerância 1e-6 relativa; (b) EP Taylor do Hub contra uma reimplementação do zero em
  numpy (sem importar `variancia.py`), tolerância 1e-6 relativa; (c) θ̂ pontual do Hub contra o parquet publicado
  (`a2_metricas_hiato`, `sensibilidade_hiato_populacao`), tolerância 1e-9 relativa.
- **Precisão da própria razão:** com R = 200 réplicas o EP por replicados tem erro de Monte Carlo relativo
  ≈ 1/√(2(R−1)) ≈ 5% (se (R−1)·EP²_rep/EP² ~ χ²(R−1), CV(EP²) = √(2/(R−1)) e, pelo delta, CV(EP) ≈ 1/√(2(R−1))). Reporto para cada razão um intervalo 95% aproximado
  [R·√(χ²_{0,025;199}/199), R·√(χ²_{0,975;199}/199)] ≈ [0,90R; 1,10R]. É **diagnóstico**, não muda a regra.
- **Família de testes (FDR):** não se aplica (não há teste de hipótese; a decisão é por faixa).
- **EMD:** não se aplica no sentido de teste. O análogo é a precisão acima: a faixa de ±10% é da mesma ordem que o
  erro de Monte Carlo de 200 réplicas, então uma célula pode sair da faixa por acaso. Isso fica dito antes.
- **Especificações:** 1 (a regra abaixo). Sensibilidades de escala/centragem: 2, fora da decisão.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral (FTP IBGE, zips atuais) | V1028001–V1028200 + chaves UPA, V1008, V1014, V2003 | 2012T1, 2019T4, 2026T2 | `data/raw/pnadc_extraido_v2/pesos_replicados/` (novo; registrado no MANIFEST) | público |
| PNAD Contínua trimestral v2 (já local) | V1028, UPA, Estrato, V2009, V2010, VD4002, VD4016 | idem | `data/raw/pnadc_extraido_v2/parquet` | público |

Junção dos replicados com o extrato por (UPA, V1008, V1014, V2003). Teste: junção 1:1, 0 linhas sem par, e
Σ V1028 do extrato = Σ V1028 relido do zip.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | Taylor Estrato/UPA é adequado | R_cq ∈ [0,90; 1,10] nas 6 células × 3 trimestres |
| H2 | Taylor **superestima** porque ignora a calibração (os replicados do IBGE são recalibrados aos totais; calibração reduz variância de médias correlacionadas com as variáveis de calibração) | R < 0,90, mais forte em P4 (onde o "ocupado" correlaciona com sexo/idade da calibração) do que em P1 |
| H3 | Taylor **subestima** porque trata a seleção como com reposição em um estágio e o universo de P1 descarta UPAs sem ninguém em P1 | R > 1,10, sobretudo nas médias de grupo menores |
| H4 | O desenho dos replicados não é o que suponho (escala diferente de 1/(R−1), p.ex. bootstrap com reescala própria do IBGE) | razões quase constantes entre células, num fator longe de 1 (ex.: todas ≈ √k para algum k) |

## 8. Critério de decisão e o que refutaria

**Regra (fixada antes):**
- Se as **18 razões principais** (6 células × 3 trimestres, escala 1/(R−1), centragem em θ̂) estiverem em
  [0,90; 1,10]: **o EP de Taylor segue** como EP oficial do Hub. H1 não refutada.
- Se **qualquer** razão principal sair de [0,90; 1,10]: H1 refutada **para aquela célula**, e o EP oficial passa a ser
  (a) o de replicados, onde houver replicados, ou (b) Taylor × fator de correção documentado por tipo de célula
  (média / razão; P1 / P4), estimado nos trimestres com replicados — a escolha entre (a) e (b) é do Felipe no gate.
  Todos os ICs das tabelas afetadas são refeitos.
- Se o padrão for o de H4 (razões quase constantes, fator ≠ 1, sem diferença entre P1/P4 e médias/razões), **paro** e
  registro em "Desvios" antes de trocar EP: pode ser escala errada minha, não defeito do Taylor.

A regra pode dar os dois resultados. O que refutaria H1: uma única razão principal fora da faixa.

## 9. Armadilhas

- Erro de Monte Carlo de 200 réplicas (~5%) é da ordem da faixa (±10%): resultado na borda não é distinguível.
- Escala do bootstrap do IBGE não verificada em documento oficial: se a escala estiver errada, a razão erra junto.
- Domínio: o Taylor do Hub usa como universo a amostra de P1 (aproximação documentada em `variancia.py`); os
  replicados não dependem disso. Uma diferença pode vir do universo, não do método.
- Junção por chave: V2003 (ordem no domicílio) é única dentro de (UPA, V1008, V1014) por trimestre *(conferido no
  dado: chave única, §10)*.
- Os pareceres de 20/10 sugerem H1 sem ter visto replicados; nada aqui foi rodado antes desta ficha.

## 10. Resultados

Rodado em 01/11/2026 (`python -m src.auditoria.r8_replicados extrair|comparar 2012 1 2019 4 2026 2`). Tabela completa:
`docs/auditoria/r8_replicados.csv`. Zips no MANIFEST (os SHA-256 de 2012T1 e 2026T2 são iguais aos da Fase 0).
Junção: 1:1 nos três trimestres, chave única, 0 linhas sem par, V1028 do extrato = V1028 do zip (rtol 1e-12).

**Células principais** (razão = EP replicados, escala 1/(R−1), centrado em θ̂ ÷ EP Taylor do Hub):

| Célula | 2012T1 | 2019T4 | 2026T2 |
|---|---|---|---|
| P1 média Branca | 0,944 | 1,020 | 1,034 |
| P1 média Negra | 1,026 | 0,969 | 1,006 |
| P1 razão Branca/Negra | 0,942 | 1,021 | 1,012 |
| P4 média Branca | 0,936 | 1,005 | 1,043 |
| P4 média Negra | 0,996 | 0,938 | 0,975 |
| P4 razão Branca/Negra | 0,913 | 1,011 | 1,049 |

**18 de 18 dentro de [0,90; 1,10]** (mínimo 0,913; máximo 1,049): **H1 não refutada; o EP de Taylor segue** [VERIFICADO].
Não há padrão de H2 (P4 abaixo de P1 sistematicamente), de H3 (acima de 1,10) nem de H4 (fator constante): as razões oscilam
em torno de 1 (média 0,99) com dispersão compatível com o erro de Monte Carlo de 200 réplicas (IC ≈ ±10% de cada razão).

Secundárias (fora da regra): Indígena 0,97–1,04; Amarela 1,03–1,08; diferença em R$ 0,94–1,02 — todas dentro de ±10%.
Sensibilidades: escala 1/R muda o EP em ×0,9975; centragem na média das réplicas, < 0,3% — nenhuma muda a decisão.

Verificações independentes (regra 3): EP Taylor do Hub × reimplementação do zero: máx. 2,8e-16; EP replicados numpy × SQL
(DuckDB): máx. 8,3e-14; θ̂ e EP Taylor contra `a2_metricas_hiato` (P1) e `sensibilidade_hiato_populacao` (P4): máx. 3,1e-15.

## 11. Afirmações permitidas

- "Os erros-padrão do Hub (linearização Estrato/UPA) foram conferidos contra os 200 pesos replicados do IBGE em 2012T1,
  2019T4 e 2026T2: nas médias e razões de médias por raça (P1 e P4) a diferença ficou entre −9% e +5%." [VERIFICADO]
- Se H1 não refutada: "Os erros-padrão do Hub (linearização Estrato/UPA) foram conferidos contra os 200 pesos
  replicados do IBGE em 2012T1, 2019T4 e 2026T2: diferença de no máximo X% nas médias e razões por raça." [VERIFICADO]
- Se refutada: "Os erros-padrão das tabelas Y foram substituídos pelos de pesos replicados do IBGE, que são Z% maiores
  (menores)."

## 12. Afirmações proibidas

- "O EP está validado" para estatísticas não testadas aqui (quantis, regressões, Theil, séries de tendência): a
  validação vale para médias e razões de médias por raça em P1/P4.
- "O EP está validado em todos os trimestres": só nos três testados.
- Citar a escala 1/(R−1) como "do IBGE" sem a confirmação documental.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-01 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): unicidade da chave já conferida na §10 |

## 14. Decisões do Felipe

*(preenchido só com o que o Felipe disser)*
- 25/11/2026: "Aprovo as duas" (25/11/2026, resposta à pergunta sobre a §11 de R8.1.1 e R8.2.11) — §11 aprovada como redigida.
