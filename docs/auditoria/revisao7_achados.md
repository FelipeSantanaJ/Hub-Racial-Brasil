# Revisão 7 — revisão adversarial (achados)

Branch `revisao7/achados`, a partir de `main` em `a3e1e10` (01/01/2027). Esta revisão só encontra e documenta: nada no
projeto foi corrigido. Números deste relatório saem de comando ou script (indicado em cada caso); números do README
são citados pela linha.

## F1 — Mapa

### Fontes lidas

- `README.md` (718 linhas; `wc -l README.md`), fichas `F` e `D1`, `src/processing/agregacoes_pnadc.py` (CRIAR_BASE,
  linhas 63–233; Theil, linhas 2521–2556), `src/utils/populacao.py`, `src/ingestion/baixar_deflator.py`,
  `src/inference/multiplicidade.py`, assinaturas de `src/inference/variancia.py`.
- `docs/auditoria/revisao6_situacao.md` (achados M1–M9 e m1–m12 da revisão 6), só para não repetir.
- `docs/proveniencia/numeros_readme.csv`: 214 trechos, situação `pendente` 128 e `identificada` 86
  (contagem por `csv.DictReader`, comando na sessão da F1).

### Análises publicadas (README)

| Bloco | Fichas | Fonte |
|---|---|---|
| Manchete: hiato de renda do trabalho Branca × Negra e queda 2012T1–2026T2 | F, R8.1.1, R8.1.3, R8.2.0, R8.2.4, B1, R8.2.10, faseR_f1 | PNADC trimestral |
| População e conceito (P1–P5), pobreza, topo 10% | S0, S1, S1.3–S1.5, T, T4, A | PNADC trimestral e anual |
| Tempo, composição e reclassificação | B1–B6, R8.2.3, R8.2.4, FR3 (RAIS) | PNADC, RAIS |
| Raça × gênero | C1, C3, C5 | PNADC |
| Decomposição do hiato | D1, R8.3.1, R8.3.2, D2, D3, D4, D5, D6, D8 | PNADC |
| Educação, origem, patrimônio | E1, E3, E6, E7, H1, H2, H3, H3.2, EF1–EF8 | PNADC, INEP, POF |
| Censo, riqueza, transições | I1, R8.3.4, D4.4, R8.3.7, H3.4, R8.3.6, H4.2, R8.3.5 | Censo 2022, POF, PNADC painel |
| Cotas | G1 | INEP |
| Desigualdade total | A (Theil, Gini) | PNADC |
| Saúde, moradia, violência | SA0–SA3, HB0–HB3, VI0–VI2 | SIM, SINASC, PNS, Censo, POF, PNADC Visita 1 |

### Números publicados mais importantes (README, por linha)

1. Hiato 74,2% (2012T1) → 65,7% (2026T2), queda 8,6 p.p. (IC95% 2,7 a 14,5) — L90, L101.
2. Faixa principal 8,1 a 12,5 p.p. (IC 3,1 a 17,4); cenários de troca 10,7 e −5,9 — L102–L104.
3. Todos os 58 trimestres significativos, z de 19,5 a 37,2 — L145–L146.
4. Mudança de patamar 2021T2 (IC 2016T1–2021T4); queda 2020T3–2021T4 de 13,9 p.p. (5,1 a 22,6) — L96, L197.
5. Decomposição: 71% associado (razão de médias), 78% (log); sobra ~16% / ~10% de renda — L240–L250.
6. Superior completo: hiato com idade, sexo e território é o dobro dos outros níveis — L134–L136, L256.
7. Raça × gênero: mulheres negras ganham 47% do que ganham homens brancos; 2/3 raça, 1/3 gênero — L231–L233.
8. Domésticas: 14% × 8% — L233–L234.
9. Renda domiciliar per capita: 99% → 82%, −17,0 p.p.; pobreza 29% × 15% — L170–L174.
10. Theil: 7,0% entre raças (7,9% Theil L) — L368–L369.
11. E1: médio aos 19 anos −7,7 p.p.; superior 25–29 +3,1 p.p. — L281–L283.
12. Fase 6: homicídio 2,5 / 2,18; 15–29 3,0 / 2,6 — L469–L477.

### Plano de ataque (prioridade = chance de erro × peso na conclusão)

| # | Alvo | Por que é provável haver erro | Como atacar |
|---|---|---|---|
| 1 | Manchete (hiato, queda, IC, z) | É o número que todo o resto referencia; depende de deflator por UF num LEFT JOIN (linha sem deflator some em silêncio via `IS NOT NULL`), de V1028 e de um IC de diferença entre trimestres com UPAs comuns | Recalcular do parquet com código próprio: média ponderada, razão, IC por linearização Estrato/UPA; cobertura do join do deflator; nominal × real; IC da queda com e sem covariância |
| 2 | Decomposição D1 / R8.3.1 | Maior superfície de interpretação (mediadoras, escala, blocos, dummies colineares já corrigidas uma vez); README resume blocos numa escala diferente da tabela | WLS próprio E0 e E8, Gelbach por bloco; conferir a frase "instrução, ocupação e vínculo" contra a tabela da escala da manchete |
| 3 | Raça × gênero C1/C3 | Shapley de dois fatores sobre razão × log pode inverter as parcelas; "dois terços" é arredondamento de uma divisão | Recalcular 47% e a repartição Shapley raça/gênero (ocupados e todos os adultos) |
| 4 | Hiato por instrução (D2 e gráfico) | "o dobro" é razão de dois coeficientes com IC; quebra do questionário de educação em 4T2015 | Regressão própria por nível; razão superior ÷ demais |
| 5 | Coerência interna do texto | Já visto na leitura: (a) L109–L110 diz "quanto maior a troca suposta … menor a queda", mas os números das L103 e L223 sobem com a troca no cenário "observado trocando" (8,6 → 9,9 → 10,7); (b) L12–L13 diz que cor ignorada entra no Theil, e o código a exclui (`agregacoes_pnadc.py:2541`); (c) ficha F:88 diz P5 ~79% em 2025, README L171 diz 82% | Confirmar cada um contra fichas e tabelas; varrer mais contradições README × fichas × deck |
| 6 | Proveniência e verificação | O CSV tem só `pendente`/`identificada`, enquanto a revisão 6 (M4) diz que manchete e D1 passaram a "reproduzidas de ponta a ponta" | Ler `PROVENIENCIA_README.md` e o gerador; testes que comparam README com tabela geradas pelo mesmo código |
| 7 | Comparações no tempo | 2012 × 2025–26 atravessam reponderação, pandemia e o questionário de 2015; deflator por UF muda o hiato de um trimestre isolado (o nominal de 2012T1 não é o publicado) | Medir no recálculo; conferir se cada ressalva está onde o número aparece |
| 8 | Inferência geral | BH por tabela com famílias de tamanho 1; variância de domínio; Welch no deck | Ler `variancia.py`, conferir contra implementação própria no recálculo do item 1 |
| 9 | Fase 6 (SA/HB/VI) | Já tem reprodução independente (129/132); menor retorno | Só leitura de coerência de texto, se sobrar tempo |

Fora do alcance previsto: recalcular Censo, INEP, POF, DATASUS e RAIS do zero (volume e tempo); os itens 1–4 cobrem os
números principais pedidos.

## F2 — Caça

Scripts de recálculo no scratchpad da sessão (`…/scratchpad/r7/`, fora do projeto). Nenhum importa `src/`: leem o
parquet com pandas (só as colunas usadas) e o deflator versionado. Comando de todos:
`PYTHONUTF8=1 .venv/Scripts/python.exe -X utf8 <script> <raiz do repo> [args]`.

| Script | O que recalcula |
|---|---|
| `s02_manchete.py` | hiato 2012T1 e 2026T2, EP por linearização Estrato/UPA, queda e IC, hiato nominal |
| `s03_z.py` | z dos 58 trimestres a partir de `hiato_racial` |
| `s04_d1.py 2026 2` | D1 em 2026T2: WLS em log E0/E8, Gelbach por bloco, PPML E0/E8, com e sem Indígena |
| `s05_nivel.py` | hiato bruto por nível de instrução (razão de médias e log), janelas e 2026T2 |
| `s06_c5_topo.py` | % de domésticas entre mulheres (C5); Pr(topo 10% de P1) Negra ÷ Branca |
| `s07_theil.py 2026 2` | Theil T e L entre raças, com e sem cor ignorada |
| `s08_preta_parda.py`, `s08b_janela2021.py` | quedas Preta, Parda, Negra e a diferença, EP por linearização |

### O que reproduziu (recálculo independente = publicado)

| Número publicado | Recalculado | Fonte do publicado |
|---|---|---|
| Hiato 74,2% (2012T1) e 65,7% (2026T2) | 74,2450 e 65,6634 (`s02`) | `hiato_racial.parquet` |
| Queda 8,6 p.p., IC 2,7 a 14,5 | 8,5816; EP 2,984 por linearização, IC 2,73 a 14,43 (`s02`). O publicado usa EP 3,026 do bootstrap Rao–Wu (`r8_f2_c1_base.json`) | R8.2.0 |
| Cobertura do deflator | 27 UFs × 58 trimestres, nenhuma linha sem deflator (`s01_schema.py`; `assert` em `s02`) | `deflator_ibge.parquet` |
| z de 19,5 a 37,2 | 19,52 (2021T1) a 37,20 (2026T2), z da diferença em R$ (`s03`) | `hiato_racial.parquet` |
| D1 log-OLS 2026T2: E0 0,422, E8 0,090 | 0,4222 e 0,0900 (78,7% associado); sem Indígena na regressão, 0,0898 (`s04`) | R8.3.1 §10.2 |
| D1 PPML 2026T2: E0 0,505, E8 0,146 | 0,5048 e 0,1461 (71,1%) (`s04`) | R8.3.1 §10.2 |
| Gelbach 2026T2 | fecha exatamente em E0 − E8 = 0,3322; instrução 0,0902, território 0,0818, ocupação 0,0799, vínculo 0,0608 (`s04`) | D1 (o publicado é a janela de 4 trimestres, com a mesma ordem) |
| Mulheres negras ganham 47% do que ganham homens brancos; raça 68% | exp(−0,746) = 0,474; 0,507 ÷ 0,746 = 68% (aritmética sobre a tabela da C3) | C3 §10 |
| Domésticas 14% × 8% | 14,3% × 7,9% (`s06`) | C5 |
| Negra ocupada com "um terço da chance" de estar no topo 10% | razão de probabilidades 0,354 (peso empatado repartido; 0,345 a 0,363 conforme o empate) (`s06`) | A |
| Theil: 7,0% entre raças (7,9% Theil L) | 6,96% e 7,92% (`s07`) | A, `theil_racial.parquet` |
| Queda de 2021: ~12 p.p. (2020T4–2021T4) e 13,9 (2020T3–2021T4) | 12,40 e 13,86 (leitura de `hiato_racial.parquet`) | B1, R8.2.10 |
| Medicina por nome exclui Veterinária | `bloco_eh_externos.py:185` e `r8_f5_ef6.py:140` (`~contains("VETERIN")`) | EF6 (suspeita levantada e descartada) |
| Pesos de uma safra só | 48 zips de 2012–2023 com data 20250815 (republicação reponderada); 2024–2026 de datas posteriores (`data/raw/pnadc_zips.csv`) | F6 |

### Achados

**A1 — A regra de leitura dos cenários de troca contradiz os próprios números.** README L109–L110: "quanto maior a
troca suposta, e quanto mais quem troca ganha como a média das pessoas brancas, menor a queda". Na tabela da R8.2.4
§10, com quem troca ganhando como quem foi observado trocando (ρ medido), a queda **sobe** com a troca: 8,6 (t = 0),
9,1 (1), 9,5 (2), 9,9 (3), 10,7 (t medido). O README repete esses números (L103 e L223). A primeira "regra" só vale no
cenário da média branca (8,6 → 2,1 → −5,9). Evidência: `sed -n 94,103p docs/studies/R8.2.4/ficha.md`. CONFIRMADO.
MÉDIA (a ressalva ensina o leitor a ler o quadro no sentido errado em metade dos cenários).

**A2 — "O primeiro desses cenários" compara cenários diferentes.** README L149–L153: o cenário adverso descrito é "troca
de 3 p.p., com a renda ausente entre P10 e P90, … limite inferior com IC −3,6 (pontual 1,7)". Logo depois: "Com a taxa
de troca medida no painel (6,1 p.p.) … o primeiro desses cenários dá −5,9 p.p.". Mas o −5,9 é a queda **pontual** da
R8.2.4 só com reclassificação (coluna "Média da origem", linha "t medido"), sem a faixa de renda ausente e sem IC. O
cenário comparável ao −3,6 (R8.2.0, linha "(e) … t = 3": faixa 1,7 a 9,6, LI −3,6) não existe para t medido nas tabelas
(`sed -n 139,152p docs/studies/R8.2.0/ficha.md`). Com a faixa de renda ausente e o IC, o limite inferior ficaria abaixo
de −5,9: em t = 3, a faixa tira 0,4 do pontual (2,1 → 1,7) e o IC tira mais 5,3 (1,7 → −3,6). CONFIRMADO (a descrição).
O tamanho do limite comparável é SUSPEITO (não calculado aqui). MÉDIA (o README subestima o cenário mais adverso que
cita).

**A3 — "É maior entre quem tem Superior completo" não vale para o hiato como o README o define.** README L134–L135: o
hiato "não desaparece entre pessoas com o mesmo nível de instrução: é maior entre quem tem Superior completo". O README
define hiato como razão das médias menos um (L49–L50). Por essa medida, na janela 2025T3–2026T2, "sem instrução" tem
hiato de 45,5% e o superior completo, 44,0%; só em 2026T2 (o trimestre do gráfico), 57,3% × 43,5% (`s05`). Em log, a
própria D2 §10 dá bruto 0,353 (sem instrução) × 0,314 (superior) (`sed -n 88,99p docs/studies/D2/ficha.md`). A frase
vale em R$ (o gráfico `renda_por_raca_escolaridade.png` mostra R$, `graficos_fase1.py:978–1030`) e vale para o hiato
condicional da D2 (0,237 contra 0,073–0,149). CONFIRMADO. MÉDIA (a frase-título da seção afirma mais do que o número
sustenta na unidade declarada). A conclusão "persiste dentro do nível" continua de pé.

**A4 — Renda indígena da PNADC ainda publicada em fichas, contra a regra C5 (Desvio 72 a).** A regra diz que a PNADC
não é usada para renda indígena "em nenhuma peça" (`docs/auditoria/r8_f8_c5_graficos_desenho.md:4`), e a D1 tirou esses
resultados com adendo (D1 §10, adendo C5). Continuam publicados: C3:86 (decomposição raça × gênero indígena, "total
0,664 … raça 0,516 + gênero 0,147"), D2:102 (hiato Branca × Indígena no superior, 0,372), D3:113 (E8 com CBO-4,
Indígena 0,100) e R8.3.1 §10.5 (PPML − log-OLS indígena). Evidência: `grep -nE "Indígena.{0,80}(lp|R\$|renda|hiato|0,[0-9]{3})"`
sobre as fichas. CONFIRMADO. MÉDIA (o README não cita esses números, mas as fichas são publicadas e contrariam a regra
que o README afirma).

**A5 — O deflator por UF faz o hiato de um trimestre isolado depender do trimestre-base.** Dentro de um trimestre, um
deflator nacional se cancela na razão das médias; o deflator por UF não, porque multiplica cada UF pela inflação
acumulada dela até a base. Resultado: o hiato nominal de 2012T1 é 73,73% (`s02`), e o publicado, 74,25%. Em 2026T2
(deflator = 1) os dois coincidem (65,66%). Logo, 0,5 dos 8,6 p.p. da queda vêm da inflação diferencial acumulada entre
UFs de 2012 a 2026, que não é um índice de nível de preços entre UFs. É o mesmo mecanismo pelo qual trocar a base para
2026T3 muda o hiato de cada trimestre em ~0,16 p.p. (README L119–L120). Já registrado como **sensibilidade** (faseR_f1;
README L155–L157: queda 8,1 com deflator nacional). O que não está registrado: que o **nível** "74,2% em 2012T1" não é
o hiato medido em 2012, e que a escolha do deflator por UF não tem justificativa para uma razão dentro do trimestre.
CONFIRMADO (os números); a escolha é de método, para o revisor humano. MÉDIA (a manchete muda de 8,6 para 8,1 p.p. e o
nível de 2012T1, de 74,2% para 73,7%).

**A6 — IC de Preta, Parda e Negra na R8.2.10 mais estreitos que os do desenho.** O bootstrap de Rao–Wu da R8.2.10 (500
réplicas, `r8_f2_renda.py:250`) deu EP menores que a linearização, nos três grupos:

| Queda 2012T1 → 2026T2 | EP publicado (R8.2.10) | EP linearização (`s08`) | IC publicado | IC por linearização |
|---|---|---|---|---|
| Parda 10,70 | 2,800 | 3,031 | 5,2 a 16,2 | 4,8 a 16,6 |
| Preta −0,23 | 3,951 | 4,236 | −8,0 a 7,5 | −8,5 a 8,1 |
| Negra 8,58 | 2,717 | 2,984 | 3,3 a 13,9 | 2,7 a 14,4 |
| Preta − Parda −10,93 | 3,544 | 3,551 | −17,9 a −4,0 | −17,9 a −4,0 |

Fonte do publicado: `docs/auditoria/r8_f2_preta_parda.csv`. A mesma queda da Negra tem EP 3,03 (R8.2.0), 2,72
(R8.2.10), 2,89 (réplicas do IBGE) e 2,98 (linearização): a dispersão entre rodadas de 500 réplicas chega a ~10%. Para a
manchete, o texto "usa o maior" (R8.2.0, adendo R2.4); para Preta e Parda (README L215–L216), não, e cita o sorteio mais
estreito. Não é bug (as sementes são distintas, `7000 + i`): é ruído de Monte Carlo não controlado. Nenhuma conclusão
muda (Parda continua excluindo zero; Preta, incluindo). Na janela de 2021 o efeito é menor (Negra: EP 4,47 × 4,63; IC
publicado 5,1 a 22,6, por linearização 4,8 a 22,9; `s08b`). CONFIRMADO. MÉDIA (muda números de IC publicados no README).

**A7 — "71% do hiato" é a fração do logaritmo, não do hiato na unidade da manchete.** README L240: "Na escala da
manchete (razão de médias), cerca de 71% do hiato … está associado". O 70,6% é 1 − E8/E0 em log-pontos do PPML. Na
unidade em que a manchete é lida (%), o hiato bruto da janela é 66,8% e o condicional, 16,2%: a parte associada é 75,7%
do hiato em % (comando sobre `docs/auditoria/r8_f3_d1_escalas.csv`, PPML, 2025T3–2026T2). O README dá os 16% certos,
mas um leitor que multiplica 29% × 66,8% chega a 19%, não a 16%. CONFIRMADO. BAIXA (o número está certo na escala em
que foi calculado; o rótulo "escala da manchete" induz a outra conta).

**A8 — Cor ignorada não entra no Theil nem no Gini, ao contrário do que diz a abertura.** README L12–L13: "Amarela e cor
ignorada … entram nas medidas de desigualdade total (Theil e Gini)". O código filtra
`raca_cor IN ('Branca', 'Preta', 'Parda', 'Indígena', 'Amarela')` no Gini (`agregacoes_pnadc.py:2503`) e no Theil
(`:2541`, com o comentário "Ignorado fica fora"). A ficha F (F1) também diz "Ignorado fica sempre fora". Efeito
numérico nulo: a cor ignorada é 0,015% do peso de P1 em 2026T2, e o Theil não muda na segunda casa (`s07`).
CONFIRMADO. BAIXA.

**A9 — "O dobro" na D2 depende do nível comparado.** README L135–L136 e L256–L257: o hiato condicional do superior
completo "é o dobro do hiato dos outros níveis". Razão superior ÷ cada nível, janela 2025T3–2026T2: sem instrução 1,59,
fundamental incompleto 2,18, fundamental completo 3,26, médio incompleto 2,82, médio completo 2,36, superior incompleto
3,09 (comando sobre `d2_hiato_por_nivel.parquet`). Em 2012, todas entre 2,0 e 2,3. O teste pré-registrado (superior −
fundamental incompleto) confirma a diferença; "o dobro" é arredondamento generoso para "sem instrução" na janela
recente. CONFIRMADO. BAIXA.

**A10 — A ordem dos blocos em PPML (H3 da R8.3.1) é decidida por estimativa pontual.** Vínculo 12,0% × território
10,1% do bruto; diferença 0,0096 lp, EP ≈ 0,0035 supondo independência entre os blocos (z ≈ 2,7; comando sobre
`r8_f3_d1_shapley.csv`). A covariância entre os blocos não está no CSV, então o IC da diferença não pode ser refeito. A
regra pré-registrada (§8) é pela ordem pontual, portanto não é desvio. SUSPEITO. BAIXA.

### Suspeitas descartadas na F2

- Registro de proveniência sem situação "reproduzida": a contagem (170 números, 37%) é calculada por
  `proveniencia_readme.py`, e a lista de linhas está em `docs/PROVENIENCIA_README.md:15`. Não é contradição.
- Renda domiciliar per capita 82% (T) × ~79% (F, S1): S1 usa 18+ (`sensibilidade_populacao.py:49` e `:356`), T todas
  as idades (`bloco_t.py`); cada texto diz a sua população.
- Linguagem causal no README: a varredura por "causa", "efeito", "explica", "resulta", "devido", "impacto" e
  "consequência" não achou frase causal sem negação ou ressalva.
- Cor ignorada e indígenas na regressão da D1: tirar os indígenas muda E8 de 0,0900 para 0,0898 (`s04`).

## F3 — Relatório

Nenhum achado é ALTA: nenhuma conclusão publicada muda de sinal ou de significância. A queda do hiato (manchete), a
persistência dentro do nível de instrução, a parte associada na D1, a decomposição raça × gênero, o topo 10% e o Theil
reproduziram com código independente (tabela "O que reproduziu"). Os achados mudam números de IC, o nível de 2012T1 e a
redação de ressalvas. Cada número abaixo vem do comando ou script citado na seção F2 do mesmo achado.

| # | Achado | Categoria | Gravidade | Situação | Evidência | Impacto na conclusão | Sugestão de correção (não aplicada) |
|---|---|---|---|---|---|---|---|
| A1 | A regra de leitura dos cenários de troca ("quanto maior a troca, menor a queda") contradiz os números de ρ medido (8,6 → 10,7) | Apresentação | MÉDIA | CONFIRMADO | README L109–L110 × R8.2.4 §10 (`sed -n 94,103p`) | Nenhuma no número; a ressalva ensina a ler metade dos cenários ao contrário | Reescrever a regra separando os dois cenários de renda: com ρ medido, a queda cresce com a troca; só com a média branca ela cai |
| A2 | "O primeiro desses cenários dá −5,9" compara uma estimativa pontual só de reclassificação com um limite inferior com faixa de renda e IC (−3,6) | Apresentação / análise | MÉDIA | CONFIRMADO (descrição); tamanho SUSPEITO | README L149–L153; R8.2.0 tabela (`sed -n 139,152p`); R8.2.4 §10 | O cenário mais adverso citado fica subestimado: o limite comparável para t medido fica abaixo de −5,9 e não foi calculado | Calcular o cenário (e) da R8.2.0 com t medido (faixa P10–P90 + IC) e citar esse limite, ou dizer explicitamente que −5,9 é pontual e sem faixa |
| A3 | "O hiato é maior entre quem tem Superior completo" não vale para o hiato em % (a definição do README): sem instrução 45,5% × superior 44,0% (janela), 57,3% × 43,5% (2026T2) | Apresentação | MÉDIA | CONFIRMADO | README L134–L135 e L49–L50; `s05`; D2 §10 (log 0,353 × 0,314) | A frase-título vale só em R$ e no hiato condicional; "persiste dentro do nível" continua de pé | Dizer "maior em reais" ou "maior no hiato condicional (D2)"; ou citar o hiato em % por nível |
| A4 | Renda indígena da PNADC publicada em C3:86, D2:102, D3:113 e R8.3.1 §10.5, contra a regra C5 (Desvio 72 a) | Apresentação / documentação | MÉDIA | CONFIRMADO | `grep` nas fichas; `r8_f8_c5_graficos_desenho.md:4`; adendo C5 na D1 | O README não cita esses números, mas as fichas contradizem a regra que o README afirma | Aplicar às quatro fichas o mesmo adendo da D1 (retirar ou marcar como fora da regra), ou restringir a regra ao que ela de fato cobre |
| A5 | O deflator por UF não se cancela na razão dentro do trimestre: hiato nominal 2012T1 73,73% × publicado 74,25%; 0,5 dos 8,6 p.p. vêm da inflação diferencial entre UFs | Análise | MÉDIA | CONFIRMADO (números); escolha de método para revisor humano | `s02` (nominal × deflacionado); README L119–L120 e L155–L157 (queda 8,1 com deflator nacional) | A manchete passa de 8,6 para 8,1 p.p. e o nível de 2012T1 de 74,2% para 73,7% se a escolha for revertida; significância mantida | Justificar o deflator por UF para razões dentro do trimestre, ou publicar o hiato nominal/deflator nacional como principal e o por UF como sensibilidade; em qualquer caso, dizer que o nível de 2012T1 depende da base |
| A6 | EP do Rao–Wu na R8.2.10 7–9% abaixo da linearização: Parda 5,2–16,2 → 4,8–16,6; Preta −8,0–7,5 → −8,5–8,1; Negra 3,3–13,9 → 2,7–14,4 | Análise / reprodução | MÉDIA | CONFIRMADO | `r8_f2_preta_parda.csv` × `s08`; `r8_f2_renda.py:250`; `s08b` (janela 2021) | Nenhuma conclusão muda (Parda exclui zero, Preta inclui); os IC publicados no README L215–L216 ficam estreitos demais | Aplicar a regra da manchete ("usar o maior EP", R8.2.0 adendo R2.4) também a Preta/Parda/Negra, ou aumentar as réplicas até a dispersão entre rodadas ficar < 2% |
| A7 | "71% do hiato" é fração do log-ponto do PPML; em % a parte associada é 75,7% (66,8% bruto, 16,2% condicional) | Apresentação | BAIXA | CONFIRMADO | README L240; `r8_f3_d1_escalas.csv` (PPML, 2025T3–2026T2) | Nenhuma; o rótulo "escala da manchete" induz a multiplicar 29% × 66,8% = 19% em vez de 16% | Dizer "71% em log-pontos" ou dar a parte em % (75,7%) ao lado |
| A8 | README diz que cor ignorada entra no Theil e no Gini; o código a exclui | Documentação | BAIXA | CONFIRMADO | README L12–L13 × `agregacoes_pnadc.py:2503` e `:2541`; ficha F | Nenhuma (0,015% do peso; Theil igual na 2ª casa, `s07`) | Corrigir a frase do README para "Amarela entra; cor ignorada fica fora" |
| A9 | "O dobro" na D2: superior ÷ outros níveis vai de 1,59 (sem instrução) a 3,26 na janela recente | Apresentação | BAIXA | CONFIRMADO | README L135–L136 e L256–L257; `d2_hiato_por_nivel.parquet` | Nenhuma; teste pré-registrado (superior − fund. incompleto) confirma a diferença | Trocar por "de 1,6 a 3,3 vezes" ou "cerca do dobro em 2012; mais que isso, exceto frente a sem instrução, na janela recente" |
| A10 | Ordem vínculo (12,0%) × território (10,1%) no PPML decidida pela estimativa pontual; z ≈ 2,7 só supondo independência | Análise | BAIXA | SUSPEITO | `r8_f3_d1_shapley.csv` (sem covariância entre blocos) | Nenhuma pela regra pré-registrada (ordem pontual); a força da ordem não está medida | Gravar as réplicas por bloco e publicar o IC da diferença entre blocos |

### O que não foi verificado

- **Covariância entre blocos da D1 (A10) e limite comparável do cenário adverso com t medido (A2):** exigem rodar o
  bootstrap do projeto ou refazer a R8.2.0 com faixa de renda; ficou fora do escopo "só encontrar".
- **Números de E1, T (pobreza), S1.x, G1 e da Fase 6:** não recalculados; só a população de S1 × T foi conferida.
- **Decks e gráficos:** só `renda_por_raca_escolaridade.png` (pelo código, não pela imagem). Nenhum deck aberto.
- **Testes tautológicos:** os testes não foram lidos um a um; só a suíte foi rodada. Resultado: `696 passed, 2 warnings in 1002.00s` (`HUB_EXIGE_HISTORICO=1 PYTHONUTF8=1
  .venv/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`, saída no scratchpad `r7/pytest.txt`). Um dos
  avisos é `RuntimeWarning: invalid value encountered in subtract` em `revisao5_versoes.py:238` (`np.abs(fb - fa)` com
  NaN), no teste `test_versoes_recalculadas_sem_mudanca_sem_registro`: um NaN nessa diferença pode passar sem ser
  comparado. SUSPEITO, não investigado. Passar nos testes não prova nenhum dos achados acima errado, porque nenhum deles
  é coberto por teste.
- **`src/inference/variancia.py` em detalhe:** a variância foi refeita por código próprio e bateu na manchete
  (linearização × Rao–Wu dentro do ruído), mas o tratamento de estratos com uma UPA no código do projeto não foi lido.
- **Censo e fontes externas (EF*):** só o filtro de Medicina × Veterinária.
- **Reprodução em outra máquina, hashes e MANIFEST:** não conferidos nesta revisão; os zips da PNADC foram conferidos
  só pela data (`data/raw/pnadc_zips.csv`).
- **Escolhas de método (deflator por UF, regra C5, regra "usar o maior EP"):** a revisão aponta a inconsistência; a
  decisão é do revisor humano.
