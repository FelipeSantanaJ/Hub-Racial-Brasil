# Ficha de pesquisa — `R8.3.6` · H3.4: validação da razão de riqueza com o inventário de bens duráveis da POF

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.6` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.6; Passada B, recálculos e rivais; valida o `H3.4`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). Conheço o H3.4 (razão Branca ÷ Negra 2,03 com *cap rate* fixo;
> 2,20 com *cap rate* variável, que a Passada B chamou de "puramente suposição") e o H3.2 (posse de 7 bens). **Não**
> conheço nenhum valor do estoque de bens duráveis.
>
> **Desvio 25 (aguarda o Felipe):** o `INVENTARIO` da POF tem quantidade (`V9005`), ano (`V1404`), forma (`V9002`) e
> estado (`V9012`) da última aquisição de cada bem, **mas não tem valor** [VERIFICADO: dicionário da POF, aba
> "Inventário"]. Uma razão de "riqueza" exige preço. Proposta: preço de cada bem = mediana do valor deflacionado
> (`V8000_DEFLA`) das aquisições do mesmo bem em `DESPESA_COLETIVA` (quadros 15–18, bens duráveis, com estado do
> produto). Se o Felipe preferir outra forma, a ficha é reescrita antes de rodar.

## 1. Pergunta

O valor estimado do estoque de bens duráveis por pessoa dá uma razão Branca ÷ Negra compatível com a razão de riqueza
imobiliária do H3.4 (≈ 2,0)?

## 2. Tipo

`D` (validação convergente de uma proxy por outra). **Não permite concluir** a lacuna de riqueza total; bens duráveis
são consumo acumulado, não ativo financeiro.

## 3. Estimando

- **Preço de referência** p_i de cada bem i do inventário = mediana ponderada (`PESO_FINAL`) de `V8000_DEFLA` das
  aquisições do mesmo bem como **novo** em `DESPESA_COLETIVA` (quadros 15–18). Correspondência entre o código do
  inventário (quadro 14) e o da aquisição pelo nome no "Cadastro de Produtos"; a tabela de correspondência é gravada
  e conferida **antes** de calcular qualquer razão. Bem sem preço (sem aquisição ou sem correspondência) sai e é
  contado (% do número de itens).
- **Valor da UC (principal)** = Σ_i V9005_i × p_i (preço de novo, sem depreciação). **Sensibilidade:** depreciação
  geométrica de 15% a.a. pela idade (2018 − `V1404`), com piso de 10% do preço.
- **Por pessoa:** valor da UC ÷ moradores, atribuído a cada morador, por raça (`V0405`), como no H3.4.
- **Razão** das médias Branca ÷ Negra (método delta) e a de Indígena (ressalva de n).

## 4. População

Moradores da POF 2017–2018, Branca, Negra (preta + parda), Indígena; todos (não só quem tem casa própria).

## 5. Método

- Médias e razão com influência linearizada por estrato/UPA (`variancia.influencia_media`, como no H3.2/H3.4).
- **Regra de decisão (fixada no plano, 2,0 ± 0,3):** razão principal **fora de [1,7; 2,3]** refuta a validação; dentro,
  "convergente". Decide a estimativa pontual da especificação principal; IC e sensibilidade são reportados ao lado.
- **Família FDR:** não se aplica (uma razão; sem teste de zero).
- **Verificação independente:** preços e razão recalculados em DuckDB direto dos `.txt` da POF, sem o código do Hub
  (1e-9 no ponto); EP da razão por bootstrap de UPAs (200; tolerância 10%, métodos diferentes).

## 6. Dados

IBGE, POF 2017–2018 (`INVENTARIO.txt` / `pof_inventario.parquet`, `DESPESA_COLETIVA.txt`, `MORADOR`; "Cadastro de
Produtos"), já baixados (`Dados_20230713.zip`, `Documentacao_20230713.zip`).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **As duas proxies convergem** | razão de bens duráveis em [1,7; 2,3] |
| H2 | **Bens duráveis são mais igualitários que a moradia** | razão < 1,7 (consumo durável se difunde antes do patrimônio) |
| H3 | **Bens duráveis são mais desiguais** | razão > 2,3 (carros e eletrônicos concentrados no topo) |

## 8. O que refutaria

H1 refutada se a razão principal cair fora de [1,7; 2,3]; então vale H2 ou H3 pelo lado. A refutação **não** derruba
o H3.4: registra que a razão ≈ 2 da moradia não é confirmada por outra proxy, e a frase do H3.4 passa a citar as duas.

## 9. Armadilhas

- Preço de novo superestima o estoque de bens antigos (por isso a sensibilidade com depreciação).
- Preço único nacional ignora qualidade: um carro de pessoa branca tende a valer mais que o de pessoa negra; o preço
  mediano **comprime** a razão (viés para baixo, contra H3).
- Quantidade limitada ao domicílio principal da UC.
- Bens sem aquisição registrada no período ficam sem preço; se forem caros e concentrados, a razão muda.
- POF 2017–18 é antiga.

## 10. Resultados

Rodado em 14/11/2026 (código e correspondência em cfbc56a, antes de rodar). Saídas: `docs/auditoria/r8_f3_pof_*.csv`,
`r8_f3_pof_decisao.json`. Os 32 bens têm preço (0% de itens sem preço); menor base: máquina de lavar louças (30
aquisições como novo). Automóvel R$ 33.933, motocicleta R$ 6.992 (mediana ponderada, R$ jan/2018).

| Especificação | Branca (R$/pessoa) | Negra | Branca ÷ Negra (IC 95%) | Branca ÷ Indígena (IC 95%) |
|---|---|---|---|---|
| **Principal: preço de novo** | 15.316 | 9.416 | **1,627** (1,591–1,662) | 1,828 (1,571–2,085) |
| Depreciação 15% a.a., piso 10% | 8.036 | 4.919 | 1,633 (1,592–1,675) | 1,817 (1,536–2,099) |
| Sem veículos (regra literal, Desvio 30) | 5.860 | 4.346 | 1,348 (1,329–1,368) | 1,423 (1,287–1,559) |

Médias aritméticas por pessoa (valor da UC ÷ moradores da UC), moradores da POF 2017–2018, pesos `PESO_FINAL`.

- **Regra:** 1,627 < 1,7 → **H1 refutada pelo critério; vale H2** (bens duráveis menos desiguais que a moradia)
  [VERIFICADO]. O IC inteiro fica abaixo de 1,7. A depreciação não muda a leitura (1,633).
- Os veículos carregam a desigualdade do estoque: sem eles, a razão cai para 1,35 [VERIFICADO]. Que isso reflita
  difusão do consumo durável antes do patrimônio é [HIPÓTESE].
- O preço único nacional comprime a razão (§9); a direção do viés é contra H3 e **a favor** de H2, então o resultado
  não descarta que a razão real em valor de mercado seja maior [INFERIDO].
- Indígena: n = 888, IC largo; só ressalva.
- **Verificação:** 32 preços, 9 médias e 6 razões em DuckDB direto dos `.txt` com o leiaute do programa de leitura
  do IBGE (≤ 1,1e-15); EP das razões por bootstrap Rao–Wu de UPAs, 200 réplicas: 6/6 dentro de 10% (maior diferença
  9,5%, Branca ÷ Negra principal; bootstrap maior).

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Entre moradores da POF 2017–2018, o valor médio por pessoa dos bens duráveis do domicílio (a preço de novo) de
  pessoas brancas é 1,63 vez o de pessoas negras (IC 1,59–1,66); sem
  veículos, 1,35. Bens duráveis não são riqueza total." [VERIFICADO]
- "Pelo critério fixado antes da conta (razão entre 1,7 e 2,3), os bens duráveis não confirmam a razão de cerca de 2
  da moradia (H3.4): são menos desiguais. A frase do H3.4 passa a citar as duas proxies."
- Indígena (1,83; IC 1,57–2,08) só como ressalva, com o n.

## 12. Afirmações proibidas

- "A lacuna de riqueza racial é X" (nem moradia nem bens duráveis são riqueza total).
- Citar o 2,20 (*cap rate* variável) sem dizer que é suposição.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-14 | Claude Code | §10 depois de rodar; §11 (propostas) gerada por `r8_f3_relatorio.py` |

## 14. Decisões do Felipe

- 13/11/2026, antes de rodar: "aceito as sugestões" — Desvio 25 aceito: preço = mediana ponderada das aquisições do
  mesmo bem como novo em `DESPESA_COLETIVA` (quadros 15–18); depreciação como sensibilidade.
- 14/11/2026, antes de calcular qualquer preço ou razão: Desvio 30 (automóvel, motocicleta e bicicleta não estão nos
  quadros 15–18; a compra fica no quadro 51 de `DESPESA_INDIVIDUAL`, que também tem `V9012`). Felipe escolheu "Incluir
  quadro 51": veículos com preço = mediana ponderada das compras como novo no quadro 51, na especificação principal
  (que decide a regra [1,7; 2,3]); a regra literal (sem veículos) sai ao lado como sensibilidade. Correspondência
  gravada em `docs/auditoria/r8_f3_pof_correspondencia.csv` antes de rodar; valor ignorado (`V8000` = 9999999.99) sai;
  todas as formas de aquisição entram (a ficha não restringia).
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
