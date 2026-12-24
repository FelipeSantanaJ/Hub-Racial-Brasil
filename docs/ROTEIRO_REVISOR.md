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

## 2. Manchetes com origem identificada (75 linhas do README, 163 de 434 números)

Lidas de [`proveniencia/numeros_readme.csv`](proveniencia/numeros_readme.csv). "Linha" é a linha do README na versão deste arquivo; o registro guarda o texto exato. As demais linhas com número estão como "pendente" no [relatório de proveniência](PROVENIENCIA_README.md): sem origem reconstruída, o que não quer dizer número errado. Os números aparecem sem sinal (o registro guarda o valor; o sinal está no trecho), e rótulos como o "5" de "Onda 5" contam como número.

### R8.2.0 ([ficha](studies/R8.2.0/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 88 | Contínua, caiu de 74,2% (2012T1) para 65,7% (2026T2): 8,6 p.p. a menos (IC95% 2,7 a 14,5). | 74,2; 65,7; 8,6; 2,7; 14,5 | `data/processed/hiato_racial.parquet`; `docs/auditoria/r8_f2_c1_base.json` | hiato_percentual em (2012,1) e (2026,2); base: D, LI_sem_limites, LS_sem_limites | `test_r24_leitura_principal_e_arredondamento` |
| 98 | \| Nada: a diferença medida \| 8,6 p.p. (IC95% 2,7 a 14,5) \| | 8,6; 2,7; 14,5 | `docs/auditoria/r8_f2_c1_base.json` | D, LI_sem_limites, LS_sem_limites | `test_r24_leitura_principal_e_arredondamento` |
| 99 | \| Faixa principal: renda ausente entre valores baixos e altos (P10 e P90) e quem muda de cor declarada com a renda observada no painel \| 8,1 a 12,5 p.p. (IC95% 3,1 a 17,4) \| | 8,1; 12,5; 3,1; 17,4 | `docs/auditoria/r8_f2_c1.csv` | cenario REGRA: D_L, D_U, LI, LS | `test_r24_leitura_principal_e_arredondamento` |
| 102 | \| 5% da renda imputada nos extremos (pior caso, não estimativa) \| −16,5 a 35,4 p.p. \| | 5; 16,5; 35,4 | `docs/auditoria/r8_f2_c1.csv` | cenario (g) 5%: D_L, D_U | `test_r24_leitura_principal_e_arredondamento` |

### R8.2.4 ([ficha](studies/R8.2.4/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 91 | troca de 6,1 p.p. de branca para negra, a queda vai a 10,7 p.p. se quem troca ganha como quem foi observado | 6,1; 10,7 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido, selecao = ρ medido: t_pp, queda_com_class_2012 | `test_revisao5_textos_ressalvas_das_fichas` |
| 92 | trocando, ou a −5,9 p.p. (o hiato aumenta) se ganha como a média das pessoas brancas (tabela abaixo). | 5,9 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido, selecao = aleatória: t_pp, queda_com_class_2012 | `test_revisao5_textos_ressalvas_das_fichas` |
| 100 | \| Troca de 6,1 p.p. de branca para negra (soma das trocas no painel, que não mede deslocamento da população), com quem troca ganhando como quem foi observado trocando \| 10,7 p.p. \| | 6,1; 10,7 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido, selecao = ρ medido: t_pp, queda_com_class_2012 | `test_r24_leitura_principal_e_arredondamento` |
| 101 | \| A mesma troca de 6,1 p.p., com quem troca ganhando como a média das pessoas brancas \| −5,9 p.p. (o hiato aumenta) \| | 6,1; 5,9 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido, selecao = aleatória: t_pp, queda_com_class_2012 | `test_r24_leitura_principal_e_arredondamento` |
| 104 | A soma de 6,1 p.p. é um cenário, não a medida de quantas pessoas mudaram de cor declarada na população. A faixa principal | 6,1 | `docs/auditoria/r8_f2_limites_troca_selecao.csv` | cenario_t = t medido: t_pp | — |

### FR3 ([ficha](studies/FR3/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 197 | PNADC mostra só 2,9 p.p. de queda de 2019 para 2022 (IC −2,6 a 8,4), e a RAIS, registro administrativo que não | 2,9; 2,6; 8,4 | `docs/auditoria/faseR_f3_rais.csv` | linha 0 (principal): delta_PF, ep_delta_PF (IC = ± 1,96 EP) | `test_f3_rais_categoria_e_textos` |
| 198 | depende de entrevista, mostra o hiato dos vínculos subindo 2,4 p.p. (de 44,8% para 47,2%; 29% a 33% dos vínculos sem | 2,4; 44,8; 47,2; 29; 33 | `docs/auditoria/faseR_f3_rais.csv` | linha 0 (principal): delta_RAIS, H_RAIS_2019, H_RAIS_2022, pct_sem_raca_2019/2022 | `test_f3_rais_categoria_e_textos` |
| 199 | raça), e ele sobe nas 3 especificações (de 2,4 a 7,2 p.p.): a queda não aparece com precisão entre os formais, e a RAIS não testa a rival da mudança de coleta e de quem | 3; 2,4; 7,2 | `docs/auditoria/faseR_f3_rais.csv` | todas as especificações: −delta_RAIS (mín. e máx.); 3 = número de especificações | `test_d82_frases_alinhadas_as_fichas` |

### D1 ([ficha](studies/D1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 226 | Na escala da manchete (razão de médias), cerca de 71% do hiato de renda entre brancos e negros ocupados está | 71 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp | `test_readme_instrucao_27_para_22_e_71_associado`, `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 227 | **associado** a idade, sexo, instrução, território, horas, vínculo, ocupação e atividade (2025–26). Os 29% restantes | 26; 29 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 228 | equivalem a cerca de 16% de renda média e não são medida de discriminação nem de sua ausência. Em médias geométricas | 16 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 229 | (log), a parte associada é 78%; a escala muda a leitura em cerca de 7 p.p. Na escala da manchete, instrução, ocupação | 78; 7 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp; escala ∈ {PPML, log-OLS} | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 230 | e vínculo são os blocos com maior parte associada. Desde 2012, a parte associada à instrução caiu de 27% para 22% do | 27; 22 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, escala = PPML, bloco = Instrução (VD3004), amostra ∈ {2012, 2025T3-2026T2}: pct_do_bruto | `test_readme_instrucao_27_para_22_e_71_associado` |
| 237 | Comparando pessoas com as mesmas características observáveis, sobra uma diferença de cerca de 16% na renda média (10% | 16; 10 | `docs/auditoria/faseR_d1_shapley.csv` | raca = Negra, amostra = 2025T3-2026T2, bloco ∈ {E0 (bruto), E8 (completo)}: valor_lp; escala ∈ {PPML, log-OLS} | `test_revisao5_manchetes_d1_i1_cotas_ef6` |

### D4 ([ficha](studies/D4/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 251 | que no resto da UF (+0,072 log-pontos; IC 0,054 a 0,090); na especificação pré-registrada (idade, sexo e instrução), | 0,072; 0,054; 0,090 | `data/processed/d4_territorio.parquet` | periodo = 2025T3-2026T2, grupo = Capital − Resto da UF, especificacao = condicional (idade, sexo, instrução, território): estimativa, ic_inferior, ic_superior | `test_revisao5_textos_ressalvas_das_fichas` |
| 252 | a diferença é −0,008 (IC −0,027 a 0,011) e não se distingue de zero ([D4](docs/studies/D4/ficha.md)). O hiato cresce | 0,008; 0,027; 0,011 | `data/processed/d4_territorio.parquet` | periodo = 2025T3-2026T2, grupo = Capital − Resto da UF, especificacao = condicional (idade, sexo, instrução): estimativa, ic_inferior, ic_superior | `test_revisao5_textos_ressalvas_das_fichas` |

### EF6 ([ficha](studies/EF6/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 284 | superior com cor declarada, a proporção dos negros que entram em Medicina é cerca da metade da dos brancos (0,8% × | 0,8 | `docs/auditoria/r8_f5_ef6_alto_retorno.csv` | ano = 2023, grupo = Medicina (CINE 0912…): pct_dos_ing_negros | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 285 | 1,6% em 2023, razão 0,50, Medicina pela CINE 0912; pelo nome do curso, que inclui Biomedicina, a razão é 0,68; | 1,6; 0,50; 0912; 0,68 | `docs/auditoria/r8_f5_ef6_alto_retorno.csv` | ano = 2023, grupo ∈ {Medicina (CINE 0912…), Medicina (E6: nome)}: pct_dos_ing_brancos, razao_N_sobre_B | `test_d82_frases_alinhadas_as_fichas`, `test_revisao5_manchetes_d1_i1_cotas_ef6` |

### I1 ([ficha](studies/I1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 310 | No Brasil, o Censo 2022 e a PNAD Contínua ficam a 3,3 p.p. uma da outra no hiato de renda do trabalho entre brancos e | 3,3 | `docs/auditoria/r8_f3_i1_decisao.json` | dif_brasil | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 311 | negros (sem diferença detectada; menor diferença detectável ≈ 6,5 p.p.); entre quem ganha até R$ 50 mil, a distância | 6,5; 50 | `docs/auditoria/r8_f3_i1_decisao.json`; `docs/auditoria/r8_f3_i1_cortes.csv` | emd_dif_brasil; maior corte (corte = R$ 50 mil) | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 312 | cai para no máximo 1,1 p.p. Pelo critério fixado antes da comparação, a validação Censo × PNADC falhou nas UFs: a | 1,1 | `docs/auditoria/r8_f3_i1_cortes.csv` | corte ∈ {R$ 10 a 50 mil}, modo ∈ {exclusão, truncamento}: max \|dif\| | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 313 | correlação entre os estados foi 0,586, abaixo do limiar de 0,6. Corrigida pelo ruído amostral da PNADC por UF, seria | 0,586; 0,6 | `docs/auditoria/r8_f3_i1_decisao.json` | pearson; limiar = r8_f3_i1.LIMIAR_R | `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 314 | 0,78, o que não muda o resultado do critério ([I1](docs/studies/I1/ficha.md), [R8.3.4](docs/studies/R8.3.4/ficha.md)). | 0,78 | `docs/auditoria/r8_f3_i1_decisao.json` | disatenuada | `test_revisao5_manchetes_d1_i1_cotas_ef6` |

### R8.3.6 ([ficha](studies/R8.3.6/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 328 | pessoas brancas é 1,63 vez o de pessoas negras (IC 1,59 a 1,66); sem veículos, 1,35. Pelo critério fixado antes da | 1,63; 1,59; 1,66; 1,35 | `docs/auditoria/r8_f3_pof_razoes.csv` | grupo = Branca ÷ Negra; especificacao ∈ {principal: preço de novo, sensibilidade (Desvio 30): sem veículos}: estimativa, ic_inferior, ic_superior | `test_revisao5_textos_ressalvas_das_fichas` |

### R8.3.5 ([ficha](studies/R8.3.5/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 336 | Cerca de 17% das pessoas não são reencontradas na visita seguinte; sem supor que essa perda é aleatória, os dados não | 17 | `docs/auditoria/r8_f3_h42_manski.csv` | definicao = D1, transicao = T2, periodo = 2012–2026, raca ∈ {Branca, Negra}: 1 − f_encontrados, ponderado por n_elegiveis | `test_revisao5_textos_ressalvas_das_fichas` |

### G1 ([ficha](studies/G1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 339 | Lei de Cotas (Onda 5, [G1](docs/studies/G1/ficha.md)): contra a média de 2009–2011, a parcela de negros entre os | 5 | `docs/auditoria/r8_f4_g1_decisao.json` | — | — |
| 340 | ingressantes das federais tratadas mudou entre −3 e +15 p.p. em 2016–2019, conforme se contem os ingressantes sem cor | 3; 15 | `docs/auditoria/r8_f4_g1_decisao.json` | decisão C3 principal: limites em ponto (via src/processing/legendas_ondas.numeros: g1_ponto_ini, g1_ponto_fim) | `test_g1_conjunto_em_ponto_do_readme_bate_com_a_decisao_c3` |
| 341 | como negros ou não; com a incerteza, o conjunto vai de −19 a +25 p.p. e inclui zero. Não é possível afirmar que a lei | 19; 25 | `docs/auditoria/faseR_g1_boot.csv` | União IC95 inferior/superior 2016–2019: valor | `test_g1_conjunto_em_ponto_do_readme_bate_com_a_decisao_c3`, `test_g1_segundo_calculo_bate_e_readme` |
| 344 | duas coisas. Com estes dados, o desenho só detectaria com 80% de chance um efeito de cerca de 9 p.p. entre declarados | 80; 9 | `docs/auditoria/faseR_g1_boot.csv` | EMD Y1 2016–2019: valor; poder = faseR_g1_boot.Z_EMD | `test_g1_segundo_calculo_bate_e_readme`, `test_revisao5_manchetes_d1_i1_cotas_ef6` |
| 345 | e de 15 a 22 p.p. nos limites. | 15; 22 | `docs/auditoria/faseR_g1_boot.csv` | EMD Y1c e EMD Y1b 2016–2019: valor | `test_g1_segundo_calculo_bate_e_readme` |

### auditoria ([ficha](studies/auditoria/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 428 | arquivos públicos originais, sem o código do Hub, chega aos mesmos valores em 129 de 132 itens conferidos, e os 66 | 129; 132; 66 | `docs/auditoria/fase6_f3.csv` | linhas sem as segundas leituras (alvo di*): veredito reproduz / total / texto = igual | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 429 | números do texto que não são constantes saem iguais ([docs/auditoria/fase6_f3.md](docs/auditoria/fase6_f3.md)). Os 3 | 3 | `docs/auditoria/fase6_f3.csv` | linhas sem as segundas leituras com veredito diferente de reproduz (todas do bloco 1) | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### SA0 ([ficha](studies/SA0/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 438 | - Em 2022, o SIM e o SINASC tinham no máximo 2,6% de registros sem cor nos grupos de causa e nos nascidos vivos; nos | 2,6 | `docs/auditoria/r8_f6_q_regras.csv` | fonte SIM/SINASC, ano 2022, pct_ignorado: máximo dos grupos de causa e nascidos vivos; recorte '<1 ano' | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 439 | óbitos de menores de 1 ano, 6,1%. [SA0](docs/studies/SA0/ficha.md) | 1; 6,1 | `docs/auditoria/r8_f6_q_regras.csv` | fonte SIM/SINASC, ano 2022, pct_ignorado: máximo dos grupos de causa e nascidos vivos; recorte '<1 ano' | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 440 | - A tendência da razão de óbitos entre negros e brancos por causas externas, mal definidas, endócrinas e entre 15 e 29 | 15; 29 | `docs/auditoria/r8_f6_q_regras.csv` | fonte SIM/SINASC, ano 2022, pct_ignorado: máximo dos grupos de causa e nascidos vivos; recorte '<1 ano' | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### HB0 ([ficha](studies/HB0/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 443 | - No Censo 2022, a cor ficou sem resposta ou foi imputada pelo IBGE em menos de 0,02% dos moradores; na PNADC, em | 0,02 | `docs/auditoria/r8_f6_hb0_censo_uf.csv`; `docs/auditoria/r8_f6_hb0_pnadc.csv` | uf BR: pct_ign_ou_imp (Censo); máximo de pct_ign (PNADC 2016–2025); 100 − pct_conc_grupo. Limites escritos no gerador, conferidos por teste | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 444 | menos de 0,05%. Em cerca de um em cada quatro domicílios há moradores de grupo de cor diferente do responsável; por | 0,05 | `docs/auditoria/r8_f6_hb0_censo_uf.csv`; `docs/auditoria/r8_f6_hb0_pnadc.csv` | uf BR: pct_ign_ou_imp (Censo); máximo de pct_ign (PNADC 2016–2025); 100 − pct_conc_grupo. Limites escritos no gerador, conferidos por teste | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### VI0 ([ficha](studies/VI0/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 446 | - Em 2022, 1,4% dos homicídios no SIM não tinham cor registrada. [VI0](docs/studies/VI0/ficha.md) | 1,4 | `docs/auditoria/r8_f6_q_completude.csv` | recorte homicidio, uf BR, ano 2022, pct_ignorado | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### SA1 ([ficha](studies/SA1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 450 | - Por causas externas, a taxa padronizada de pessoas negras foi 30% maior que a de brancas em 2022 (27% padronizando | 30; 27 | `docs/auditoria/r8_f6_sa1_principal.csv`; `docs/auditoria/r8_f6_sa1_por_raca.csv`; `docs/auditoria/r8_f6_sa1_por_uf.csv` | grupo externas: r_as, r_asu; por_raca externas × Parda: r_as; por_uf publicavel: mínimo e máximo de r_as | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 451 | também por UF); entre pardos, 44% maior. Sem leitura de causa. [SA1](docs/studies/SA1/ficha.md) | 44 | `docs/auditoria/r8_f6_sa1_principal.csv`; `docs/auditoria/r8_f6_sa1_por_raca.csv`; `docs/auditoria/r8_f6_sa1_por_uf.csv` | grupo externas: r_as, r_asu; por_raca externas × Parda: r_as; por_uf publicavel: mínimo e máximo de r_as | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 452 | - A razão padronizada Negra ÷ Branca varia entre UFs, de 0,54 a 1,66: abaixo de 1 em todas as UFs do Sul e do Sudeste | 0,54; 1,66; 1 | `docs/auditoria/r8_f6_sa1_principal.csv`; `docs/auditoria/r8_f6_sa1_por_raca.csv`; `docs/auditoria/r8_f6_sa1_por_uf.csv` | grupo externas: r_as, r_asu; por_raca externas × Parda: r_as; por_uf publicavel: mínimo e máximo de r_as | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### SA2 ([ficha](studies/SA2/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 456 | - Em 2024, 77% das mães negras e 85% das brancas fizeram 7 ou mais consultas de pré-natal. Comparando mães da mesma UF | 77; 85; 7 | `docs/auditoria/r8_f6_sa2_prenatal.csv`; `docs/auditoria/r8_f6_sa2_prenatal_serie.csv`; `docs/auditoria/r8_f6_sa2_rmm.csv` | prenatal 2024: '7+ consultas' e '1o trimestre' (p_N, p_B, bruta, pad); série 2015 '7+ consultas' bruta; rmm 2022-24 Brasil Negra e Preta razao_razao | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 457 | e da mesma faixa de idade, a diferença cai de 8,3 para 4,3 pontos; em 2015, era de 18 pontos. É registro de | 8,3; 4,3; 18 | `docs/auditoria/r8_f6_sa2_prenatal.csv`; `docs/auditoria/r8_f6_sa2_prenatal_serie.csv`; `docs/auditoria/r8_f6_sa2_rmm.csv` | prenatal 2024: '7+ consultas' e '1o trimestre' (p_N, p_B, bruta, pad); série 2015 '7+ consultas' bruta; rmm 2022-24 Brasil Negra e Preta razao_razao | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 458 | consultas, não qualidade do pré-natal. Começar o pré-natal no 1º trimestre: 83% das mães negras e 89% das brancas em | 1; 83; 89 | `docs/auditoria/r8_f6_sa2_prenatal.csv`; `docs/auditoria/r8_f6_sa2_prenatal_serie.csv`; `docs/auditoria/r8_f6_sa2_rmm.csv` | prenatal 2024: '7+ consultas' e '1o trimestre' (p_N, p_B, bruta, pad); série 2015 '7+ consultas' bruta; rmm 2022-24 Brasil Negra e Preta razao_razao | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 459 | 2024; entre mães da mesma UF e idade, a diferença é de 4,0 pontos. [SA2](docs/studies/SA2/ficha.md) | 4,0 | `docs/auditoria/r8_f6_sa2_prenatal.csv`; `docs/auditoria/r8_f6_sa2_prenatal_serie.csv`; `docs/auditoria/r8_f6_sa2_rmm.csv` | prenatal 2024: '7+ consultas' e '1o trimestre' (p_N, p_B, bruta, pad); série 2015 '7+ consultas' bruta; rmm 2022-24 Brasil Negra e Preta razao_razao | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 460 | - Em 2022–2024, a mortalidade materna registrada de mulheres negras foi 16% maior que a de brancas; a de mulheres | 16 | `docs/auditoria/r8_f6_sa2_prenatal.csv`; `docs/auditoria/r8_f6_sa2_prenatal_serie.csv`; `docs/auditoria/r8_f6_sa2_rmm.csv` | prenatal 2024: '7+ consultas' e '1o trimestre' (p_N, p_B, bruta, pad); série 2015 '7+ consultas' bruta; rmm 2022-24 Brasil Negra e Preta razao_razao | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 461 | pretas, 78% maior. No Norte e no Nordeste, a registrada de negras ficou abaixo da de brancas. A mortalidade infantil | 78 | `docs/auditoria/r8_f6_sa2_prenatal.csv`; `docs/auditoria/r8_f6_sa2_prenatal_serie.csv`; `docs/auditoria/r8_f6_sa2_rmm.csv` | prenatal 2024: '7+ consultas' e '1o trimestre' (p_N, p_B, bruta, pad); série 2015 '7+ consultas' bruta; rmm 2022-24 Brasil Negra e Preta razao_razao | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### SA3 ([ficha](studies/SA3/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 464 | - Na PNS 2019, 7% dos adultos negros e 5% dos brancos avaliavam a própria saúde como ruim ou muito ruim; a diferença | 7; 5 | `docs/auditoria/r8_f6_sa3_resultados.csv` | ano 2019, quesitos A1 (p_a, p_b), A2 (delta_b, delta_p), A3 (p_a, p_b, delta_p); padronização idade × sexo × UF | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 465 | se mantém entre pessoas de mesma idade, sexo e UF. 19% dos adultos negros e 37% dos brancos tinham plano de saúde | 19; 37 | `docs/auditoria/r8_f6_sa3_resultados.csv` | ano 2019, quesitos A1 (p_a, p_b), A2 (delta_b, delta_p), A3 (p_a, p_b, delta_p); padronização idade × sexo × UF | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 466 | médico em 2019; entre pessoas de mesma idade, sexo e UF, a diferença ainda é de 14 pontos. A diferença na consulta | 14 | `docs/auditoria/r8_f6_sa3_resultados.csv` | ano 2019, quesitos A1 (p_a, p_b), A2 (delta_b, delta_p), A3 (p_a, p_b, delta_p); padronização idade × sexo × UF | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 467 | ao médico nos últimos 12 meses (5,5 pontos) cai para 1,9 entre pessoas de mesma idade, sexo e UF. Escolaridade e | 12; 5,5; 1,9 | `docs/auditoria/r8_f6_sa3_resultados.csv` | ano 2019, quesitos A1 (p_a, p_b), A2 (delta_b, delta_p), A3 (p_a, p_b, delta_p); padronização idade × sexo × UF | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### HB1 ([ficha](studies/HB1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 472 | - Em 2025, 63% das pessoas negras e 77% das brancas viviam em domicílio com esgoto ligado à rede geral ou a fossa | 63; 77 | `docs/auditoria/r8_f6_hb1_antes_depois.csv` | situacao 'nas duas', tabela racial, indicador esgoto_adequado, ano 2025, Negra e Branca: media_depois | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 473 | ligada à rede (PNAD Contínua, Visita 1; cada morador pela própria cor). [HB1](docs/studies/HB1/ficha.md) | 1 | `docs/auditoria/r8_f6_hb1_antes_depois.csv` | situacao 'nas duas', tabela racial, indicador esgoto_adequado, ano 2025, Negra e Branca: media_depois | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### HB2 ([ficha](studies/HB2/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 474 | - No Censo 2022, 59% dos domicílios com responsável negro e 73% dos com responsável branco tinham esgoto ligado à rede | 59; 73 | `docs/auditoria/r8_f6_hb2_amostra.csv`; `docs/auditoria/r8_f6_hb2_decisao.json`; `docs/auditoria/r8_f6_hb2_universo_decomp.csv` | amostra nivel BR: I2, I6, I7 por N e B; decisao W['I2']; universo_decomp I2 responsavel X 1 e 2: entre_mun ÷ delta | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 476 | responsável). Cerca de 72% dessa diferença acompanha onde os domicílios estão (UF, urbano/rural e tipo de setor) e | 72 | `docs/auditoria/r8_f6_hb2_amostra.csv`; `docs/auditoria/r8_f6_hb2_decisao.json`; `docs/auditoria/r8_f6_hb2_universo_decomp.csv` | amostra nivel BR: I2, I6, I7 por N e B; decisao W['I2']; universo_decomp I2 responsavel X 1 e 2: entre_mun ÷ delta | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 477 | cerca de 28% aparece dentro dessas áreas; com os dados de todos os setores, entre 76% e 77% fica entre municípios. | 28; 76; 77 | `docs/auditoria/r8_f6_hb2_amostra.csv`; `docs/auditoria/r8_f6_hb2_decisao.json`; `docs/auditoria/r8_f6_hb2_universo_decomp.csv` | amostra nivel BR: I2, I6, I7 por N e B; decisao W['I2']; universo_decomp I2 responsavel X 1 e 2: entre_mun ÷ delta | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 479 | negro são menos próprios (70% × 73%) e mais adensados (14% × 7% com mais de 2 moradores por dormitório). | 70; 73; 14; 7; 2 | `docs/auditoria/r8_f6_hb2_amostra.csv`; `docs/auditoria/r8_f6_hb2_decisao.json`; `docs/auditoria/r8_f6_hb2_universo_decomp.csv` | amostra nivel BR: I2, I6, I7 por N e B; decisao W['I2']; universo_decomp I2 responsavel X 1 e 2: entre_mun ÷ delta | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### HB3 ([ficha](studies/HB3/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 481 | - Na POF 2017–18, entre moradias próprias já pagas, o aluguel que os moradores estimam para a casa é em média 1,8 | 18; 1,8 | `docs/auditoria/r8_f6_hb3_resultados.csv` | especificação principal: PPML 'hiato' (exp da estimativa) e 'R =' (1 − R) | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 483 | aritmética, cerca de 66% dessa diferença acompanha tamanho, saneamento, paredes e UF/urbano-rural; o restante | 66 | `docs/auditoria/r8_f6_hb3_resultados.csv` | especificação principal: PPML 'hiato' (exp da estimativa) e 'R =' (1 − R) | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### VI1 ([ficha](studies/VI1/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 490 | - Em 2022, a taxa de homicídio de pessoas negras foi 2,5 vezes a de pessoas brancas, comparando pessoas de mesma idade | 2,5 | `docs/auditoria/r8_f6_vi1_principal.csv`; `docs/auditoria/r8_f6_vi1_por_raca.csv`; `docs/auditoria/r8_f6_vi1_y35_taxas.csv` | regra homicidio e 'homicidio 15-29': r_as, r_asu, IC, lim_r_asu, pct_cor_ignorada, peso_indeterminada_pct; por_raca homicidio Parda e Preta r_as; y35 regiao Brasil Negra e Branca | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 491 | e sexo; comparando também dentro da mesma UF, 2,18 vezes (IC 95% [2,13; 2,23]). Mesmo se todas as mortes de intenção | 2,18; 95; 2,13; 2,23 | `docs/auditoria/r8_f6_vi1_principal.csv`; `docs/auditoria/r8_f6_vi1_por_raca.csv`; `docs/auditoria/r8_f6_vi1_y35_taxas.csv` | regra homicidio e 'homicidio 15-29': r_as, r_asu, IC, lim_r_asu, pct_cor_ignorada, peso_indeterminada_pct; por_raca homicidio Parda e Preta r_as; y35 regiao Brasil Negra e Branca | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 492 | indeterminada fossem homicídios, a razão seria 1,9. 1,1% dos homicídios não têm cor registrada e as mortes de | 1,9; 1,1 | `docs/auditoria/r8_f6_vi1_principal.csv`; `docs/auditoria/r8_f6_vi1_por_raca.csv`; `docs/auditoria/r8_f6_vi1_y35_taxas.csv` | regra homicidio e 'homicidio 15-29': r_as, r_asu, IC, lim_r_asu, pct_cor_ignorada, peso_indeterminada_pct; por_raca homicidio Parda e Preta r_as; y35 regiao Brasil Negra e Branca | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 493 | intenção indeterminada são 25% de homicídios + indeterminadas no Brasil. [VI1](docs/studies/VI1/ficha.md) | 25 | `docs/auditoria/r8_f6_vi1_principal.csv`; `docs/auditoria/r8_f6_vi1_por_raca.csv`; `docs/auditoria/r8_f6_vi1_y35_taxas.csv` | regra homicidio e 'homicidio 15-29': r_as, r_asu, IC, lim_r_asu, pct_cor_ignorada, peso_indeterminada_pct; por_raca homicidio Parda e Preta r_as; y35 regiao Brasil Negra e Branca | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 494 | - Entre 15 e 29 anos, a razão foi 3,0 (idade e sexo) e 2,6 (também por UF); com todas as mortes de intenção | 15; 29; 3,0; 2,6 | `docs/auditoria/r8_f6_vi1_principal.csv`; `docs/auditoria/r8_f6_vi1_por_raca.csv`; `docs/auditoria/r8_f6_vi1_y35_taxas.csv` | regra homicidio e 'homicidio 15-29': r_as, r_asu, IC, lim_r_asu, pct_cor_ignorada, peso_indeterminada_pct; por_raca homicidio Parda e Preta r_as; y35 regiao Brasil Negra e Branca | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 495 | indeterminada, 2,5. Sem cor registrada: 1,0%. A diferença é maior entre pardos (razão 2,8) que entre pretos (1,4). É | 2,5; 1,0; 2,8; 1,4 | `docs/auditoria/r8_f6_vi1_principal.csv`; `docs/auditoria/r8_f6_vi1_por_raca.csv`; `docs/auditoria/r8_f6_vi1_y35_taxas.csv` | regra homicidio e 'homicidio 15-29': r_as, r_asu, IC, lim_r_asu, pct_cor_ignorada, peso_indeterminada_pct; por_raca homicidio Parda e Preta r_as; y35 regiao Brasil Negra e Branca | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 497 | - Óbitos registrados no SIM como intervenção legal: 1,75 por 100 mil pessoas negras por ano em 2022–2024, contra 0,53 | 1,75; 100; 0,53 | `docs/auditoria/r8_f6_vi1_principal.csv`; `docs/auditoria/r8_f6_vi1_por_raca.csv`; `docs/auditoria/r8_f6_vi1_y35_taxas.csv` | regra homicidio e 'homicidio 15-29': r_as, r_asu, IC, lim_r_asu, pct_cor_ignorada, peso_indeterminada_pct; por_raca homicidio Parda e Preta r_as; y35 regiao Brasil Negra e Branca | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 498 | entre brancas (razão bruta 3,3). O registro pode ser incompleto (subnotificação) e não equivale a letalidade | 3,3 | `docs/auditoria/r8_f6_vi1_principal.csv`; `docs/auditoria/r8_f6_vi1_por_raca.csv`; `docs/auditoria/r8_f6_vi1_y35_taxas.csv` | regra homicidio e 'homicidio 15-29': r_as, r_asu, IC, lim_r_asu, pct_cor_ignorada, peso_indeterminada_pct; por_raca homicidio Parda e Preta r_as; y35 regiao Brasil Negra e Branca | `test_secao_saude_moradia_violencia_igual_as_fichas` |

### VI2 ([ficha](studies/VI2/ficha.md))

| Linha | Trecho do README | Números | Tabela | Chave | Teste |
|---|---|---|---|---|---|
| 500 | - Entre jovens de 15 a 29 anos com a mesma escolaridade, a taxa de homicídio de negros foi maior que a de brancos em | 15; 29 | `docs/auditoria/r8_f6_vi2_taxas.csv`; `docs/auditoria/r8_f6_vi2_decisao.json` | cenário principal, níveis L1, L2, L3 e bruta: razao, taxa_negra, taxa_branca; decisao controle esc_ignorada_pct | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 501 | todos os níveis, em 2022–2024: 2,6 vezes até o fundamental incompleto, 2,1 vezes do fundamental completo ao médio | 2,6; 2,1 | `docs/auditoria/r8_f6_vi2_taxas.csv`; `docs/auditoria/r8_f6_vi2_decisao.json` | cenário principal, níveis L1, L2, L3 e bruta: razao, taxa_negra, taxa_branca; decisao controle esc_ignorada_pct | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 502 | completo e 2,2 vezes no superior. Sem separar por escolaridade, 3,2 vezes. Ressalva: 14% dos óbitos sem escolaridade | 2,2; 3,2; 14 | `docs/auditoria/r8_f6_vi2_taxas.csv`; `docs/auditoria/r8_f6_vi2_decisao.json` | cenário principal, níveis L1, L2, L3 e bruta: razao, taxa_negra, taxa_branca; decisao controle esc_ignorada_pct | `test_secao_saude_moradia_violencia_igual_as_fichas` |
| 504 | duas raças: de 225 para 4,8 por 100 mil por ano entre jovens negros e de 86 para 2,2 entre brancos. Parte da | 225; 4,8; 100; 86; 2,2 | `docs/auditoria/r8_f6_vi2_taxas.csv`; `docs/auditoria/r8_f6_vi2_decisao.json` | cenário principal, níveis L1, L2, L3 e bruta: razao, taxa_negra, taxa_branca; decisao controle esc_ignorada_pct | `test_secao_saude_moradia_violencia_igual_as_fichas` |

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
