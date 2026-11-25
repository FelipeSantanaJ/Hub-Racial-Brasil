# Ficha de pesquisa — `R8.2.1` · Quem respondeu renda? Não resposta de rendimento por raça e trimestre

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.1` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.1) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. Nenhuma taxa de não resposta foi calculada antes desta ficha.

## 1. Pergunta

Entre ocupados 18+ com ocupação definida, qual a taxa de não resposta de rendimento (sem `VD4016`) por raça e trimestre,
e ela mudou em 2020T2–2021?

## 2. Tipo

`D`. Não identifica por que a pessoa não respondeu.

## 3. Estimando

NR_g,q = % ponderada (V1028), em p.p. de ocupados elegíveis, com `VD4016` nulo ou zero. Contrastes por grupo:
telefone (2020T2–2021T2) − pré (2019T2–2020T1) e retorno (2021T3–2022T2) − pré; diferença Negra − Branca desses contrastes.

## 4. População

- **Elegíveis:** `VD4002` = 1, `V2009` ≥ 18, `V4010` não nulo e ≠ 0000, `VD4009` ≠ 10 (familiar auxiliar, sem remuneração
  por desenho; dicionário IBGE conferido em 08/11/2026 [VERIFICADO]).
- **Grupos:** Branca, Preta, Parda, Negra, Indígena (Amarela só na tabela).
- **Sensibilidade:** sem a exigência de ocupação definida; incluindo o familiar auxiliar.

## 5. Método

- **Estimador:** média ponderada de indicador; contrastes de médias de trimestres.
- **Incerteza:** `variancia` (Taylor, Estrato/UPA). Contrastes entre períodos somam variâncias por trimestre (ignora a
  sobreposição de painel entre trimestres vizinhos; covariância positiva, o que torna o EP conservador) [INFERIDO].
- **Família FDR:** {telefone, retorno} × {Branca, Preta, Parda, Negra, Indígena} + {telefone, retorno} × (Negra − Branca).
- **Decisão:** "mudou" se q < 0,05 **e** |Δ| ≥ 0,5 p.p. "Não resposta diferencial" se o contraste Negra − Branca tiver
  q < 0,05 e |Δ| ≥ 0,5 p.p. Pode dar os dois resultados.
- **EMD (antes de estimar):** com NR ≈ 2%, n ≈ 110 mil por trimestre em Negra e deff ≈ 3 [suposição], EP ≈ 0,07 p.p. por
  trimestre. Com 4–5 trimestres, o EMD (80%, 5%) do contraste é ≈ 0,15 p.p. O limiar de 0,5 p.p. é detectável.
- **Supressão:** n < 30 ou n_kish < 30 não publica.
- **Separar "ignorado" de "só benefícios":** o extrato não tem `V4033`, `V40331`, `V403311`, `V403312`, `V40332`, `V40333`.
  Extração complementar do FTP do IBGE para **2012T1, 2019T4, 2020T3, 2021T4 e 2026T2** (registrar no MANIFEST). Dá a
  fração de NR por motivo: declarou faixa sem valor; só produtos; só benefícios; sem informação.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | UPA, Estrato, V1028, V2009, V2010, V4010, V4012, VD4002, VD4009, VD4016 | 2012T1–2026T2 | `pnadc_extraido_v2` | público |
| PNAD Contínua (zips do IBGE) | V4033, V40331, V403311, V403312, V40332, V40333 | 5 trimestres | extração nova, chaves `UPA, V1008, V1014, V2003` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A coleta por telefone aumentou a não resposta** | telefone − pré > 0 em todos os grupos, voltando no retorno |
| H2 | **Não resposta diferencial por raça** | contraste Negra − Branca diferente de zero |
| H3 | **Não resposta irrelevante** | NR < 1% sempre, ou efeito nos limites < 1 p.p. do hiato |
| H4 | **Quase toda a NR é não remuneração em dinheiro, não recusa** | motivo "só benefícios ou produtos" > 50% da NR |

## 8. O que refutaria

H1 é refutada se os contrastes telefone − pré tiverem |Δ| < 0,5 p.p. ou q ≥ 0,05. H2, se o contraste Negra − Branca falhar a regra.
H3, se NR ≥ 1% em algum grupo principal em algum trimestre e o limite P10–P90 mexer ≥ 1 p.p. no hiato. H4, se o motivo não passar de 50% em algum dos 5 trimestres.

## 9. Armadilhas

- `VD4016` nulo não é sinônimo de recusa (ver H4).
- A **não resposta da entrevista inteira** (domicílio não entrevistado) não está no microdado: esta ficha só mede item, não
  unidade. A queda da taxa de aproveitamento na pandemia [VERIFICADO: IBGE, documentos 2021–22] fica para a R8.2.2.
- Renda zero com ocupação remunerada pode ser erro de digitação ou pró-labore; fica como NR.
- Indígena tem amostra pequena: a supressão é provável em contrastes.

## 10. Resultados

**O que se mede não é não resposta.** Entre elegíveis, o `VD4016` ausente é trabalhador que recebe **só em benefícios**: 2012T1: 100% · 2019T4: 100% · 2020T3: 100% · 2021T4: 100% · 2026T2: 100% [VERIFICADO: tabela `r8_f2_nr_motivos.csv`; em P1 ninguém tem `V40333`]. O IBGE imputa rendimento no sistema regular (Notas técnicas 1.14, Anexo 8) e o dicionário não tem marca de imputação [VERIFICADO]. **A não resposta real de rendimento não é observável no microdado** [INFERIDO; Desvio 20].

Tabela completa por raça × trimestre: `docs/auditoria/r8_f2_nao_resposta.csv`. % de elegíveis com `VD4016` ausente:

| Trimestre | Branca | Negra | Indígena |
|---|---|---|---|
| 2012T1 | 0,26 | 0,61 | 0,42 |
| 2015T2 | 0,14 | 0,48 | 1,72 |
| 2016T2 | 0,12 | 0,12 | 0,40 |
| 2019T4 | 0,14 | 0,10 | 0,09 |
| 2020T3 | 0,08 | 0,08 | 0,94 |
| 2021T4 | 0,10 | 0,10 | 0,55 |
| 2026T2 | 0,10 | 0,07 | 0,49 |

| Contraste | Grupo | Δ (p.p.) | IC95% | q BH | "mudou" |
|---|---|---|---|---|---|
| telefone − pré | Branca | −0,030 | −0,060 a −0,001 | 0,180 | não |
| retorno − pré | Branca | −0,039 | −0,063 a −0,015 | 0,019 | não |
| telefone − pré | Preta | −0,010 | −0,054 a 0,033 | 0,729 | não |
| retorno − pré | Preta | −0,022 | −0,060 a 0,016 | 0,480 | não |
| telefone − pré | Parda | −0,017 | −0,044 a 0,009 | 0,476 | não |
| retorno − pré | Parda | 0,001 | −0,019 a 0,021 | 0,945 | não |
| telefone − pré | Negra | −0,016 | −0,039 a 0,007 | 0,476 | não |
| retorno − pré | Negra | −0,004 | −0,022 a 0,014 | 0,729 | não |
| telefone − pré | Indígena | 0,188 | −0,153 a 0,529 | 0,480 | não |
| retorno − pré | Indígena | 0,096 | −0,119 a 0,310 | 0,572 | não |
| telefone − pré | Negra − Branca | 0,014 | −0,023 a 0,052 | 0,605 | não |
| retorno − pré | Negra − Branca | 0,035 | 0,005 a 0,065 | 0,130 | não |

H1 e H2 refutadas pela regra (nenhum Δ alcança 0,5 p.p.). H4 confirmada (100% nos 5 trimestres). H3 não se pode afirmar: o medido é baixo, mas o que importa não é observado.

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- A proporção de ocupados sem `VD4016` é pequena e corresponde a quem recebe só em benefícios. A pesquisa imputa rendimento e não marca quem foi imputado; a não resposta real não é conhecida.

## 12. Afirmações proibidas

- "Os negros se recusam mais a declarar renda" (o dado não mede recusa por si só).
- "A pandemia causou a não resposta" (calendário não é causa).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
