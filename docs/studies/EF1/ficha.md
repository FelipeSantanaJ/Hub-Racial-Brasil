# Ficha de pesquisa — `EF1` · Trilha educacional: em que elo a diferença Branca × Negra se forma (níveis × transições)

| Campo | Valor |
|---|---|
| ID no plano | `EF1` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-19 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Conheço os níveis já publicados no E1 (médio completo aos
> 19, superior completo aos 25–29, por janela); nenhuma transição condicional nem coorte foi calculada.

## 1. Pergunta

Em que elo da trajetória escolar a diferença Branca × Negra se forma — acesso (frequentar), permanência, conclusão do
fundamental, passagem ao médio e conclusão, ingresso no superior e conclusão — e ela é diferença de **nível**
(completou k) que já vem de elos anteriores ou de **transição** (dado que chegou a k, passou)?

## 2. Tipo

`D`/`C`. Proporções e decomposição contábil multiplicativa em corte repetido. A PNADC não acompanha a mesma pessoa da
escola ao superior: "coorte" é grupo de nascimento aproximado (ano da entrevista − idade), e transições são razões
entre níveis da mesma coorte aparente, não trajetórias individuais. Não diz **por que** um elo difere (EF2–EF5).

## 3. Estimando

Por raça r ∈ {Branca, Negra} (secundários: Preta, Parda, Indígena), proporções ponderadas na idade indicada:

| Elo | Nível N_k (base: todos da idade) | Transição τ_k (base: quem chegou ao elo anterior) |
|---|---|---|
| T0 acesso | frequenta escola aos 6–14 (`V3002` = 1) | — |
| T1 conclusão do fundamental | EF completo aos 16 (`VD3004` ≥ 3) | τ1 = N1 (base = todos) |
| T2 conclusão do médio | EM completo aos 19 (`VD3004` ≥ 5) | τ2 = Pr(EM completo \| EF completo), 19 anos |
| T3 ingresso no superior | superior incompleto ou completo, ou frequenta graduação, aos 18–24 | τ3 = Pr(ingressou \| EM completo), 18–24 |
| T4 conclusão do superior | superior completo aos 25–29 (`VD3004` = 7) | τ4 = Pr(superior completo \| ingressou), 25–29 |
| P permanência (auxiliar) | — | Pr(frequenta \| EF completo e EM incompleto), 15–17 |

- **Decomposição multiplicativa (principal):** com bases na mesma idade (25–29, para que todos os elos se refiram à
  mesma coorte aparente), N4 = τ1·τ2·τ3·τ4 e ln(N4_B/N4_N) = Σ_k ln(τk_B/τk_N). Parcela do elo k = ln(τk_B/τk_N) ÷
  ln(N4_B/N4_N). É exata (identidade), não modelo. A versão 25–29 de τ1–τ3 é retrospectiva (quem tem EF completo aos
  25–29) e é a usada na partição; as versões nas idades da tabela acima (16, 19, 18–24) são a leitura "no tempo".
- **Kitagawa por elo (aditiva, auxiliar):** a diferença N4_B − N4_N partida em contribuição de cada τ_k pela média
  simétrica das duas ordens (Shapley nos 4 fatores, 24 ordens).
- **Coorte aparente (B4):** τ1–τ4 por grupo de nascimento de 5 anos (1960–64 … 1995–99), medidos aos 25–29 sempre que
  a coorte tiver 25–29 em algum trimestre de 2012T1–2026T2; idades mais velhas (30–34, 35–39) para as coortes antigas
  só como sensibilidade (o nível sobe com conclusões tardias e mortalidade diferencial).
- **Janelas:** 2016 (4 trimestres; `V3003A`) e 2025T3–2026T2 para T0 e P; os níveis por `VD3004` (harmonizado pelo
  IBGE) também em 2012.
- Escala: proporções em %, diferenças Branca − Negra em p.p., razões τ_B/τ_N e log-razões.

## 4. População

- **Universo:** pessoas nas idades indicadas, PNAD Contínua trimestral (todas, não P1); pesos `V1028`.
- **Raça:** Branca e Negra (preta + parda); Preta, Parda e Indígena em separado como secundárias; Amarela e Ignorado fora.
- **Exclusões:** nenhuma além de raça; EJA conta como frequência e a conclusão por EJA conta como conclusão
  (o `VD3004` não distingue).
- **Sensibilidade obrigatória:** T4 medido aos 30–34 (conclusão tardia); T3 com "frequenta graduação" excluindo
  pós-graduação.

## 5. Método

- **Estimador:** proporções ponderadas por domínio; τ_k como razão de duas proporções no mesmo domínio de idade.
- **Incerteza:** linearização Estrato/UPA (`variancia.influencia_media`); log-razões e parcelas pelo método delta sobre
  as influências (mesma amostra, covariância das UPAs comuns). Parcelas: IC delta e, como checagem, bootstrap de
  Rao–Wu (200 réplicas).
- **Regra de decisão por elo (pré-fixada):** elo k **difere** se o IC 95% de ln(τk_B/τk_N) excluir 0 **e** |ponto| ≥
  0,05 (≈ 5%); **igual** se o IC inteiro estiver em [−0,05; 0,05]; **indeterminado** nos demais. **Elo dominante** =
  o de maior parcela, se o IC da diferença entre a maior e a segunda maior parcela excluir 0; senão "empate entre k e j".
- **Família de testes (FDR):** {τ1…τ4, P} × {2016, 2025–26} × {Branca − Negra} = 10 testes de ln-razão, BH. Preta,
  Parda, Indígena e coortes: famílias próprias, descritivas.
- **EMD:** 2,80 × EP realizado da ln-razão de cada elo, publicado ao lado; "igual" só com o IC dentro da margem.
- **Supressão:** n_kish ≥ 30 e CV ≤ 30% (regra da R8.3.8); Indígena por coorte provavelmente suprimido.
- **Verificação independente (regra 3):** N_k e τ_k de 2025–26 recalculados em DuckDB SQL direto do parquet (1e-9);
  EP por pesos replicados (200, `V1028001`…) contra Taylor em 2025T2 (razão em [0,9; 1,1], como na R8.1.1); a soma das
  parcelas = 1 por construção (checagem, não verificação).
- **Aceite de reprodução:** N2 aos 19 e N4 aos 25–29 da janela 2025–26 reproduzem o E1 publicado (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | `V2009`, `V2010`, `V3002`, `V3003A`, `V3006`, `VD3004`, `V1028`, `V1028001`–`200`, `Estrato`, `UPA` | 2012T1–2026T2 | `data/raw/pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Acesso inicial / herança de nível:** as transições condicionais são iguais; a diferença só aparece no nível porque se acumula de um elo anterior ao observado | todos os τ_k "igual"; N4 difere |
| H2 | **Elos da educação básica:** a diferença se forma em T1–T2 (conclusão do fundamental e do médio) | parcela de τ1 + τ2 ≥ 50% de ln(N4_B/N4_N); τ1 ou τ2 dominante |
| H3 | **Elos do superior:** a diferença se forma no ingresso e/ou na conclusão do superior, dado o médio completo | parcela de τ3 + τ4 ≥ 50%; τ3 ou τ4 dominante |
| H4 | **Convergência na básica, não no superior (E1, H3), agora em transições:** entre coortes, ln(τ1) e ln(τ2) convergem e ln(τ3), ln(τ4) não | inclinação por coorte de ln(τ_B/τ_N) negativa com IC excluindo 0 em τ1/τ2 e IC incluindo 0 (ou positiva) em τ3/τ4 |

## 8. O que refutaria

- **H1** refutada se algum τ_k "difere" (regra §5). Se todos forem "igual" e N4 diferir, H1 vale e a pergunta passa a
  ser anterior ao elo T1 (acesso inicial, pré-escola), o que a PNADC só vê por T0.
- **H2 × H3**: decididas pela soma das parcelas (≥ 50%); se nenhuma soma ≥ 50% com IC excluindo 50%, "não decidido".
- **H4** refutada se ln(τ3) ou ln(τ4) também convergirem (IC da inclinação excluindo 0, sinal negativo), ou se ln(τ1)
  e ln(τ2) não convergirem.

## 9. Armadilhas

- **Corte repetido:** τ_k é razão entre estoques, não taxa de passagem individual; migração e mortalidade
  diferenciais por raça entram no estoque. "Coorte" é aproximada (data de nascimento vs. entrevista).
- **Conclusão tardia e EJA:** quem conclui o médio aos 22 entra em τ2 aos 25–29, não aos 19; por isso a partição é
  feita aos 25–29 e a leitura "no tempo" à parte.
- **Reclassificação racial (Fase 2, R8.2.4/R8.2.11):** a composição de quem se declara negro muda entre coortes e
  janelas; a convergência de H4 pode ser composição.
- **Quebra 4T2015** (`V3003` → `V3003A`) só afeta T0/P; níveis usam `VD3004`.
- **2020–21** (telefone, regime de respostas repetidas, Desvio 23): trimestres de 2020T2–2021T4 entram só na
  sensibilidade por coorte, com marca.
- **Parcelas com denominador pequeno:** se ln(N4_B/N4_N) tiver IC perto de 0, as parcelas explodem; nesse caso só se
  publicam as ln-razões.
- **Multiplicidade:** 10 testes confirmatórios; o resto é descritivo.

## 10. Resultados

<!-- r8f5:ef1:inicio -->
Rodado em 19/11/2026 (`src/auditoria/r8_f5_ef1.py`; verificação `src/auditoria/r8_f5_ef1_verif.py`; tabelas em
`docs/auditoria/r8_f5_ef1_*.csv`). Tudo abaixo sai dos CSVs (`src/auditoria/r8_f5_fichas.py`). Proporções em % do
universo da idade indicada; ln-razão = ln(τ_Branca/τ_Negra); IC 95% por linearização Estrato/UPA (método delta);
EMD = 2,80 × EP. Coorte = ano da entrevista − idade (aproximada; corte repetido, não painel).

**Leituras fixadas antes de rodar** (a §5 não dizia; nenhuma depois de ver número): (i) a família confirmatória de 10
testes usa os elos "no tempo" da tabela da §3 (τ1 aos 16, τ2 aos 19, τ3 aos 18–24, τ4 aos 25–29, P aos 15–17); as
versões aos 25–29 entram só na partição; (ii) T0 é relatado, fora da família (a §5 não o lista); (iii) as famílias
secundárias (Branca/Preta, Branca/Parda, Branca/Indígena) usam os mesmos 5 elos × 2 janelas; (iv) o ingresso (c3) é
definido dentro de quem tem EM completo, para a cadeia ser aninhada e a identidade exata; (v) estimativas de janela
empilham os 4 trimestres com o peso `V1028`, como o E1; (vi) a coorte 1980–84 aos 25–29 só tem os nascidos em
1983–84 (28–29 anos em 2012–13): parcial, mas dentro da regra da §3 ("algum trimestre"), então entra; está marcada
na tabela.

#### 10.1 Reprodução do E1 (aceite)

| medida | raça | E1 publicado | EF1 | dif. absoluta | tolerância 1e-9 |
|---|---|---|---|---|---|
| N2 EM completo aos 19 | Branca | 81,116842 | 81,116842 | 8,5e−14 | passa |
| N2 EM completo aos 19 | Negra | 68,338080 | 68,338080 | 1,4e−13 | passa |
| N4 superior completo aos 25–29 | Branca | 34,804873 | 34,804873 | 9,2e−14 | passa |
| N4 superior completo aos 25–29 | Negra | 16,306048 | 16,306048 | 6,0e−14 | passa |

#### 10.2 Níveis e elos, Branca × Negra

| janela | medida | Branca % | Negra % | dif. p.p. | ln-razão | IC 95% | EMD | q (BH, 10) | regra §5 |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | N1 EF completo aos 16 | 81,0 | 66,9 | 14,0 | 0,191 | [0,169; 0,212] | 0,031 | — | — |
| 2016 | N2 EM completo aos 19 | 66,7 | 49,3 | 17,4 | 0,302 | [0,270; 0,334] | 0,046 | — | — |
| 2016 | N3 ingressou no superior, 18–24 | 34,2 | 16,4 | 17,8 | 0,734 | [0,698; 0,769] | 0,050 | — | — |
| 2016 | N4 superior completo aos 25–29 | 27,4 | 10,6 | 16,9 | 0,955 | [0,904; 1,006] | 0,073 | — | — |
| 2016 | T0 frequenta (6–14) | 99,3 | 98,9 | 0,4 | 0,004 | [0,003; 0,006] | 0,002 | — | igual |
| 2016 | τ1 EF completo aos 16 | 81,0 | 66,9 | 14,0 | 0,191 | [0,169; 0,212] | 0,031 | 0,0000 | difere |
| 2016 | τ2 EM \| EF, aos 19 | 73,7 | 60,2 | 13,5 | 0,202 | [0,173; 0,231] | 0,041 | 0,0000 | difere |
| 2016 | τ3 ingresso \| EM, 18–24 | 48,2 | 30,7 | 17,5 | 0,450 | [0,420; 0,481] | 0,043 | 0,0000 | difere |
| 2016 | τ4 superior \| ingresso, 25–29 | 68,6 | 56,1 | 12,5 | 0,201 | [0,171; 0,232] | 0,043 | 0,0000 | difere |
| 2016 | P frequenta \| EF e EM incompleto, 15–17 | 96,3 | 94,8 | 1,5 | 0,016 | [0,011; 0,021] | 0,007 | 0,0000 | igual |
| 2025T3–2026T2 | N1 EF completo aos 16 | 90,2 | 83,2 | 7,0 | 0,081 | [0,065; 0,097] | 0,023 | — | — |
| 2025T3–2026T2 | N2 EM completo aos 19 | 81,1 | 68,3 | 12,8 | 0,171 | [0,146; 0,197] | 0,037 | — | — |
| 2025T3–2026T2 | N3 ingressou no superior, 18–24 | 41,2 | 23,2 | 18,0 | 0,574 | [0,542; 0,606] | 0,045 | — | — |
| 2025T3–2026T2 | N4 superior completo aos 25–29 | 34,8 | 16,3 | 18,5 | 0,758 | [0,713; 0,803] | 0,064 | — | — |
| 2025T3–2026T2 | T0 frequenta (6–14) | 99,4 | 99,4 | 0,0 | 0,000 | [−0,001; 0,001] | 0,002 | — | igual |
| 2025T3–2026T2 | τ1 EF completo aos 16 | 90,2 | 83,2 | 7,0 | 0,081 | [0,065; 0,097] | 0,023 | 0,0000 | difere |
| 2025T3–2026T2 | τ2 EM \| EF, aos 19 | 83,9 | 73,1 | 10,8 | 0,138 | [0,114; 0,161] | 0,034 | 0,0000 | difere |
| 2025T3–2026T2 | τ3 ingresso \| EM, 18–24 | 50,8 | 33,0 | 17,8 | 0,430 | [0,402; 0,459] | 0,041 | 0,0000 | difere |
| 2025T3–2026T2 | τ4 superior \| ingresso, 25–29 | 71,6 | 59,8 | 11,8 | 0,180 | [0,151; 0,209] | 0,042 | 0,0000 | difere |
| 2025T3–2026T2 | P frequenta \| EF e EM incompleto, 15–17 | 96,5 | 95,9 | 0,6 | 0,006 | [−0,005; 0,017] | 0,015 | 0,2883 | igual |

Regra §5 nos 10 testes confirmatórios: **8 "difere"**, 2 "igual"
(P em 2016, P em 2025T3–2026T2: IC dentro de ±0,05 em log),
0 "indeterminado". Maior q entre os "difere":
0,0000. Acesso aos 6–14 (T0) é quase universal nos dois grupos (fora da
família; ln-razão 0,000 em 2025T3–2026T2).

#### 10.3 Partição multiplicativa aos 25–29 (identidade exata) e Shapley aditivo

| janela | elo | ln-razão | parcela % | IC 95% (delta) | EP delta (p.p.) | EP Rao–Wu (p.p.) | Shapley p.p. | EP |
|---|---|---|---|---|---|---|---|---|
| 2012 | τ1 | 0,171 | 15,5 | [14,5; 16,4] | 0,48 | 0,46 | 2,44 | 0,08 |
| 2012 | τ2 | 0,134 | 12,2 | [11,2; 13,1] | 0,49 | 0,52 | 1,92 | 0,09 |
| 2012 | τ3 | 0,569 | 51,4 | [49,3; 53,5] | 1,07 | 1,00 | 7,81 | 0,26 |
| 2012 | τ4 | 0,232 | 20,9 | [18,5; 23,4] | 1,23 | 1,19 | 3,28 | 0,24 |
| 2016 | τ1 | 0,140 | 14,7 | [13,6; 15,7] | 0,52 | 0,50 | 2,51 | 0,10 |
| 2016 | τ2 | 0,131 | 13,7 | [12,6; 14,8] | 0,56 | 0,53 | 2,34 | 0,11 |
| 2016 | τ3 | 0,483 | 50,6 | [48,3; 52,8] | 1,17 | 1,07 | 8,42 | 0,31 |
| 2016 | τ4 | 0,201 | 21,1 | [18,6; 23,6] | 1,28 | 1,26 | 3,59 | 0,27 |
| 2025T3–2026T2 | τ1 | 0,060 | 8,0 | [7,1; 8,8] | 0,44 | 0,44 | 1,49 | 0,08 |
| 2025T3–2026T2 | τ2 | 0,093 | 12,3 | [11,1; 13,5] | 0,61 | 0,60 | 2,30 | 0,11 |
| 2025T3–2026T2 | τ3 | 0,425 | 56,0 | [52,9; 59,2] | 1,61 | 1,51 | 10,28 | 0,45 |
| 2025T3–2026T2 | τ4 | 0,180 | 23,7 | [20,5; 27,0] | 1,64 | 1,60 | 4,42 | 0,36 |

| janela | N4 Branca % | N4 Negra % | ln(N4_B/N4_N) | EP | τ1+τ2 % [IC] | τ3+τ4 % [IC] | elo dominante | H2 × H3 |
|---|---|---|---|---|---|---|---|---|
| 2012 | 23,1 | 7,6 | 1,106 | 0,028 | 27,6 [26,1; 29,1] | 72,4 [70,9; 73,9] | τ3 | H3 (elos do superior ≥ 50%) |
| 2016 | 27,4 | 10,6 | 0,955 | 0,026 | 28,3 [26,6; 30,0] | 71,7 [70,0; 73,4] | τ3 | H3 (elos do superior ≥ 50%) |
| 2025T3–2026T2 | 34,8 | 16,3 | 0,758 | 0,023 | 20,2 [18,6; 21,9] | 79,8 [78,1; 81,4] | τ3 | H3 (elos do superior ≥ 50%) |

Soma das parcelas = 1 e soma do Shapley = N4_B − N4_N em todas as janelas (checagem por construção, não verificação).
Rao–Wu (200 réplicas, semente fixa, estratos de UPA única num pseudoestrato) ÷ delta: de 0,92
a 1,07 nas 12 parcelas.

#### 10.4 Coortes aparentes (B4) e H4

Aos 25–29, sem 2020T2–2021T4 (principal):

| coorte | anos observados | N4 Branca % | N4 Negra % | ln τ1 | ln τ2 | ln τ3 | ln τ4 | ln N4 |
|---|---|---|---|---|---|---|---|---|
| 1980–1984 | 2012, 2013 | 24,3 | 7,9 | 0,185 | 0,134 | 0,575 | 0,230 | 1,125 |
| 1985–1989 | 2012, 2013, 2014, 2015, 2016, 2017, 2018 | 25,4 | 9,4 | 0,153 | 0,139 | 0,504 | 0,200 | 0,996 |
| 1990–1994 | 2015, 2016, 2017, 2018, 2019, 2020, 2022, 2023 | 28,3 | 12,1 | 0,113 | 0,116 | 0,428 | 0,188 | 0,845 |
| 1995–1999 | 2020, 2022, 2023, 2024, 2025, 2026 | 32,8 | 15,2 | 0,073 | 0,097 | 0,434 | 0,163 | 0,767 |

Inclinação de ln(τ_B/τ_N) por grupo de 5 anos de nascimento (contraste OLS não ponderado nos pontos médios; EP pelo
desenho, com a covariância entre coortes que dividem UPAs):

| amostra | elo | inclinação | IC 95% | leitura |
|---|---|---|---|---|
| principal (sem 2020T2–2021T4) | τ1 | −0,0378 | [−0,0418; −0,0339] | converge |
| principal (sem 2020T2–2021T4) | τ2 | −0,0136 | [−0,0183; −0,0088] | converge |
| principal (sem 2020T2–2021T4) | τ3 | −0,0498 | [−0,0649; −0,0347] | converge |
| principal (sem 2020T2–2021T4) | τ4 | −0,0212 | [−0,0348; −0,0077] | converge |
| principal (sem 2020T2–2021T4) | N4 | −0,1224 | [−0,1453; −0,0996] | converge |
| sensibilidade (com 2020–21) | τ1 | −0,0381 | [−0,0420; −0,0341] | converge |
| sensibilidade (com 2020–21) | τ2 | −0,0139 | [−0,0187; −0,0092] | converge |
| sensibilidade (com 2020–21) | τ3 | −0,0505 | [−0,0655; −0,0354] | converge |
| sensibilidade (com 2020–21) | τ4 | −0,0208 | [−0,0344; −0,0072] | converge |
| sensibilidade (com 2020–21) | N4 | −0,1232 | [−0,1460; −0,1005] | converge |

Aos 30–34 e 35–39 (coortes 1970–74 a 1995–99), só sensibilidade: `r8_f5_ef1_coortes.csv`.

#### 10.5 Preta, Parda e Indígena (famílias próprias, descritivas)

| janela | comparação | elo | ln-razão | IC 95% | q (BH, família) | regra §5 | publicável |
|---|---|---|---|---|---|---|---|
| 2016 | Branca / Preta | τ1 | 0,239 | [0,188; 0,290] | 0,000 | difere | sim |
| 2016 | Branca / Preta | τ2 | 0,213 | [0,147; 0,280] | 0,000 | difere | sim |
| 2016 | Branca / Preta | τ3 | 0,480 | [0,417; 0,542] | 0,000 | difere | sim |
| 2016 | Branca / Preta | τ4 | 0,274 | [0,182; 0,365] | 0,000 | difere | sim |
| 2016 | Branca / Preta | P | 0,014 | [0,004; 0,024] | 0,008 | igual | sim |
| 2016 | Branca / Parda | τ1 | 0,184 | [0,162; 0,205] | 0,000 | difere | sim |
| 2016 | Branca / Parda | τ2 | 0,200 | [0,172; 0,229] | 0,000 | difere | sim |
| 2016 | Branca / Parda | τ3 | 0,446 | [0,415; 0,477] | 0,000 | difere | sim |
| 2016 | Branca / Parda | τ4 | 0,189 | [0,158; 0,220] | 0,000 | difere | sim |
| 2016 | Branca / Parda | P | 0,016 | [0,011; 0,021] | 0,000 | igual | sim |
| 2016 | Branca / Indígena | τ1 | 0,584 | [0,259; 0,910] | 0,004 | difere | sim |
| 2016 | Branca / Indígena | τ2 | 0,308 | [0,016; 0,601] | 0,077 | difere | sim |
| 2016 | Branca / Indígena | τ3 | 0,378 | [−0,020; 0,776] | 0,089 | indeterminado | sim |
| 2016 | Branca / Indígena | τ4 | 0,420 | [−0,043; 0,883] | 0,094 | indeterminado | **não** |
| 2016 | Branca / Indígena | P | 0,012 | [−0,026; 0,050] | 0,533 | indeterminado | sim |
| 2025T3–2026T2 | Branca / Preta | τ1 | 0,112 | [0,079; 0,145] | 0,000 | difere | sim |
| 2025T3–2026T2 | Branca / Preta | τ2 | 0,178 | [0,130; 0,226] | 0,000 | difere | sim |
| 2025T3–2026T2 | Branca / Preta | τ3 | 0,475 | [0,417; 0,533] | 0,000 | difere | sim |
| 2025T3–2026T2 | Branca / Preta | τ4 | 0,230 | [0,169; 0,291] | 0,000 | difere | sim |
| 2025T3–2026T2 | Branca / Preta | P | 0,009 | [−0,005; 0,023] | 0,213 | igual | sim |
| 2025T3–2026T2 | Branca / Parda | τ1 | 0,075 | [0,059; 0,092] | 0,000 | difere | sim |
| 2025T3–2026T2 | Branca / Parda | τ2 | 0,130 | [0,105; 0,154] | 0,000 | difere | sim |
| 2025T3–2026T2 | Branca / Parda | τ3 | 0,421 | [0,391; 0,451] | 0,000 | difere | sim |
| 2025T3–2026T2 | Branca / Parda | τ4 | 0,168 | [0,137; 0,199] | 0,000 | difere | sim |
| 2025T3–2026T2 | Branca / Parda | P | 0,005 | [−0,006; 0,016] | 0,337 | igual | sim |
| 2025T3–2026T2 | Branca / Indígena | τ1 | 0,181 | [0,041; 0,320] | 0,037 | difere | sim |
| 2025T3–2026T2 | Branca / Indígena | τ2 | 0,129 | [−0,007; 0,265] | 0,089 | indeterminado | sim |
| 2025T3–2026T2 | Branca / Indígena | τ3 | 0,401 | [0,168; 0,633] | 0,004 | difere | sim |
| 2025T3–2026T2 | Branca / Indígena | τ4 | 0,396 | [0,047; 0,745] | 0,065 | difere | sim |
| 2025T3–2026T2 | Branca / Indígena | P | 0,021 | [−0,025; 0,068] | 0,412 | indeterminado | sim |

| janela | rival | τ3+τ4 % | IC 95% | elo dominante | H2 × H3 |
|---|---|---|---|---|---|
| 2016 | Preta | 75,4 | [71,7; 79,1] | τ3 | H3 |
| 2016 | Parda | 70,9 | [69,2; 72,7] | τ3 | H3 |
| 2016 | Indígena | 75,4 | [63,1; 87,6] | empate entre τ3 e τ4 | H3 |
| 2025T3–2026T2 | Preta | 82,1 | [79,5; 84,8] | τ3 | H3 |
| 2025T3–2026T2 | Parda | 79,1 | [77,4; 80,9] | τ3 | H3 |
| 2025T3–2026T2 | Indígena | 86,1 | [77,5; 94,8] | empate entre τ3 e τ4 | H3 |

Células suprimidas pela regra R8.3.8 (n_kish ≥ 30 e CV ≤ 30%): 16 linhas
(2012: 8; 2016: 8); comparações envolvidas:
Branca / Indígena, Indígena; medidas: N4 superior completo aos 25–29, τ4 (25–29), τ4 superior | ingresso (só graduação), 25–29, τ4 superior | ingresso, 25–29.

#### 10.6 Sensibilidades obrigatórias (§4)

| janela | medida | estimativa | IC 95% | regra / decisão |
|---|---|---|---|---|
| 2016 | τ3 ingresso \| EM, 30–34 | 0,479 | [0,441; 0,516] | difere |
| 2016 | τ4 superior \| ingresso, 30–34 | 0,149 | [0,121; 0,176] | difere |
| 2016 | partição aos 30–34: τ3+τ4 | 67,2% | [65,3; 69,0] | H3 |
| 2025T3–2026T2 | τ3 ingresso \| EM, 30–34 | 0,432 | [0,400; 0,463] | difere |
| 2025T3–2026T2 | τ4 superior \| ingresso, 30–34 | 0,120 | [0,097; 0,143] | difere |
| 2025T3–2026T2 | partição aos 30–34: τ3+τ4 | 75,3% | [73,4; 77,1] | H3 |

"Frequenta graduação excluindo pós" (c3 só com graduação): idêntico à principal (maior diferença 0,0e+00 em
log), porque quem frequenta pós já tem `VD3004` = 7.

#### 10.7 Verificação independente (regra 3)

- Pontuais (N_k, τ_k, ln-razões e parcelas de 2016 e 2025T3–2026T2) em DuckDB SQL direto do parquet com os códigos
  brutos: 72 de 72 dentro de 1e-9 (maior diferença 3,6e−13).
- EP das 10 ln-razões confirmatórias por linearização reescrita linha a linha: 10 de 10
  dentro de 1e-6 relativo (maior 2,6e−14), **no mesmo universo de linhas** (6–34, com Indígena).
  Na primeira rodada a verificação lia 15–29 sem Indígena e divergia até 6,4e-5: o conjunto de UPAs por estrato muda
  n_h e a média das UPAs únicas. Não é erro de fórmula; a diferença fica em `r8_f5_ef1_ep_universo.csv`.
- Pesos replicados do IBGE contra Taylor, razão EP replicados ÷ Taylor nos 6 itens (τ1–τ4, P, N4), regra [0,9; 1,1]:
  **2025T2** (o trimestre da ficha; replicados baixados em 19/11/2026 pela decisão (b) do Desvio 41)
  0,952 a 1,032,
  6 de 6 dentro; 2026T2 (1ª rodada, mantida ao lado)
  0,965 a 1,043,
  6 de 6 dentro.

#### 10.8 Decisões pela regra pré-registrada

- **H1 (acesso inicial / herança de nível): refutada.** 8 de 10 elos "difere"
  (τ1 em 2016, τ2 em 2016, τ3 em 2016, τ4 em 2016, τ1 em 2025T3–2026T2, τ2 em 2025T3–2026T2, τ3 em 2025T3–2026T2, τ4 em 2025T3–2026T2). A
  permanência aos 15–17 (P) é "igual" pela regra; as transições de conclusão e ingresso, não.
- **H2 × H3:** τ3 + τ4 = 71,7% (2016) e
  79,8% (2025T3–2026T2) de ln(N4_B/N4_N); decisão: 2016 "H3 (elos do superior ≥ 50%)",
  2025T3–2026T2 "H3 (elos do superior ≥ 50%)". **Elo dominante: τ3 (2016) e τ3
  (2025T3–2026T2)**; parcela de τ3 = 56,0% em 2025T3–2026T2 (τ3 = ingresso no superior
  dado o médio completo).
- **H4: H4 refutada: τ3 e/ou τ4 também convergem** (com 2020–21: H4 refutada: τ3 e/ou τ4 também convergem).
  Entre as coortes 1980–84 e 1995–99 (aos 25–29), inclinação de ln(τ_B/τ_N) por 5 anos: τ1
  −0,038, τ2 −0,014, τ3
  −0,050, τ4 −0,021 (ICs na tabela 10.4).
- **Escalas lado a lado (descritivo, sem IC da mudança entre janelas):** de 2016 para 2025T3–2026T2, a parcela de
  τ3 + τ4 subiu e ln τ1 aos 25–29 foi de
  0,140
  para 0,060; a parcela é relativa, então ela sobe no superior também quando os elos da
  básica encolhem. Em N4, a razão caiu (ln 0,955 → 0,758) e a diferença em p.p. foi
  de 16,9 para 18,5. As duas escalas
  ficam juntas em qualquer frase.
- **Limites (§9):** razões de estoques, não trajetórias; a convergência por coorte pode ser composição de quem se
  declara negro (Fase 2: reclassificação) [HIPÓTESE, não testada aqui]; elos anteriores ao fundamental (pré-escola,
  aprendizado) não são vistos pela PNADC. Por que τ3 difere é a pergunta de EF2–EF6.
<!-- r8f5:ef1:fim -->

## 11. Afirmações permitidas

<!-- r8f5:ef1:s11:inicio -->
Aprovada pelo Felipe em 19/11/2026 ("seção 11 do EF1 aprovada"; ver seção 14). Texto público só na Fase 8.

- "Entre jovens de 25 a 29 anos (PNAD Contínua, 2025T3–2026T2), 34,8% dos brancos e
  16,3% dos negros têm superior completo. Na razão entre esses dois números, cerca de
  56% está associada à passagem do médio completo ao ingresso no superior e cerca de
  20% à conclusão do fundamental e do médio" — decomposição contábil
  multiplicativa, com a escala dita. [VERIFICADO: pontos por SQL independente]
- "Em cada transição de conclusão e ingresso observada, do fundamental à conclusão do superior, a proporção de quem
  passa é maior entre brancos do que entre negros. O acesso à escola dos 6 aos 14 anos e a frequência aos 15–17 de
  quem está entre o fundamental e o médio completos são praticamente iguais nos dois grupos (diferença dentro de ±5%,
  com o IC)." Sem "a diferença nasce em": elos anteriores ao fundamental não são vistos. [VERIFICADO]
- "Entre os nascidos em 1980–84 e em 1995–99, a razão branco/negro diminuiu em todas as transições, inclusive no
  ingresso e na conclusão do superior." Sempre com a ressalva: coorte aproximada em corte repetido; parte pode ser
  mudança de quem se declara negro. [INFERIDO]
<!-- r8f5:ef1:s11:fim -->

## 12. Afirmações proibidas

- "A diferença de escolaridade é explicada por [elo]" ou "devido a" (C6): a decomposição é contábil.
- "Jovens negros abandonam mais o superior" como trajetória individual: τ4 é razão de estoques.
- "A diferença nasce no elo k" sem a ressalva de que elos anteriores à PNADC (pré-escola, aprendizado) não são vistos.
- "O hiato racial na educação acabou" em qualquer elo "igual": "igual" é dentro de ±5% com o IC; não é ausência.
- Qualquer leitura de discriminação ou de ausência dela.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-19 | Claude Code | seção 10 (resultados, gerada por `r8_f5_fichas.py`) e proposta da seção 11; seções 1–9 inalteradas |
| 2026-11-19 | Claude Code | decisões do Felipe (§14); §10.7 com os replicados de 2025T2 (Desvio 41 (b)); §11 marcada como aprovada |

## 14. Decisões do Felipe

- 19/11/2026: "seção 11 do EF1 aprovada" — as três afirmações da seção 11 aprovadas como redigidas.
- 19/11/2026: "na vdd desvio 41: b" (corrigindo um "a" enviado antes) — baixar os replicados de 2025T2 e repetir a
  checagem do EP. Feito: replicados ÷ Taylor em 2025T2 dentro de [0,9; 1,1] nos 6 itens (§10.7).
