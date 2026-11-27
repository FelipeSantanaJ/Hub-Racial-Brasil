# Fase R, roteiro F1 — desenho e critérios fixados ANTES de rodar

Escrito em 27/11/2026, antes de calcular qualquer EP, limite ou queda desta fase. Pedido do Felipe (F1): (a) EP do
coeficiente de tendência por pesos replicados; (b) segundo cálculo independente dos limites LI/LS da C1 (R8.2.0) e do
DFL da EF4.2; (c) pergunta 8 da Fase R (deflator nacional × por UF). Critério geral dado pelo Felipe: razão
réplicas/método em [0,9; 1,1], senão trocar o método ou declarar.

## 0. O que eu já sabia antes de fixar (propriedades do dado, sem resultado)

- Réplicas do IBGE (V1028001–200) extraídas só em 2012T1, 2019T4, 2025T2 e 2026T2.
- **As réplicas são sorteadas de forma independente em cada trimestre** [VERIFICADO, `chk_rep.py` no scratchpad]:
  correlação, entre trimestres, do multiplicador médio da mesma UPA (V1028r/V1028) entre −0,021 e 0,021 nas réplicas
  1, 2 e 50, nos pares 2025T2×2026T2 (3.009 UPAs comuns), 2012T1×2019T4 (2.913) e 2019T4×2025T2 (5.195).
  Consequência: as réplicas validam a variância de cada trimestre, **não a covariância entre trimestres**.
- As UPAs se repetem entre trimestres (rotação) e o `Estrato` da UPA é o mesmo nos dois trimestres em 100% das UPAs
  comuns. Os erros amostrais de H_t são, portanto, correlacionados ao longo da série.
- Série principal (R8.1.3/B1): `hiato_racial.hiato_percentual`, H_t = 100·(M_B/M_N − 1), P1, `VD4016` × deflator
  habitual da UF. Trechos publicados (R8.1.3 §10 E): 2012T1–2020T4 (inclinação +0,05 p.p./ano, IC EWC −0,23 a 0,32,
  ν = 4, "estável") e 2021T4–2026T2 (+0,66, IC −0,12 a 1,44, ν = 2, EMD 0,97 → README "~1 p.p. por ano").
- Um deflator nacional é um escalar por trimestre: dentro do trimestre ele cancela na razão M_B/M_N. Com deflator
  nacional, H_t = H_t nominal (a Fase R registrou 73,73 em 2012T1). [VERIFICADO pela álgebra; confere-se no número]

## (a) Coeficiente de tendência

**Estimando.** b = Σ_t c_t·H_t, com c_t os pesos da inclinação de MQO no trecho (t em anos). A EWC mede a incerteza de
b como parâmetro de série temporal; o que nunca foi medido é a parte **amostral** (de desenho) de b, que inclui a
covariância entre trimestres vinda das UPAs repetidas.

**Método D (principal, novo):** linearização de Taylor **conjunta**: variável linearizada de H_t por pessoa, somada por
UPA ao longo de todos os trimestres do contraste (z_u = Σ_t c_t Σ_{i∈u,t} w_i u_i), variância com reposição dentro
do `Estrato` (n_h/(n_h−1)·Σ(z_u − z̄_h)²). Com um trimestre, é o EP de Taylor usual de H_t.

**Método D2 (segunda implementação, independente):** bootstrap de Rao–Wu **conjunto**: um multiplicador por UPA
(n_h − 1 sorteios com reposição no estrato), o **mesmo** em todos os trimestres; B = 1.000; semente 20261127; código
próprio (sem `bloco_a`).

**Conferências e critérios (fixados aqui):**

| # | Comparação | Critério | Se falhar |
|---|---|---|---|
| A1 | H_t do microdado × `hiato_racial` (58 trimestres) | ≤ 1e-6 p.p. | parar: não é a mesma série |
| A2 | EP_D(H_t) × EP réplicas IBGE nos 4 trimestres | razão em [0,9; 1,1] | declarar; usar o maior dos dois |
| A3 | EP_D2 × EP_D nas 2 inclinações de trecho e no D 2012T1→2026T2 | razão em [0,9; 1,1] | declarar; usar o maior |
| A4 | Covariância entre trimestres | sem réplicas coerentes, não validável por réplicas: **declarada** como validada por D2 (segundo método de desenho), não pelo IBGE | — |

**Regra para o texto público** (B1/R8.1.3 e README), por trecho, com EP_des = maior entre D e D2:

- IC conservador = b ± max(t_{0,975;ν}·EP_EWC; 1,96·EP_des); EMD conservador = max(EMD_EWC; (1,96 + 0,8416)·EP_des).
- Antes (2012T1–2020T4): "estável" **só se** o IC conservador ficar dentro de ±0,5 p.p./ano (margem da R8.1.3 §8).
  Se sair, a frase vira "sem tendência detectada (EMD = X)" no README e na ficha, como manda a regra 8.
- Depois (2021T4–2026T2): o "~1 p.p. por ano" do README passa a sair do EMD conservador; fica "~1" se o EMD
  conservador estiver em [0,75; 1,25), senão o README cita o valor com uma casa.
- Se EP_des ≤ EP_EWC nos dois trechos, a EWC fica, e o README ganha a frase de que o erro amostral (com covariância
  entre trimestres) foi medido e é menor que o da EWC.

## (b) Segundo cálculo: C1 (R8.2.0) e EF4.2

**C1.** Reimplementação do zero (sem importar `r8_f2_*`, `bloco_a`, `bloco_s`): microdado por SQL próprio; P10/P90 por
célula raça × sexo × idade (18–29, 30–39, 40–49, 50–59, 60+) × instrução em 4 (VD3004 1–2, 3–4, 5–6, 7) × UF, com
colapso UF → região → Brasil (< 30 respondentes) e, sem célula, o quantil do grupo; contrafactual de reclassificação
pela fórmula da ficha; grade de t e ρ lidas das mesmas tabelas da R8.2.4; c de Imbens–Manski por bisseção própria.
EP de cada limite pelos **pesos replicados do IBGE** (2012T1 e 2026T2), P10/P90 fixos nas réplicas (mesma
simplificação da ficha); para os limites com V1027, réplica = V1027·V1028_r/V1028 (aproximação, declarada).
Cenário (f) (4 trimestres somados) só pontual: não há réplicas nos trimestres da janela.

| # | Critério | Se falhar |
|---|---|---|
| B1 | H_L, H_U, D_L, D_U de todos os cenários a ≤ 1e-6 p.p. do `r8_f2_c1.csv` | número do README sem segundo cálculo sai do texto público |
| B2 | ep_D_L e ep_D_U: razão réplicas/Rao–Wu em [0,9; 1,1] | declarar na ficha |
| B3 | LI e LS da REGRA com o EP das réplicas iguais aos do README com 1 casa (3,1 e 17,2) e degrau_com_IC igual em todos os cenários | README passa a citar o mais conservador (LI menor, LS maior); troca de degrau vai ao Felipe |

**EF4.2.** O README não cita número da EF4.2 (confere-se por teste). Segundo cálculo mesmo assim, em
`faseR_f1_ef42.py`: amostra reconstruída por SQL próprio a partir da ficha (Visita 5, corresidentes `V2005`
04/05/06, origem = maior `VD3004` de responsável/cônjuge, décimo da renda per capita sem o jovem com limiares dos
não-filhos, UF, situação, área, idade, sexo), logit por Newton próprio, Δ_DFL, R = Δ_DFL/Δ0, MQO por equações normais
e EP CR1 próprio; **EP do DFL por linearização** (função de influência com a etapa do logit; Estrato/UPA), método
distinto do Rao–Wu publicado.

| # | Critério | Se falhar |
|---|---|---|
| E1 | n, Δ_DFL, R e MQO a ≤ 1e-9 (proporção) | declarar na ficha EF4 |
| E2 | EP do MQO (CR1) a ≤ 1e-6 | declarar |
| E3 | razão EP linearização/Rao–Wu do DFL em [0,9; 1,1] | declarar; ficha cita o maior |

## (c) Pergunta 8: deflator nacional

D_nac = H^nom_2012T1 − H^nom_2026T2 (e a queda de 2021, 2020T3→2021T4), ao lado de D_UF. EP da diferença pareada
D_nac − D_UF: réplicas do IBGE (2012T1, 2026T2) e método D (2020T3, 2021T4). Conferência numérica de que um deflator
nacional qualquer dá H^nom (≤ 1e-9).

- **Muda** se |D_nac − D_UF| ≥ 1 p.p. **ou** |D_nac − D_UF|/EP ≥ 1,96, na queda de ponta a ponta ou na de 2021.
- Muda → frase no README ("com deflator nacional, a queda é X") e em LIMITACOES; não muda → só LIMITACOES e ficha.

## Saídas

`src/auditoria/faseR_f1_tendencia.py`, `faseR_f1_c1.py`, `faseR_f1_ef42.py`, `faseR_f1_deflator.py` → CSVs
`docs/auditoria/faseR_f1_*.csv`; relatório `docs/auditoria/faseR_f1.md` gerado por `faseR_f1_relatorio.py`; testes em
`tests/test_readme_faseR.py`.
