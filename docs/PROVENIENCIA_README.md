# Proveniência dos números do README

<!-- Gerado por `python -m src.auditoria.proveniencia_readme`; não editar à mão. -->

Registro: [`docs/proveniencia/numeros_readme.csv`](proveniencia/numeros_readme.csv), uma entrada por linha do README com número (revisão 5, 22/12/2026). Definições no início de `src/auditoria/proveniencia_readme.py`.
Os indicadores são **separados** e não se somam.

| Indicador | Números | % |
|---|---|---|
| Números no README (fora anos e marcadores) | 458 em 214 linhas | 100% |
| Proveniência identificada (ficha, tabela, chave, gerador, período) | 198 | 43% |
| Pegos por teste automático (mutação) | 287 | 63% |
| Reproduzidos de ponta a ponta (microdado → tabela → README) | 170 | 37% |

Reproduzido de ponta a ponta = proveniência identificada, número pego por teste que o compara com a tabela, e cada tabela da linha igual numa reprodução em clone limpo: a r25 (13–15/12/2026, main `9ed97de`, roteiro inteiro) ou a da revisão 6 (29–30/12/2026, `03c1353`, só os passos da manchete, T, E1, C, D e D1; [revisao6_reproducao](auditoria/revisao6_reproducao.md)); mesma máquina, tolerância 1e-9, e sem mudança no git desde então. Linhas: L008, L157, L158, L009, L010, L011, L012, L013, L031, L033, L034, L035, L049, L050, L051, L060, L061, L062, L064, L065, L066, L067, L069, L159, L160, L076, L078, L079, L088, L163, L165, L095, L096, L097, L166, L167, L168, L169, L170, L171, L172, L173, L174, L175, L176, L177, L178, L179, L180, L181, L182, L183, L184, L185, L186, L187, L188, L189, L190, L191, L192, L193, L194, L195, L196, L197, L198, L199, L200, L201, L202, L203, L204, L217, L218. Um número só conta aqui se o registro o liga a uma tabela; os pendentes não entram, mesmo que a tabela deles tenha saído igual. Não é reprodução em outra máquina nem por outra pessoa.

Pendente = origem não reconstruída nesta revisão; não quer dizer número errado, quer dizer que o registro ainda não aponta tabela, chave e gerador.

| id | Situação | Números | Testados | Ficha | Tabela |
|---|---|---|---|---|---|
| L001 | pendente | 1 | — | — | — |
| L002 | pendente | 1 | — | — | — |
| L003 | pendente | 1 | 4 | — | — | — |
| L004 | pendente | 4 | — | — | — |
| L005 | pendente | 5 | — | — | — |
| L006 | pendente | 6 | — | — | — |
| L007 | pendente | 2 | 6 | 4 | 6 | — | — | — |
| L008 | identificada | 74,2 | 65,7 | 8,6 | 2,7 | 14,5 | 74,2 | 65,7 | 8,6 | 2,7 | 14,5 | docs/studies/R8.2.0/ficha.md | data/processed/hiato_racial.parquet;docs/auditoria/r8_f2_c1_base.json |
| L157 | identificada | 6,1 | 10,7 | 6,1 | 10,7 | docs/studies/R8.2.4/ficha.md | docs/auditoria/r8_f2_limites_troca_selecao.csv |
| L158 | identificada | 5,9 | 5,9 | docs/studies/R8.2.4/ficha.md | docs/auditoria/r8_f2_limites_troca_selecao.csv |
| L009 | identificada | 8,6 | 2,7 | 14,5 | 8,6 | 2,7 | 14,5 | docs/studies/R8.2.0/ficha.md | docs/auditoria/r8_f2_c1_base.json |
| L010 | identificada | 8,1 | 12,5 | 3,1 | 17,4 | 8,1 | 12,5 | 3,1 | 17,4 | docs/studies/R8.2.0/ficha.md | docs/auditoria/r8_f2_c1.csv |
| L011 | identificada | 6,1 | 10,7 | 6,1 | 10,7 | docs/studies/R8.2.4/ficha.md | docs/auditoria/r8_f2_limites_troca_selecao.csv |
| L012 | identificada | 6,1 | 5,9 | 6,1 | 5,9 | docs/studies/R8.2.4/ficha.md | docs/auditoria/r8_f2_limites_troca_selecao.csv |
| L013 | identificada | 5 | 16,5 | 35,4 | 16,5 | 35,4 | docs/studies/R8.2.0/ficha.md | docs/auditoria/r8_f2_c1.csv |
| L014 | identificada | 6,1 | — | docs/studies/R8.2.4/ficha.md | docs/auditoria/r8_f2_limites_troca_selecao.csv |
| L015 | pendente | 0,16 | — | — | — |
| L016 | pendente | 58 | — | — | — |
| L017 | pendente | 19,5 | 37,2 | 19,5 | 37,2 | — | — |
| L018 | pendente | 74,2 | 65,7 | — | — | — |
| L019 | pendente | 8,1 | 12,5 | 3,1 | 17,4 | 8,1 | 12,5 | — | — |
| L020 | pendente | 3 | 3,6 | 1,7 | 3 | 3,6 | 1,7 | — | — |
| L021 | pendente | 1,6 | 1,6 | — | — |
| L022 | pendente | 6,1 | 5,9 | 5 | 6,1 | 5,9 | 5 | — | — |
| L023 | pendente | 16,5 | 35,4 | 16,5 | 35,4 | — | — |
| L024 | pendente | 8,1 | 8,6 | 8,1 | 8,6 | — | — |
| L025 | pendente | 13,4 | 13,9 | 66 | 60 | 13,4 | 13,9 | — | — |
| L026 | pendente | 18 | 0 | — | — | — |
| L027 | pendente | 1 | 0 | — | — | — |
| L028 | pendente | 1 | 16 | — | — | — |
| L029 | pendente | 21 | 4 | — | — | — |
| L030 | pendente | 1 | — | — | — |
| L031 | identificada | 65,7 | 60 | 65,7 | 60 | docs/studies/R8.2.0/ficha.md | data/processed/hiato_racial.parquet |
| L032 | pendente | 17,5 | 17,5 | — | — |
| L033 | identificada | 29 | 15 | 29 | 15 | docs/studies/T/ficha.md | data/processed/t2_pobreza.parquet |
| L034 | identificada | 8,30 | 32 | 32 | docs/studies/T/ficha.md | data/processed/t2_pobreza.parquet |
| L035 | identificada | 16 | 2 | 16 | docs/studies/T/ficha.md | data/processed/t2_pobreza.parquet |
| L036 | pendente | 10 | — | — | — |
| L037 | pendente | 9 | 10 | 15 | — | — | — |
| L038 | pendente | 16 | 19 | 14 | — | — | — |
| L039 | pendente | 24 | 136 | — | — | — |
| L040 | pendente | 10 | 31 | 10 | 31 | — | — |
| L041 | pendente | 5,1 | 16,3 | 0,27 | 0,25 | 5,1 | 16,3 | 0,27 | 0,25 | — | — |
| L042 | pendente | 0,99 | 1,17 | 0,99 | 1,17 | — | — |
| L043 | pendente | 2 | — | — | — |
| L044 | pendente | 12 | 75 | 63 | 12 | 75 | 63 | — | — |
| L045 | pendente | 18 | 16 | 36 | 18 | 16 | 36 | — | — |
| L046 | pendente | 10 | 10 | — | — |
| L047 | pendente | 1 | 1 | — | — |
| L048 | pendente | 1,7 | 1,7 | — | — |
| L049 | identificada | 2,9 | 2,6 | 8,4 | 2,9 | 2,6 | 8,4 | docs/studies/FR3/ficha.md | docs/auditoria/faseR_f3_rais.csv |
| L050 | identificada | 2,4 | 44,8 | 47,2 | 29 | 33 | 2,4 | 44,8 | 47,2 | 29 | 33 | docs/studies/FR3/ficha.md | docs/auditoria/faseR_f3_rais.csv |
| L051 | identificada | 3 | 2,4 | 7,2 | 3 | 2,4 | 7,2 | docs/studies/FR3/ficha.md | docs/auditoria/faseR_f3_rais.csv |
| L052 | pendente | 14,1 | 13,9 | 14,1 | 13,9 | — | — |
| L053 | pendente | 10,7 | 5,2 | 16,2 | 10,7 | — | — |
| L054 | pendente | 0,2 | 8,0 | 7,5 | 0,2 | — | — |
| L055 | pendente | 1,6 | 1,6 | — | — |
| L056 | pendente | 0,8 | 2,4 | 0,8 | 2,4 | — | — |
| L057 | pendente | 60 | 60 | — | — |
| L058 | pendente | 0 | 3 | — | — | — |
| L059 | pendente | 8,6 | 9,9 | 2,1 | 8,6 | — | — | — |
| L060 | identificada | 47 | 47 | docs/studies/C1/ficha.md | data/processed/c123_racaxsexo_celulas.parquet |
| L061 | identificada | 14 | 14 | docs/studies/C5/ficha.md | data/processed/c5_trabalho_domestico.parquet |
| L062 | identificada | 8 | 8 | docs/studies/C5/ficha.md | data/processed/c5_trabalho_domestico.parquet |
| L063 | pendente | 3 | — | — | — |
| L064 | identificada | 71 | 71 | docs/studies/D1/ficha.md | docs/auditoria/faseR_d1_shapley.csv |
| L065 | identificada | 26 | 29 | 29 | docs/studies/D1/ficha.md | docs/auditoria/faseR_d1_shapley.csv |
| L066 | identificada | 16 | 16 | docs/studies/D1/ficha.md | docs/auditoria/faseR_d1_shapley.csv |
| L067 | identificada | 78 | 7 | 78 | 7 | docs/studies/D1/ficha.md | docs/auditoria/faseR_d1_shapley.csv |
| L069 | identificada | 16 | 10 | 16 | 10 | docs/studies/D1/ficha.md | docs/auditoria/faseR_d1_shapley.csv |
| L070 | pendente | 27 | — | — | — |
| L071 | pendente | 4 | — | — | — |
| L072 | pendente | 23 | — | — | — |
| L073 | pendente | 2,4 | — | — | — |
| L159 | identificada | 0,072 | 0,054 | 0,090 | 0,072 | 0,054 | 0,090 | docs/studies/D4/ficha.md | data/processed/d4_territorio.parquet |
| L160 | identificada | 0,008 | 0,027 | 0,011 | 0,008 | 0,027 | 0,011 | docs/studies/D4/ficha.md | data/processed/d4_territorio.parquet |
| L074 | pendente | 35 | — | — | — |
| L075 | pendente | 4 | — | — | — |
| L076 | identificada | 14 | 15 | 10 | 10 | docs/studies/E1/ficha.md | data/processed/e1_escolarizacao_idade.parquet |
| L077 | pendente | 15 | 18 | 24 | — | — | — |
| L078 | identificada | 6,9 | 11,8 | 4,9 | 3,7 | 6,2 | 19 | 6,9 | 11,8 | 4,9 | 3,7 | 6,2 | docs/studies/E1/ficha.md | data/processed/e1_escolarizacao_idade.parquet |
| L079 | identificada | 20,5 | 12,8 | 7,7 | 10,3 | 5,2 | 25 | 29 | 15,4 | 18,5 | 20,5 | 12,8 | 7,7 | 10,3 | 5,2 | 15,4 | 18,5 | docs/studies/E1/ficha.md | data/processed/e1_escolarizacao_idade.parquet |
| L080 | pendente | 65 | 49 | — | — | — |
| L081 | pendente | 40 | — | — | — |
| L082 | pendente | 9 | 0,4 | — | — | — |
| L083 | identificada | 0,8 | 0,8 | docs/studies/EF6/ficha.md | docs/auditoria/r8_f5_ef6_alto_retorno.csv |
| L084 | identificada | 1,6 | 0,50 | 0912 | 0,68 | 1,6 | 0,50 | 0912 | 0,68 | docs/studies/EF6/ficha.md | docs/auditoria/r8_f5_ef6_alto_retorno.csv |
| L161 | pendente | 6 | 14 | 15 | 17 | — | docs/studies/EF1/ficha.md | — |
| L162 | pendente | 25 | 29 | — | docs/studies/EF8/ficha.md | — |
| L085 | pendente | 6 | — | — | — |
| L086 | identificada | 3,3 | 3,3 | docs/studies/I1/ficha.md | docs/auditoria/r8_f3_i1_decisao.json |
| L087 | identificada | 6,5 | 50 | 6,5 | 50 | docs/studies/I1/ficha.md | docs/auditoria/r8_f3_i1_decisao.json;docs/auditoria/r8_f3_i1_cortes.csv |
| L088 | identificada | 1,1 | 1,1 | docs/studies/I1/ficha.md | docs/auditoria/r8_f3_i1_cortes.csv |
| L089 | identificada | 0,586 | 0,6 | 0,586 | 0,6 | docs/studies/I1/ficha.md | docs/auditoria/r8_f3_i1_decisao.json |
| L090 | identificada | 0,78 | 0,78 | docs/studies/I1/ficha.md | docs/auditoria/r8_f3_i1_decisao.json |
| L091 | pendente | 30 | — | — | — |
| L092 | pendente | 70 | — | — | — |
| L163 | identificada | 1,63 | 1,59 | 1,66 | 1,35 | 1,63 | 1,59 | 1,66 | 1,35 | docs/studies/R8.3.6/ficha.md | docs/auditoria/r8_f3_pof_razoes.csv |
| L164 | pendente | 2 | — | docs/studies/R8.3.6/ficha.md | — |
| L165 | identificada | 17 | 17 | docs/studies/R8.3.5/ficha.md | docs/auditoria/r8_f3_h42_manski.csv |
| L093 | identificada | 5 | — | docs/studies/G1/ficha.md | docs/auditoria/r8_f4_g1_decisao.json |
| L094 | identificada | 3 | 15 | 3 | 15 | docs/studies/G1/ficha.md | docs/auditoria/r8_f4_g1_decisao.json |
| L095 | identificada | 19 | 25 | 19 | 25 | docs/studies/G1/ficha.md | docs/auditoria/faseR_g1_boot.csv |
| L096 | identificada | 80 | 9 | 80 | 9 | docs/studies/G1/ficha.md | docs/auditoria/faseR_g1_boot.csv |
| L097 | identificada | 15 | 22 | 15 | 22 | docs/studies/G1/ficha.md | docs/auditoria/faseR_g1_boot.csv |
| L099 | pendente | 10 | — | — | — |
| L100 | pendente | 10 | — | — | — |
| L101 | pendente | 37 | 57 | 37 | 57 | — | — |
| L102 | pendente | 20 | 20 | — | — |
| L103 | pendente | 61 | 5.000 | 61 | — | — |
| L104 | pendente | 10 | — | — | — |
| L105 | pendente | 57,3 | 3,4 | 0,76 | 57,3 | 3,4 | 0,76 | — | — |
| L106 | pendente | 4 | 25 | 25 | — | — | — |
| L108 | pendente | 6 | 30 | — | — | — |
| L109 | pendente | 42 | 59 | 48 | 42 | 59 | 48 | — | — |
| L110 | pendente | 54 | 67 | 60 | 54 | 67 | 60 | — | — |
| L111 | pendente | 7,0 | 7,0 | — | — |
| L112 | pendente | 7,9 | 7,9 | — | — |
| L113 | pendente | 3 | 4 | — | — | — |
| L115 | pendente | 3.000 | 3.000 | — | — |
| L116 | pendente | 58 | 76 | 58 | 76 | — | — |
| L117 | pendente | 3.000 | 58 | 50 | 3.000 | — | — | — |
| L118 | pendente | 10 | 1.500 | — | — | — |
| L119 | pendente | 766 | 10 | 5 | 6 | 5 | 6 | — | — |
| L120 | pendente | 1.500 | 2.000 | 3.000 | 5.000 | 10.000 | 4 | 6 | 4 | 6 | — | — |
| L121 | pendente | 621 | 417 | 8 | 8 | 621 | 417 | — | — |
| L122 | pendente | 85 | 85 | — | — |
| L123 | pendente | 565 | 565 | — | — |
| L124 | pendente | 8 | 11 | — | — | — |
| L125 | pendente | 61 | — | — | — |
| L126 | pendente | 61 | — | — | — |
| L127 | pendente | 10 | 10 | 3 | — | — | — |
| L128 | pendente | 181 | — | — | — |
| L129 | pendente | 1 | — | — | — |
| L130 | pendente | 2 | — | — | — |
| L131 | pendente | 3.12 | 15 | 2 | — | — | — |
| L132 | pendente | 7 | 39 | — | — | — |
| L133 | pendente | 58 | 58 | 256 | 58 | 58 | 256 | — | — |
| L134 | pendente | 0 | — | — | — |
| L135 | pendente | 1 | — | — | — |
| L136 | pendente | 8 | 8 | 72 | 8 | 8 | 72 | — | — |
| L137 | pendente | 2 | 13 | 2 | 13 | — | — |
| L138 | pendente | 0,16 | 0,04 | 0,16 | 0,04 | — | — |
| L139 | pendente | 58 | — | — | — |
| L140 | pendente | 10 | 1 | 15 | 58 | 1 | 9 | — | — | — |
| L141 | pendente | 200 | 9 | 5 | 5 | 6 | 0,25 | 0,38 | 10 | 3 | 8 | 3,5 | 0,7 | 0,99 | 1,03 | 4,2 | 3,4 | 3,1 | 17,4 | 2 | 6 | 5 | 5 | 6 | 0,25 | 0,38 | 10 | 3 | 8 | 3,5 | 0,7 | 4,2 | 3,4 | 6 | — | — |
| L142 | pendente | 80 | 1 | — | — | — |
| L143 | pendente | 3 | 8 | 3 | — | — | — |
| L144 | pendente | 8 | 8 | 30 | — | — | — |
| L145 | pendente | 1 | 18 | — | — | — |
| L146 | pendente | 0 | — | — | — |
| L147 | pendente | 58 | — | — | — |
| L148 | pendente | 58 | — | — | — |
| L149 | pendente | 0,1 | 0,1 | — | — |
| L150 | pendente | 4.0 | — | — | — |
| L151 | pendente | 1 | — | — | — |
| L152 | pendente | 2 | — | — | — |
| L153 | pendente | 3 | — | — | — |
| L154 | pendente | 4 | — | — | — |
| L155 | pendente | 5 | — | — | — |
| L156 | pendente | 6 | — | — | — |
| L166 | identificada | 2,6 | 2,6 | docs/studies/SA0/ficha.md | docs/auditoria/r8_f6_q_regras.csv |
| L167 | identificada | 1 | 6,1 | 1 | 6,1 | docs/studies/SA0/ficha.md | docs/auditoria/r8_f6_q_regras.csv |
| L168 | identificada | 15 | 29 | 15 | 29 | docs/studies/SA0/ficha.md | docs/auditoria/r8_f6_q_regras.csv |
| L169 | identificada | 0,02 | 0,02 | docs/studies/HB0/ficha.md | docs/auditoria/r8_f6_hb0_censo_uf.csv;docs/auditoria/r8_f6_hb0_pnadc.csv |
| L170 | identificada | 0,05 | 0,05 | docs/studies/HB0/ficha.md | docs/auditoria/r8_f6_hb0_censo_uf.csv;docs/auditoria/r8_f6_hb0_pnadc.csv |
| L171 | identificada | 1,4 | 1,4 | docs/studies/VI0/ficha.md | docs/auditoria/r8_f6_q_completude.csv |
| L172 | identificada | 30 | 27 | 30 | 27 | docs/studies/SA1/ficha.md | docs/auditoria/r8_f6_sa1_principal.csv;docs/auditoria/r8_f6_sa1_por_raca.csv;docs/auditoria/r8_f6_sa1_por_uf.csv |
| L173 | identificada | 44 | 44 | docs/studies/SA1/ficha.md | docs/auditoria/r8_f6_sa1_principal.csv;docs/auditoria/r8_f6_sa1_por_raca.csv;docs/auditoria/r8_f6_sa1_por_uf.csv |
| L174 | identificada | 0,54 | 1,66 | 1 | 0,54 | 1,66 | 1 | docs/studies/SA1/ficha.md | docs/auditoria/r8_f6_sa1_principal.csv;docs/auditoria/r8_f6_sa1_por_raca.csv;docs/auditoria/r8_f6_sa1_por_uf.csv |
| L175 | identificada | 77 | 85 | 7 | 77 | 85 | 7 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L176 | identificada | 8,3 | 4,3 | 18 | 8,3 | 4,3 | 18 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L177 | identificada | 1 | 83 | 89 | 1 | 83 | 89 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L178 | identificada | 4,0 | 4,0 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L179 | identificada | 16 | 16 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L180 | identificada | 78 | 78 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L181 | identificada | 7 | 5 | 7 | 5 | docs/studies/SA3/ficha.md | docs/auditoria/r8_f6_sa3_resultados.csv |
| L182 | identificada | 19 | 37 | 19 | 37 | docs/studies/SA3/ficha.md | docs/auditoria/r8_f6_sa3_resultados.csv |
| L183 | identificada | 14 | 14 | docs/studies/SA3/ficha.md | docs/auditoria/r8_f6_sa3_resultados.csv |
| L184 | identificada | 12 | 5,5 | 1,9 | 12 | 5,5 | 1,9 | docs/studies/SA3/ficha.md | docs/auditoria/r8_f6_sa3_resultados.csv |
| L185 | identificada | 63 | 77 | 63 | 77 | docs/studies/HB1/ficha.md | docs/auditoria/r8_f6_hb1_antes_depois.csv |
| L186 | identificada | 1 | 1 | docs/studies/HB1/ficha.md | docs/auditoria/r8_f6_hb1_antes_depois.csv |
| L187 | identificada | 59 | 73 | 59 | 73 | docs/studies/HB2/ficha.md | docs/auditoria/r8_f6_hb2_amostra.csv;docs/auditoria/r8_f6_hb2_decisao.json;docs/auditoria/r8_f6_hb2_universo_decomp.csv |
| L188 | identificada | 72 | 72 | docs/studies/HB2/ficha.md | docs/auditoria/r8_f6_hb2_amostra.csv;docs/auditoria/r8_f6_hb2_decisao.json;docs/auditoria/r8_f6_hb2_universo_decomp.csv |
| L189 | identificada | 28 | 76 | 77 | 28 | 76 | 77 | docs/studies/HB2/ficha.md | docs/auditoria/r8_f6_hb2_amostra.csv;docs/auditoria/r8_f6_hb2_decisao.json;docs/auditoria/r8_f6_hb2_universo_decomp.csv |
| L190 | identificada | 70 | 73 | 14 | 7 | 2 | 70 | 73 | 14 | 7 | 2 | docs/studies/HB2/ficha.md | docs/auditoria/r8_f6_hb2_amostra.csv;docs/auditoria/r8_f6_hb2_decisao.json;docs/auditoria/r8_f6_hb2_universo_decomp.csv |
| L191 | identificada | 18 | 1,8 | 18 | 1,8 | docs/studies/HB3/ficha.md | docs/auditoria/r8_f6_hb3_resultados.csv |
| L192 | identificada | 66 | 66 | docs/studies/HB3/ficha.md | docs/auditoria/r8_f6_hb3_resultados.csv |
| L193 | identificada | 2,5 | 2,5 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L194 | identificada | 2,18 | 95 | 2,13 | 2,23 | 2,18 | 95 | 2,13 | 2,23 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L195 | identificada | 1,9 | 1,1 | 1,9 | 1,1 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L196 | identificada | 25 | 25 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L197 | identificada | 15 | 29 | 3,0 | 2,6 | 15 | 29 | 3,0 | 2,6 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L198 | identificada | 2,5 | 1,0 | 2,8 | 1,4 | 2,5 | 1,0 | 2,8 | 1,4 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L199 | identificada | 1,75 | 100 | 0,53 | 1,75 | 100 | 0,53 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L200 | identificada | 3,3 | 3,3 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L201 | identificada | 15 | 29 | 15 | 29 | docs/studies/VI2/ficha.md | docs/auditoria/r8_f6_vi2_taxas.csv;docs/auditoria/r8_f6_vi2_decisao.json |
| L202 | identificada | 2,6 | 2,1 | 2,6 | 2,1 | docs/studies/VI2/ficha.md | docs/auditoria/r8_f6_vi2_taxas.csv;docs/auditoria/r8_f6_vi2_decisao.json |
| L203 | identificada | 2,2 | 3,2 | 14 | 2,2 | 3,2 | 14 | docs/studies/VI2/ficha.md | docs/auditoria/r8_f6_vi2_taxas.csv;docs/auditoria/r8_f6_vi2_decisao.json |
| L204 | identificada | 225 | 4,8 | 100 | 86 | 2,2 | 225 | 4,8 | 100 | 86 | 2,2 | docs/studies/VI2/ficha.md | docs/auditoria/r8_f6_vi2_taxas.csv;docs/auditoria/r8_f6_vi2_decisao.json |
| L205 | identificada | 129 | 132 | 66 | 129 | 132 | 66 | docs/auditoria/fase6_f3_desenho.md | docs/auditoria/fase6_f3.csv |
| L206 | identificada | 3 | 3 | docs/auditoria/fase6_f3_desenho.md | docs/auditoria/fase6_f3.csv |
| L207 | pendente | 3 | — | — | — |
| L208 | pendente | 0 | 3 | — | — | — |
| L209 | pendente | 13,9 | 5,1 | 22,6 | 13,9 | 5,1 | 22,6 | — | — |
| L210 | pendente | 25 | 34 | — | — | — |
| L211 | pendente | 87 | 45 | 54 | — | — | — |
| L212 | pendente | 80 | — | — | — |
| L213 | pendente | 28 | 6 | 28 | 6 | — | — |
| L215 | pendente | 10 | 10 | — | — |
| L216 | pendente | 3.000 | 3.000 | — | — |
| L217 | identificada | 99 | 82 | 17,0 | 9,4 | 24,6 | 99 | 82 | 17,0 | 9,4 | 24,6 | docs/studies/T/ficha.md | data/processed/t1_renda_domiciliar_per_capita.parquet;docs/auditoria/revisao6_f2_mudancas.csv |
| L218 | identificada | 3,1 | 1,5 | 4,6 | 3,1 | 1,5 | 4,6 | docs/studies/E1/ficha.md | data/processed/e1_escolarizacao_idade.parquet |
| L219 | pendente | 84 | — | — | — |
