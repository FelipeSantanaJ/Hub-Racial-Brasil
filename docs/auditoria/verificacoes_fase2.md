# Verificações — Fase 2 do Rumo ao 8

Regra 3 do mestre. Gerado por `r8_f2_relatorio.py` de `r8_f2_verificacoes.csv`; segundo cálculo em `r8_f2_verif.py`: SQL no DuckDB, sem importar os módulos das análises. Resultado: **39 de 39 ok**.

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| H 2012T1 | 74.2450408202 | 74.2450408202 | 6.5e-13 | 1e-09 | ok |
| H 2026T2 | 65.6634292343 | 65.6634292343 | 8.5e-13 | 1e-09 | ok |
| C1 H_2012_L (P10–P90) | 73.8388676868 | 73.8388676868 | 6.4e-13 | 1e-09 | ok |
| C1 H_2012_U (P10–P90) | 75.0936883804 | 75.0936883804 | 6.3e-13 | 1e-09 | ok |
| C1 H_2026_L (P10–P90, t = 0) | 65.5126573135 | 65.5126573135 | 9.0e-13 | 1e-09 | ok |
| C1 H_2026_U (P10–P90, t = 0) | 65.7599444375 | 65.7599444375 | 8.7e-13 | 1e-09 | ok |
| C1 D_L (só V1028) | 8.0789232494 | 8.0789232494 | 1.5e-12 | 1e-09 | ok |
| C1 H_2026_L (só V1028, grade) | 62.7994881924 | 62.7994881924 | 8.0e-13 | 1e-09 | ok |
| Vintage H 2012T1 com V1027 | 75.0041366954 | 75.0041366954 | 2.2e-12 | 1e-09 | ok |
| R8.2.3 H 2020T3 | 76.6839726585 | 76.6839726585 | 9.8e-13 | 1e-09 | ok |
| R8.2.3 H 2021T4 | 62.8281500194 | 62.8281500194 | 4.0e-13 | 1e-09 | ok |
| R8.2.3 H* 2020T3 (composição 2019) | 74.6459820211 | 74.6459820211 | 7.1e-14 | 1e-09 | ok |
| R8.2.3 H* 2021T4 (composição 2019) | 63.2505072096 | 63.2505072096 | 7.1e-14 | 1e-09 | ok |
| R8.2.3 parcela de composição | 17.7567791657 | 17.7567791657 | 3.5e-12 | 1e-09 | ok |
| R8.2.4 t acumulado, adultos | 6.9091461333 | 6.9091461333 | 4.9e-14 | 1e-09 | ok |
| R8.2.4 t acumulado, P1 | 6.0533836629 | 6.0533836629 | 1.3e-13 | 1e-09 | ok |
| R8.2.4 ρ B→N (destino) | 1.1838673604 | 1.1838673604 | 5.8e-14 | 1e-09 | ok |
| R8.2.6 Δ% média Branca | -16.2882534927 | -16.2882534926 | 3.5e-12 | 1e-09 | ok |
| R8.2.6 Δ% média Negra | -9.1648223643 | -9.1648223643 | 1.6e-12 | 1e-09 | ok |
| R8.2.6 H na mediana 2020T3 | 55.1661234498 | 55.1661234498 | 0.0e+00 | 1e-09 | ok |
| R8.2.6 H no P90 2021T4 | 82.0481470906 | 82.0481470906 | 0.0e+00 | 1e-09 | ok |
| R8.2.9 H Censo, base | 116.8374057606 | 116.8374057606 | 1.8e-12 | 1e-09 | ok |
| R8.2.9 H Censo, só não imputada | 112.8282615884 | 112.8282615884 | 4.5e-12 | 1e-09 | ok |
| R8.2.9 H PNADC 12 trimestres | 67.4480834215 | 67.4480834215 | 9.8e-13 | 1e-09 | ok |
| R8.2.9 H PNADC 2022T3 | 39.9745694126 | 39.9745694126 | 2.6e-13 | 1e-09 | ok |
| R8.2.9 H Censo até P99,9 | 107.7400525686 | 107.7400525686 | 1.5e-12 | 1e-09 | ok |
| R8.2.9 H PNADC até P99,9 | 66.4007715640 | 66.4007715640 | 1.1e-12 | 1e-09 | ok |
| R8.2.9 H Censo, UF × situação | 79.2023806727 | 79.2023806727 | 2.4e-12 | 1e-09 | ok |
| R8.2.9 H Censo, final | 78.5876903680 | 78.5876903680 | 5.1e-13 | 1e-09 | ok |
| R8.2.10 H Preta 2012T1 | 73.8052873262 | 73.8052873262 | 7.7e-13 | 1e-09 | ok |
| R8.2.10 H Parda 2012T1 | 74.3337882862 | 74.3337882862 | 1.1e-12 | 1e-09 | ok |
| R8.2.10 H Preta 2026T2 | 74.0364198317 | 74.0364198317 | 5.5e-13 | 1e-09 | ok |
| R8.2.10 H Parda 2026T2 | 63.6363566511 | 63.6363566511 | 3.1e-13 | 1e-09 | ok |
| R8.2.7 H 2012T1, b VD4017 efetiva principal | 73.2770921113 | 73.2770921113 | 1.8e-12 | 1e-09 | ok |
| R8.2.7 H 2026T2, b VD4017 efetiva principal | 65.8854679618 | 65.8854679618 | 8.5e-14 | 1e-09 | ok |
| R8.2.7 H 2012T1, c VD4019 habitual todos | 75.4767125019 | 75.4767125019 | 6.0e-13 | 1e-09 | ok |
| R8.2.7 H 2026T2, c VD4019 habitual todos | 66.3069155272 | 66.3069155272 | 7.8e-13 | 1e-09 | ok |
| R8.2.7 H 2012T1, d VD4020 efetiva todos | 74.5696015188 | 74.5696015188 | 1.3e-12 | 1e-09 | ok |
| R8.2.7 H 2026T2, d VD4020 efetiva todos | 66.3865611275 | 66.3865611275 | 5.7e-13 | 1e-09 | ok |

## Divergência encontrada e resolvida

A primeira rodada divergiu em H_2012 (73,8389 × 73,8483). Causa: o SQL da verificação não fazia o último nível do colapso previsto na ficha R8.2.0 (P10/P90 do grupo racial) e somava esses casos como zero. Corrigida a verificação; o resultado original ficou igual.

## O que NÃO tem segundo cálculo

- EPs e ICs por bootstrap de Rao-Wu (só uma implementação). Comparação de método: EP de D 3,03 (bootstrap) contra 2,98 (Taylor, publicado em `a2_metricas_hiato`).
- LI e LS do C1 (dependem desses EPs); D_U com V1027 no pior caso.
- Grade e Manski da R8.2.8 e hot-deck (aleatório).
- Fluxos da R8.2.3 e R8.2.6; ρ líquido e efeito de visita (exploratórios).
- A verificação de t usa os mesmos arquivos de pares; o pareamento em si só foi conferido pela regra de H4.2.
- Tabela de limites R8.2.4: conferido só H_2026_L na grade, e a Passada A em um ponto.
- `r8_f2_repeticao_exploratorio.csv`: um único cálculo em SQL. Substituído, para 2012–2026, por `r8_f211_e1_regime.csv` (dois caminhos; ver abaixo).

## R8.2.11 (13/11/2026; exploratória)

Publicado: `src/auditoria/r8_f211_regime.py` (pandas/numpy; somas por UPA × matriz de Rao-Wu). Independente: `src/auditoria/r8_f211_verif.py` (SQL direto no microdado e nos pares; EP por laço de réplicas com peso replicado pessoa a pessoa). Detalhe em `r8_f211_verif.csv`.

| Item | Publicado | Independente | Tolerância | Resultado |
|---|---|---|---|---|
| E1 renda, ocupação e cor/raça idênticas, 57 pares (máx. dif.) | — | ≤ 1,6e-12 | 1e-9 | ok |
| H v1, v2–5, todas; % Branca v1, v2–5 em 2012T1, 2016T3, 2020T3, 2021T1, 2021T4, 2026T2 (30 valores) | — | ≤ 6,2e-12 | 1e-9 | ok |
| E3 D_v1 anual | 5,901115 | 5,901115 | 1e-9 | ok |
| E3 D anual | 8,154628 | 8,154628 | 1e-9 | ok |
| E5 D_v1 2020T3 × 2021T4 | 12,313535 | 12,313535 | 1e-9 | ok |
| E5 D 2020T3 × 2021T4 | 13,855823 | 13,855823 | 1e-9 | ok |
| EP de E3 D_v1 − D anual | 2,772611 | 2,772611 | 1e-6 | ok |

38 de 38 ok. Sem segundo cálculo: os demais EPs (mesma matriz de multiplicadores), as inclinações de E4 e o pareamento (mesmas chaves da R8.2.4).
