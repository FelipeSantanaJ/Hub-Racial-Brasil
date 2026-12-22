# Ficha de pesquisa — `B5` · Quanto da variação do hiato é ciclo e quanto é tendência?

| Campo | Valor |
|---|---|
| ID no plano | `B5` (`docs/PLANO_DE_ANALISE.md`, Bloco B) |
| Onda | 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-10-13 / 2026-10-13 |
| Estado de publicação | **Aprovado com ressalvas** (aprovado pelo Felipe em 13/10/2026) |
| PR | `onda2/b-c` |

> Seções 1–9 escritas **antes** de rodar (13/10/2026).

## 1. Pergunta

O hiato racial sobe ou desce com o ciclo econômico (medido pela taxa de desocupação), depois de descontar a
tendência? A resposta é diferente para quem trabalha (P1) e para todos os adultos (P4)?

## 2. Tipo

`D`. Associação entre duas séries; a taxa de desocupação é um indicador de ciclo, não uma causa isolável.

## 3. Estimando

c em hiato_t = α + β·t + c·desocupação_t + δ·pandemia_t + sazonalidade + e_t, em p.p. de hiato por p.p. de
desocupação; séries P1 e P4, Branca × Negra (total, homens, mulheres). Desocupação = desocupados ÷ força de
trabalho, 14+ (definição do IBGE), calculada dos microdados por trimestre. Também: variância da série explicada por
tendência vs. por ciclo (R² parciais).

## 4. População

P1 e P4 (Bloco T), como no S1.

## 5. Método

- **Estimador:** OLS sobre as séries publicadas (`sensibilidade_hiato_populacao`) + taxa de desocupação.
- **Incerteza:** EWC (ν = 5), Newey-West e GLS AR(1) ao lado; "associação confiável" só se os três concordam.
- **FDR:** família = as 6 séries (P1, P4 × total/homens/mulheres), BH sobre o p de c.

## 6. Dados

PNAD Contínua trimestral v2 (desocupação: `VD4001`, `VD4002`, `V1028`); tabelas do S1.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **P4 contracíclico:** na crise, pessoas negras perdem mais ocupação e o hiato entre todos os adultos sobe | c > 0 em P4 |
| H2 | **P1 pró-cíclico por seleção:** na crise saem de P1 os de menor renda (mais negros), e o hiato entre ocupados cai | c < 0 em P1 |
| H3 | **Sem ciclo:** o hiato é tendência + ruído | c com IC incluindo zero nas duas |

## 8. O que refutaria

- H1 é refutada se c em P4 (total) tiver IC EWC incluindo zero ou for negativo.
- H2 é refutada se c em P1 for ≥ 0 com IC excluindo zero.

## 9. Armadilhas

- Desocupação e hiato podem ter tendências comuns (ambos caem depois de 2021): sem o termo de tendência a associação
  seria espúria; com ele, o ciclo é identificado só pelos desvios.
- Pandemia: desocupação e coleta mudaram juntas; a dummy separa só o nível.
- 58 pontos: poder baixo para o termo de ciclo (reportar EMD).

## 10. Resultados

`b5_ciclo_tendencia.parquet` (+ `b5_taxa_desocupacao.parquet`). Coeficiente da desocupação em p.p. de hiato por p.p.
de desocupação, com tendência, dummy 2020–21 e trimestre (IC 95% EWC):

| População | Comparação | Coeficiente | Confiável (3 métodos)? | R² sem desocupação → com |
|---|---|---|---|---|
| P1 | Branca × Negra | +0,60 (0,20 a 1,00) | não (GLS AR(1) inclui zero) | 0,61 → 0,71 |
| P1 | mulheres | +0,56 (0,19 a 0,93) | não | 0,42 → 0,55 |
| P4 | Branca × Negra | **+1,58 (1,06 a 2,11)** | sim | 0,43 → 0,75 |
| P4 | homens | +1,62 (0,89 a 2,35) | sim | 0,51 → 0,76 |
| P4 | mulheres | +1,41 (0,97 a 1,85) | sim | 0,41 → 0,68 |

**Leitura das hipóteses.** H1 confirmada: entre todos os adultos, cada ponto de desocupação a mais está associado a
+1,6 p.p. no hiato (contracíclico). H2 refutada: em P1 o sinal também é positivo (não há queda do hiato por seleção na
crise); a associação não passa no critério dos três métodos. H3 refutada para P4. Desocupação e tendência juntas
explicam 75% da variância de P4; sem a desocupação, 43%.

**Atualização T3 (18/12/2026; desenho na §14, commit 98c23a2).** `docs/auditoria/b5_t3_desenho.csv` e
`b5_t3_canais.csv` (`src/auditoria/b5_t3_desenho.py`). Conferências: B5-1, B5-2 e B5-4 com diferença ≤ 1e-12; B5-3
(D2 ÷ D) de 1,00 a 1,01. O erro de desenho (covariância entre trimestres e erro na
desocupação) é maior que o da EWC nas 6 séries, e o IC conservador passa a ser o de desenho:

| População | Comparação | Coeficiente | IC EWC (§10) | IC conservador | EP desenho ÷ EP EWC | EMD conservador | p BH conservador | Confiável (4 critérios)? |
|---|---|---|---|---|---|---|---|---|
| P1 | Branca × Negra | +0,60 | 0,20 a 1,00 | −0,10 a 1,30 | 2,3 | 1,00 | 0,137 | não |
| P1 | homens | +0,56 | 0,08 a 1,05 | −0,23 a 1,36 | 2,1 | 1,14 | 0,165 | não |
| P1 | mulheres | +0,56 | 0,19 a 0,93 | −0,14 a 1,26 | 2,5 | 0,99 | 0,137 | não |
| P4 | Branca × Negra | +1,58 | 1,06 a 2,11 | 0,78 a 2,39 | 2,0 | 1,15 | 0,003 | sim |
| P4 | homens | +1,62 | 0,89 a 2,35 | 0,74 a 2,49 | 1,6 | 1,25 | 0,005 | sim |
| P4 | mulheres | +1,41 | 0,97 a 1,84 | 0,53 a 2,28 | 2,6 | 1,25 | 0,005 | sim |

Atenuação pelo erro na desocupação: λ = 0,998 (acima de 0,9: sem correção). Canais em P4 (EP de desenho):

| Comparação | L4 (P4, log-pontos ×100) | LE (inserção em P1) | L1 (renda em P1) | Fração do emprego |
|---|---|---|---|---|
| Branca × Negra | 0,87 (EP 0,22) | 0,52 (EP 0,05) | 0,35 (EP 0,21) | 60% |
| homens | 0,89 (EP 0,24) | 0,56 (EP 0,05) | 0,32 (EP 0,23) | 64% |
| mulheres | 0,76 (EP 0,24) | 0,43 (EP 0,07) | 0,33 (EP 0,21) | 56% |

**Leitura das hipóteses após a T3.** H1 mantida: em P4 a associação exclui zero nos 4 critérios. Em P1 o IC
conservador inclui zero nas 3 séries: sem associação detectada (EMD conservador 1,0). Pelo critério da §8, H2
deixa de ser refutada (o IC passa a incluir zero), mas o sinal pontual segue positivo e não a apoia. Pela regra da §14.4 (fração do emprego entre 1/3 e 2/3), os dois canais contribuem; a parte da
renda (L1), sozinha, não é distinguível de zero, e a do emprego (LE) é.

## 11. Afirmações permitidas

- "Quando o desemprego sobe 1 ponto, o hiato de renda do trabalho entre todos os adultos brancos e negros sobe cerca
  de 1,6 ponto (IC 95%: 0,8 a 2,4), descontada a tendência, com o erro amostral entre trimestres incluído. Na
  decomposição em log, cerca de 60% dessa associação vem da diferença de ocupação entre os grupos, e o resto da renda
  de quem segue ocupado."
- Registro: até 17/12/2026 a frase citava o IC só da EWC (1,1 a 2,1); trocada pela T3 (§14). Em 22/12/2026
  (revisão independente, achado 8) entrou "na decomposição em log": o 1,6 é do hiato em %, e a fração de 60% vem da
  decomposição em log (`b5_t3_canais.csv`, LE/L4), regra 5 do MESTRE.

## 12. Afirmações proibidas

- "O desemprego causa o hiato."

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-10-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-10-13 | Felipe Santana | aprovada com ressalvas |
| 2026-12-17 | Claude Code | §14: adendo de desenho T3 (antes de rodar) |
| 2026-12-18 | Claude Code | §10 atualização T3 e §11 com o IC conservador e os canais (aprovado pelo Felipe) |

## 14. Adendo de desenho T3 (17/12/2026), escrito antes de rodar

Origem: revisão independente de 17/12 (`docs/auditoria/revisao_independente_1712.md`), achados 4 e 5. O IC da §10
usa só a EWC, que trata o hiato e a desocupação como séries sem erro. As duas saem da mesma amostra e das mesmas UPAs
repetidas entre trimestres. Além disso, o hiato P4 contém a taxa de ocupação, e a ligação com a desocupação é em
parte mecânica. Este adendo fixa o cálculo e a regra de decisão **antes** de qualquer número novo. O estimando, as
6 séries e a estimativa pontual da §10 não mudam.

**14.1 O que muda no erro.** c = e_k'(X'X)⁻¹X'y, com y = H_t (hiato) e a coluna k = U_t (desocupação). As duas são
estimativas amostrais: c é não linear nos dados, e o erro de U_t também atenua c (erro na variável).

**Método D (Taylor conjunta).** Derivadas de c em cada trimestre: ∂c/∂H_t = a_t (linha k de (X'X)⁻¹X') e
∂c/∂U_t = g_t = [(X'X)⁻¹]_kk·ê_t − a_t·c (ê = resíduo do MQO). Variável linearizada por UPA, somada nos 58 trimestres:
z_u = Σ_t (a_t·z^H_{u,t} + g_t·z^U_{u,t}). z^H é o da Fase R (`faseR_f1_tendencia.z_upa`); em P4, W conta todos os
adultos de 18+ e S só a renda de quem está em P1. z^U = 100·(D_u − U_t·F_u)/F_t, com D os desocupados e F a força de
trabalho, de 14+. Homens e mulheres usam a mesma fórmula, restrita ao sexo. A variância é com reposição dentro do
`Estrato`, como na Fase R (a).

**Método D2 (Rao–Wu conjunto, código próprio).** Um multiplicador por UPA, o mesmo em todos os trimestres
(`faseR_f1_tendencia.multiplicadores`), B = 1.000, semente 20261127. Em cada réplica recalculam-se H_t (6 séries) e
U_t, e o MQO é reestimado. O D2 capta a não linearidade e o erro na variável sem depender da derivada.

**14.2 Conferências (critérios fixados aqui).**

| # | Comparação | Critério | Se falhar |
|---|---|---|---|
| B5-1 | H_t do microdado × `sensibilidade_hiato_populacao` (58 trimestres, 6 séries) e U_t × `b5_taxa_desocupacao` | ≤ 1e-6 | parar: não é a mesma série |
| B5-2 | c recalculado × `b5_ciclo_tendencia` | ≤ 1e-9 | parar |
| B5-3 | EP_D2 ÷ EP_D, nas 6 séries | razão em [0,9; 1,1] | declarar; usar o maior |
| B5-4 | Identidade 1 + H4/100 = (e_B/e_N)·(1 + H1/100), com e = fração dos adultos em P1, por trimestre | ≤ 1e-9 | declarar o resíduo na 14.4 |

**14.3 Regra para o texto público** (§11, README e deck), por série, com EP_des = maior entre D e D2:

- IC conservador = c ± max(t_{0,975;ν}·EP_EWC; 1,96·EP_des); EMD conservador = max(EMD_EWC; (1,96 + 0,8416)·EP_des).
  O p de cada série é o maior entre o da EWC e o de desenho, e o BH das 6 séries é refeito com ele.
- "Associação confiável" passa a exigir 4 critérios: os 3 da §5 e o IC de desenho excluindo zero.
- P4 total (frase do README):
  - se 1,96·EP_des ≤ t·EP_EWC, o IC fica e o README ganha a frase de que o erro amostral, com covariância entre
    trimestres e erro na desocupação, foi medido e é menor que o da EWC;
  - se o IC conservador for mais largo e excluir zero, o README cita o IC conservador (números do script);
  - se incluir zero, a frase vira "sem associação detectada (EMD = X)", a §11 sai e H1 passa a "não confirmada".
- **Atenuação.** Razão de confiabilidade λ = 1 − média_t(var_des(U_t)) ÷ var(U_t residualizada nos demais
  regressores). Se λ < 0,9, a ficha reporta c/λ como sensibilidade. Se λ < 0,8, o README ganha uma ressalva de
  atenuação. A estimativa principal continua sendo c.

**14.4 Canal do emprego × canal da renda.** Pela B5-4, log(1 + H4/100) = log(e_B/e_N) + log(1 + H1/100). Com os
mesmos regressores, o MQO é linear em y, então o coeficiente da desocupação em L4 é exatamente a soma dos
coeficientes em LE (razão de inserção em P1, a margem extensiva da S1.4) e em L1 (renda de quem está em P1). Os três
coeficientes e seus EP vêm do mesmo D2. Leitura fixada antes de rodar (fração = coef_LE ÷ coef_L4):

- fração ≥ 2/3: "a associação vem sobretudo de quem perde a ocupação, não da renda de quem segue ocupado";
- fração ≤ 1/3: "a associação vem sobretudo da renda de quem segue ocupado";
- no meio: "os dois canais contribuem".

Essa leitura entra na §11 e no README junto com o coeficiente. Ela torna explícito que o P4 depende mecanicamente da
taxa de ocupação.

**14.5 Arquivos (F2).** `src/auditoria/b5_t3_desenho.py` → `docs/auditoria/b5_t3_desenho.csv` (6 séries: c,
EP_EWC, EP_D, EP_D2, IC e EMD conservadores, p, BH, λ, c/λ) e `docs/auditoria/b5_t3_canais.csv` (L4, LE, L1).
Teste em `tests/test_b5_t3.py`: conferências B5-1 a B5-4, soma exata dos canais e regra da 14.3 aplicada ao CSV.
