# Ficha de pesquisa — `EF7` · Da escola ao salário: quanto da trilha chega ao hiato de renda

| Campo | Valor |
|---|---|
| ID no plano | `EF7` (`docs/rumo8/FASE_5_trilha_educacional.md`; revê o D2) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-20 |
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
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhum hiato, contrafactual, quantil ou % do EF7 calculado; já vistos: D2 publicado, R8.3.1 — inclusive o fechamento `r8_f3_d1_fechamento.csv`, 2026T2, 18+ —, EF1–EF6 aprovados). Ver L1–L11 abaixo. |

**Leituras fixadas em 20/11/2026 (antes de rodar):**

- **L1 · Universo.** PNADC trimestral v2 (`agregacoes_pnadc.PARQUET_GLOB`), janela principal 2025T3–2026T2 e janela
  2016 (2016T1–T4), 4 trimestres empilhados com `V1028` (a divisão por 4 não muda razões). P1 **da manchete**
  (`em_p1` e renda > 0, sem excluir horas; `r8_f3_ppml.micro_f3` + `p1_manchete`), renda = `VD4016` × deflator
  habitual (como na R8.3.1), 25–64 anos (`V2009`). Branca = `V2010` 1; Negra = 2 + 4; Preta e Parda secundárias
  (C0, C4, razão e Shapley ao lado; fora da regra e do FDR). `VD3004` ausente: fora, com contagem relatada.
- **L2 · Escalas.** PPML: h = M_B ÷ M_N − 1 (%), M = média aritmética ponderada da renda. Log: h = L̄_B − L̄_N (média
  ponderada de ln renda, lp). Razão da trilha, contribuições e Shapley calculados em cada escala separadamente; na PPML
  as contribuições são diferenças de h em p.p. do hiato percentual.
- **L3 · Faixas de idade.** 8 faixas de 5 anos (25–29 … 60–64); toda reponderação é dentro da faixa; a distribuição
  etária dos negros não muda.
- **L4 · Elos (árvore de VD3004).** Por raça e faixa: q1 = P(≥ 3), s1 = P(= 1 \| ≤ 2); q2 = P(≥ 5 \| ≥ 3),
  s2 = P(= 3 \| 3–4); q3 = P(≥ 6 \| ≥ 5); q4 = P(= 7 \| ≥ 6). p1 = (1−q1)s1, p2 = (1−q1)(1−s1), p3 = q1(1−q2)s2,
  p4 = q1(1−q2)(1−s2), p5 = q1q2(1−q3), p6 = q1q2q3(1−q4), p7 = q1q2q3q4. **Elo τ1 = (q1, s1); τ2 = (q2, s2); τ3 = q3;
  τ4 = q4.** Leitura necessária para que C4 seja a distribuição completa dos brancos, como diz a §3: a repartição
  "sem instrução × fundamental incompleto" vai com τ1 e "fundamental completo × médio incompleto" com τ2. Sensibilidade
  fora da regra: s1 e s2 sempre dos negros ("só transições"; C4′ ≠ distribuição dos brancos), C4′ e razão relatados.
  C_k (sequencial) = parâmetros dos brancos nos elos 1..k; Shapley = média das 24 ordens (16 subconjuntos).
- **L5 · DFL.** M_N(C) = Σ_a π_N(a) Σ_l p_C(l\|a) ȳ_N(a,l), π_N(a) = parcela do peso negro na faixa,
  ȳ_N(a,l) = média da renda (ou de ln) dos negros na célula; equivale a pesos w·p_C(l\|a) ÷ p_N(l\|a). Célula
  raça × nível × faixa com peso negro zero e p_C > 0: **paro e registro desvio** (não improviso).
- **L6 · Supressão.** EF7.1: hiato por nível só se as duas raças têm n_kish ≥ 30 e CV da média ≤ 30% no nível (o mesmo
  para quantis e sobrequalificação). EF7.2: as células raça × nível × faixa da reponderação não são publicadas; conto
  as que falham (n_kish < 30 ou CV > 30%) e a parcela do peso negro **contrafactual de C4** nelas; se > 5%, a razão da
  janela é marcada "frágil" (a classe não muda).
- **L7 · Incerteza.** Tudo é função de totais por UPA (W, Σw·y, Σw·ln y por raça × faixa × nível). EP linearizado
  pelo método delta (gradiente numérico por diferenças centrais, passo relativo 1e-6) com
  `variancia.variancia_linearizada` (Estrato/UPA; UPAs empilhadas nos 4 trimestres, como na R8.3.1). **Rao–Wu**: 200
  réplicas sobre os totais por UPA (n_h − 1 UPAs com reposição; estratos de UPA única num pseudoestrato, como no EF1),
  semente 20261120, mesmas réplicas para tudo; EP = raiz da média dos desvios quadráticos em torno da estimativa da
  amostra inteira; IC = ± 1,96 × EP. **A regra da §5 usa o IC de Rao–Wu**; o linearizado vai ao lado.
- **L8 · Regra.** R = [h(C0) − h(C4)] ÷ h(C0), por escala. Classe **principal na janela 2025T3–2026T2**; 2016 com a
  mesma regra, ao lado. H4: classes da janela principal diferentes entre PPML e log. **Elo de maior contribuição:**
  φ_k ÷ Σφ; o maior e o segundo fixados pelo ponto; "identificado" se o IC de φ_(1) − φ_(2) excluir 0, senão "não
  identificado". **H3:** "não refutada" se o elo identificado for τ3 ou τ4; "refutada" se for τ1 ou τ2; se não
  identificado, IC de (φ3 + φ4) − (φ1 + φ2): exclui 0 a favor do superior → "não refutada (pelo grupo)"; a favor da
  básica → "refutada (pelo grupo)"; senão "indeterminada". Decomposição sequencial (ordem do funil) ao lado.
- **L9 · FDR (18 testes, BH 5%).** 4 razões (2 escalas × 2 janelas), p bilateral contra 0,5 com EP de Rao–Wu; 14
  hiatos por nível (7 × 2 escalas, janela principal), p contra 0 com EP linearizado (PPML: ln(M_B/M_N); log: L̄_B −
  L̄_N). q publicado ao lado; classe que dependa de teste não rejeitado pelo BH é marcada.
- **L10 · EF7.1 (D2 revisto, sem controle).** (i) Hiato bruto por nível, duas escalas, duas janelas (2016 fora do
  FDR); ao lado, descritivo, os negros reponderados (DFL por células) à distribuição dos brancos em faixa (8) × sexo
  (2) × grande região (5) **dentro do nível**; célula com brancos e sem negros: massa branca fora, % relatado. (ii)
  Quantis P10/P50/P90 da renda no superior completo (7) e no **médio completo (só 5)**: Q_B ÷ Q_N − 1 (%) e ln Q_B −
  ln Q_N (mesma informação, as duas escritas); quantil ponderado `bloco_a._quantis`, Rao–Wu 200
  (`bloco_a.multiplicadores_rao_wu`, semente 20261120), EP e IC percentil; heaping dito. (iii) Sobrequalificação
  (D2.4): superior completo em P1 25–64, `VD4011` 04–09 (principal; 09 e 03–09 ao lado), % Branca, % Negra, diferença
  em p.p. bruta (linearizada) e reponderada como em (i). Só os 14 hiatos de (i) da janela principal entram no FDR.
- **L11 · Verificação (regra 3).** (i) Hiato PPML por nível (7 × 2 janelas): `statsmodels` GLM Poisson com
  `var_weights`, exp(β_Branca) − 1, contra razão de médias em DuckDB SQL direto do parquet (1e-9); (ii) hiato log por
  nível em SQL (1e-9); (iii) M_N(C4) e h(C4) nas duas escalas contra reponderação linha a linha w·p_B/p_N em numpy
  (1e-9); (iv) soma das contribuições sequenciais e do Shapley = h(C0) − h(C4) (1e-12); (v) **âncora:** o mesmo código
  com 18+ em 2026T2 reproduz `hiato_pct` = 65,66342923434101 de `r8_f3_d1_fechamento.csv` (1e-9); (vi) EP linearizado
  de h(C0) log contra a influência do WLS de `bloco_d` (outra implementação; 1e-6 relativa); (vii) % sobrequalificado
  (principal) por raça em SQL (1e-9).

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
