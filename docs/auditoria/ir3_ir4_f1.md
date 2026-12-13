# IR3 e IR4 — F1: as validações falham (diagnóstico e desvios propostos)

Data: 11/12/2026. Script: `src/auditoria/ir3_ir4_topo.py --so-validacao` (só a estimativa pontual, sem bootstrap).
Saída: `ir3_ir4_validacao.csv`. **Nenhum número por raça foi calculado para leitura**: as duas validações são trava
das fichas (§8) e falharam. Visto nos diagnósticos, só do IRPF: a fração de capital por colchete (abaixo).

## IR3 — IR total reconstruído × Tabela IV (tolerância ±1%): falha

| AC | 2017 | 2019 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| Reconstruído ÷ Tabela − 1 | −6,9% | −8,3% | −12,1% | −6,4% | −10,6% |

**Causa: falta renda na PNADC, não alíquota.** Por faixa de posto (2017 / 2023), a razão imposto PNADC ÷ IR acompanha
a razão de renda:

| Posto | Imposto | Renda (RB3) |
|---|---|---|
| P90–P99 | 0,945 / 0,935 | 0,935 / 0,926 |
| P99 até a junção | 0,699 / 0,784 | 0,699 / 0,781 |
| acima da junção | 0,995 / 0,969 | 0,967 / 0,969 |

A correção do IR1 só ajusta a PNADC acima da junção (P99,2–P99,8). Entre P90 e a junção, a PNADC tem de 6% a 30% menos
renda que o IR na mesma posição. Parte disso é conceito: a RB3 inclui renda de capital e exclusiva, que a PNADC quase não
capta. Aplicada a essa renda, a alíquota certa gera menos imposto. A meta de ±1% supunha que a PNADC corrigida
reproduzisse a renda do IR em toda a faixa dos declarantes, e o método não faz isso.

**Desvio IR3-1 (proposto).**
- (a) **[recomendo]** Trocar a validação por: a alíquota efetiva agregada dos declarantes reconstruída (Σ imposto ÷ Σ
  renda acima do posto de entrada do IRPF) bate com a da Tabela IV (Σ Imposto Devido ÷ Σ RB3), tolerância ±0,5 p.p.
  Isso testa o que o IR3 mede, uma razão. A falta de imposto em nível (6% a 12%) vai na ressalva.
- (b) Parar o IR3.

## IR4 — soma das partes da RB3 × RB3 por colchete (±2%): falha

- **Colchetes de baixo:** nos primeiros centis, a RB3 é quase zero (c3 = R$ 270) e a razão explode (até 10⁸ %).
  O teste "em cada colchete com RB3 > 0" não tem sentido ali.
- **Do c50 para cima:** em 2017 e 2019, as partes somam de 98,6% a 100% da RB3 (passa). Em 2022, 2023 e 2024, somam de
  103,1% a 114,2% da RB3, com a mesma definição de RB3 escrita na tabela. Alguma coluna passou a incluir algo que a RB3
  não inclui, e com o que está publicado não dá para saber qual.

**Desvio IR4-1 (proposto).**
- (a) **[recomendo]** Fração de capital = capital ÷ **soma das partes** (e não ÷ RB3), consistente nos dois períodos.
  Validação só do c50 para cima: 2017–2019 a ±2% (passa); em 2022–2024, a diferença de 3% a 14% fica declarada.
  Com o denominador antigo, a fração de capital de 2022–2024 subiria de 3% a 14% (em termos relativos). A comparação
  2017 × 2024 (H3) ganha essa ressalva.
- (b) Parar o IR4.

**Já visto (só do IRPF), fração de capital ÷ RB3:** centil 99, de 28% (2017) a 40% (2024); último décimo de milésimo
(dm10), de 70% a 91%.

## Decisão e validação refeita (12/12/2026)

Desvios IR3-1 (a) e IR4-1 (a) aprovados ("aprovado os dois desvios, pode rodar o completo"). Com eles
(`ir3_ir4_validacao.csv`):
- IR3: alíquota agregada dos declarantes reconstruída 6,11% a 6,41% contra 6,40% a 6,68% na Tabela IV; diferença
  de −0,24 a −0,31 p.p. (tolerância ±0,5 p.p.): **passa**. Ressalva: em nível, falta de 6% a 12% do imposto.
- IR4: do c50 para cima, a soma das partes fica a até 1,4% da RB3 em 2017–2019: **passa**. Em 2022–2024 fica até
  14% acima (mediana +3,5%), declarado.

## Resultados (500 réplicas Rao–Wu, IC95%)

Tabelas geradas de `docs/auditoria/ir3_ir4_resultados.csv`. "Hiato" é o do IR1 (renda média dos brancos ÷ dos
negros − 1); o hiato antes do IR em S0 reproduz o IR1 (140,7 / 135,2 / 106,8 / 128,3 / 107,5).

### IR3, S0
| | 2017 | 2019 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| Alíquota efetiva, brancos (%) | 5,2 [5,1; 5,3] | 5,3 [5,2; 5,4] | 5,6 [5,5; 5,7] | 5,4 [5,3; 5,4] | 5,5 [5,4; 5,6] |
| Alíquota efetiva, negros (%) | 2,2 [2,1; 2,4] | 2,5 [2,4; 2,7] | 3,1 [3,0; 3,2] | 3,2 [3,1; 3,4] | 3,2 [3,1; 3,4] |
| Alíquota no 1% mais rico, brancos (%) | 7,9 [7,5; 8,4] | 7,6 [7,5; 7,7] | 7,3 [7,1; 7,5] | 5,6 [5,5; 5,7] | 6,3 [6,1; 6,5] |
| Alíquota no 1% mais rico, negros (%) | 8,8 [7,8; 9,9] | 8,5 [7,7; 9,2] | 7,0 [5,9; 8,1] | 6,5 [5,6; 7,3] | 6,4 [5,7; 7,0] |
| Hiato antes do IR (%) | 140,7 [124,0; 157,5] | 135,2 [124,6; 145,8] | 106,8 [95,3; 118,4] | 128,3 [111,7; 145,0] | 107,5 [92,9; 122,1] |
| Hiato depois do IR (%) | 133,5 [117,5; 149,5] | 128,5 [118,6; 138,4] | 101,5 [90,3; 112,6] | 123,3 [107,1; 139,5] | 102,6 [88,5; 116,7] |
| Δ do IR no hiato (p.p.) | −7,3 [−8,2; −6,4] | −6,7 [−7,4; −6,0] | −5,4 [−5,9; −4,8] | −5,0 [−5,6; −4,4] | −4,9 [−5,5; −4,3] |
| Contrafactual H2: t do P99 no topo (p.p. a mais) | −2,4 [−3,4; −1,4] | −2,7 [−3,2; −2,2] | −1,6 [−2,3; −0,8] | −3,6 [−4,7; −2,4] | −2,2 [−3,0; −1,3] |

### IR4, S0
| | 2017 | 2019 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| Δ capital (p.p.) | 27,7 [18,6; 36,9] | 30,1 [24,9; 35,4] | 21,8 [14,3; 29,3] | 37,6 [27,4; 47,9] | 26,4 [17,2; 35,5] |
| Fração do Δ do IR1 que é capital (%) | 59,1 [51,5; 66,7] | 62,5 [58,1; 66,9] | 62,8 [55,3; 70,3] | 65,7 [61,9; 69,4] | 72,1 [67,4; 76,7] |
| Δ capital, sócio ME/EPP como trabalho (p.p.) | 24,5 [16,0; 33,1] | 26,7 [22,1; 31,3] | 18,0 [10,9; 25,0] | 32,8 [23,3; 42,3] | 22,6 [14,6; 30,6] |
| Fração, sócio ME/EPP como trabalho (%) | 52,3 [44,0; 60,5] | 55,3 [50,8; 59,9] | 51,9 [42,2; 61,6] | 57,3 [52,9; 61,6] | 61,8 [55,6; 68,1] |

### S1 e S2

S1:
| | 2017 | 2019 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| Δ do IR no hiato (p.p.) | −7,4 [−8,3; −6,5] | −6,8 [−7,5; −6,1] | −5,4 [−6,0; −4,8] | −5,0 [−5,6; −4,3] | −4,9 [−5,5; −4,3] |
| Δ capital (p.p.) | 31,3 [23,1; 39,5] | 35,8 [32,4; 39,1] | 27,7 [21,0; 34,3] | 50,9 [46,0; 55,7] | 37,2 [30,9; 43,5] |
| Fração capital (%) | 60,2 [53,7; 66,7] | 64,1 [60,5; 67,7] | 65,9 [60,2; 71,6] | 67,9 [65,6; 70,2] | 74,3 [70,9; 77,7] |

S2:
| | 2017 | 2019 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| Δ do IR no hiato (p.p.) | −6,3 [−7,0; −5,6] | −5,7 [−6,2; −5,2] | −5,1 [−5,6; −4,7] | −4,9 [−5,3; −4,5] | −4,7 [−5,2; −4,2] |
| Δ capital (p.p.) | −1,1 [−7,6; 5,5] | −7,5 [−10,3; −4,8] | −5,8 [−10,6; −1,0] | −19,2 [−21,5; −16,9] | −9,9 [−14,6; −5,1] |
| Fração capital (%) | −23,6 [−4114,4; 4067,1] | 159,2 [−5407,6; 5726,1] | 1367,9 [−4370,3; 7106,0] | 79,0 [71,9; 86,1] | 96,4 [−1183,6; 1376,4] |

2024−2017: S0 13,0 [4,2; 21,7]; S1 14,1 [6,9; 21,3]; S2 120,0 [−4165,7; 4405,8]


Leitura das tabelas de S2: no S2 o Δ do IR1 é quase zero ou negativo, então a fração do capital não tem
denominador estável e não é lida; vale só o Δ capital, que é negativo (o capital do topo, todo negro em S2, puxa o
hiato para baixo).

Sensibilidades (`ir3_ir4_sensibilidades.csv`): curvas em degrau em vez de interpoladas mudam as alíquotas em até
0,03 p.p. e o Δ do IR em até 0,04 p.p. Sem a correção do IR1, o Δ do IR no hiato é de −3,9 a −4,9 p.p.

## Hipóteses

**IR3**
- **H1 (IR progressivo na média): confirmada.** A alíquota dos negros fica de 2,2% a 3,2%, contra 5,2% a 5,6% para
  os brancos. O IR reduz o hiato em 4,9 a 7,3 p.p. ("mexe" em todos os anos, q < 0,001), em S0, S1 e S2.
- **H2 (topo regressivo come a progressividade): parcial.** A alíquota no 1% mais rico (5,6% a 7,9% nos brancos) é
  maior que a média, mas cai no topo, e de 2017 a 2023 cai mais. Pôr a alíquota do P99 em todo o topo reduziria o
  hiato em mais 1,6 a 3,6 p.p. O IC fica todo além de 2 p.p. em 2019 e 2023. Em 2017, 2022 e 2024 o IC cruza
  2 p.p.: inconclusivo.
- **H3 (o IR quase não mexe): refutada** (todos os anos "mexe").

**IR4**
- **H1 (o hiato escondido é capital): confirmada em S0 e S1.** A fração do Δ do IR1 que é renda de capital vai de
  59% (2017) a 72% (2024), com o IC acima de 50% em todos os anos. Com renda de sócio de ME/EPP contada como
  trabalho, fica entre 52% e 62%, e o IC cruza 50% em 2017 e 2022.
- **H2 (é trabalho bem pago): refutada** em S0 e S1.
- **H3 (muda no tempo): inconclusiva.** 2024 − 2017 = +13,0 p.p. [4,2; 21,7]: o IC não fica dentro de ±15 nem a
  estimativa chega a 15. A mudança de 2022–2024 nas partes da RB3 pesa nessa comparação.

## Ressalvas

- Alíquota e composição são do colchete de renda, não da pessoa: brancos e negros com a mesma renda recebem o mesmo
  t e o mesmo c.
- Só IRPF; sem impostos indiretos nem tributação na empresa.
- IR3: em nível, o imposto reconstruído fica de 6% a 12% abaixo do da Receita (renda da PNADC entre P90 e a junção).
- IR4: denominador = soma das partes; em 2022–2024 as partes passam a RB3 sem explicação publicada.
- Tudo depende de S (raça do topo que falta), como no IR1; em S2 a fração do capital não é definida.

## Próximo

Aprovação dos resultados e das §10–§11 das fichas do IR3 e do IR4.
