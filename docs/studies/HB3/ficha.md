# Ficha de pesquisa — `HB3` · Condição física do domicílio e riqueza imobiliária (POF 2017–18), sem dupla contagem

| Campo | Valor |
|---|---|
| ID no plano | `HB3` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Habitação) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Parte da H3.4 (razão Branca ÷ Negra da riqueza imobiliária
> por pessoa: 2,03 com *cap rate* uniforme; envelope 1,91–2,34) e da R8.3.6 (Fase 3). Variáveis de características do
> domicílio da POF [fixadas na §13 pelo dicionário, antes de rodar].

## 1. Pergunta

Quanto da diferença Branca × Negra no valor da moradia própria (H3.4) acompanha as condições físicas e de saneamento
do domicílio (as mesmas dimensões de HB2) e a localização, e quanto fica entre domicílios de condições iguais?

## 2. Tipo

`C`. Decomposição contábil. Condição física e localização são mediadoras (regra 4).

## 3. Estimando

- Domicílios com moradia própria quitada (como H3.4), POF 2017–18, raça da pessoa de referência; valor = aluguel
  estimado mensal declarado, como na H3.4 (condição de ocupação `V0217` = 1).
- **Duas escalas (regra 5), lado a lado:**
  - **PPML:** E[valor | X] = exp(Xβ), com X = água de rede, esgoto adequado, banheiro, paredes, cômodos, dormitórios,
    UF × situação. Razão contrafactual: média prevista dos domicílios negros com o β e a distribuição de X dos brancos.
  - **log-OLS:** ln(valor) com o mesmo X; hiato em log-pontos.
- **R = parte que fica entre domicílios de X igual ÷ hiato bruto** (Oaxaca–Blinder com coeficientes dos brancos; PPML:
  na razão das médias aritméticas; log: na média geométrica). 1 − R = parte "associada a" X.
- **Dupla contagem:** a ficha produz a regra de leitura de HB2 + H3.4: os dois hiatos falam do **mesmo ativo**; nenhuma
  peça soma "precariedade" e "riqueza imobiliária" como desvantagens independentes.

## 4. População

Domicílios da POF 2017–18 com moradia própria quitada e aluguel estimado > 0, pessoa de referência Branca ou Negra
(Indígena só descritivo). Sensibilidade: incluindo "própria, ainda pagando" (como H3.4).

## 5. Método

- **Incerteza:** linearização de Taylor com estrato e UPA da POF (como H3.4); R por delta e, como segunda conta, bootstrap
  Rao–Wu (500 réplicas).
- **Regra (pré-fixada, nas duas escalas):** "**a maior parte acompanha as condições e a localização**" se o IC 95% de R
  ficar abaixo de 0,5; "**a maior parte fica entre domicílios de condições iguais**" se acima de 0,5; senão
  "indeterminado". Se as duas escalas discordarem, a frase usa as duas.
- **Família de testes (FDR):** 2 regras (PPML, log), BH a 5%.
- **EMD:** 2,80 × EP de R.
- **Supressão:** n_kish ≥ 30 nas células publicadas.
- **Verificação independente:** ≥ 5 números (hiato bruto nas duas escalas; R nas duas escalas; razão Branca ÷ Negra da
  H3.4 reproduzida, âncora 1e-9) por segunda implementação (statsmodels GLM Poisson × implementação própria por IRLS;
  OLS por `lstsq`), 1e-9 pontual e 1e-6 EP.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| POF 2017–18 | `DOMICILIO` (características físicas, saneamento [fixado na §13]), aluguel estimado, condição de ocupação, `MORADOR` (cor/raça da pessoa de referência), pesos, estrato, UPA | 2017–18 | `data/raw/externos/pof_2017_18` | público |
| H3.4 | `h34_riqueza_imobiliaria` | — | `data/processed` | — |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | O valor menor das casas de negros acompanha condição física e localização | R < 0,5 |
| H2 | Mesmo com condições e localização iguais, o valor declarado é menor | R > 0,5 |

## 8. O que refutaria

H1 por R com IC acima de 0,5; H2 por R com IC abaixo de 0,5. As duas saídas são possíveis.

## 9. Armadilhas

- **Valor declarado** pelo morador (quanto pagaria de aluguel), com viés onde não há mercado de aluguel (H3.4 §9).
- **Localização em UF × situação** é grossa; vizinhança não observada vai para R.
- **POF 2017–18 × Censo 2022:** anos e fontes diferentes; HB3 não compara níveis entre as duas.
- **Mediadoras** (regra 4): condição física é consequência de renda e história.

## 10. Resultados

<!-- r8f6:hb3:inicio -->
**Rodada em 20/11/2026** (leituras da §13 em 14c0258; código e verificação em ffbc08b, antes de qualquer
resultado; 3092472 corrigiu o formato de `V0306` no parquet, sem zero à esquerda, depois de a trava parar a primeira
execução antes de qualquer número). Gerador: `src/auditoria/r8_f6_hb3.py`.

**Base** [VERIFICADO]: 57.920 domicílios da POF 2017–18; 112 com mais de uma UC
(raça da pessoa de referência da UC 1); 301 com pessoa de referência Amarela fora; nenhum sem pessoa de
referência na UC 1; nenhum X faltante. Réplicas Rao–Wu descartadas: 0.

**Médias por raça da pessoa de referência, própria já paga, aluguel estimado > 0** (descritivo):

|  | Branca | Negra | Preta | Parda | Indígena |
|---|---|---|---|---|---|
| aluguel estimado médio (R$ jan/2018) | 998 | 545 | 560 | 541 | 655 |
| média geométrica (R$ jan/2018) | 710 | 415 | 435 | 410 | 471 |
| água da rede geral (%) | 87,0 | 79,8 | 83,6 | 78,8 | 79,8 |
| esgoto adequado, sobre todos (%) | 69,4 | 50,7 | 59,0 | 48,6 | 51,1 |
| banheiro exclusivo (%) | 99,0 | 95,1 | 95,5 | 95,0 | 93,6 |
| parede alvenaria/taipa com revestimento (%) | 89,3 | 83,6 | 82,8 | 83,8 | 76,9 |
| cômodos (média) | 6,71 | 5,81 | 5,72 | 5,84 | 5,44 |
| dormitórios (média) | 1,85 | 1,90 | 1,91 | 1,90 | 1,78 |
| n (n_kish) | 15.310 (7.287) | 23.794 (11.032) | 4.305 (2.173) | 19.489 (8.863) | 215 (102) |

**Decomposição com coeficientes dos brancos (regra §5; família BH = 2 testes da especificação principal)** [VERIFICADO]:

| especificação | escala | hiato bruto B ÷ N | R [IC 95%] | EP Taylor | EP Rao–Wu | EMD | p_BH (R = 0,5) | regra §5 |
|---|---|---|---|---|---|---|---|---|
| principal: própria já paga | PPML | razão das médias 1,832 (ln 0,605 ± 0,053) | 0,344 [0,295; 0,393] | 0,025 | 0,023 | 0,070 | 0,000 | **a maior parte acompanha as condições e a localização** |
| principal: própria já paga | log-OLS | 0,537 log-pontos ± 0,032 | 0,228 [0,195; 0,262] | 0,017 | 0,017 | 0,048 | 0,000 | **a maior parte acompanha as condições e a localização** |
| sensibilidade: própria, paga ou pagando | PPML | razão das médias 1,794 (ln 0,584 ± 0,049) | 0,354 [0,306; 0,401] | 0,024 | 0,023 | 0,068 | — | **a maior parte acompanha as condições e a localização** |
| sensibilidade: própria, paga ou pagando | log-OLS | 0,524 log-pontos ± 0,032 | 0,239 [0,205; 0,272] | 0,017 | 0,016 | 0,048 | — | **a maior parte acompanha as condições e a localização** |

**Leitura das regras.** Nas duas escalas o IC de R fica abaixo de 0,5 → **"a maior parte acompanha as condições e a
localização"** → **H1 não refutada, H2 refutada**; as escalas concordam e a sensibilidade (paga ou pagando) dá a mesma
classe. PPML (razão das médias aritméticas): o valor médio declarado é 1,83 vezes maior nos
domicílios de referência branca; com o X dos negros e os coeficientes dos brancos, a média prevista dos negros sobe de
R$ 545 para R$ 671, e 34% do hiato em log da razão fica entre domicílios
de X igual. log-OLS (média geométrica): 23%. X inclui tamanho (cômodos, dormitórios), saneamento,
paredes e UF × situação; não foi pré-registrada a partição de 1 − R por bloco, então esta ficha não diz qual bloco pesa
mais. [VERIFICADO: números; INFERIDO: leitura]

**Cadeia de porquês** (regra 10). (1) Por que o valor declarado é menor? Dado: POF; acompanha tamanho, saneamento e
localização (1 − R ≈ 66% PPML). (2) Por que as casas diferem em tamanho e saneamento?
Renda e história de acesso à terra e ao crédito [HIPÓTESE]; HB2 mostra que saneamento varia sobretudo entre lugares. (3)
Por que sobra R entre domicílios de X igual? Vizinhança abaixo de UF × situação, qualidade não medida, ou o próprio valor
declarado [HIPÓTESE]. **Ponto de parada: limite do dado** — a POF pública não tem localização abaixo da UF × situação
nem valor de mercado observado. O resíduo não é discriminação medida nem ausência dela.

Verificação independente (`r8_f6_verif_hb3.csv`): **7 de 7** dentro da tolerância (maior diferença 4.7e-12). Inclui a razão Branca ÷ Negra da H3.4 (2,03) reproduzida por leitura independente.
<!-- r8f6:hb3:fim -->

## 11. Afirmações permitidas

<!-- r8f6:hb3:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("aprovado"; ver seção 14). Texto público só na Fase 8.

1. "Na POF 2017–18, entre moradias próprias já pagas, o aluguel que os moradores estimam para a casa é em média
   1,8 vezes maior quando a pessoa de referência é branca (média aritmética)." Sempre com
   "valor declarado pelo morador" e "domicílios (raça da pessoa de referência)".
2. "Na média aritmética, cerca de 66% dessa diferença acompanha tamanho, saneamento,
   paredes e UF/urbano-rural; o restante aparece entre casas com essas características iguais." Em frase separada, se
   necessário: "Na média geométrica, a parte que acompanha essas características é de cerca de
   77%." Nunca as duas escalas na mesma frase; nunca "explicado por"; condição física e
   localização são mediadoras.
3. **Regra de leitura HB2 + H3.4 (dupla contagem):** precariedade (HB2) e riqueza imobiliária (H3.4) falam do mesmo ativo;
   na média aritmética, cerca de 66% do hiato de valor acompanha as mesmas condições
   físicas e a localização. Nenhuma peça soma as duas como desvantagens independentes; quando aparecerem juntas, dizer "a moradia
   menor e com pior saneamento é também a que vale menos".
4. Indígena só descritivo (n_kish ≈ 102); sem decomposição.
5. Sem comparação de níveis com o Censo 2022 (HB2): fonte e ano diferentes.
<!-- r8f6:hb3:s11:fim -->

## 12. Afirmações proibidas

- Somar o hiato de precariedade (HB2) e o de riqueza imobiliária (H3.4) como duas desvantagens.
- "O mercado imobiliário desvaloriza casas de negros" a partir de R (é resíduo, não discriminação medida).
- "Explicado pelas condições do domicílio".
- Misturar PPML e log na mesma frase.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras e implementação fixadas antes de rodar** (lidos só o `Dicionários de váriaveis.xls` da POF 2017–18, abas Domicílio e Morador, e o código da H3.4 em `bloco_integracao.py`; nenhum valor do microdado). **Layout `DOMICILIO.txt`:** larguras de `DOM_W`/`DOM_N` (H3.4) conferem com o dicionário posição a posição (1–79). **Valor:** Σ `V8000_DEFLA` de `ALUGUEL_ESTIMADO.txt` por domicílio (todas as UCs), como a H3.4; população principal `V0217` = 1 ("próprio – já pago") e valor > 0; sensibilidade `V0217` ∈ {1, 2}. **Raça:** a POF só tem pessoa de referência **da UC** (`V0306` = 01); usa-se a da UC 1 (`NUM_UC` = 1) como pessoa de referência do domicílio; `V0405` 1 Branca, 2 Preta, 4 Parda, 5 Indígena, 3 Amarela (fora); Negra = 2 + 4; domicílio sem `V0306` = 01 na UC 1 fica fora (contado); nº de domicílios com mais de uma UC relatado (só contagem). **Peso/desenho:** `PESO_FINAL`, `ESTRATO_POF`, `COD_UPA` do registro de domicílio. **X (só os listados na §3):** água de rede `V0207` = 1; esgoto adequado `V0212` = 1 ("rede geral, rede pluvial ou fossa ligada à rede") **sobre todos**, branco (sem banheiro, sanitário nem buraco) = 0, como o Desvio 62 (b); banheiro exclusivo `V02111` ≥ 1; parede `V0202` = 1 ("alvenaria com revestimento / taipa com revestimento", não separável, como I5 do HB2); cômodos `V0205` e dormitórios `V0206` lineares; células UF × `TIPO_SITUACAO_REG` em dummies (referência = célula com mais domicílios brancos). Lixo, pavimentação (`V0220`) e material de telhado/piso **não** entram (não estão na §3). Célula sem domicílio branco na população → PARA e vira desvio. **Decomposição (coeficientes dos brancos):** PPML ponderado nos brancos (IRLS próprio, tolerância 1e-13): m_c = média ponderada de exp(xβ_B) nos negros; hiato G_a = ln(m_B/m_N); **R_a = ln(m_c/m_N) ÷ G_a**. log-OLS ponderado nos brancos (equações normais): G_g = ȳ_B − ȳ_N em ln(valor); **R_g = (x̄_N·β_B − ȳ_N) ÷ G_g**. **EP (Taylor):** funções de influência analíticas (escore do PPML/OLS × H⁻¹ + médias de domínio), z com peso, `variancia_linearizada` (estrato/UPA). **Rao–Wu:** 500 réplicas, n_h − 1 UPAs por estrato, semente 20261120, os dois modelos reestimados em cada réplica; relatado ao lado (método diferente; sem tolerância). **Regra:** IC 95% (Taylor) de R abaixo de 0,5 → "a maior parte acompanha as condições e a localização"; acima → "a maior parte fica entre domicílios de condições iguais"; se o IC excluir 0,5 mas p_BH (2 testes de R = 0,5) > 0,05 → "indeterminado". EMD = 2,80 × EP. n_kish ≥ 30 por grupo. Indígena só médias. **Verificação (`r8_f6_hb3_verif.py`):** (1) razão Branca ÷ Negra da H3.4 (principal, 5% a.a.) recalculada com leitura por fatia de posição (sem `read_fwf`) contra `h34_riqueza_imobiliaria.parquet`, 1e-9; (2) G_a e (3) G_g por DuckDB SQL, 1e-9; (4) R_a por statsmodels GLM Poisson (`var_weights`), 1e-9; (5) R_g por `lstsq` em √w·X, 1e-9; (6) EP de R_a e R_g pelo jacobiano numérico das equações empilhadas e agregação estrato/UPA em pandas, 1e-6. |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): variáveis do dicionário da POF já fixadas na §13 |

## 14. Decisões do Felipe

- 20/11/2026, depois de rodar: "aprovado" (resposta ao pedido de decisão sobre as §11 do HB2 e do HB3 e a pessoa de referência da UC 1) → §11 aprovada como redigida (de3d3cc); raça = pessoa de referência da UC 1 mantida.
