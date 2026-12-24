# Proveniência dos números do README

<!-- Gerado por `python -m src.auditoria.proveniencia_readme`; não editar à mão. -->

Registro: [`docs/proveniencia/numeros_readme.csv`](proveniencia/numeros_readme.csv), uma entrada por linha do README com número (revisão 5, 22/12/2026). Definições no início de `src/auditoria/proveniencia_readme.py`.
Os indicadores são **separados** e não se somam.

| Indicador | Números | % |
|---|---|---|
| Números no README (fora anos e marcadores) | 409 em 195 linhas | 100% |
| Proveniência identificada (ficha, tabela, chave, gerador, período) | 103 | 25% |
| Pegos por teste automático (mutação) | 203 | 50% |
| Reproduzidos de ponta a ponta (microdado → tabela → README) | 87 | 21% |

Reproduzido de ponta a ponta = proveniência identificada, número pego por teste que o compara com a tabela, e todas as tabelas da linha iguais na reprodução em clone limpo r25 (13–15/12/2026, main `9ed97de`, mesma máquina, tolerância 1e-9) e sem mudança no git desde então. Linhas: L011, L012, L157, L158, L159, L160, L161, L162, L163, L164, L165, L166, L167, L168, L169, L170, L171, L172, L173, L174, L175, L176, L177, L178, L179, L180, L181, L182, L183, L184, L185, L186, L187, L188, L189, L190, L191, L192, L193, L194, L195. A r25 reproduziu o roteiro inteiro, mas um número só conta aqui se o registro o liga a uma tabela; os pendentes não entram, mesmo que a tabela deles tenha saído igual. Não é reprodução em outra máquina nem por outra pessoa.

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
| L024 | pendente | 8,1 | 8,6 | — | — | — |
| L025 | pendente | 13,4 | 13,9 | 66 | 60 | — | — | — |
| L026 | pendente | 18 | 0 | — | — | — |
| L027 | pendente | 1 | 0 | — | — | — |
| L028 | pendente | 1 | 16 | — | — | — |
| L029 | pendente | 21 | 4 | — | — | — |
| L030 | pendente | 1 | — | — | — |
| L031 | pendente | 65,7 | 60 | — | — | — |
| L032 | pendente | 17,5 | 17,5 | — | — |
| L033 | pendente | 99 | 82 | 29 | 15 | 99 | 82 | 29 | 15 | — | — |
| L034 | pendente | 8,30 | 32 | 32 | — | — |
| L035 | pendente | 16 | 2 | 16 | — | — |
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
| L046 | pendente | 10 | — | — | — |
| L047 | pendente | 1 | — | — | — |
| L048 | pendente | 1,7 | — | — | — |
| L049 | pendente | 2,9 | 2,6 | 8,4 | — | — | — |
| L050 | pendente | 2,4 | 44,8 | 47,2 | 29 | 33 | — | — | — |
| L051 | pendente | 3 | 2,4 | 7,2 | 3 | 2,4 | 7,2 | — | — |
| L052 | pendente | 14,1 | 13,9 | 14,1 | 13,9 | — | — |
| L053 | pendente | 10,7 | 5,2 | 16,2 | 10,7 | — | — |
| L054 | pendente | 0,2 | 8,0 | 7,5 | 0,2 | — | — |
| L055 | pendente | 1,6 | 1,6 | — | — |
| L056 | pendente | 0,8 | 2,4 | 0,8 | 2,4 | — | — |
| L057 | pendente | 60 | 60 | — | — |
| L058 | pendente | 0 | 3 | — | — | — |
| L059 | pendente | 8,6 | 9,9 | 2,1 | 8,6 | — | — | — |
| L060 | pendente | 47 | — | — | — |
| L061 | pendente | 14 | — | — | — |
| L062 | pendente | 8 | — | — | — |
| L063 | pendente | 3 | — | — | — |
| L064 | pendente | 71 | — | — | — |
| L065 | pendente | 26 | 29 | — | — | — |
| L066 | pendente | 16 | — | — | — |
| L067 | pendente | 78 | 7 | — | — | — |
| L068 | pendente | 27 | 22 | — | — | — |
| L069 | pendente | 16 | 10 | — | — | — |
| L070 | pendente | 27 | — | — | — |
| L071 | pendente | 4 | — | — | — |
| L072 | pendente | 23 | — | — | — |
| L073 | pendente | 2,4 | — | — | — |
| L074 | pendente | 35 | — | — | — |
| L075 | pendente | 4 | — | — | — |
| L076 | pendente | 14 | 15 | 10 | 18 | 10 | 18 | — | — |
| L077 | pendente | 15 | 18 | 24 | — | — | — |
| L078 | pendente | 6,9 | 11,8 | 19 | 20,5 | 12,8 | 6,9 | 11,8 | 20,5 | 12,8 | — | — |
| L079 | pendente | 25 | 29 | 15,4 | 18,5 | 15,4 | 18,5 | — | — |
| L080 | pendente | 65 | 49 | — | — | — |
| L081 | pendente | 40 | — | — | — |
| L082 | pendente | 9 | 0,4 | — | — | — |
| L083 | pendente | 0,8 | — | — | — |
| L084 | pendente | 1,6 | 0,50 | 0912 | 0,68 | 0,50 | 0912 | 0,68 | — | — |
| L085 | pendente | 6 | — | — | — |
| L086 | pendente | 3,3 | — | — | — |
| L087 | pendente | 6,5 | 50 | — | — | — |
| L088 | pendente | 1,1 | — | — | — |
| L089 | pendente | 0,586 | 0,6 | — | — | — |
| L090 | pendente | 0,78 | — | — | — |
| L091 | pendente | 30 | — | — | — |
| L092 | pendente | 70 | — | — | — |
| L093 | pendente | 5 | — | — | — |
| L094 | pendente | 3 | 15 | — | — | — |
| L095 | pendente | 19 | 25 | — | — | — |
| L096 | pendente | 80 | 9 | — | — | — |
| L097 | pendente | 15 | 22 | — | — | — |
| L098 | pendente | 10 | — | — | — |
| L099 | pendente | 10 | — | — | — |
| L100 | pendente | 10 | — | — | — |
| L101 | pendente | 37 | 57 | 37 | 57 | — | — |
| L102 | pendente | 20 | 84 | 20 | — | — |
| L103 | pendente | 61 | 5.000 | 61 | — | — |
| L104 | pendente | 10 | — | — | — |
| L105 | pendente | 57,3 | 3,4 | 0,76 | 57,3 | 3,4 | 0,76 | — | — |
| L106 | pendente | 10 | 4 | 25 | — | — | — |
| L107 | pendente | 25 | — | — | — |
| L108 | pendente | 6 | 30 | — | — | — |
| L109 | pendente | 42 | 59 | 48 | 42 | 59 | 48 | — | — |
| L110 | pendente | 54 | 67 | 60 | 54 | 67 | 60 | — | — |
| L111 | pendente | 7,0 | 7,0 | — | — |
| L112 | pendente | 7,9 | 7,9 | — | — |
| L113 | pendente | 3 | 4 | — | — | — |
| L114 | pendente | 3.000 | — | — | — |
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
| L133 | pendente | 2 | 58 | 256 | 2 | 58 | 256 | — | — |
| L134 | pendente | 0 | — | — | — |
| L135 | pendente | 1 | — | — | — |
| L136 | pendente | 8 | 8 | 72 | 8 | 8 | 72 | — | — |
| L137 | pendente | 2 | 13 | 2 | 13 | — | — |
| L138 | pendente | 0,16 | 0,04 | 0,16 | 0,04 | — | — |
| L139 | pendente | 58 | — | — | — |
| L140 | pendente | 10 | 1 | 15 | 58 | 1 | 9 | — | — | — |
| L141 | pendente | 200 | 9 | 5 | 5 | 6 | 0,25 | 0,38 | 10 | 3 | 8 | 0,99 | 1,03 | 4,2 | 3,4 | 3,1 | 17,4 | 2 | 6 | 5 | 5 | 6 | 0,25 | 0,38 | 10 | 3 | 8 | 6 | — | — |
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
| L157 | identificada | 2,6 | 2,6 | docs/studies/SA0/ficha.md | docs/auditoria/r8_f6_q_regras.csv |
| L158 | identificada | 1 | 6,1 | 1 | 6,1 | docs/studies/SA0/ficha.md | docs/auditoria/r8_f6_q_regras.csv |
| L159 | identificada | 15 | 29 | 15 | 29 | docs/studies/SA0/ficha.md | docs/auditoria/r8_f6_q_regras.csv |
| L160 | identificada | 0,02 | 0,02 | docs/studies/HB0/ficha.md | docs/auditoria/r8_f6_hb0_censo_uf.csv;docs/auditoria/r8_f6_hb0_pnadc.csv |
| L161 | identificada | 0,05 | 0,05 | docs/studies/HB0/ficha.md | docs/auditoria/r8_f6_hb0_censo_uf.csv;docs/auditoria/r8_f6_hb0_pnadc.csv |
| L162 | identificada | 1,4 | 1,4 | docs/studies/VI0/ficha.md | docs/auditoria/r8_f6_q_completude.csv |
| L163 | identificada | 30 | 27 | 30 | 27 | docs/studies/SA1/ficha.md | docs/auditoria/r8_f6_sa1_principal.csv;docs/auditoria/r8_f6_sa1_por_raca.csv;docs/auditoria/r8_f6_sa1_por_uf.csv |
| L164 | identificada | 44 | 44 | docs/studies/SA1/ficha.md | docs/auditoria/r8_f6_sa1_principal.csv;docs/auditoria/r8_f6_sa1_por_raca.csv;docs/auditoria/r8_f6_sa1_por_uf.csv |
| L165 | identificada | 0,54 | 1,66 | 1 | 0,54 | 1,66 | 1 | docs/studies/SA1/ficha.md | docs/auditoria/r8_f6_sa1_principal.csv;docs/auditoria/r8_f6_sa1_por_raca.csv;docs/auditoria/r8_f6_sa1_por_uf.csv |
| L166 | identificada | 77 | 85 | 7 | 77 | 85 | 7 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L167 | identificada | 8,3 | 4,3 | 18 | 8,3 | 4,3 | 18 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L168 | identificada | 1 | 83 | 89 | 1 | 83 | 89 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L169 | identificada | 4,0 | 4,0 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L170 | identificada | 16 | 16 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L171 | identificada | 78 | 78 | docs/studies/SA2/ficha.md | docs/auditoria/r8_f6_sa2_prenatal.csv;docs/auditoria/r8_f6_sa2_prenatal_serie.csv;docs/auditoria/r8_f6_sa2_rmm.csv |
| L172 | identificada | 7 | 5 | 7 | 5 | docs/studies/SA3/ficha.md | docs/auditoria/r8_f6_sa3_resultados.csv |
| L173 | identificada | 19 | 37 | 19 | 37 | docs/studies/SA3/ficha.md | docs/auditoria/r8_f6_sa3_resultados.csv |
| L174 | identificada | 14 | 14 | docs/studies/SA3/ficha.md | docs/auditoria/r8_f6_sa3_resultados.csv |
| L175 | identificada | 12 | 5,5 | 1,9 | 12 | 5,5 | 1,9 | docs/studies/SA3/ficha.md | docs/auditoria/r8_f6_sa3_resultados.csv |
| L176 | identificada | 63 | 77 | 63 | 77 | docs/studies/HB1/ficha.md | docs/auditoria/r8_f6_hb1_antes_depois.csv |
| L177 | identificada | 1 | 1 | docs/studies/HB1/ficha.md | docs/auditoria/r8_f6_hb1_antes_depois.csv |
| L178 | identificada | 59 | 73 | 59 | 73 | docs/studies/HB2/ficha.md | docs/auditoria/r8_f6_hb2_amostra.csv;docs/auditoria/r8_f6_hb2_decisao.json;docs/auditoria/r8_f6_hb2_universo_decomp.csv |
| L179 | identificada | 72 | 72 | docs/studies/HB2/ficha.md | docs/auditoria/r8_f6_hb2_amostra.csv;docs/auditoria/r8_f6_hb2_decisao.json;docs/auditoria/r8_f6_hb2_universo_decomp.csv |
| L180 | identificada | 28 | 76 | 77 | 28 | 76 | 77 | docs/studies/HB2/ficha.md | docs/auditoria/r8_f6_hb2_amostra.csv;docs/auditoria/r8_f6_hb2_decisao.json;docs/auditoria/r8_f6_hb2_universo_decomp.csv |
| L181 | identificada | 70 | 73 | 14 | 7 | 2 | 70 | 73 | 14 | 7 | 2 | docs/studies/HB2/ficha.md | docs/auditoria/r8_f6_hb2_amostra.csv;docs/auditoria/r8_f6_hb2_decisao.json;docs/auditoria/r8_f6_hb2_universo_decomp.csv |
| L182 | identificada | 18 | 1,8 | 18 | 1,8 | docs/studies/HB3/ficha.md | docs/auditoria/r8_f6_hb3_resultados.csv |
| L183 | identificada | 66 | 66 | docs/studies/HB3/ficha.md | docs/auditoria/r8_f6_hb3_resultados.csv |
| L184 | identificada | 2,5 | 2,5 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L185 | identificada | 2,18 | 95 | 2,13 | 2,23 | 2,18 | 95 | 2,13 | 2,23 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L186 | identificada | 1,9 | 1,1 | 1,9 | 1,1 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L187 | identificada | 25 | 25 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L188 | identificada | 15 | 29 | 3,0 | 2,6 | 15 | 29 | 3,0 | 2,6 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L189 | identificada | 2,5 | 1,0 | 2,8 | 1,4 | 2,5 | 1,0 | 2,8 | 1,4 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L190 | identificada | 1,75 | 100 | 0,53 | 1,75 | 100 | 0,53 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L191 | identificada | 3,3 | 3,3 | docs/studies/VI1/ficha.md | docs/auditoria/r8_f6_vi1_principal.csv;docs/auditoria/r8_f6_vi1_por_raca.csv;docs/auditoria/r8_f6_vi1_y35_taxas.csv |
| L192 | identificada | 15 | 29 | 15 | 29 | docs/studies/VI2/ficha.md | docs/auditoria/r8_f6_vi2_taxas.csv;docs/auditoria/r8_f6_vi2_decisao.json |
| L193 | identificada | 2,6 | 2,1 | 2,6 | 2,1 | docs/studies/VI2/ficha.md | docs/auditoria/r8_f6_vi2_taxas.csv;docs/auditoria/r8_f6_vi2_decisao.json |
| L194 | identificada | 2,2 | 3,2 | 14 | 2,2 | 3,2 | 14 | docs/studies/VI2/ficha.md | docs/auditoria/r8_f6_vi2_taxas.csv;docs/auditoria/r8_f6_vi2_decisao.json |
| L195 | identificada | 225 | 4,8 | 100 | 86 | 2,2 | 225 | 4,8 | 100 | 86 | 2,2 | docs/studies/VI2/ficha.md | docs/auditoria/r8_f6_vi2_taxas.csv;docs/auditoria/r8_f6_vi2_decisao.json |
