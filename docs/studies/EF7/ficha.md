# Ficha de pesquisa — `EF7` · Da escola ao salário: quanto da trilha chega ao hiato de renda

| Campo | Valor |
|---|---|
| ID no plano | `EF7` (`docs/rumo8/FASE_5_trilha_educacional.md`; revê o D2) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Conheço o D2 publicado (hiato por nível, quantis,
> sobrequalificação) e a R8.3.1 (PPML × log-OLS; instrução no top-3). Nenhum contrafactual por elo foi calculado.

## 1. Pergunta

Com o mesmo nível de instrução, a renda difere entre brancos e negros? E, numa contabilidade descritiva, quanto do hiato
de renda acompanha cada elo da trilha (EF1) — fundamental, médio, ingresso e conclusão do superior — e quanto fica dentro
do nível?

## 2. Tipo

`C`, contabilidade descritiva por reponderação. Não é decomposição causal: dar aos negros a distribuição de instrução dos
brancos não diz o que aconteceria com a renda deles (equilíbrio geral, qualidade, seleção). Instrução é mediadora
(regra 4).

## 3. Estimando

- **Escala (regra 5):** razão de médias aritméticas (M_B ÷ M_N − 1, em %; PPML) como principal e diferença de médias
  de ln (log-OLS) ao lado; nunca na mesma frase.
- **População:** P1 (ocupados com renda habitual do trabalho principal > 0), 25–64 anos, janela 2025T3–2026T2; 2016
  como segunda janela.
- **EF7.1 — D2 revisto:** hiato por nível de `VD3004` (7 níveis) nas duas escalas; quantis P10/P50/P90 no superior
  completo e no médio completo; sobrequalificação (D2.4) com a mesma definição. Sem "controle": idade, sexo e território
  só como reponderação descritiva ao lado.
- **EF7.2 — caminhos descritivos (sequencial):** contrafactuais por reponderação DFL da distribuição de instrução dos
  negros, elo a elo, na ordem do funil: C0 = observado; C1 = negros com a probabilidade de EF completo dos brancos
  (mesma idade); C2 = C1 + τ2 dos brancos; C3 = C2 + τ3; C4 = C3 + τ4 (= distribuição de instrução completa dos brancos,
  dentro de faixas de idade de 5 anos). Contribuição do elo k = hiato(C_{k−1}) − hiato(C_k). "Dentro do nível" =
  hiato(C4).
- **Sensibilidade:** Shapley sobre os 4 elos (24 ordens), porque a sequência depende da ordem.

## 4. População

P1, 25–64, Branca × Negra; Preta e Parda secundárias; Indígena fora da PNADC para renda (C5).

## 5. Método

- **Incerteza:** bootstrap de Rao–Wu (200 réplicas) reestimando os pesos DFL; linearização para os hiatos observados.
- **Regra (pré-fixada, nas duas escalas separadamente):**
  - **"A maior parte acompanha a trilha"** se [hiato(C0) − hiato(C4)] ÷ hiato(C0) ≥ 0,5 com IC excluindo 0,5;
  - **"A maior parte fica dentro do nível"** se a mesma razão ≤ 0,5 com IC excluindo 0,5;
  - senão **"comparáveis"**.
  - **Elo de maior contribuição** = o de maior parcela no Shapley, se o IC da diferença para o segundo excluir 0.
- **Família de testes (FDR):** {razão da trilha} × {PPML, log} × {2016, 2025–26} = 4, mais hiato por nível (7 × 2
  escalas, janela recente) = 18, BH.
- **EMD:** 2,80 × EP realizado.
- **Supressão:** n_kish ≥ 30, CV ≤ 30% (célula raça × nível × faixa de idade).
- **Verificação independente:** hiato por nível (7 níveis, PPML) por `statsmodels` GLM Poisson com pesos (1e-9 ponto)
  contra a razão de médias direta em DuckDB SQL (1e-9); C4 (distribuição completa) contra a reponderação por células
  (frequências) em numpy (1e-9); contribuições somam o total (checagem).

## 6. Dados

PNAD Contínua trimestral v2: `VD3004`, `V2009`, `V2010`, `V2007`, `VD4016`, `VD4002`, `VD4011`, `V1028`, `Estrato`,
`UPA`; população P1 (`populacao.na_populacao_referencia`).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A trilha acompanha a maior parte** do hiato de renda | razão ≥ 0,5 |
| H2 | **O hiato fica sobretudo dentro do nível** | razão ≤ 0,5 |
| H3 | **O superior é o elo de maior contribuição** (prêmio do diploma alto e diferença de τ3/τ4) | maior parcela Shapley em τ3 + τ4 |
| H4 | **Escala importa:** as conclusões H1/H2 diferem entre PPML e log (como na R8.3.1) | regras com saídas diferentes nas duas escalas |

## 8. O que refutaria

H1 refutada se a razão ≤ 0,5 (IC); H2 se ≥ 0,5 (IC); H3 se a maior parcela for τ1 ou τ2; H4 se as saídas coincidirem
nas duas escalas.

## 9. Armadilhas

- **Ordem dos elos** muda as contribuições (por isso Shapley).
- **Qualidade/curso/instituição** dentro do nível não observados (EF6, E3): "dentro do nível" não é "mesma educação".
- **Seleção em P1** (S0/S1.3): quem trabalha com renda difere por raça.
- **Corte repetido:** a instrução de 25–64 hoje reflete coortes antigas.
- **Escala** (regra 5).

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "Se negros tivessem a escolaridade dos brancos, ganhariam X" (contrafactual causal).
- "O hiato é explicado pela escolaridade" / "devido à escolaridade" (C6).
- "O hiato dentro do nível é discriminação" ou "não é".
- Misturar PPML e log na mesma frase.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
