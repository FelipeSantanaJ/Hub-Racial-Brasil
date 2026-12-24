# Inventário dos documentos citados pelo README e pelo PAUTAS

<!-- Gerado por `python -m src.auditoria.inventario_docs`; não editar à mão. -->

Gerado por `src/auditoria/inventario_docs.py` (revisão 5, 22/12/2026). Seis indicadores **separados**; as
definições exatas estão no início do script. Horas em UTC.

> **Nenhum indicador, nem todos juntos, é auditoria científica concluída.** A e B dizem se texto e tabela estão
> sincronizados; C, se alguém ou algum teste comparou o número escrito com a tabela; D, se a tabela saiu de
> código versionado (não que foi reexecutada); E, se outra implementação chegou ao mesmo número depois da
> última geração; F, se depende de dado que o Hub não tem. Estimando, população e leitura se conferem na ficha.

| Indicador | Documentos |
|---|---|
<<<<<<< HEAD
| A. atualizado (texto posterior à geração das tabelas) | 53 de 55 (os 6 registros datados de `docs/auditoria/` ficam fora) |
| B. vinculado (meta descreve o parquet do repositório) | 61 de 61 |
| C. conferido (teste ou marca de conferência) | 14 de 61 (teste: 6; marca: 8) |
| D. gerado por código versionado (commit limpo no meta) | 58 de 61 |
| E. validado por implementação independente, depois da geração | 2 de 61 com todas as tabelas; 12 com parte |
| F. depende de dados inacessíveis | 0 de 61 |
=======
| A. atualizado (texto posterior à geração das tabelas) | 52 de 54 (os 6 registros datados de `docs/auditoria/` ficam fora) |
| B. vinculado (meta descreve o parquet do repositório) | 60 de 60 |
| C. conferido (teste ou marca de conferência) | 14 de 60 (teste: 6; marca: 8) |
| D. gerado por código versionado (commit limpo no meta) | 57 de 60 |
| E. validado por implementação independente, depois da geração | 1 de 60 com todas as tabelas; 13 com parte |
| F. depende de dados inacessíveis | 0 de 60 |
>>>>>>> origin/main

| Documento | Tabelas | Tabela gerada por último | Gerada em | Texto revisto em | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|
| `docs/ANALISE_CAUSAL_COTAS.md` | 3 | `did_cotas_servico_publico_heterogeneidade` | 2026-10-13 14:15 | 2026-12-22 19:12 | sim | sim | teste | sim | não | não |
| `docs/ANALISE_FASE1.md` | 6 | `desalento_subutilizacao` | 2026-11-21 22:18 | 2026-12-22 16:23 | sim | sim | teste | sim | não | não |
| `docs/ANALISE_RACA_GENERO.md` | 16 | `hiato_regional_pretaparda` | 2026-11-14 20:24 | 2026-12-22 16:23 | sim | sim | não | sim | não | não |
| `docs/DESVIOS.md` | 5 | `extremos_composicao_racial` | 2026-11-25 13:51 | 2026-12-24 08:24 | sim | sim | não | sim | não | não |
| `docs/LIMITACOES_E_METODOLOGIA.md` | 33 | `quartis_multi_racial` | 2026-11-25 14:08 | 2026-12-22 19:12 | sim | sim | teste | sim | 2 de 33 | não |
| `docs/PLANO.md` | 18 | `faixas_salario_minimo` | 2026-11-21 23:00 | 2026-12-22 19:12 | sim | sim | teste | não | 1 de 18 | não |
| `docs/PLANO_DE_ANALISE.md` | 1 | `decomposicao_raca_genero` | 2026-11-02 13:07 | 2026-12-22 16:23 | sim | sim | não | sim | não | não |
<<<<<<< HEAD
| `docs/PROVENIENCIA_README.md` | 1 | `hiato_racial` | 2026-11-02 12:06 | 2026-12-24 03:54 | sim | sim | não | sim | todas | não |
| `docs/REPRODUCAO_GRAFO.md` | 2 | `precisao_graficos` | 2026-11-25 14:26 | 2026-12-24 03:54 | sim | sim | não | sim | não | não |
=======
| `docs/PROVENIENCIA_README.md` | 2 | `d4_territorio` | 2026-12-15 00:05 | 2026-12-24 04:24 | sim | sim | não | sim | 1 de 2 | não |
| `docs/REPRODUCAO_GRAFO.md` | 2 | `precisao_graficos` | 2026-11-25 14:26 | 2026-12-24 06:27 | sim | sim | não | sim | não | não |
>>>>>>> origin/main
| `docs/auditoria/antes_depois.md` | 54 | `habitacao_hiato_regional` | 2026-11-20 16:46 | 2026-10-13 04:32 | n/a (registro datado) | sim | não | sim | 1 de 54 | não |
| `docs/auditoria/faseR_f1.md` | 1 | `hiato_racial` | 2026-11-02 12:06 | 2026-12-15 00:07 | n/a (registro datado) | sim | não | sim | todas | não |
| `docs/auditoria/faseR_f2.md` | 1 | `deflator_ibge` | 2026-09-04 20:02 | 2026-11-27 20:29 | n/a (registro datado) | sim | não | não | não | não |
| `docs/auditoria/faseR_passo3.md` | 1 | `a4_desigualdade_decomposicao` | 2026-11-02 14:17 | 2026-11-26 20:32 | n/a (registro datado) | sim | não | sim | não | não |
| `docs/auditoria/r25_reproducao.md` | 3 | `c4_penalidade_maternidade` | 2026-12-15 01:48 | 2026-12-15 16:37 | n/a (registro datado) | sim | não | sim | não | não |
| `docs/auditoria/rodada1.md` | 10 | `extremos_distribuicao_racial` | 2026-11-25 13:51 | 2026-10-13 02:26 | n/a (registro datado) | sim | não | sim | 2 de 10 | não |
| `docs/studies/A/ficha.md` | 6 | `a6_dominancia` | 2026-11-02 14:17 | 2026-12-22 16:23 | sim | sim | não | sim | 1 de 6 | não |
| `docs/studies/B1/ficha.md` | 10 | `b1_degraus_hiato` | 2026-11-02 14:45 | 2026-12-22 16:23 | sim | sim | não | sim | 2 de 10 | não |
| `docs/studies/B2/ficha.md` | 2 | `b2_composicao_racial_coortes` | 2026-11-02 14:57 | 2026-12-24 03:48 | sim | sim | não | sim | não | não |
| `docs/studies/B3/ficha.md` | 4 | `b3_quantis_janelas` | 2026-11-02 14:46 | 2026-12-22 21:14 | sim | sim | marca | sim | não | não |
| `docs/studies/B4/ficha.md` | 3 | `b4_apc` | 2026-11-02 15:00 | 2026-12-19 15:10 | sim | sim | não | sim | não | não |
| `docs/studies/B5/ficha.md` | 3 | `b5_taxa_desocupacao` | 2026-11-02 14:45 | 2026-12-22 13:51 | sim | sim | não | sim | 1 de 3 | não |
| `docs/studies/B6/ficha.md` | 2 | `b6_projecao_condicional` | 2026-11-02 14:45 | 2026-12-22 18:37 | sim | sim | não | sim | não | não |
| `docs/studies/C1/ficha.md` | 4 | `c1_quantis_celulas` | 2026-12-15 01:46 | 2026-12-22 21:14 | sim | sim | marca | sim | não | não |
| `docs/studies/C3/ficha.md` | 3 | `c123_racaxsexo_domiciliar_anual` | 2026-12-15 01:46 | 2026-12-19 15:10 | sim | sim | não | sim | não | não |
| `docs/studies/C5/ficha.md` | 2 | `c5_tendencia` | 2026-12-15 01:51 | 2026-12-23 00:58 | sim | sim | marca | sim | não | não |
| `docs/studies/D1/ficha.md` | 8 | `d1_extensiva_p1` | 2026-11-02 16:18 | 2026-12-24 03:50 | sim | sim | não | sim | não | não |
| `docs/studies/D2/ficha.md` | 4 | `d2_sobrequalificacao` | 2026-12-15 00:05 | 2026-12-19 23:01 | sim | sim | não | sim | não | não |
| `docs/studies/D3/ficha.md` | 3 | `d3_segregacao_200perm` | 2026-12-22 21:21 | 2026-12-22 21:14 | não | sim | teste | sim | não | não |
| `docs/studies/D4.4/ficha.md` | 1 | `d44_segregacao_residencial` | 2026-10-20 21:40 | 2026-11-14 22:06 | sim | sim | não | sim | não | não |
| `docs/studies/D4/ficha.md` | 1 | `d4_territorio` | 2026-12-15 00:05 | 2026-12-19 20:30 | sim | sim | não | sim | não | não |
| `docs/studies/D5/ficha.md` | 1 | `d5_posicao_ocupacao` | 2026-12-15 00:05 | 2026-12-19 12:03 | sim | sim | não | sim | não | não |
| `docs/studies/D6/ficha.md` | 1 | `d6_hiato_idade` | 2026-12-15 00:05 | 2026-12-19 15:10 | sim | sim | não | sim | não | não |
| `docs/studies/E1/ficha.md` | 1 | `e1_escolarizacao_idade` | 2026-11-14 21:06 | 2026-12-19 19:26 | sim | sim | não | sim | não | não |
| `docs/studies/E3/ficha.md` | 1 | `e3_saeb_proficiencia` | 2026-11-02 17:17 | 2026-12-24 03:50 | sim | sim | não | sim | não | não |
| `docs/studies/E6/ficha.md` | 1 | `e6_superior_composicao` | 2026-12-19 16:22 | 2026-12-19 16:21 | não | sim | teste | sim | não | não |
| `docs/studies/E7/ficha.md` | 1 | `e7_escolas_segregacao` | 2026-11-02 17:11 | 2026-12-22 21:14 | sim | sim | marca | sim | não | não |
| `docs/studies/EF6/ficha.md` | 1 | `e6_superior_composicao` | 2026-12-19 16:22 | 2026-12-19 19:26 | sim | sim | não | sim | não | não |
| `docs/studies/F/ficha.md` | 3 | `heaping_renda_faixas` | 2026-11-02 13:39 | 2026-12-23 00:58 | sim | sim | não | sim | não | não |
| `docs/studies/G1/ficha.md` | 3 | `g1_series_grupos` | 2026-11-15 00:31 | 2026-12-24 08:24 | sim | sim | não | sim | não | não |
| `docs/studies/H1/ficha.md` | 2 | `h1_corresidencia` | 2026-11-14 21:08 | 2026-12-22 21:14 | sim | sim | marca | sim | não | não |
| `docs/studies/H2/ficha.md` | 2 | `h2_mobilidade_quintis` | 2026-11-02 17:00 | 2026-12-22 21:14 | sim | sim | marca | sim | não | não |
| `docs/studies/H3.2/ficha.md` | 1 | `h32_pof_bens` | 2026-11-02 17:11 | 2026-12-19 23:01 | sim | sim | não | sim | não | não |
| `docs/studies/H3.4/ficha.md` | 1 | `h34_riqueza_imobiliaria` | 2026-10-20 21:41 | 2026-12-19 20:30 | sim | sim | não | sim | não | não |
| `docs/studies/H3/ficha.md` | 1 | `h3_patrimonio_proxy` | 2026-11-02 17:05 | 2026-12-19 19:26 | sim | sim | não | sim | não | não |
| `docs/studies/H4.2/ficha.md` | 4 | `transicao_informal_formal` | 2026-11-02 13:35 | 2026-12-19 19:26 | sim | sim | não | sim | não | não |
<<<<<<< HEAD
| `docs/studies/HB1/ficha.md` | 1 | `habitacao_hiato_racial` | 2026-11-20 16:42 | 2026-12-24 03:22 | sim | sim | não | sim | não | não |
| `docs/studies/HB3/ficha.md` | 1 | `h34_riqueza_imobiliaria` | 2026-10-20 21:41 | 2026-12-24 03:22 | sim | sim | não | sim | não | não |
| `docs/studies/I1/ficha.md` | 1 | `i1_censo_pnadc` | 2026-11-02 17:19 | 2026-12-23 22:56 | sim | sim | não | sim | não | não |
=======
| `docs/studies/I1/ficha.md` | 1 | `i1_censo_pnadc` | 2026-11-02 17:19 | 2026-12-24 03:50 | sim | sim | não | sim | não | não |
>>>>>>> origin/main
| `docs/studies/R8.1.1/ficha.md` | 2 | `a2_metricas_hiato` | 2026-11-02 14:17 | 2026-12-19 19:26 | sim | sim | não | sim | 1 de 2 | não |
| `docs/studies/R8.1.3/ficha.md` | 3 | `a2_metricas_hiato` | 2026-11-02 14:17 | 2026-12-23 00:47 | sim | sim | não | sim | 2 de 3 | não |
| `docs/studies/R8.1.6/ficha.md` | 7 | `renda` | 2026-11-14 21:29 | 2026-11-25 18:54 | sim | sim | não | não | 5 de 7 | não |
| `docs/studies/R8.2.0/ficha.md` | 1 | `a2_metricas_hiato` | 2026-11-02 14:17 | 2026-12-19 15:10 | sim | sim | não | sim | não | não |
| `docs/studies/R8.2.10/ficha.md` | 1 | `a2_metricas_hiato_preta_parda` | 2026-11-02 14:17 | 2026-11-26 17:53 | sim | sim | não | sim | não | não |
| `docs/studies/R8.2.3/ficha.md` | 1 | `a2_metricas_hiato` | 2026-11-02 14:17 | 2026-12-19 15:10 | sim | sim | não | sim | não | não |
| `docs/studies/R8.3.1/ficha.md` | 1 | `d1_aninhada` | 2026-11-02 16:17 | 2026-11-25 18:54 | sim | sim | não | sim | não | não |
| `docs/studies/R8.3.5/ficha.md` | 1 | `h42_transicoes` | 2026-11-02 11:32 | 2026-11-25 18:54 | sim | sim | não | sim | não | não |
| `docs/studies/S1.3/ficha.md` | 1 | `s13_limites_hiato` | 2026-11-02 14:33 | 2026-12-19 15:10 | sim | sim | não | sim | não | não |
| `docs/studies/S1.4/ficha.md` | 1 | `s14_margens_intensiva_extensiva` | 2026-11-02 14:36 | 2026-12-22 21:14 | sim | sim | marca | sim | não | não |
| `docs/studies/S1.5/ficha.md` | 4 | `s15_selecao_episodios` | 2026-11-02 14:45 | 2026-12-22 21:14 | sim | sim | marca | sim | 2 de 4 | não |
| `docs/studies/S1/ficha.md` | 3 | `sensibilidade_hiato_p5_anual` | 2026-11-02 13:39 | 2026-12-19 22:30 | sim | sim | não | sim | 2 de 3 | não |
| `docs/studies/T/ficha.md` | 4 | `linhas_pobreza_ppc` | 2026-11-02 17:20 | 2026-12-22 16:23 | sim | sim | não | sim | não | não |
| `docs/studies/T4/ficha.md` | 1 | `t4_decimos_renda_domiciliar` | 2026-11-14 21:20 | 2026-12-22 16:23 | sim | sim | não | sim | não | não |
