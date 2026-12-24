# Ficha de pesquisa — `HB2` · Condições do domicílio por raça do responsável (Censo 2022)

| Campo | Valor |
|---|---|
| ID no plano | `HB2` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Habitação) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de rodar (20/11/2026). Desenho de "entre × dentro" conforme Desvio 57 (b):
> decomposição individual na amostra pública + leitura por setor censitário com os agregados por setor, marcada
> ecológica. Só o layout do Censo foi lido. Depende de HB0.

## 1. Pergunta

Domicílios chefiados por pessoas negras têm piores condições de água, esgoto, banheiro, lixo, paredes, densidade e
posse, e a diferença de saneamento é entre regiões (UF, situação, tipo de setor; município e setor no ecológico) ou
dentro delas?

## 2. Tipo

`D`/`C`. Decomposição contábil; território é em parte consequência de processos ligados à raça (regra 4).

## 3. Estimando

Unidade principal: **domicílio** particular permanente ocupado, pela cor/raça do responsável (`P0170` = 01, `P0210`);
sensibilidade: **pessoas**, pela própria raça. Grupos: Branca, Preta, Parda, Negra, Indígena.

Indicadores (proporção de domicílios; códigos conferidos no layout e fixados na §13 antes de rodar):
- **I1 água:** rede geral de distribuição (`D0260` = 1); à parte, canalizada dentro de casa (`D0300`).
- **I2 esgoto adequado:** rede geral/pluvial ou fossa séptica ligada à rede (`D0250`; códigos a fixar).
- **I3 banheiro exclusivo** com chuveiro e vaso (`D0280` ≥ 1).
- **I4 lixo coletado** (`D0310`; coletado no domicílio ou em caçamba).
- **I5 paredes** de alvenaria com revestimento (`D0210` = 1).
- **I6 adensamento excessivo:** > 2 moradores por dormitório (`D0240`), como no HB1.
- **I7 posse:** próprio (já pago ou pagando) × alugado × cedido/outro (`D0190`).

Para cada indicador: diferença Negra − Branca (p.p.), Brasil e UF.

**Entre × dentro (I1, I2, I3, I4; principal = I2):** com células c = UF × situação (`D0140`) × tipo de setor (`D0120`),
Δ = Σ_c (s_N,c − s_B,c)·p̄_c + Σ_c s̄_c·(p_N,c − p_B,c), s = distribuição dos domicílios do grupo entre células, p =
proporção do indicador, barras = média dos dois grupos (decomposição simétrica). Parcela "dentro" W = segundo termo ÷ Δ.

**Ecológico por setor (Desvio 57 b):** para I1, I2, I4 (os que existirem nos agregados por setor): exposição média ao
indicador do setor, ponderada pela população negra e pela branca de cada setor (agregados `cor_ou_raca`); diferença de
exposição decomposta em entre municípios e entre setores dentro do município (mesma fórmula, células = município).

## 4. População

Domicílios particulares permanentes ocupados (`D0130` = 01) da amostra pública do Censo 2022, peso `D0110`; Brasil e
27 UFs. Ecológico: todos os setores com população residente e indicador disponível (universo).

## 5. Método

- **Incerteza:** a versão pública não traz estrato nem conglomerado [VERIFICADO: layout DOMI só com `D0010`, `D0020`,
  `D0100`, `D0110`, `D0120`, `D0140`]. EP por bootstrap de domicílios dentro de UF × situação (500 réplicas), tratado
  como **piso** (sem efeito de conglomerado). Ecológico: universo, sem EP de amostragem.
- **Regra entre × dentro (pré-fixada, I2 principal; I1, I3, I4 com a mesma regra):** "**a maior parte é dentro**" se o
  IC 95% de W ficar acima de 0,5; "**a maior parte é entre**" se abaixo de 0,5; senão "indeterminado". O mesmo para o
  ecológico (dentro do município × entre municípios), sem IC (universo): "dentro" se W > 0,5.
- **Família de testes (FDR):** 7 diferenças Negra − Branca nacionais (I1–I7; para I7, "próprio") + 4 regras W = 11,
  BH a 5%. UF: descritivo.
- **EMD:** 2,80 × EP (piso) da diferença.
- **Supressão:** n_kish ≥ 30 e CV ≤ 30% por célula UF × raça; Indígena só nacional e onde passar.
- **Verificação independente:** ≥ 5 números (I1, I2 e I7 por raça do responsável, Brasil) contra a tabela do universo do
  Censo 2022 no SIDRA por cor/raça do responsável [VERIFICADO: não existe no universo de 2022; ver Desvio 58] — fontes diferentes (amostra × universo),
  tolerância = 1 p.p., e a divergência é relatada; e reescrita em DuckDB SQL dos mesmos números da amostra (1e-9).
  W de I2 recalculado por segunda implementação (regressão com efeitos de célula; 1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| Censo 2022, amostra pública | DOMI `D0110 D0120 D0130 D0140 D0190 D0210 D0240 D0250 D0260 D0280 D0300 D0310` + marcas; PESS `P0170 P0210` | 2022 | `censo_2022/microdados/<UF>.zip` | público |
| Censo 2022, agregados por setor | população por cor/raça; características do domicílio [arquivo a baixar] | 2022 | `censo_2022/Agregados_por_setores_*` | público |
| SIDRA, Censo 2022 | domicílios por cor/raça do responsável × características [VERIFICADO: não existe; por cor do morador há 6894, 7555, 9397, 9541 e 9938 (Desvio 58)] | 2022 | API SIDRA | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | A diferença de saneamento é sobretudo **entre** lugares (onde se mora) | W < 0,5 |
| H2 | A diferença é sobretudo **dentro** de lugares parecidos | W > 0,5 |
| H3 | No ecológico, a diferença é sobretudo entre setores do mesmo município (segregação local) | W_ecol > 0,5 |
| H4 | Posse não difere, condição física sim (como H3 da H3.4 na POF) | I7 próprio sem diferença detectada; I1–I6 com diferença |

## 8. O que refutaria

H1 por W com IC acima de 0,5; H2 por W com IC abaixo de 0,5. As duas saídas são possíveis.

## 9. Armadilhas

- **Raça do responsável** não é a raça de todos os moradores (HB0 mede a concordância).
- **Amostra pública** é subamostra; EP sem conglomerado é piso.
- **Ecológico** (setor) não é diferença individual; falácia ecológica.
- **Célula UF × situação × tipo de setor** é grossa: "dentro" pode esconder segregação fina (por isso o ecológico).
- **Território é mediadora** (regra 4): "entre" não quer dizer "não racial".
- Códigos de esgoto mudam entre fontes (lição do HB1): fixar pelo layout do Censo, não pelo da PNADC.

## 10. Resultados

<!-- r8f6:hb2:inicio -->
**Rodada em 20/11/2026** (leituras da §13 em f3cd65f/9333954; Desvios 65 (a) e 66 (a) decididos antes de rodar;
código e verificação em 407dda3, antes de qualquer resultado). Gerador: `src/auditoria/r8_f6_hb2.py`.

**Amostra pública** [VERIFICADO]: 7.603.456 domicílios particulares permanentes ocupados,
7.602.550 com cor do responsável declarada; 185 células UF × situação × tipo de setor.
EP por bootstrap de domicílios dentro de UF × situação (500 réplicas) = **piso** (sem conglomerado).
Proporção de domicílios pela cor do responsável (%); diferença Negra − Branca em p.p.:

| indicador | Branca | Preta | Parda | Negra | Indígena | N − B (p.p.) [IC] | EMD (p.p.) | q BH |
|---|---|---|---|---|---|---|---|---|
| I1 água da rede geral | 87,2 | 84,4 | 80,7 | 81,5 | 59,6 | −5,7 [−5,8; −5,6] | 0,08 | 0,000 |
| I1b água encanada dentro de casa | 98,1 | 94,8 | 94,0 | 94,2 | 65,0 | −3,9 [−3,9; −3,9] | 0,04 | — |
| I2 esgoto adequado (sobre todos) | 72,7 | 64,0 | 57,4 | 58,8 | 28,3 | −13,9 [−13,9; −13,8] | 0,10 | 0,000 |
| I2s esgoto adequado (só com banheiro/sanitário) | 72,9 | 64,5 | 57,9 | 59,3 | 31,5 | −13,6 [−13,7; −13,5] | 0,10 | — |
| I3 banheiro exclusivo com chuveiro e vaso | 99,3 | 97,6 | 97,2 | 97,3 | 72,2 | −2,0 [−2,1; −2,0] | 0,02 | 0,000 |
| I4 lixo coletado | 95,0 | 91,3 | 89,0 | 89,5 | 56,5 | −5,5 [−5,5; −5,5] | 0,05 | 0,000 |
| I5 parede de alvenaria ou taipa com revestimento | 90,4 | 86,3 | 86,1 | 86,1 | 54,9 | −4,3 [−4,3; −4,2] | 0,07 | 0,000 |
| I6 adensamento > 2 por dormitório | 7,0 | 13,9 | 13,9 | 13,9 | 34,4 | 6,9 [6,9; 7,0] | 0,08 | 0,000 |
| I7 próprio | 72,9 | 69,0 | 70,1 | 69,9 | 78,5 | −3,0 [−3,1; −3,0] | 0,11 | 0,000 |
| I7b alugado | 21,4 | 24,0 | 22,7 | 23,0 | 14,6 | 1,6 [1,5; 1,7] | 0,10 | — |
| I7c cedido ou outra | 5,7 | 7,0 | 7,2 | 7,2 | 6,9 | 1,4 [1,4; 1,5] | 0,06 | — |

**Entre × dentro das células UF × situação × tipo de setor (regra §5)** [VERIFICADO]:

| indicador | Δ N − B (p.p.) | entre células | dentro das células | W [IC 95%] | q BH (W = 0,5) | regra §5 |
|---|---|---|---|---|---|---|
| I1 água da rede geral | −5,7 | −5,4 | −0,3 | 0,060 [0,052; 0,069] | 0,000 | **a maior parte é entre** |
| I2 esgoto adequado (sobre todos) | −13,9 | −10,0 | −3,9 | 0,281 [0,277; 0,285] | 0,000 | **a maior parte é entre** |
| I3 banheiro exclusivo com chuveiro e vaso | −2,0 | −1,4 | −0,6 | 0,314 [0,306; 0,321] | 0,000 | **a maior parte é entre** |
| I4 lixo coletado | −5,5 | −4,4 | −1,1 | 0,200 [0,195; 0,204] | 0,000 | **a maior parte é entre** |

**Universo (agregados por setor, cor do responsável), Brasil, X = 1 e X = 2** [VERIFICADO]:

| indicador | X | Branca | Preta | Parda | Negra | N − B (p.p.) |
|---|---|---|---|---|---|---|
| I1 água da rede geral | 1 | 87,3 | 84,1 | 80,6 | 81,4 | −5,9 |
| I2 esgoto adequado (sobre todos) | 1 | 72,7 | 63,8 | 57,2 | 58,6 | −14,1 |
| I3 banheiro exclusivo com chuveiro e vaso | 1 | 99,3 | 97,5 | 97,2 | 97,3 | −2,1 |
| I4 lixo coletado | 1 | 95,0 | 91,0 | 88,9 | 89,4 | −5,6 |
| I1 água da rede geral | 2 | 86,5 | 82,0 | 79,9 | 80,4 | −6,2 |
| I2 esgoto adequado (sobre todos) | 2 | 72,1 | 62,4 | 56,8 | 58,0 | −14,1 |
| I3 banheiro exclusivo com chuveiro e vaso | 2 | 99,1 | 96,7 | 96,9 | 96,8 | −2,2 |
| I4 lixo coletado | 2 | 94,6 | 89,9 | 88,5 | 88,8 | −5,8 |

**Decomposição do universo em 3 níveis** (X = 1 / X = 2; Desvio 65 (a)). Ecológico no sentido de usar contagens agregadas
por setor; as parcelas são exatas dentro de cada ponta, exceto pelo sigilo (Desvio 66):

| indicador | versão | Δ N − B (p.p.) | entre municípios | entre setores do município | dentro do setor | W_mun |
|---|---|---|---|---|---|---|
| I1 água da rede geral | domicílios (cor do resp.) | −5,9 / −6,2 | −5,4 / −5,5 | −0,7 / −0,8 | 0,2 / 0,2 | 0,090 / 0,111 |
| I1 água da rede geral | exposição (população) | −6,5 / −6,7 | −5,6 / −5,7 | −1,0 / −1,0 | 0,0 / −0,0 | 0,149 / 0,151 |
| I2 esgoto adequado (sobre todos) | domicílios (cor do resp.) | −14,1 / −14,1 | −10,8 / −10,7 | −2,9 / −3,0 | −0,4 / −0,4 | 0,230 / 0,242 |
| I2 esgoto adequado (sobre todos) | exposição (população) | −14,4 / −14,4 | −11,5 / −11,5 | −2,8 / −2,9 | 0,0 / −0,0 | 0,197 / 0,199 |
| I3 banheiro exclusivo com chuveiro e vaso | domicílios (cor do resp.) | −2,1 / −2,2 | −1,4 / −1,5 | −0,3 / −0,4 | −0,3 / −0,3 | 0,334 / 0,318 |
| I3 banheiro exclusivo com chuveiro e vaso | exposição (população) | −2,1 / −2,3 | −1,7 / −1,8 | −0,4 / −0,5 | 0,0 / 0,0 | 0,202 / 0,202 |
| I4 lixo coletado | domicílios (cor do resp.) | −5,6 / −5,8 | −4,3 / −4,4 | −1,0 / −1,0 | −0,3 / −0,3 | 0,226 / 0,228 |
| I4 lixo coletado | exposição (população) | −6,1 / −6,2 | −4,8 / −4,8 | −1,4 / −1,4 | −0,0 / 0,0 | 0,222 / 0,222 |

| indicador | W_mun X = 1 | W_mun X = 2 | classe (§5, Desvio 66 a) |
|---|---|---|---|
| I1 água da rede geral | 0,090 | 0,111 | **entre municípios** |
| I2 esgoto adequado (sobre todos) | 0,230 | 0,242 | **entre municípios** |
| I3 banheiro exclusivo com chuveiro e vaso | 0,334 | 0,318 | **entre municípios** |
| I4 lixo coletado | 0,226 | 0,228 | **entre municípios** |

**Por UF, amostra (N − B em p.p.; "s" = suprimido por n_kish < 30 ou CV > 30%), descritivo:**

| UF | I1 N − B | I2 N − B | I4 N − B | I7 N − B |
|---|---|---|---|---|
| RO | −3,8 | −2,7 | 1,1 | −3,9 |
| AC | −3,5 | −8,9 | −5,2 | 1,8 |
| AM | 0,6 | −9,7 | −5,9 | 2,7 |
| RR | −2,0 | −10,0 | −3,3 | 2,1 |
| PA | −1,3 | −7,9 | −7,3 | 1,4 |
| AP | 0,8 | −5,0 | −4,0 | 3,1 |
| TO | −2,4 | −9,2 | −3,8 | −1,1 |
| MA | −4,1 | −8,0 | −9,2 | 0,1 |
| PI | −1,6 | −6,4 | −6,3 | 0,8 |
| CE | −3,6 | −8,4 | −3,8 | −2,5 |
| RN | −1,9 | −7,0 | −2,0 | −1,3 |
| PB | −2,8 | −9,5 | −2,6 | −1,5 |
| PE | −1,6 | −9,7 | −3,5 | −1,0 |
| AL | −1,9 | −4,9 | −2,6 | −1,2 |
| SE | −3,7 | −8,4 | −1,8 | −1,9 |
| BA | −0,7 | −1,6 | −1,3 | −0,9 |
| MG | −0,6 | −5,1 | −3,0 | −3,9 |
| ES | 5,4 | 1,0 | 1,1 | −7,5 |
| RJ | −4,4 | −2,6 | −1,1 | −2,2 |
| SP | −0,2 | −3,3 | −0,3 | −8,0 |
| PR | 1,2 | −5,4 | −0,0 | −8,1 |
| SC | 3,6 | 1,1 | −0,1 | −19,9 |
| RS | 2,9 | 2,3 | −0,0 | −7,8 |
| MS | −0,5 | −10,1 | −1,5 | −5,2 |
| MT | 0,8 | −3,3 | −0,6 | −4,1 |
| GO | −2,3 | −9,9 | −1,1 | −6,3 |
| DF | −1,6 | −3,0 | −0,7 | −6,3 |

**Sensibilidade por pessoas (própria cor), Brasil (%):**

| indicador (pessoas, própria cor) | Branca | Preta | Parda | Indígena |
|---|---|---|---|---|
| I1 água da rede geral | 86,7 | 84,3 | 79,5 | 51,9 |
| I2 esgoto adequado (sobre todos) | 71,1 | 63,4 | 54,9 | 19,3 |
| I7 próprio | 73,7 | 71,0 | 72,0 | 83,7 |

Universo: 458.772 setores.

**Leitura das regras.** Entre × dentro (§5, amostra): I1–I4 "a maior parte é entre" (IC de W abaixo de 0,5 nos quatro)
→ **H1 não refutada, H2 refutada** no saneamento (I2 principal). Ecológico (universo): W_mun ≤ 0,5 com X = 1 e X = 2 nos
quatro → "entre municípios" → **H3 refutada**; a exposição pela população (sensibilidade pré-registrada) dá a mesma classe.
**H4 refutada**: posse também difere (I7 −3,0 p.p., IC exclui 0). Os 11 testes da
família rejeitam no BH (q < 0,001); o EP é piso (sem conglomerado), então o IC estreito não é a incerteza total.
Território é mediadora (regra 4): "entre" diz onde a diferença aparece, não que ela não seja ligada à raça; a célula
UF × situação × tipo de setor é grossa, e o nível de setor (universo) leva a mesma leitura. [VERIFICADO: números;
INFERIDO: leitura]

Verificação independente (`r8_f6_verif_hb2.csv`): pontuais (SQL dos CSV, regressão com efeitos de célula, universo em SQL) **20 de 20** (maior diferença 4.4e-15). Amostra × universo por cor do responsável (fontes diferentes, 1 p.p., relatado): X = 1: **159 de 168** (Brasil: máx. 0,25 p.p.; UFs acima de 1 p.p.: AM, RR); X = 2: **116 de 168** (Brasil: máx. 1,15 p.p.; UFs acima de 1 p.p.: AC, AL, AM, AP, BA, BR, CE, MA, MT, PA, PB, PE, PI, PR, RJ, RO, RR, RS, SC, SE, SP, TO). Pessoas (própria cor) × SIDRA 6894/7555/9938: **9 de 9** (máx. 0,27 p.p.). A ponta X = 1 fica mais perto da amostra, como o perfil do Desvio 66 sugere (o valor recuperado é 1 em ~70% dos casos); X = 2 infla as categorias raras nas UFs com setores pequenos [INFERIDO].
<!-- r8f6:hb2:fim -->

## 11. Afirmações permitidas

<!-- r8f6:hb2:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("aprovado"; ver seção 14). Texto público só na Fase 8.

1. "No Censo 2022, 59% dos domicílios com responsável negro e
   73% dos com responsável branco tinham esgoto ligado à rede geral ou a fossa ligada
   à rede (domicílio sem banheiro conta como não adequado; amostra do Censo; cor do responsável)." Diferença
   −13,9 p.p.; sempre dizer "domicílios (cor do responsável)" ou "pessoas (própria cor)".
2. "Cerca de 72% dessa diferença acompanha onde os domicílios estão (UF, urbano/rural e tipo de
   setor) e cerca de 28% aparece dentro dessas áreas; com os dados de todos os setores, entre
   76% e 77% fica entre municípios." Sempre com: "onde se mora também está ligado à raça;
   isso não separa o que é racial do que é regional".
3. Água da rede, banheiro e lixo seguem a mesma leitura ("a maior parte entre lugares"), com as diferenças da tabela
   nacional (amostra, cor do responsável).
4. "Domicílios com responsável negro são menos próprios (70% ×
   73%) e mais adensados (14% ×
   7% com mais de 2 moradores por dormitório)." Posse e condição física diferem
   (H4 refutada); sem decomposição para posse.
5. Indígena só nacional e descritivo; UF só com a supressão da §5. Parede = "alvenaria ou taipa com revestimento".
6. Resultado do setor censitário sempre como agregado ("nos dados por setor"), nunca como diferença entre pessoas.
<!-- r8f6:hb2:s11:fim -->

## 12. Afirmações proibidas

- "A diferença de saneamento é regional, não racial" (ou o contrário).
- "Explicado pela região".
- Percentual sem dizer se é de domicílios (raça do responsável) ou de pessoas.
- Resultado ecológico por setor como se fosse individual.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (lidos só `doc/layout_publico.xlsx` e `dicionario_de_dados_agregados_por_setores_censitarios_20261113.xlsx`; nenhum valor do microdado nem dos agregados). **Microdado (DOMI/PESS):** universo `D0130` = 01; peso `D0110`; responsável `P0170` = 01; `P0210` 1 Branca, 2 Preta, 3 Amarela, 4 Parda, 5 Indígena, 9 ignorado (Negra = 2 + 4; ignorado fora, contado). **I1** = `D0260` = 1 (rede geral de distribuição); à parte, `D0300` = 1 (encanada até dentro da casa); `D0290` (acesso à rede, sim/não) não entra (conceito de acesso, não de uso). **I2** = `D0250` ∈ {1 rede geral ou pluvial, 2 fossa séptica/filtro ligada à rede}; universo = todos os domicílios, `D0250` = 9 ("não tem banheiro nem sanitário") = 0, como o Desvio 62 (b) do HB1; sensibilidade = universo sem o código 9; branco contado. **I3** = `D0280` ≥ 1 (banheiros exclusivos com chuveiro e vaso, inclusive no terreno). **I4** = `D0310` ∈ {1 coletado no domicílio, 2 caçamba}. **I5** = `D0210` = 1, rótulo do layout "alvenaria **ou taipa** COM revestimento" (não separável, como no HB1). **I6** = `D0240` > 2 (campo com 2 decimais, moradores por cômodo-dormitório); branco contado. **I7** = `D0190` ∈ {1 já pago/herdado/ganho, 2 ainda pagando} = próprio; 3 alugado; 4–7 cedido ou outra. **Células:** `D0140` (1 urbana, 2 rural) × `D0120` (01, 02, 03, 05, 06, 07, 08; não há 04) × UF. **Agregados por setor (universo):** o dicionário traz domicílios particulares permanentes ocupados **por cor/raça do responsável** (5 categorias, na ordem branca, preta, amarela, parda, indígena) para água, banheiro, esgoto e lixo, no arquivo "Características do Domicílio – Parte 2": água rede geral `V00143`–`V00147`; encanada até dentro `V00211`–`V00215`; esgoto rede/pluvial `V00341`–`V00345`, fossa ligada à rede `V00346`–`V00350`, sem banheiro nem sanitário `V00376`–`V00380`; lixo coletado `V00421`–`V00425`, caçamba `V00426`–`V00430`; banheiros exclusivos 1/2/3/4+ em blocos de 5 a partir de `V00260`; total de domicílios por cor do responsável `V01332`–`V01336` (tema Cor ou Raça). Ordem de 5 em 5 [VERIFICADO no dicionário para 143–147, 341–349, 421–429; os demais blocos a conferir pelo rótulo ao rodar]. Posse, paredes e densidade **não** aparecem por cor do responsável nos agregados. Isso contradiz a premissa do Desvio 58 e muda o que o ecológico pode fazer → **Desvio 65** (decisão do Felipe antes de rodar). Leitura do cabeçalho dos zips dos agregados (nomes de coluna, supressão por sigilo) barrada pelo classificador; fica para a rodada. |
| 2026-11-20 | Claude Code | **Cabeçalhos dos agregados** (só nomes de coluna, comando enviado pelo Felipe): Parte 2 = 1 CSV, `;`, 407 colunas, chave `setor`, contém `V00143`, `V00260`, `V00279`, `V00341`, `V00380`, `V00421`, `V00430`; cor ou raça = 1 CSV, `;`, 96 colunas, chave `CD_SETOR`, contém `V01332`–`V01336`; básico = 1 CSV, `;`, 38 colunas (`CD_SETOR`, `SITUACAO`, `CD_SIT`, `CD_TIPO`, `AREA_KM2`, `CD_REGIAO`, `NM_REGIAO`, `CD_UF`, …; município a confirmar). Supressão por sigilo ainda não verificada (perfil barrado no auto mode). |
| 2026-11-20 | Claude Code | **Implementação fixada antes de rodar** (Desvios 65 (a) e 66 (a); código e verificação commitados antes de qualquer resultado): `src/auditoria/r8_f6_hb2.py` e `r8_f6_hb2_verif.py`. Amostra: bootstrap de domicílios com reposição dentro de UF × `D0140` (n_h sorteios, 500 réplicas, semente 20261120; IC normal ± 1,96 EP); célula sem um dos grupos: p do ausente := p do presente (parcela dentro = 0; identidade exata); domicílio com responsável de cor ignorada fora (contado); quesito em branco fora do denominador daquele indicador (contado). Família BH: 7 diferenças (z = dif/EP) + 4 testes de W contra 0,5. H4 "não refutada" se o IC de I7 incluir 0 e os de I1–I6 excluírem. Universo: numerador e denominador de cada indicador pelas categorias do próprio bloco (água 8, esgoto 8, banheiro 7, lixo 6 categorias); Negra = Preta + Parda; X = 1 e X = 2 em todas as células, inclusive na população por cor (`V01317`, `V01318`, `V01320`) da sensibilidade de exposição; **sem** a recuperação por subtração do Desvio 66 (a), porque as categorias nem sempre somam o total do tema Cor ou Raça (perfil: 3–4% dos setores completos), então a subtração não é exata — as duas pontas X = 1/X = 2 já cobrem esses casos (faixa mais larga, conservadora). Decomposição aninhada simétrica: Δ = entre municípios + Σ_m s̄_m·[entre setores + dentro do setor]; município sem um dos grupos não entra nas parcelas internas. Classe ecológica: "dentro do município" se W_mun > 0,5 com X = 1 e com X = 2, "entre municípios" se ≤ 0,5 nas duas, senão "indeterminado". Verificação: (1) I1, I2, I7 B/N/dif Brasil em DuckDB SQL dos CSV extraídos (1e-9); (2) W de I2 por WLS com efeitos de célula (1e-9); (3) parcelas e W_mun de I2 do universo em SQL, X = 1 e 2 (1e-9); (4) amostra × universo por responsável, I1/I2/I4, B/N, Brasil e UFs (1 p.p., relatado); (5) pessoas × SIDRA 6894 (cat. 72144 "possui ligação e utiliza como principal" ÷ total), 7555 (46290 ÷ 46292), 9938 (73554 ÷ 95826), cor 2776/2777/2779, idade total (1 p.p.). |
| 2026-12-21 | Claude Code | Marca "tabela a confirmar" retirada (nova busca das marcas sem fonte): a API de agregados do IBGE não tem, no universo de 2022, tabela de saneamento ou condição de ocupação por cor do responsável (por responsável só 9877–9880, moradores e tipo); por cor do morador há 6894, 7555, 9397, 9541 e 9938. A conferência segue o Desvio 58 (a) |

## 14. Decisões do Felipe

- 20/11/2026, Desvio 58: "siga com as recomendações" → (a): a conferência amostra × universo (tolerância 1 p.p.) é feita na sensibilidade por pessoas (pela própria cor), com as tabelas SIDRA 6894 (I1), 7555 (I2) e 9938 (I7); a reescrita em DuckDB SQL (1e-9) segue na versão por responsável.
- 20/11/2026, antes de rodar, Desvio 65: "desvio 65:1" → (a) (1ª opção): ecológico principal = decomposição do universo dos agregados por setor, por cor/raça do responsável, em entre municípios / entre setores do mesmo município / dentro do setor, para I1, I2, I4 (I3 se os blocos de banheiro conferirem pelo rótulo); regra lida como W_mun = (setor no município + dentro do setor) ÷ Δ, H3 se W_mun > 0,5, as 3 parcelas relatadas; a exposição ponderada pela população do setor fica como sensibilidade; verificação amostra × universo por raça do responsável (I1, I2, I4; Brasil e UFs; tolerância 1 p.p.) acrescentada à do Desvio 58 (a). Setores com supressão por sigilo ficam fora e são contados.
- 20/11/2026, depois de rodar: "aprovado" (resposta ao pedido de decisão sobre as §11 do HB2 e do HB3) → §11 aprovada como redigida (cd5afe3).
