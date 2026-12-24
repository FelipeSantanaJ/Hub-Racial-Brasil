# Roteiro para um revisor independente

<!-- Gerado por `python -m src.auditoria.roteiros_revisao`; não editar à mão. -->

Para quem não participou do projeto e quer conferir, sozinho, se os números das manchetes do README saem das tabelas e se as frases respeitam o que cada ficha permite. Não é preciso rodar o microdado: as tabelas estão versionadas. Partes 1 e 2 pedem só leitura; a parte 3 pede Python 3.12 e o `requirements.lock`.

O que este roteiro **não** cobre: refazer as tabelas a partir do microdado (isso é o [roteiro de outra máquina](ROTEIRO_OUTRA_MAQUINA.md)), julgar o desenho de cada estudo (leia a ficha inteira) e os resultados que dependem de dado de acesso restrito, que não foram feitos.

## 1. O que conferir em cada manchete

1. **O número.** Abra a tabela indicada, aplique a chave (linha, coluna, filtro) e arredonde como o README. O número tem de ser o mesmo.
2. **A frase.** Abra a ficha, §11 (afirmações permitidas) e §12 (proibidas). A frase do README tem de caber na §11 e não pode cair na §12. Notas datadas abaixo da §11 e a §14 (decisões) valem como ressalva.
3. **A ressalva.** Se a ficha exige uma ressalva "ao lado", ela tem de estar na mesma frase ou na seguinte.
4. **A causa.** Nenhuma frase pode dizer que algo causa a diferença, salvo onde a ficha é causal (só G1, e ela diz que não identifica o efeito).
5. **O teste.** O teste indicado compara o README com a tabela; rode-o (parte 3). Se o número não tem teste, anote.

## 2. Manchetes com origem identificada (34 linhas do README, 76 de 347 números)

Lidas de [`proveniencia/numeros_readme.csv`](proveniencia/numeros_readme.csv). "Linha" é a linha do README na versão deste arquivo; o registro guarda o texto exato. As demais linhas com número estão como "pendente" no [relatório de proveniência](PROVENIENCIA_README.md): sem origem reconstruída, o que não quer dizer número errado. Os números aparecem sem sinal (o registro guarda o valor; o sinal está no trecho), e rótulos como o "5" de "Onda 5" contam como número.

### R8.2.0 ([ficha](studies/R8.2.0/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 87 | Contínua, caiu de 74,2% (2012T1) para 65,7% (2026T2): 8,6 p.p. a menos (IC95% 2,7 a 14,5). | 74,2; 65,7; 8,6; 2,7; 14,5 | `data/processed/hiato_racial.parquet`; `docs/auditoria/r8_f2_c1_base.json` | hiato_percentual em (2012,1) e (2026,2); base: D, LI_sem_limites, LS_sem_limites | `test_r24_leitura_principal_e_arredondamento` |
| 97 | \| Nada: a diferença medida \| 8,6 p.p. (IC95% 2,7 a 14,5) \| | 8,6; 2,7; 14,5 | `docs/auditoria/r8_f2_c1_base.json` | D, LI_sem_limites, LS_sem_limites | `test_r24_leitura_principal_e_arredondamento` |
| 98 | \| Faixa principal: renda ausente entre valores baixos e altos (P10 e P90) e quem muda de cor declarada com a renda observada no painel \| 8,1 a 12,5 p.p. (IC95% 3,1 a 17,4) \| | 8,1; 12,5; 3,1; 17,4 | `docs/auditoria/r8_f2_c1.csv` | cenario REGRA: D_L, D_U, LI, LS | `test_r24_leitura_principal_e_arredondamento` |
| 101 | \| 5% da renda imputada nos extremos (pior caso, não estimativa) \| −16,5 a 35,4 p.p. \| | 5; 16,5; 35,4 | `docs/auditoria/r8_f2_c1.csv` | cenario (g) 5%: D_L, D_U | `test_r24_leitura_principal_e_arredondamento` |

### R8.2.4 ([ficha](studies/R8.2.4/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 90 | troca de 6,1 p.p. de branca para negra, a queda vai a 10,7 p.p. se quem troca ganha como quem foi observado | 6,1; 10,7 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido, selecao = ρ medido: t_pp, queda_com_class_2012 | `test_revisao5_textos_ressalvas_das_fichas` |
| 91 | trocando, ou a −5,9 p.p. (o hiato aumenta) se ganha como a média das pessoas brancas (tabela abaixo). | 5,9 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido, selecao = aleatória: t_pp, queda_com_class_2012 | `test_revisao5_textos_ressalvas_das_fichas` |
| 99 | \| Troca de 6,1 p.p. de branca para negra (soma das trocas no painel, que não mede deslocamento da população), com quem troca ganhando como quem foi observado trocando \| 10,7 p.p. \| | 6,1; 10,7 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido, selecao = ρ medido: t_pp, queda_com_class_2012 | `test_r24_leitura_principal_e_arredondamento` |
| 100 | \| A mesma troca de 6,1 p.p., com quem troca ganhando como a média das pessoas brancas \| −5,9 p.p. (o hiato aumenta) \| | 6,1; 5,9 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido, selecao = aleatória: t_pp, queda_com_class_2012 | `test_r24_leitura_principal_e_arredondamento` |
| 103 | A soma de 6,1 p.p. é um cenário, não a medida de quantas pessoas mudaram de cor declarada na população. A faixa principal | 6,1 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido: t_pp | — |

### FR3 ([ficha](studies/FR3/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 196 | PNADC mostra só 2,9 p.p. de queda de 2019 para 2022 (IC −2,6 a 8,4), e a RAIS, registro administrativo que não | 2,9; 2,6; 8,4 | `docs/auditoria/faseR_f3_rais.csv` | linha 0 (principal): delta_PF, ep_delta_PF (IC = ± 1,96 EP) | `test_f3_rais_categoria_e_textos` |
| 197 | depende de entrevista, mostra o hiato dos vínculos subindo 2,4 p.p. (de 44,8% para 47,2%; 29% a 33% dos vínculos sem | 2,4; 44,8; 47,2; 29; 33 | `docs/auditoria/faseR_f3_rais.csv` | linha 0 (principal): delta_RAIS, H_RAIS_2019, H_RAIS_2022, pct_sem_raca_2019/2022 | `test_f3_rais_categoria_e_textos` |
| 198 | raça), e ele sobe nas 3 especificações (de 2,4 a 7,2 p.p.): a queda não aparece com precisão entre os formais, e a RAIS não testa a rival da mudança de coleta e de quem | 3; 2,4; 7,2 | `docs/auditoria/faseR_f3_rais.csv` | todas as especificações: −delta_RAIS (mín. e máx.); 3 = número de especificações | `test_d82_frases_alinhadas_as_fichas` |

### D1 ([ficha](studies/D1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 225 | Na escala da manchete (razão de médias), cerca de 71% do hiato de renda entre brancos e negros ocupados está | 71 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp | `test_readme_instrucao_27_para_22_e_71_associado`, `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 226 | **associado** a idade, sexo, instrução, território, horas, vínculo, ocupação e atividade (2025–26). Os 29% restantes | 26; 29 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 227 | equivalem a cerca de 16% de renda média e não são medida de discriminação nem de sua ausência. Em médias geométricas | 16 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 228 | (log), a parte associada é 78%; a escala muda a leitura em cerca de 7 p.p. Na escala da manchete, instrução, ocupação | 78; 7 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp; escala ∈ {PPML, log-OLS} | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 229 | e vínculo são os blocos com maior parte associada. Desde 2012, a parte associada à instrução caiu de 27% para 22% do | 27; 22 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, escala = PPML, bloco = Instrução (VD3004), amostra ∈ {2012, 2025T3-2026T2}: pct_do_bruto | `test_readme_instrucao_27_para_22_e_71_associado` |
| 236 | Comparando pessoas com as mesmas características observáveis, sobra uma diferença de cerca de 16% na renda média (10% | 16; 10 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp; escala ∈ {PPML, log-OLS} | `test_revisao5_manchetes_d1_i1_cotas_ef6` |

### D4 ([ficha](studies/D4/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 250 | que no resto da UF (+0,072 log-pontos; IC 0,054 a 0,090); na especificação pré-registrada (idade, sexo e instrução), | 0,072; 0,054; 0,090 | `data/processed/d4_territorio.parquet` | periodo = 2025T3-2026T2, grupo = Capital − Resto da UF, especificacao = condicional (idade, sexo, instrução, território): estimativa, ic_inferior, ic_superior | `test_revisao5_textos_ressalvas_das_fichas` |
| 251 | a diferença é −0,008 (IC −0,027 a 0,011) e não se distingue de zero ([D4](docs/studies/D4/ficha.md)). O hiato cresce | 0,008; 0,027; 0,011 | `data/processed/d4_territorio.parquet` | periodo = 2025T3-2026T2, grupo = Capital − Resto da UF, especificacao = condicional (idade, sexo, instrução): estimativa, ic_inferior, ic_superior | `test_revisao5_textos_ressalvas_das_fichas` |

### EF6 ([ficha](studies/EF6/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 283 | superior com cor declarada, a proporção dos negros que entram em Medicina é cerca da metade da dos brancos (0,8% × | 0,8 | `docs/auditoria/r8_f5_ef6_alto_retorno.csv` | ano = 2023, grupo = Medicina (CINE 0912…): pct_dos_ing_negros | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 284 | 1,6% em 2023, razão 0,50, Medicina pela CINE 0912; pelo nome do curso, que inclui Biomedicina, a razão é 0,68; | 1,6; 0,50; 0912; 0,68 | `docs/auditoria/r8_f5_ef6_alto_retorno.csv` | ano = 2023, grupo ∈ {Medicina (CINE 0912…), Medicina (E6: nome)}: pct_dos_ing_brancos, razao_N_sobre_B | `test_d82_frases_alinhadas_as_fichas`, `test_revisao5_manchetes_d1_i1_cotas_ef6` |

### I1 ([ficha](studies/I1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 309 | No Brasil, o Censo 2022 e a PNAD Contínua ficam a 3,3 p.p. uma da outra no hiato de renda do trabalho entre brancos e | 3,3 | `docs/auditoria/r8_f3_i1_decisao.json` | dif_brasil | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 310 | negros (sem diferença detectada; menor diferença detectável ≈ 6,5 p.p.); entre quem ganha até R$ 50 mil, a distância | 6,5; 50 | `docs/auditoria/r8_f3_i1_decisao.json`; `docs/auditoria/r8_f3_i1_cortes.csv` | emd_dif_brasil; maior corte (corte = R$ 50 mil) | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 311 | cai para no máximo 1,1 p.p. Pelo critério fixado antes da comparação, a validação Censo × PNADC falhou nas UFs: a | 1,1 | `docs/auditoria/r8_f3_i1_cortes.csv` | corte ∈ {R$ 10 a 50 mil}, modo ∈ {exclusão, truncamento}: max \|dif\| | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 312 | correlação entre os estados foi 0,586, abaixo do limiar de 0,6. Corrigida pelo ruído amostral da PNADC por UF, seria | 0,586; 0,6 | `docs/auditoria/r8_f3_i1_decisao.json` | pearson; limiar = r8_f3_i1.LIMIAR_R | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 313 | 0,78, o que não muda o resultado do critério ([I1](docs/studies/I1/ficha.md), [R8.3.4](docs/studies/R8.3.4/ficha.md)). | 0,78 | `docs/auditoria/r8_f3_i1_decisao.json` | disatenuada | `test_revisao5_manchetes_d1_i1_cotas_ef6` |

### R8.3.6 ([ficha](studies/R8.3.6/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 327 | pessoas brancas é 1,63 vez o de pessoas negras (IC 1,59 a 1,66); sem veículos, 1,35. Pelo critério fixado antes da | 1,63; 1,59; 1,66; 1,35 | `docs/auditoria/r8_f3_pof_razoes.csv` | grupo = Branca ÷ Negra; especificacao ∈ {principal: preço de novo, sensibilidade (Desvio 30): sem veículos}: estimativa, ic_inferior, ic_superior | `test_revisao5_textos_ressalvas_das_fichas` |

### R8.3.5 ([ficha](studies/R8.3.5/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 335 | Cerca de 17% das pessoas não são reencontradas na visita seguinte; sem supor que essa perda é aleatória, os dados não | 17 | `docs/auditoria/r8_f3_h42_manski.csv` | definicao = D1, transicao = T2, periodo = 2012–2026, raca ∈ {Branca, Negra}: 1 − f_encontrados, ponderado por n_elegiveis | `test_revisao5_textos_ressalvas_das_fichas` |

### G1 ([ficha](studies/G1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 338 | Lei de Cotas (Onda 5, [G1](docs/studies/G1/ficha.md)): contra a média de 2009–2011, a parcela de negros entre os | 5 | `docs/auditoria/r8_f4_g1_decisao.json` | — | — |
| 339 | ingressantes das federais tratadas mudou entre −3 e +15 p.p. em 2016–2019, conforme se contem os ingressantes sem cor | 3; 15 | `docs/auditoria/r8_f4_g1_decisao.json` | decisão C3 principal: limites em ponto (via src/processing/legendas_ondas.numeros: g1_ponto_ini, g1_ponto_fim) | `test_g1_conjunto_em_ponto_do_readme_bate_com_a_decisao_c3` |
| 340 | como negros ou não; com a incerteza, o conjunto vai de −19 a +25 p.p. e inclui zero. Não é possível afirmar que a lei | 19; 25 | `docs/auditoria/faseR_g1_boot.csv` | União IC95 inferior/superior 2016–2019: valor | `test_g1_conjunto_em_ponto_do_readme_bate_com_a_decisao_c3`, `test_g1_segundo_calculo_bate_e_readme` |
| 343 | duas coisas. Com estes dados, o desenho só detectaria com 80% de chance um efeito de cerca de 9 p.p. entre declarados | 80; 9 | `docs/auditoria/faseR_g1_boot.csv` | EMD Y1 2016–2019: valor; poder = faseR_g1_boot.Z_EMD | `test_g1_segundo_calculo_bate_e_readme`, `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 344 | e de 15 a 22 p.p. nos limites. | 15; 22 | `docs/auditoria/faseR_g1_boot.csv` | EMD Y1c e EMD Y1b 2016–2019: valor | `test_g1_segundo_calculo_bate_e_readme` |

## 3. Como rodar a conferência automática

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.lock   # Windows: .venv\Scripts\pip
python -m pytest -q tests/test_readme_faseR.py tests/test_proveniencia_readme.py
python -m src.auditoria.faseR_numeros_readme      # imprime cada número no formato do README
python -m src.auditoria.proveniencia_readme       # refaz o relatório de proveniência
python -X utf8 -m src.auditoria.r8_f8_lint        # frases proibidas (tests/frases_proibidas.toml)
```

Os testes conferem o README contra as tabelas versionadas; não recalculam as tabelas do microdado. Para saber se um teste de fato pega o número, troque um dígito no README e rode de novo: tem de reprovar (`python -m src.auditoria.proveniencia_readme --mutacao` faz isso para todos, ~4 min).

## 4. Como devolver

Uma linha por item conferido, num arquivo novo (`docs/auditoria/revisor_<nome>_<data>.md`) ou numa issue:

| Linha do README | Número confere? | Frase cabe na §11? | Ressalva presente? | Observação |
|---|---|---|---|---|
| | sim / não | sim / não | sim / não / não se aplica | |

Diga também o que não conferiu. Não corrija o README nem a ficha: anote; a correção passa pelo autor e fica registrada (nota datada na ficha ou desvio em [DESVIOS.md](DESVIOS.md)).
