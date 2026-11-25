# Verificações — Fase 8

<!-- r8f8:precisao_graficos:inicio -->
## 8.2 (i) — Regra de supressão no grão plotado (`graficos_fase1`, `graficos_arvore`, `graficos_aprofundamentos`)

Gerado por `python -m src.processing.precisao_graficos` (não editar à mão). Método: `docs/auditoria/r8_f8_precisao_graficos_desenho.md` + adendo do Desvio 76 (`r8_f8_precisao_graficos_adendo_d76.md`: razão, pool).

Pontos: 24.974 · publicáveis 24.024 · não publicáveis 950.

Por tipo: nivel 24.838 (23.888 publicáveis) · pool 6 (6 publicáveis) · razao 130 (130 publicáveis).

| Teste | O que compara | n | Maior diferença | Tolerância | Resultado |
|---|---|---|---|---|---|
| T1 | valor plotado × média no domínio (DuckDB, microdado) | 24974 | 7,2e-15 (relativa) | 1e-9 | passou |
| T2 | ponto de uma célula × linha do parquet (n_kish; CV) | 8087 | 6,2e-16; 2,2e-16 | 1e-9; 1e-6 | passou |
| T3 | CV por `variancia.erro_padrao_media_design` linha a linha (pandas) e n_kish (Σw)²/Σw², amostra de pontos agregados, semente 20261121 | 30 | 1,1e-16; 6,3e-16 | 1e-6; 1e-9 | passou |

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
| horas_trabalhadas | renda_por_hora_real_media | 17.551089 | 17.551089 | 0.007714 | 0.007714 | 62908.536 | 62908.536 |
| informalidade | pct_com_carteira | 62.564088 | 62.564088 | 0.004713 | 0.004713 | 38721.746 | 38721.746 |
| informalidade | pct_contribui_previdencia | 56.653351 | 56.653351 | 0.004631 | 0.004631 | 118789.457 | 118789.457 |
| ocupacao | taxa_desocupacao_pct | 10.760753 | 10.760753 | 0.014365 | 0.014365 | 111610.486 | 111610.486 |
| renda | renda_habitual_real_media | 3056.858843 | 3056.858843 | 0.039457 | 0.039457 | 1066.381 | 1066.381 |
| renda_completa | renda_habitual_real_media | 1669.601806 | 1669.601806 | 0.026850 | 0.026850 | 442.000 | 442.000 |
| renda_completa_geracao | renda_habitual_real_media | 4474.357671 | 4474.357671 | 0.043320 | 0.043320 | 231.210 | 231.210 |
| renda_multidimensional_faixa | renda_habitual_real_media | 2403.265437 | 2403.265437 | 0.011452 | 0.011452 | 12372.032 | 12372.032 |
| renda_multidimensional_geracao | renda_habitual_real_media | 7077.664438 | 7077.664438 | 0.327243 | 0.327243 | 31.576 | 31.576 |
| renda_por_escolaridade | renda_habitual_real_media | 1798.504550 | 1798.504550 | 0.016779 | 0.016779 | 3606.064 | 3606.064 |
| renda_por_geracao | renda_habitual_real_media | 3879.184499 | 3879.184499 | 0.014498 | 0.014498 | 15065.538 | 15065.538 |
| sobrequalificacao | pct_sobrequalificado | 1.782381 | 1.782381 | 0.796700 | 0.796700 | 38.080 | 38.080 |
| alfabetizacao | pct_alfabetizado | 89.150288 | 89.150288 | 0.002712 | 0.002712 | 21452.215 | 21452.215 |
| desalento_subutilizacao | pct_desalento | 4.815607 | 4.815607 | 0.028570 | 0.028570 | 27291.591 | 27291.591 |
| escolaridade | pct_nivel_instrucao=Fundamental completo ou equivalente | 8.021184 | 8.021184 | 0.153846 | 0.153846 | 369.018 | 369.018 |
| escolaridade | pct_nivel_instrucao=Fundamental incompleto ou equivalente | 24.800583 | 24.800583 | 0.006985 | 0.006985 | 69736.084 | 69736.084 |
| escolaridade | pct_nivel_instrucao=Médio completo ou equivalente | 30.286299 | 30.286299 | 0.083221 | 0.083221 | 369.018 | 369.018 |
| escolaridade | pct_nivel_instrucao=Médio incompleto ou equivalente | 7.670920 | 7.670920 | 0.140557 | 0.140557 | 472.628 | 472.628 |
| escolaridade | pct_nivel_instrucao=Sem instrução e menos de 1 ano de estudo | 7.076237 | 7.076237 | 0.150609 | 0.150609 | 472.628 | 472.628 |
| escolaridade | pct_nivel_instrucao=Superior completo | 10.139127 | 10.139127 | 0.015591 | 0.015591 | 60229.111 | 60229.111 |
| escolaridade | pct_nivel_instrucao=Superior incompleto ou equivalente | 4.128524 | 4.128524 | 0.162122 | 0.162122 | 472.628 | 472.628 |

| A3 (adendo D76) | CV da razão por `variancia_linearizada` sobre u = z_num/M_num − z_den/M_den no microdado (pandas), semente 20261125 | 10 | 1,3e-18; 4,1e-16 | 1e-6; 1e-9 | passou |

T4: `tests/test_precisao_graficos.py` (ponto com n_kish < 30 mascarado; publicável não; modo aplicar sem parquet falha; suavização não muda valor; `mascarar_linhas`: marca da própria linha, marca nula ou ausente falha).
<!-- r8f8:precisao_graficos:fim -->

<!-- r8f8:aceite:inicio -->
## Aceite da Fase 8 (gerado por `src/auditoria/r8_f8_relatorio.py`)

| Teste | Resultado | Situação |
|---|---|---|
| grep por frases proibidas em README.md, docs/ e conteudo/ vazio | 0 ocorrências | passou |
| Todos os parquets em escopo com _meta.json limpo | 0 de 185 com "-modificado" | passou |
| Teste de frases proibidas no CI e passando | `tests/test_frases_proibidas.py` coletado pelo `python -m pytest` do `ci.yml`: sim | passou |
| 8.7 suíte completa verde (local, mesmo comando do CI) | 352 passed, 0 failed | passou |
| 8.2 regra de precisão no ponto plotado (T1–T4) | 24.974 pontos; 950 não publicáveis | passou |
| 8.2 C5-T3 (domínios Indígena de renda saem; Branca/Negra idênticos) | fase1 7.312 → 5.905; árvore 30.976 → 21.209 | passou |
| 8.2 C5-T4 (imagens publicadas sem renda indígena da PNADC) | 622 imagens; 15 citam Indígena, todas fora da regra | passou |
| 8.2 A6 do adendo D76 (colunas antigas dos extremos) | tolerância 1e-9 (Desvio 77) | passou |

<!-- r8f8:aceite:fim -->
