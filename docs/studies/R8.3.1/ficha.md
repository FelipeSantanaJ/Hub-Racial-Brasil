# Ficha de pesquisa — `R8.3.1` · D1 na escala da manchete: PPML e log-OLS lado a lado

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.1` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.1; Anexo A, problema 4; refaz parte do `D1`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar qualquer análise da Fase 3 (13/11/2026).
>
> **Não é pré-registro cego.** Conheço o D1 em log-OLS (E0 0,427 → E8 0,094; 77,9% associado, janela 2025T3–2026T2;
> 78,2% em 2012) e o recálculo da Passada A em PPML, só em 2026T2 e 2012T1: E0 = 0,505 (= ln 1,66), E8 = 0,146,
> 71,1% associado (2012T1: 71,5%).

## 1. Pergunta

Quando a decomposição do D1 é feita na escala da manchete (razão de médias aritméticas, via PPML), quanto do hiato
Branca × Negra fica associado às covariáveis e quanto sobra, e isso difere do que o log-OLS diz?

## 2. Tipo

`C` (contabilidade). As covariáveis de E3 a E8 são em boa parte **mediadoras** (00_MESTRE, regra 4): "associado a",
nunca "explicado por"; a parte que sobra não é discriminação medida nem ausência dela.

## 3. Estimando

- **PPML:** E[renda | raça, X] = exp(α + β_raça + X'γ), estimado por pseudo-máxima verossimilhança de Poisson
  ponderada por `V1028`. Com só as dummies de raça (E0), −β_Negra = **ln(M_Branca / M_Negra)** exatamente, onde M é a
  média aritmética ponderada de `VD4016` real; é a escala da manchete (H = 100 × (M_B/M_N − 1)). Nas especificações
  E1–E8, −β é o **log da razão de médias condicionais** (log-pontos da média aritmética).
- **log-OLS:** o do D1 (−β em ln renda = log da razão de médias **geométricas**).
- Em cada escala: hiato condicional em E0…E8 (mesma sequência e mesmas covariáveis do D1), "% associada" =
  100 × (1 − β_E8/β_E0), e a parte não associada em % de renda = 100 × (exp(−β_E8) − 1).
- **Shapley-Shorrocks em PPML** (8 blocos, 256 ajustes) para a contribuição de cada bloco sem depender da ordem.
  Gelbach não se aplica a modelo não linear: em PPML não há identidade exata; só log-OLS tem Gelbach.

## 4. População

- **Universo:** P1 (ocupados 18+ com `VD4016` > 0; `populacao.REFERENCIA`), Branca, Negra (Preta + Parda), Indígena
  (Amarela e Ignorado fora), como no D1.
- **Teste de fechamento (aceite):** 2026T2 e 2012T1, trimestres isolados, **universo da manchete** (P1, sem excluir
  horas faltantes), Branca × Negra.
- **Decomposição:** janelas do D1 (2012 = 4 trimestres; 2025T3–2026T2) e trimestres isolados 2012T1 e 2026T2; a
  amostra exclui horas faltantes, como no D1; o n excluído é reportado e E0 é recalculado nessa amostra (o fechamento
  com a manchete é testado na amostra sem exclusão).
- **Sensibilidade:** Branca × Indígena (IC largos; não decide nada).

## 5. Método

- **Estimador:** IRLS de Poisson ponderado (implementação própria em `src/auditoria/r8_f3_ppml.py`), convergência
  em |Δβ|∞ < 1e-12. log-OLS: `bloco_d.Sistema` (inalterado).
- **Incerteza:** função de influência do M-estimador de Poisson (ψ_i = A⁻¹ x_i w_i (y_i − μ_i), A = Σ w μ x x'),
  linearizada por Estrato/UPA (`bloco_d.ep_de`, sem o fator (n−1)/(n−k), como as demais regressões do Hub; Desvio
  8, aprovado). Diferença PPML − log-OLS na "% associada": influência conjunta, mesma
  linearização.
- **Família FDR:** não há bateria de testes de zero. Um único teste declarado: H1 abaixo.
- **EMD:** não se aplica (nenhuma afirmação de "não há diferença", salvo H2, que usa o IC).
- **Supressão:** Indígena com n e CV; componente com CV > 30% não publica.
- **Verificação independente (regra 3):** coeficientes PPML de E0, E4 e E8 em 2026T2 por `statsmodels` GLM Poisson com
  `freq_weights` (outro motor), tolerância 1e-9 em β (convergência apertada nos dois); E0 contra ln(M_B/M_N) calculado
  em SQL a partir do microdado, tolerância 1e-9 (aceite da fase: 1e-6). EP de E8: segunda implementação por soma de
  influências em DuckDB, tolerância 1e-6.

## 6. Dados

PNAD Contínua trimestral v2 (`data/raw/pnadc_extraido_v2`), as mesmas variáveis do D1; deflator habitual do IBGE.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A escala muda a leitura**: a "% associada" em PPML é menor que em log-OLS | % associada (PPML) − % associada (log-OLS) ≤ −5 p.p., IC excluindo zero, na janela recente |
| H2 | **A escala não muda a leitura** | diferença entre −5 e +5 p.p. (ou IC incluindo zero) |
| H3 | **A ordem dos blocos é a mesma nas duas escalas** | os três maiores blocos do Shapley em PPML são instrução, território e ocupação (em qualquer ordem), como no log-OLS |

## 8. O que refutaria

- H1 refutada se a diferença for > −5 p.p. ou se o IC incluir zero; H2 refutada se a diferença sair de ±5 p.p. com IC
  excluindo zero. As duas não podem ser confirmadas juntas.
- H3 refutada se horas, vínculo ou atividade entrar entre os três maiores em PPML.
- **Aceite da fase (não é hipótese):** |E0_PPML − ln(M_B/M_N)| ≤ 1e-6 em 2026T2 e 2012T1. Se falhar, PARO e reporto.
- **Regra de texto (decidida agora):** a frase pública da "parte associada" passa a citar a escala da manchete
  (PPML); se H1 for confirmada, a frase de log-OLS só aparece ao lado, com a escala dita.

## 9. Armadilhas

- PPML pesa mais o topo da distribuição (escala aritmética): a parte associada a ocupação/instrução pode mudar por
  isso, não por "outro mecanismo".
- Sem identidade de Gelbach em PPML: a soma das contribuições do Shapley fecha por construção, mas não há
  repartição "exata" do tipo Σ Γβ.
- Colinearidade entre atividade 11 e doméstico (D1, seção 10): o mesmo `montar_x` remove a coluna.
- Mediadoras (regra 4) e escala (regra 5): nunca uma frase com PPML e log-OLS misturados sem dizer qual é qual.
- 2026T2 e 2012T1 isolados têm EP maior que as janelas.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "X% do hiato é explicado por instrução/ocupação" (regra 4).
- Comparar a parte não associada de PPML com a de log-OLS como se fossem o mesmo estimando.
- "O resíduo é discriminação" (C2).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
