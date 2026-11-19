# Ficha de pesquisa — `EF6` · Superior: a diferença é de acesso, de tipo de curso/IES ou de evasão?

| Campo | Valor |
|---|---|
| ID no plano | `EF6` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Conheço os resultados publicados do E6 (2014 e 2023) e do
> G1/R8.4.1 (C3 = C). Nenhuma pseudo-coorte nem índice de segmentação foi calculado.

## 1. Pergunta

Entre quem concluiu o médio, a diferença Branca × Negra no superior completo é sobretudo de **acesso** (ingressar), de
**tipo** (rede, modalidade, área e curso em que se ingressa) ou de **evasão** (ingressar e não concluir)?

## 2. Tipo

`D`. Duas fontes: PNADC (pessoas; acesso e conclusão em corte repetido, via τ3 e τ4 do EF1) e Censo da Educação Superior
(contagens administrativas por curso; tipo e pseudo-coorte). Sem desenho causal; as cotas só entram com os limites da
Fase 4.

## 3. Estimando

- **Acesso × evasão (PNADC):** do EF1, parcelas de ln(τ3_B/τ3_N) e ln(τ4_B/τ4_N) na soma das duas (aos 25–29).
- **Tipo (Censo Superior):** entre ingressantes de 2014 e de 2023 com cor/raça declarada, índice de dissimilaridade de
  Duncan D entre Negros e Brancos na distribuição por célula rede (federal, estadual/municipal, privada) × modalidade
  (presencial, EaD) × área CINE geral; e % em três cursos de alto retorno (Medicina, Direito, Engenharias; definição do
  E6). D também só entre presenciais.
- **Evasão por pseudo-coorte (Censo Superior):** razão R_r = concluintes da raça r no curso em t+k ÷ ingressantes da
  raça r no mesmo curso em t, com k = duração padrão do curso [variável a confirmar] arredondada, t = 2014–2017;
  agregada por rede × modalidade; razão R_N ÷ R_B. **Não é taxa de conclusão:** mistura transferências, retenção e a
  mudança de declaração de cor entre ingresso e conclusão; dito em toda tabela.
- **Declaração:** % não declarada entre ingressantes e entre concluintes por ano e rede; a pseudo-coorte é calculada
  também com Y1b/Y1c-like (não declarados todos como negros / todos como não negros) para dar limites.
- **Ligação com G1:** frase do C3 com os dois limites, sem efeito.

## 4. População

- PNADC: como EF1 (25–29; base = EM completo).
- Censo Superior: cursos de graduação, todas as IES; ingressantes e concluintes por cor/raça [`QT_ING_*`, `QT_CONC_*` a
  confirmar no dicionário de cada ano].

## 5. Método

- **Incerteza:** PNADC por linearização (do EF1). Censo Superior é censo: sem EP amostral; D com bootstrap de cursos
  (1.000 réplicas) só como estabilidade, dito assim.
- **Regra (pré-fixada):**
  - **"Acesso domina"** se a parcela de τ3 ≥ 0,6 com IC excluindo 0,5; **"evasão domina"** se a de τ4 ≥ 0,6 com IC
    excluindo 0,5; senão **"acesso e evasão comparáveis"**.
  - **"Segmentação relevante"** se D ≥ 0,20 em 2023; **"baixa"** se D < 0,10; senão "moderada" (limiares fixados
    aqui, sem referência externa).
  - **"Evasão maior entre negros no registro"** se R_N ÷ R_B < 0,9 **nos dois limites** de declaração; **"menor"** se >
    1,1 nos dois; senão **"não identificado pela declaração"**.
- **Família de testes (FDR):** só os testes da PNADC (já na família do EF1); o resto é censo.
- **EMD:** da PNADC, herdado do EF1.
- **Supressão:** cursos com < 30 ingressantes declarados de cada raça fora da pseudo-coorte.
- **Verificação independente:** D de 2023 recalculado em DuckDB direto do CSV do INEP (1e-9); R_N e R_B de 2014→ em
  SQL (1e-9); totais de ingressantes por raça de 2014 e 2023 iguais aos do E6 publicado (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| Censo da Educação Superior | curso, IES, rede, modalidade, área CINE, ingressantes e concluintes por cor/raça, duração [a confirmar] | 2014–2023 | `data/raw/externos/inep/microdados_censo_da_educacao_superior_*.zip` | público |
| PNADC | do EF1 | — | — | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Acesso** | "acesso domina" |
| H2 | **Evasão** | "evasão domina" e R_N ÷ R_B < 0,9 nos dois limites |
| H3 | **Tipo de curso/IES** | D ≥ 0,20 em 2023 |

## 8. O que refutaria

H1 refutada se "evasão domina"; H2 refutada se "acesso domina" ou se R_N ÷ R_B ≥ 0,9 em algum limite; H3 refutada se
D < 0,10. As três podem coexistir (acesso + segmentação).

## 9. Armadilhas

- **Mudança de declaração** entre ingresso e conclusão e entre anos (R8.4.1: Y3 caiu de 55% para 15% nas federais).
- **Transferência e reingresso** contam como evasão na pseudo-coorte.
- **EaD** cresceu muito no período; a composição muda o D.
- **PNADC × Censo Superior** medem populações diferentes (residentes × matrículas).
- **Cotas:** nenhuma frase de efeito (C3 = C).

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "Estudantes negros evadem mais" a partir da pseudo-coorte sem os dois limites de declaração.
- "As cotas aumentaram (ou não) a conclusão" (G2 Bloqueado por dado).
- "Taxa de conclusão" para R_r.
- "Explicado pelo tipo de curso".

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
