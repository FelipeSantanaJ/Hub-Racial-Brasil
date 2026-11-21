# Verificações — Fase 8

<!-- r8f8:precisao_graficos:inicio -->
## 8.2 (i) — Regra de supressão no grão plotado (`graficos_fase1`, `graficos_arvore`)

Gerado por `python -m src.processing.precisao_graficos` (não editar à mão). Método: `docs/auditoria/r8_f8_precisao_graficos_desenho.md`.

Pontos: 34.912 · publicáveis 26.071 · não publicáveis 8.841.

| Teste | O que compara | n | Maior diferença | Tolerância | Resultado |
|---|---|---|---|---|---|
| T1 | valor plotado × média no domínio (DuckDB, microdado) | 34912 | 7,2e-15 (relativa) | 1e-9 | passou |
| T2 | ponto de uma célula × linha do parquet (n_kish; CV) | 15509 | 7,2e-16; 2,8e-16 | 1e-9; 1e-6 | passou |
| T3 | CV por `variancia.erro_padrao_media_design` linha a linha (pandas) e n_kish (Σw)²/Σw², amostra de pontos agregados, semente 20261121 | 30 | 5,6e-17; 6,2e-16 | 1e-6; 1e-9 | passou |

Pontos do T3:

| Tabela | Indicador | Valor publicado | Valor independente | CV | CV independente | n_kish | n_kish independente |
|---|---|---|---|---|---|---|---|
| alfabetizacao | pct_alfabetizado | 64.942891 | 64.942891 | 0.005561 | 0.005561 | 22346.721 | 22346.721 |
| desalento_subutilizacao | pct_desalento | 9.336602 | 9.336602 | 0.148928 | 0.148928 | 447.127 | 447.127 |
| escolaridade | pct_nivel_instrucao=Fundamental completo ou equivalente | 8.112013 | 8.112013 | 0.016688 | 0.016688 | 39065.134 | 39065.134 |
| escolaridade | pct_nivel_instrucao=Fundamental incompleto ou equivalente | 24.014701 | 24.014701 | 0.067070 | 0.067070 | 472.628 | 472.628 |
| escolaridade | pct_nivel_instrucao=Médio completo ou equivalente | 35.094921 | 35.094921 | 0.061510 | 0.061510 | 472.628 | 472.628 |
| escolaridade | pct_nivel_instrucao=Médio incompleto ou equivalente | 7.383756 | 7.383756 | 0.018880 | 0.018880 | 39065.134 | 39065.134 |
| escolaridade | pct_nivel_instrucao=Sem instrução e menos de 1 ano de estudo | 2.591750 | 2.591750 | 0.028166 | 0.028166 | 39065.134 | 39065.134 |
| escolaridade | pct_nivel_instrucao=Superior completo | 12.146500 | 12.146500 | 0.224281 | 0.224281 | 369.018 | 369.018 |
| escolaridade | pct_nivel_instrucao=Superior incompleto ou equivalente | 7.143878 | 7.143878 | 0.018011 | 0.018011 | 43613.623 | 43613.623 |
| horas_trabalhadas | renda_por_hora_real_media | 16.970872 | 16.970872 | 0.098139 | 0.098139 | 495.948 | 495.948 |
| informalidade | pct_com_carteira | 64.789138 | 64.789138 | 0.004565 | 0.004565 | 38009.538 | 38009.538 |
| renda | renda_habitual_real_media | 2047.701421 | 2047.701421 | 0.225118 | 0.225118 | 11.596 | 11.596 |
| renda_completa | renda_habitual_real_media | 1598.924175 | 1598.924175 | 0.029337 | 0.029337 | 434.130 | 434.130 |
| renda_completa_geracao | renda_habitual_real_media | 1552.477741 | 1552.477741 | 0.089413 | 0.089413 | 91.047 | 91.047 |
| renda_multidimensional_faixa | renda_habitual_real_media | 3373.341813 | 3373.341813 | 0.024446 | 0.024446 | 16052.776 | 16052.776 |
| renda_multidimensional_geracao | renda_habitual_real_media | 2602.627574 | 2602.627574 | 0.007378 | 0.007378 | 14803.951 | 14803.951 |
| renda_por_escolaridade | renda_habitual_real_media | 1595.638221 | 1595.638221 | 0.216657 | 0.216657 | 16.519 | 16.519 |
| renda_por_geracao | renda_habitual_real_media | 2080.077853 | 2080.077853 | 0.065664 | 0.065664 | 146.726 | 146.726 |
| sobrequalificacao | pct_sobrequalificado | 1.659428 | 1.659428 | 0.084863 | 0.084863 | 8325.224 | 8325.224 |
| alfabetizacao | pct_alfabetizado | 89.150288 | 89.150288 | 0.002712 | 0.002712 | 21452.215 | 21452.215 |
| desalento_subutilizacao | pct_desalento | 4.815607 | 4.815607 | 0.028570 | 0.028570 | 27291.591 | 27291.591 |
| escolaridade | pct_nivel_instrucao=Fundamental completo ou equivalente | 8.021184 | 8.021184 | 0.153846 | 0.153846 | 369.018 | 369.018 |
| escolaridade | pct_nivel_instrucao=Fundamental incompleto ou equivalente | 24.800583 | 24.800583 | 0.006985 | 0.006985 | 69736.084 | 69736.084 |
| escolaridade | pct_nivel_instrucao=Médio completo ou equivalente | 30.286299 | 30.286299 | 0.083221 | 0.083221 | 369.018 | 369.018 |
| escolaridade | pct_nivel_instrucao=Médio incompleto ou equivalente | 7.670920 | 7.670920 | 0.140557 | 0.140557 | 472.628 | 472.628 |
| escolaridade | pct_nivel_instrucao=Sem instrução e menos de 1 ano de estudo | 7.076237 | 7.076237 | 0.150609 | 0.150609 | 472.628 | 472.628 |
| escolaridade | pct_nivel_instrucao=Superior completo | 10.139127 | 10.139127 | 0.015591 | 0.015591 | 60229.111 | 60229.111 |
| escolaridade | pct_nivel_instrucao=Superior incompleto ou equivalente | 4.128524 | 4.128524 | 0.162122 | 0.162122 | 472.628 | 472.628 |
| horas_trabalhadas | renda_por_hora_real_media | 25.761696 | 25.761696 | 0.021169 | 0.021169 | 16182.243 | 16182.243 |
| informalidade | pct_com_carteira | 71.814043 | 71.814043 | 0.004800 | 0.004800 | 26362.883 | 26362.883 |

T4: `tests/test_precisao_graficos.py` (ponto com n_kish < 30 mascarado; publicável não; modo aplicar sem parquet falha; suavização não muda valor; `mascarar_linhas`: marca da própria linha, marca nula ou ausente falha).
<!-- r8f8:precisao_graficos:fim -->
