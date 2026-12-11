# IR1 — F3: correção do topo pelo IRPF, validação (ii) e hiato corrigido

Data: 11/12/2026. Script: `src/auditoria/ir1_f3_bfm.py` (etapa 9 do `reproduzir`). Saídas em `docs/auditoria/`:
`ir1_f3_validacao_ii.csv`, `ir1_f3_hiato.csv`, `ir1_f3_sensibilidades.csv`, `ir1_f3_juncao.csv`, `ir1_f3_theta.csv`.
Desvios desta fase, todos fixados antes de rodar a parte que afetam e aprovados: IR1-3 (regra do "não mexe"),
IR1-4 (alvo da validação ii) e IR1-5 (réplicas de M2 sem junção).

## 1. Implementação

- **Distribuição do IR:** Pareto generalizada por Hermite cúbico de φ(x); o artigo usa spline quíntica. Ela
  reproduz as pessoas e a renda acima de cada limite de centil com erro de 0,00% (testado em 2017, 2023 e 2024).
- **Junção:** θ por faixa de centésimo da PNADC (milésimo acima de P99), a partir do limite de obrigatoriedade
  do AC; a junção é o início do trecho final com θ ≥ 1. Ela cai entre **P99,2 e P99,8** em todos os anos e nas
  duas medidas, ou seja, só o último 0,2% a 0,8% é reponderado.
- **Topo sintético (replace):** acima do maior valor da PNADC, com 0,001% a 0,03% dos adultos.
- **S0:** composição racial do 0,1% mais rico da PNADC no ano, com 79% a 89% de brancos conforme o ano. Em M2 de
  2023, 2020 e 2021, o 0,1% tem menos de 100 pessoas na amostra (99, 91 e 94), e a composição vem do
  empilhamento 2017–2024 (84,3% brancos), fixa em todas as réplicas, como manda a ficha (§5).
- **Incerteza:** Rao–Wu com 500 réplicas, correção refeita em cada uma; Δ pareado (mesma réplica com e sem
  correção).
- **Réplicas de M2 sem junção (IR1-5):** 2017: 1; 2019: 69; 2022: 0; 2023: 39; 2024: 1. Nessas réplicas, vale a
  junção da estimativa pontual. Com só as réplicas de junção própria, o EP do Δ muda no máximo 0,3 p.p. (2019:
  2,23 → 1,92). Em M1, nenhuma réplica ficou sem junção.

## 2. Validação (ii) — passa (Desvio IR1-4)

AC 2023, renda total dos adultos (M1), S0, com as declarações conjuntas divididas pelo casal, como faz a SPE.

| Teste | IR1 | SPE corrigido | Passa |
|---|---|---|---|
| Média anual | R$ 38.764 | R$ 39.100 (±5%) | sim |
| Mediana anual | R$ 17.574 | R$ 18.000 (±5%) | sim |
| % brancos no centil 99 | 77,8 | 79,8 [76,5; 82,7] | sim |
| % brancos no centil 100 | 78,4 | 78,6 [73,7; 82,8] | sim |

Com a correção, o 1% mais rico passa de 12,8% para 28,2% da renda em 2023, e de 12,8%–14,0% para 22,8%–28,2%
nos outros anos.

## 3. Hiato corrigido, S0 (principal), e decisão pré-registrada

Hiato % = (média dos brancos ÷ média dos negros − 1) × 100. A decisão segue a ficha e o IR1-3: "mexe" se q < 0,05
e |Δ| ≥ 2 p.p. no nível ou ≥ 1 p.p. na variação. FDR (BH) sobre 12 testes.

| Medida | Ano | Sem correção | Corrigido | Δ (p.p.) | IC95% do Δ | Decisão |
|---|---|---|---|---|---|---|
| M1 renda total | 2017 | 93,8 | 140,7 | +46,9 | [35,1; 58,8] | mexe |
| | 2019 | 87,0 | 135,2 | +48,2 | [40,9; 55,5] | mexe |
| | 2022 | 72,2 | 106,8 | +34,7 | [25,3; 44,0] | mexe |
| | 2023 | 71,0 | 128,3 | +57,3 | [43,5; 71,2] | mexe |
| | 2024 | 70,9 | 107,5 | +36,6 | [25,0; 48,1] | mexe |
| | queda 2017→2024 | 22,9 | 33,3 | +10,4 | [−5,8; 26,6] | **inconclusivo** |
| M2 trabalho | 2017 | 81,1 | 93,0 | +11,9 | [6,4; 17,4] | mexe |
| | 2019 | 73,4 | 85,1 | +11,7 | [7,3; 16,1] | mexe |
| | 2022 | 64,1 | 73,3 | +9,2 | [6,1; 12,3] | mexe |
| | 2023 | 64,2 | 70,9 | +6,7 | [3,5; 9,9] | mexe |
| | 2024 | 65,6 | 71,6 | +6,0 | [3,5; 8,6] | mexe |
| | queda 2017→2024 | 15,5 | 21,4 | +5,9 | [−0,1; 11,9] | **inconclusivo** |

Em 2020 e 2021, que são sensibilidade, M1 tem Δ de +45,8 e +53,9, e M2 de +4,8 e +7,2.

## 4. Raça suposta para o topo que falta (S1 = todos brancos, S2 = todos negros)

| M1 | 2017 | 2019 | 2022 | 2023 | 2024 | queda 2017→2024 |
|---|---|---|---|---|---|---|
| Δ S0 | +46,9 | +48,2 | +34,7 | +57,3 | +36,6 | +10,4 |
| Δ S1 | +52,0 | +55,8 | +42,0 | +74,9 | +50,1 | +1,9 |
| Δ S2 | +4,5 | −4,7 | −0,4 | **−24,3** | **−10,2** | +14,8 |

Em M2, S1 dá de +7,8 a +12,5 e S2 de −0,8 a +7,3.

## 5. Sensibilidades (S0, estimativa pontual)

| Variante | Δ M1, 2017 a 2024 | Δ M1 da queda | Δ M2, 2017 a 2024 | Δ M2 da queda |
|---|---|---|---|---|
| Principal | +34,7 a +57,3 | +10,4 | +6,0 a +11,9 | +5,9 |
| Junção fixa em P90 | +38,5 a +57,9 | +9,7 | +7,0 a +15,5 | +8,1 |
| Junção fixa em P95 | +38,4 a +57,9 | +9,0 | +7,9 a +15,3 | +7,4 |
| Interpolação linear | +35,2 a +58,4 | +10,1 | +6,3 a +12,4 | +6,1 |
| Sem replace | +24,0 a +34,7 | +10,7 | +4,3 a +10,7 | +6,4 |
| Dependentes divididos | +20,1 a +40,6 | −2,0 | sem junção (θ < 1 no topo) | — |
| Conjuntas divididas (2023–24) | +54,5 / +34,2 | — | +5,1 / +3,5 | — |

## 6. Hipóteses da ficha (§7–8)

- **H1, "o topo esconde hiato": confirmada.** Em S0, Δ ≥ 2 p.p. em todos os anos nas duas medidas, de +35 a +57
  p.p. em M1 e de +6 a +12 em M2. Vale em todas as sensibilidades com junção, inclusive sem replace.
- **H2, "o topo muda a tendência": não confirmada, inconclusiva.** A queda 2017→2024 fica maior com a correção
  (+10,4 p.p. em M1, de 22,9 para 33,3), mas o IC vai de −5,8 a +26,6. Pela regra do IR1-3, é inconclusivo, não
  "não mexe". As sensibilidades vão de +9,0 a +10,7, com exceção de dependentes divididos (−2,0).
- **H3, "a correção não mexe": refutada** no nível.
- **H4, "tudo depende da raça suposta": confirmada no nível de M1 e refutada na variação.** Com o topo sintético
  todo negro (S2), o Δ fica negativo em 2019, 2022, 2023 e 2024 (−24,3 em 2023). A tendência tem o mesmo sinal
  em S1 e S2 (+1,9 e +14,8).

## 7. Comparação externa e pontos de atenção

- **Médias por raça da SPE para 2023**, deixadas fora da validação: brancos R$ 54,8 mil; pardos R$ 26,2 mil e
  pretos R$ 26,6 mil, ou R$ 26,3 mil para os negros ponderados pela população da Tabela 4 da SPE. O hiato
  implícito é de cerca de **108%**. O IR1 dá 128,3% (S0), 125,5% (conjuntas divididas) e 101,6% (sem replace).
  A SPE fica, portanto, entre a versão com e a versão sem as observações sintéticas. Hipótese a checar na F4: no
  `bfmcorr`, o replace dá as rendas do IR às observações da própria PNADC, por posto, mantendo a raça delas. Aqui,
  o topo acima do máximo da PNADC entra como observação nova, com a raça de S0. Isso pode mudar a massa de
  renda atribuída a cada grupo. Por enquanto, a diferença fica **não explicada**.
- **O replace pesa muito.** Ele é de 0,001% a 0,03% dos adultos, mas responde por um quarto a metade do Δ de M1 (2017: 26%; 2023: 47%).
  O resultado de nível depende da raça de pouquíssimas pessoas que a PNADC não vê (H4).
- **A junção alta (P99,2–P99,8)** é a regra pré-registrada aplicada aos dados. Fixar a junção em P90 ou P95 muda
  pouco o Δ (+1 a +4 p.p.), porque θ oscila em torno de 1 abaixo do topo (mediana por faixa de 0,92 a 1,26); é
  essa oscilação que empurra a junção endógena para o fim da distribuição.
- **Dependentes divididos:** os dependentes são, na maioria, crianças, e dividir a renda com eles tira o IR de
  cima da PNADC até no topo de M2. A ficha previa essa sensibilidade, mas ela não é uma unidade plausível para
  renda de adultos.

## 8. Próximo (F4, só com aprovação)

Seção 10 (resultados) e 11 (afirmações permitidas) da ficha; investigar a diferença com a SPE (replace por posto ×
sintéticos) como sensibilidade declarada; S3 só se o Felipe trouxer o painel de raça da Receita.
