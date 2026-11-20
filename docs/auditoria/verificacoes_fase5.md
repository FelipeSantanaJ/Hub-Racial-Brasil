# Verificações — Fase 5 do Rumo ao 8

Regra 3 do mestre. Gerado por `src/auditoria/r8_f5_relatorio.py` a partir dos CSV de verificação de cada ficha (`r8_f5_ef*_verif*.csv`); o segundo cálculo de cada ficha está em `src/auditoria/r8_f5_ef*_verif.py`, sem importar o código das análises (DuckDB SQL direto do microdado/CSV, linearização reescrita, `statsmodels`, `lstsq`). Resultado: **877 de 877 ok**.

Tolerâncias (fixadas nas fichas antes de rodar): pontuais 1e-9; EP entre implementações da mesma fórmula 1e-6 (relativa); o tipo (absoluta/relativa) está em cada linha.

| Ficha | Itens | Ok |
|---|---|---|
| EF1 | 82 | 82 |
| EF2 | 92 | 92 |
| EF3 | 61 | 61 |
| EF4 (EF4.1/4.2) | 64 | 64 |
| EF4 (EF4.3) | 201 | 201 |
| EF5 | 135 | 135 |
| EF6 | 46 | 46 |
| EF7 | 61 | 61 |
| EF8 | 135 | 135 |

### EF1 (82 de 82 ok; `r8_f5_ef1_verif.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| EF1 2016 N1 EF completo aos 16 Branca (%) | 80.96300529 | 80.96300529 | 5.7e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 N1 EF completo aos 16 Negra (%) | 66.91392248 | 66.91392248 | 8.5e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 N2 EM completo aos 19 Branca (%) | 66.69466939 | 66.69466939 | 2.8e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 N2 EM completo aos 19 Negra (%) | 49.31964776 | 49.31964776 | 1.9e-13 | 1e-09 (absoluta) | ok |
| EF1 2016 N3 ingressou no superior, 18–24 Branca (%) | 34.15290146 | 34.15290146 | 1.8e-13 | 1e-09 (absoluta) | ok |
| EF1 2016 N3 ingressou no superior, 18–24 Negra (%) | 16.40058194 | 16.40058194 | 1.0e-13 | 1e-09 (absoluta) | ok |
| EF1 2016 N4 superior completo aos 25–29 Branca (%) | 27.42101539 | 27.42101539 | 3.6e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 N4 superior completo aos 25–29 Negra (%) | 10.5556318 | 10.5556318 | 4.4e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 T0 Branca (%) | 99.31012625 | 99.31012625 | 2.6e-13 | 1e-09 (absoluta) | ok |
| EF1 2016 T0 Negra (%) | 98.88227494 | 98.88227494 | 9.9e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 T0 ln(τ_B/τ_N) | 0.004317541679 | 0.004317541679 | 3.7e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 τ1 Branca (%) | 80.96300529 | 80.96300529 | 2.8e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 τ1 Negra (%) | 66.91392248 | 66.91392248 | 9.9e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 τ1 ln(τ_B/τ_N) | 0.1905852712 | 0.1905852712 | 1.9e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 τ2 Branca (%) | 73.69436769 | 73.69436769 | 2.8e-13 | 1e-09 (absoluta) | ok |
| EF1 2016 τ2 Negra (%) | 60.21760053 | 60.21760053 | 1.3e-13 | 1e-09 (absoluta) | ok |
| EF1 2016 τ2 ln(τ_B/τ_N) | 0.2019616969 | 0.2019616969 | 1.9e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 τ3 Branca (%) | 48.24407688 | 48.24407688 | 2.1e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 τ3 Negra (%) | 30.74955126 | 30.74955126 | 8.2e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 τ3 ln(τ_B/τ_N) | 0.4503976602 | 0.4503976602 | 3.0e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 τ4 Branca (%) | 68.62385769 | 68.62385769 | 5.7e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 τ4 Negra (%) | 56.10478623 | 56.10478623 | 2.8e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 τ4 ln(τ_B/τ_N) | 0.2014191291 | 0.2014191291 | 1.4e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 P Branca (%) | 96.32224863 | 96.32224863 | 2.1e-13 | 1e-09 (absoluta) | ok |
| EF1 2016 P Negra (%) | 94.79701025 | 94.79701025 | 2.8e-14 | 1e-09 (absoluta) | ok |
| EF1 2016 P ln(τ_B/τ_N) | 0.01596145536 | 0.01596145536 | 2.1e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 parcela τ1 (25–29) | 0.1466354426 | 0.1466354426 | 8.7e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 parcela τ2 (25–29) | 0.1367817115 | 0.1367817115 | 9.7e-16 | 1e-09 (absoluta) | ok |
| EF1 2016 parcela τ3 (25–29) | 0.505595475 | 0.505595475 | 8.4e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 parcela τ4 (25–29) | 0.210987371 | 0.210987371 | 7.5e-16 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 N1 EF completo aos 16 Branca (%) | 90.18813441 | 90.18813441 | 3.6e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 N1 EF completo aos 16 Negra (%) | 83.18902718 | 83.18902718 | 2.8e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 N2 EM completo aos 19 Branca (%) | 81.11684214 | 81.11684214 | 5.7e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 N2 EM completo aos 19 Negra (%) | 68.33808029 | 68.33808029 | 1.6e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 N3 ingressou no superior, 18–24 Branca (%) | 41.17838356 | 41.17838356 | 5.0e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 N3 ingressou no superior, 18–24 Negra (%) | 23.19768272 | 23.19768272 | 1.7e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 N4 superior completo aos 25–29 Branca (%) | 34.80487293 | 34.80487293 | 1.1e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 N4 superior completo aos 25–29 Negra (%) | 16.30604825 | 16.30604825 | 6.0e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 T0 Branca (%) | 99.44845859 | 99.44845859 | 5.7e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 T0 Negra (%) | 99.41051638 | 99.41051638 | 1.6e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 T0 ln(τ_B/τ_N) | 0.0003815991625 | 0.0003815991625 | 1.9e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ1 Branca (%) | 90.18813441 | 90.18813441 | 3.4e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ1 Negra (%) | 83.18902718 | 83.18902718 | 2.8e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ1 ln(τ_B/τ_N) | 0.08078241665 | 0.08078241665 | 4.0e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ2 Branca (%) | 83.86711714 | 83.86711714 | 9.9e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ2 Negra (%) | 73.06326385 | 73.06326385 | 1.7e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ2 ln(τ_B/τ_N) | 0.1379079135 | 0.1379079135 | 1.2e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ3 Branca (%) | 50.81083805 | 50.81083805 | 3.1e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ3 Negra (%) | 33.04069561 | 33.04069561 | 3.6e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ3 ln(τ_B/τ_N) | 0.4303696773 | 0.4303696773 | 4.7e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ4 Branca (%) | 71.55662854 | 71.55662854 | 1.6e-13 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ4 Negra (%) | 59.77337397 | 59.77337397 | 3.6e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 τ4 ln(τ_B/τ_N) | 0.1799288333 | 0.1799288333 | 1.1e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 P Branca (%) | 96.46261366 | 96.46261366 | 5.7e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 P Negra (%) | 95.89758702 | 95.89758702 | 8.5e-14 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 P ln(τ_B/τ_N) | 0.005874689886 | 0.005874689886 | 1.3e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 parcela τ1 (25–29) | 0.07953163921 | 0.07953163921 | 4.7e-16 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 parcela τ2 (25–29) | 0.1228946657 | 0.1228946657 | 1.2e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 parcela τ3 (25–29) | 0.5602698475 | 0.5602698475 | 1.9e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T3-2026T2 parcela τ4 (25–29) | 0.2373038476 | 0.2373038476 | 1.3e-15 | 1e-09 (absoluta) | ok |
| EF1 2016 τ1 EP ln-razão (Taylor reescrito) | 0.01096099379 | 0.01096099379 | 1.7e-15 | 1e-06 (relativa) | ok |
| EF1 2016 τ2 EP ln-razão (Taylor reescrito) | 0.01461529664 | 0.01461529664 | 6.8e-15 | 1e-06 (relativa) | ok |
| EF1 2016 τ3 EP ln-razão (Taylor reescrito) | 0.01549384327 | 0.01549384327 | 4.6e-15 | 1e-06 (relativa) | ok |
| EF1 2016 τ4 EP ln-razão (Taylor reescrito) | 0.01543583061 | 0.01543583061 | 3.6e-15 | 1e-06 (relativa) | ok |
| EF1 2016 P EP ln-razão (Taylor reescrito) | 0.002502244346 | 0.002502244346 | 2.6e-14 | 1e-06 (relativa) | ok |
| EF1 2025T3-2026T2 τ1 EP ln-razão (Taylor reescrito) | 0.008271113789 | 0.008271113789 | 8.8e-15 | 1e-06 (relativa) | ok |
| EF1 2025T3-2026T2 τ2 EP ln-razão (Taylor reescrito) | 0.01200453875 | 0.01200453875 | 6.6e-15 | 1e-06 (relativa) | ok |
| EF1 2025T3-2026T2 τ3 EP ln-razão (Taylor reescrito) | 0.01471937826 | 0.01471937826 | 4.2e-15 | 1e-06 (relativa) | ok |
| EF1 2025T3-2026T2 τ4 EP ln-razão (Taylor reescrito) | 0.01485982114 | 0.01485982114 | 1.2e-16 | 1e-06 (relativa) | ok |
| EF1 2025T3-2026T2 P EP ln-razão (Taylor reescrito) | 0.005532535024 | 0.005532535024 | 1.0e-14 | 1e-06 (relativa) | ok |
| EF1 2025T2 τ1 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.07267712941 | 0.07267712941 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF1 2025T2 τ2 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.1230768865 | 0.1230768865 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF1 2025T2 τ3 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.4396017434 | 0.4396017434 | 5.3e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T2 τ4 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.1764614197 | 0.1764614197 | 3.6e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T2 P ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.01247623024 | 0.01247623024 | 3.6e-15 | 1e-09 (absoluta) | ok |
| EF1 2025T2 N4 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.781410244 | 0.781410244 | 3.6e-15 | 1e-09 (absoluta) | ok |
| EF1 2026T2 τ1 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.07477297085 | 0.07477297085 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF1 2026T2 τ2 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.1265939383 | 0.1265939383 | 5.3e-15 | 1e-09 (absoluta) | ok |
| EF1 2026T2 τ3 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.428873753 | 0.428873753 | 1.8e-15 | 1e-09 (absoluta) | ok |
| EF1 2026T2 τ4 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.1810264945 | 0.1810264945 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF1 2026T2 P ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.01304851386 | 0.01304851386 | 3.6e-15 | 1e-09 (absoluta) | ok |
| EF1 2026T2 N4 ln(τ_B/τ_N): ponto replicados (r = 0) × Hub | 0.7497928639 | 0.7497928639 | 1.8e-15 | 1e-09 (absoluta) | ok |

### EF2 (92 de 92 ok; `r8_f5_ef2_verif.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| EF2.1 só estuda 14–17 Branca | 0.8437909451 | 0.8437909451 | 2.2e-16 | 1e-09 (absoluta) | ok |
| EF2.1 só estuda 14–17 Negra | 0.837306435 | 0.837306435 | 7.8e-16 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. só estuda 14–17 | 0.0050836842 | 0.0050836842 | 0.0e+00 | 1e-06 (relativa) | ok |
| EF2.1 estuda e trabalha 14–17 Branca | 0.1011105811 | 0.1011105811 | 1.4e-17 | 1e-09 (absoluta) | ok |
| EF2.1 estuda e trabalha 14–17 Negra | 0.09633142299 | 0.09633142299 | 1.4e-17 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. estuda e trabalha 14–17 | 0.003606688431 | 0.003606688431 | 2.4e-16 | 1e-06 (relativa) | ok |
| EF2.1 só trabalha 14–17 Branca | 0.01539648656 | 0.01539648656 | 3.5e-18 | 1e-09 (absoluta) | ok |
| EF2.1 só trabalha 14–17 Negra | 0.02098734336 | 0.02098734336 | 1.0e-17 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. só trabalha 14–17 | 0.001293382955 | 0.001293382955 | 8.4e-16 | 1e-06 (relativa) | ok |
| EF2.1 nem estuda nem trabalha 14–17 Branca | 0.03970198717 | 0.03970198717 | 6.9e-18 | 1e-09 (absoluta) | ok |
| EF2.1 nem estuda nem trabalha 14–17 Negra | 0.04537479869 | 0.04537479869 | 6.9e-18 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. nem estuda nem trabalha 14–17 | 0.003500212219 | 0.003500212219 | 3.7e-16 | 1e-06 (relativa) | ok |
| EF2.1 só estuda 18–19 Branca | 0.3102382545 | 0.3102382545 | 2.2e-16 | 1e-09 (absoluta) | ok |
| EF2.1 só estuda 18–19 Negra | 0.2625489222 | 0.2625489222 | 1.7e-16 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. só estuda 18–19 | 0.007789506512 | 0.007789506512 | 4.5e-16 | 1e-06 (relativa) | ok |
| EF2.1 estuda e trabalha 18–19 Branca | 0.1846347792 | 0.1846347792 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF2.1 estuda e trabalha 18–19 Negra | 0.1295789898 | 0.1295789898 | 8.3e-17 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. estuda e trabalha 18–19 | 0.007148040869 | 0.007148040869 | 1.2e-16 | 1e-06 (relativa) | ok |
| EF2.1 só trabalha 18–19 Branca | 0.2744074804 | 0.2744074804 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF2.1 só trabalha 18–19 Negra | 0.3205401626 | 0.3205401626 | 3.3e-16 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. só trabalha 18–19 | 0.007833018341 | 0.007833018341 | 4.4e-16 | 1e-06 (relativa) | ok |
| EF2.1 nem estuda nem trabalha 18–19 Branca | 0.2307194858 | 0.2307194858 | 8.3e-17 | 1e-09 (absoluta) | ok |
| EF2.1 nem estuda nem trabalha 18–19 Negra | 0.2873319254 | 0.2873319254 | 2.2e-16 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. nem estuda nem trabalha 18–19 | 0.006836428905 | 0.006836428905 | 2.5e-16 | 1e-06 (relativa) | ok |
| EF2.1 só estuda 14–19 Branca | 0.66889062 | 0.66889062 | 4.4e-16 | 1e-09 (absoluta) | ok |
| EF2.1 só estuda 14–19 Negra | 0.6483417212 | 0.6483417212 | 3.3e-16 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. só estuda 14–19 | 0.005222968555 | 0.005222968555 | 1.7e-16 | 1e-06 (relativa) | ok |
| EF2.1 estuda e trabalha 14–19 Branca | 0.1284900877 | 0.1284900877 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF2.1 estuda e trabalha 14–19 Negra | 0.1072623231 | 0.1072623231 | 8.3e-17 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. estuda e trabalha 14–19 | 0.003559034792 | 0.003559034792 | 1.2e-16 | 1e-06 (relativa) | ok |
| EF2.1 só trabalha 14–19 Branca | 0.1003011414 | 0.1003011414 | 1.4e-16 | 1e-09 (absoluta) | ok |
| EF2.1 só trabalha 14–19 Negra | 0.1194722026 | 0.1194722026 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. só trabalha 14–19 | 0.003176706644 | 0.003176706644 | 1.4e-16 | 1e-06 (relativa) | ok |
| EF2.1 nem estuda nem trabalha 14–19 Branca | 0.1023181509 | 0.1023181509 | 9.7e-17 | 1e-09 (absoluta) | ok |
| EF2.1 nem estuda nem trabalha 14–19 Negra | 0.1249237531 | 0.1249237531 | 8.3e-17 | 1e-09 (absoluta) | ok |
| EF2.1 EP dif. nem estuda nem trabalha 14–19 | 0.00325746149 | 0.00325746149 | 0.0e+00 | 1e-06 (relativa) | ok |
| EF2.2 DFL (i) 14–17 2016 (statsmodels × numpy) | 0.008284058892 | 0.008284058892 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (ii) 14–17 2016 (statsmodels × numpy) | 0.0008664064456 | 0.0008664064456 | 1.4e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (iii) 14–17 2016 (statsmodels × numpy) | 0.01431229221 | 0.01431229221 | 5.7e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (i) 18–19 2016 (statsmodels × numpy) | -0.03576203658 | -0.03576203658 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (ii) 18–19 2016 (statsmodels × numpy) | -0.05790542388 | -0.05790542388 | 4.9e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (iii) 18–19 2016 (statsmodels × numpy) | -0.02482535941 | -0.02482535941 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (i) 14–17 2025 (statsmodels × numpy) | 0.009590477615 | 0.009590477615 | 1.4e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (ii) 14–17 2025 (statsmodels × numpy) | 0.003825302958 | 0.003825302958 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (iii) 14–17 2025 (statsmodels × numpy) | 0.02649595199 | 0.02649595199 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (i) 18–19 2025 (statsmodels × numpy) | -0.02329178748 | -0.02329178748 | 5.2e-17 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (ii) 18–19 2025 (statsmodels × numpy) | -0.03717597754 | -0.03717597754 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF2.2 DFL (iii) 18–19 2025 (statsmodels × numpy) | 0.0131022935 | 0.0131022935 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF2.2 Pr(trabalha) 14–17 2016 Branca | 0.1141824291 | 0.1141824291 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF2.2 Pr(trabalha) 14–17 2016 Negra | 0.121791538 | 0.121791538 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF2.2 Pr(trabalha) 18–19 2016 Branca | 0.3910597019 | 0.3910597019 | 1.1e-15 | 1e-09 (absoluta) | ok |
| EF2.2 Pr(trabalha) 18–19 2016 Negra | 0.3611249103 | 0.3611249103 | 4.4e-16 | 1e-09 (absoluta) | ok |
| EF2.2 Pr(trabalha) 14–17 2025 Branca | 0.1080734764 | 0.1080734764 | 2.2e-16 | 1e-09 (absoluta) | ok |
| EF2.2 Pr(trabalha) 14–17 2025 Negra | 0.1182293095 | 0.1182293095 | 9.7e-17 | 1e-09 (absoluta) | ok |
| EF2.2 Pr(trabalha) 18–19 2025 Branca | 0.4450922455 | 0.4450922455 | 1.2e-15 | 1e-09 (absoluta) | ok |
| EF2.2 Pr(trabalha) 18–19 2025 Negra | 0.4201171222 | 0.4201171222 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF2.3 a Branca pré-2020 (2016T1–2019T4) | 0.04854354983 | 0.04854354983 | 3.5e-17 | 1e-09 (absoluta) | ok |
| EF2.3 b1 Branca pré-2020 (2016T1–2019T4) | 0.07790298247 | 0.07790298247 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF2.3 b0 Branca pré-2020 (2016T1–2019T4) | 0.03635717891 | 0.03635717891 | 4.2e-17 | 1e-09 (absoluta) | ok |
| EF2.3 c Branca pré-2020 (2016T1–2019T4) | 0.1055805369 | 0.1055805369 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF2.3 a Negra pré-2020 (2016T1–2019T4) | 0.05313970893 | 0.05313970893 | 1.2e-16 | 1e-09 (absoluta) | ok |
| EF2.3 b1 Negra pré-2020 (2016T1–2019T4) | 0.07991350159 | 0.07991350159 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF2.3 b0 Negra pré-2020 (2016T1–2019T4) | 0.03842824523 | 0.03842824523 | 9.0e-17 | 1e-09 (absoluta) | ok |
| EF2.3 c Negra pré-2020 (2016T1–2019T4) | 0.1052346052 | 0.1052346052 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF2.3 a Branca pós-2022 (2022T2–2026T2) | 0.04777295428 | 0.04777295428 | 4.2e-17 | 1e-09 (absoluta) | ok |
| EF2.3 b1 Branca pós-2022 (2022T2–2026T2) | 0.05743714158 | 0.05743714158 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF2.3 b0 Branca pós-2022 (2022T2–2026T2) | 0.02329399146 | 0.02329399146 | 3.5e-17 | 1e-09 (absoluta) | ok |
| EF2.3 c Branca pós-2022 (2022T2–2026T2) | 0.1092376594 | 0.1092376594 | 4.2e-17 | 1e-09 (absoluta) | ok |
| EF2.3 a Negra pós-2022 (2022T2–2026T2) | 0.05204894643 | 0.05204894643 | 6.2e-17 | 1e-09 (absoluta) | ok |
| EF2.3 b1 Negra pós-2022 (2022T2–2026T2) | 0.05987774933 | 0.05987774933 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF2.3 b0 Negra pós-2022 (2022T2–2026T2) | 0.02408036542 | 0.02408036542 | 2.4e-17 | 1e-09 (absoluta) | ok |
| EF2.3 c Negra pós-2022 (2022T2–2026T2) | 0.1409826961 | 0.1409826961 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF2.4 trabalho 2016–18 (V3034) Branca | 0.4023180122 | 0.4023180122 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF2.4 trabalho 2016–18 (V3034) Negra | 0.379337738 | 0.379337738 | 2.2e-16 | 1e-09 (absoluta) | ok |
| EF2.4 trabalho 2019–25 (V3034C) Branca | 0.4682152968 | 0.4682152968 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF2.4 trabalho 2019–25 (V3034C) Negra | 0.453850768 | 0.453850768 | 4.4e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2019 Branca | 0.03888441425 | 0.03888441425 | 4.2e-17 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2018 Branca | 0.04356727242 | 0.04356727242 | 2.2e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2017 Branca | 0.04053785569 | 0.04053785569 | 1.9e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2024 Negra | 0.04811543494 | 0.04811543494 | 1.3e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2019 Negra | 0.04932851578 | 0.04932851578 | 3.2e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2018 Negra | 0.0517490475 | 0.0517490475 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2017 Negra | 0.05371952373 | 0.05371952373 | 2.3e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2024 Branca | 0.03620257059 | 0.03620257059 | 1.4e-17 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2016 Branca | 0.04104995473 | 0.04104995473 | 9.7e-17 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2025 Branca | 0.03209219277 | 0.03209219277 | 1.9e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2023 Negra | 0.04660895057 | 0.04660895057 | 8.3e-17 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2022 Branca | 0.0405132368 | 0.0405132368 | 3.5e-17 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2023 Branca | 0.03596915189 | 0.03596915189 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2022 Negra | 0.05575492882 | 0.05575492882 | 3.7e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2016 Negra | 0.05882824059 | 0.05882824059 | 1.7e-16 | 1e-09 (absoluta) | ok |
| EF2.5 trabalho infantil 5–17 2025 Negra | 0.04445358404 | 0.04445358404 | 1.5e-16 | 1e-09 (absoluta) | ok |

### EF3 (61 de 61 ok; `r8_f5_ef3_verif.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| A1 % distorção 1º EF Branca 2016 | 0.03991581909 | 0.03991581909 | 6.9e-18 | 1e-09 (absoluta) | ok |
| A1 % distorção 1º EF Negra 2016 | 0.06451005713 | 0.06451005713 | 2.4e-16 | 1e-09 (absoluta) | ok |
| A1 % distorção 6º EF Branca 2016 | 0.1194000748 | 0.1194000748 | 8.3e-17 | 1e-09 (absoluta) | ok |
| A1 % distorção 6º EF Negra 2016 | 0.2184842879 | 0.2184842879 | 1.7e-16 | 1e-09 (absoluta) | ok |
| A1 % distorção 1ª EM Branca 2016 | 0.1037179098 | 0.1037179098 | 3.1e-16 | 1e-09 (absoluta) | ok |
| A1 % distorção 1ª EM Negra 2016 | 0.1859799337 | 0.1859799337 | 4.2e-16 | 1e-09 (absoluta) | ok |
| A2 EP dif. 6º EF 2016 | 0.00720536968 | 0.00720536968 | 1.3e-14 | 1e-06 (relativa) | ok |
| A2 EP dif. 1ª EM 2016 | 0.006528989851 | 0.006528989851 | 3.6e-15 | 1e-06 (relativa) | ok |
| A3 D_dentro anos iniciais 2016 | 0.02296642518 | 0.02296642518 | 8.0e-17 | 1e-09 (absoluta) | ok |
| A3 D_dentro anos finais 2016 | 0.03389661928 | 0.03389661928 | 1.7e-16 | 1e-09 (absoluta) | ok |
| A3 D_dentro médio 2016 | 0.0345817848 | 0.0345817848 | 2.1e-17 | 1e-09 (absoluta) | ok |
| A1 % distorção 1º EF Branca 2025T3-2026T2 | 0.03438854322 | 0.03438854322 | 9.7e-17 | 1e-09 (absoluta) | ok |
| A1 % distorção 1º EF Negra 2025T3-2026T2 | 0.04868295066 | 0.04868295066 | 1.4e-17 | 1e-09 (absoluta) | ok |
| A1 % distorção 6º EF Branca 2025T3-2026T2 | 0.04951454357 | 0.04951454357 | 3.5e-17 | 1e-09 (absoluta) | ok |
| A1 % distorção 6º EF Negra 2025T3-2026T2 | 0.08711888974 | 0.08711888974 | 6.9e-17 | 1e-09 (absoluta) | ok |
| A1 % distorção 1ª EM Branca 2025T3-2026T2 | 0.04428094925 | 0.04428094925 | 8.3e-17 | 1e-09 (absoluta) | ok |
| A1 % distorção 1ª EM Negra 2025T3-2026T2 | 0.08991217627 | 0.08991217627 | 1.7e-16 | 1e-09 (absoluta) | ok |
| A2 EP dif. 6º EF 2025T3-2026T2 | 0.005188454241 | 0.005188454241 | 1.8e-14 | 1e-06 (relativa) | ok |
| A2 EP dif. 1ª EM 2025T3-2026T2 | 0.004708975903 | 0.004708975903 | 2.0e-14 | 1e-06 (relativa) | ok |
| A3 D_dentro anos iniciais 2025T3-2026T2 | 0.008779903696 | 0.008779903696 | 7.8e-17 | 1e-09 (absoluta) | ok |
| A3 D_dentro anos finais 2025T3-2026T2 | 0.01322951646 | 0.01322951646 | 3.6e-17 | 1e-09 (absoluta) | ok |
| A3 D_dentro médio 2025T3-2026T2 | 0.01738805887 | 0.01738805887 | 8.3e-17 | 1e-09 (absoluta) | ok |
| B1 β b2 reprovação anos finais | 0.8129242135 | 0.8129242135 | 4.1e-16 | 1e-09 (relativa) | ok |
| B1 EP b2 reprovação anos finais | 0.1078451003 | 0.1078451003 | 0.0e+00 | 1e-06 (relativa) | ok |
| B1 β b2 abandono anos finais | 0.2255036843 | 0.2255036843 | 3.7e-16 | 1e-09 (relativa) | ok |
| B1 EP b2 abandono anos finais | 0.01884160525 | 0.01884160525 | 3.5e-15 | 1e-06 (relativa) | ok |
| B1 β b2 TDI anos finais | 2.537880756 | 2.537880756 | 5.2e-16 | 1e-09 (relativa) | ok |
| B1 EP b2 TDI anos finais | 0.2085352976 | 0.2085352976 | 2.0e-15 | 1e-06 (relativa) | ok |
| B1 β b2 reprovação médio | 1.081369036 | 1.081369036 | 1.0e-15 | 1e-09 (relativa) | ok |
| B1 EP b2 reprovação médio | 0.1672675106 | 0.1672675106 | 2.2e-15 | 1e-06 (relativa) | ok |
| B1 β b2 abandono médio | 1.018362997 | 1.018362997 | 6.5e-16 | 1e-09 (relativa) | ok |
| B1 EP b2 abandono médio | 0.0850542463 | 0.0850542463 | 2.0e-15 | 1e-06 (relativa) | ok |
| B1 β b2 TDI médio | 3.400751231 | 3.400751231 | 2.0e-15 | 1e-09 (relativa) | ok |
| B1 EP b2 TDI médio | 0.2324273723 | 0.2324273723 | 4.9e-15 | 1e-06 (relativa) | ok |
| B2 % não declarada UF 21 | 22.26323944 | 22.26323944 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 33 | 31.5276501 | 31.5276501 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 25 | 18.76254445 | 18.76254445 | 3.6e-15 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 12 | 28.07481678 | 28.07481678 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 41 | 16.6381415 | 16.6381415 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 15 | 34.03873629 | 34.03873629 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 52 | 15.088227 | 15.088227 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 53 | 33.9038077 | 33.9038077 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 29 | 19.44652338 | 19.44652338 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 28 | 15.8635575 | 15.8635575 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 14 | 15.68376091 | 15.68376091 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 22 | 23.57582253 | 23.57582253 | 3.6e-15 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 42 | 14.78901267 | 14.78901267 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 17 | 9.486720978 | 9.486720978 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 16 | 13.20375084 | 13.20375084 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 43 | 16.73153987 | 16.73153987 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 50 | 7.194715684 | 7.194715684 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 11 | 5.92133886 | 5.92133886 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 27 | 16.68966763 | 16.68966763 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 31 | 10.57341406 | 10.57341406 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 35 | 18.21859664 | 18.21859664 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 24 | 29.64287082 | 29.64287082 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 51 | 18.23865141 | 18.23865141 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 23 | 14.39946102 | 14.39946102 | 1.8e-15 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 26 | 25.98807514 | 25.98807514 | 0.0e+00 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 13 | 12.78937247 | 12.78937247 | 1.8e-15 | 1e-09 (absoluta) | ok |
| B2 % não declarada UF 32 | 6.371444445 | 6.371444445 | 0.0e+00 | 1e-09 (absoluta) | ok |

### EF4 (EF4.1/4.2) (64 de 64 ok; `r8_f5_ef4_verificacao.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| EF4.1 A medio Δ0 universo | 0.1733091265 | 0.1733091265 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 A medio Δ0 suporte | 0.1733091265 | 0.1733091265 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 A medio Δ_S1 (DFL = células) | 0.08446144891 | 0.08446144891 | 8.3e-16 | 1e-09 (absoluta) | ok |
| EF4.1 corresidência A medio Δ_S1 todos | 0.09181087037 | 0.09181087037 | 1.2e-16 | 1e-09 (absoluta) | ok |
| EF4.1 corresidência A medio Δ_S1 filhos | 0.0941845184 | 0.0941845184 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF4.1 A superior Δ0 universo | 0.1259025656 | 0.1259025656 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 A superior Δ0 suporte | 0.1259025656 | 0.1259025656 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 A superior Δ_S1 (DFL = células) | 0.08173031119 | 0.08173031119 | 7.8e-16 | 1e-09 (absoluta) | ok |
| EF4.1 corresidência A superior Δ_S1 todos | 0.09694739878 | 0.09694739878 | 1.4e-17 | 1e-09 (absoluta) | ok |
| EF4.1 corresidência A superior Δ_S1 filhos | 0.1084723152 | 0.1084723152 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF4.1 B medio Δ0 universo | 0.1763011476 | 0.1763011476 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 B medio Δ0 suporte | 0.1763011476 | 0.1763011476 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 B medio Δ_S1 (DFL = células) | 0.08925972634 | 0.08925972634 | 8.9e-16 | 1e-09 (absoluta) | ok |
| EF4.1 corresidência B medio Δ_S1 todos | 0.09571666244 | 0.09571666244 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF4.1 corresidência B medio Δ_S1 filhos | 0.0941845184 | 0.0941845184 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B superior Δ0 universo | 0.1244419819 | 0.1244419819 | 1.4e-17 | 1e-09 (absoluta) | ok |
| EF4.1 B superior Δ0 suporte | 0.1244419819 | 0.1244419819 | 1.4e-17 | 1e-09 (absoluta) | ok |
| EF4.1 B superior Δ_S1 (DFL = células) | 0.08157175803 | 0.08157175803 | 4.3e-16 | 1e-09 (absoluta) | ok |
| EF4.1 corresidência B superior Δ_S1 todos | 0.09519484254 | 0.09519484254 | 9.7e-17 | 1e-09 (absoluta) | ok |
| EF4.1 corresidência B superior Δ_S1 filhos | 0.1084723152 | 0.1084723152 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF4.1 A max medio S2 DFL statsmodels × NR | 1.665334537e-16 | 0 | 1.7e-16 | 1e-09 (absoluta) | ok |
| EF4.1 A max superior S2 DFL statsmodels × NR | 2.775557562e-17 | 0 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF4.1 A max medio S3 DFL statsmodels × NR | 5.551115123e-17 | 0 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF4.1 A max superior S3 DFL statsmodels × NR | 1.110223025e-16 | 0 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF4.1 A max medio S4 DFL statsmodels × NR | 1.110223025e-16 | 0 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF4.1 A max superior S4 DFL statsmodels × NR | 8.326672685e-17 | 0 | 8.3e-17 | 1e-09 (absoluta) | ok |
| EF4.1 A sep medio S2 DFL statsmodels × NR | 0 | 0 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 A sep superior S2 DFL statsmodels × NR | 5.551115123e-17 | 0 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF4.1 A sep medio S3 DFL statsmodels × NR | 1.665334537e-16 | 0 | 1.7e-16 | 1e-09 (absoluta) | ok |
| EF4.1 A sep superior S3 DFL statsmodels × NR | 0 | 0 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 A sep medio S4 DFL statsmodels × NR | 2.220446049e-16 | 0 | 2.2e-16 | 1e-09 (absoluta) | ok |
| EF4.1 A sep superior S4 DFL statsmodels × NR | 1.665334537e-16 | 0 | 1.7e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B max medio S2 DFL statsmodels × NR | 3.330669074e-16 | 0 | 3.3e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B max superior S2 DFL statsmodels × NR | 1.387778781e-16 | 0 | 1.4e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B max medio S3 DFL statsmodels × NR | 1.110223025e-16 | 0 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B max superior S3 DFL statsmodels × NR | 2.775557562e-17 | 0 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF4.1 B max medio S4 DFL statsmodels × NR | 0 | 0 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 B max superior S4 DFL statsmodels × NR | 2.775557562e-17 | 0 | 2.8e-17 | 1e-09 (absoluta) | ok |
| EF4.1 B sep medio S2 DFL statsmodels × NR | 1.665334537e-16 | 0 | 1.7e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B sep superior S2 DFL statsmodels × NR | 1.387778781e-16 | 0 | 1.4e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B sep medio S3 DFL statsmodels × NR | 0 | 0 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 B sep superior S3 DFL statsmodels × NR | 5.551115123e-17 | 0 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF4.1 B sep medio S4 DFL statsmodels × NR | 5.551115123e-17 | 0 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF4.1 B sep superior S4 DFL statsmodels × NR | 0 | 0 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF4.1 A medio MQO S4 coef. | 0.08098762985 | 0.08098762985 | 9.7e-17 | 1e-09 (absoluta) | ok |
| EF4.1 A medio MQO S4 EP (CR1) | 0.006128354968 | 0.006128354968 | 9.5e-18 | 1e-06 (absoluta) | ok |
| EF4.1 A superior MQO S4 coef. | 0.05481257743 | 0.05481257743 | 2.6e-16 | 1e-09 (absoluta) | ok |
| EF4.1 A superior MQO S4 EP (CR1) | 0.004390427887 | 0.004390427887 | 6.9e-18 | 1e-06 (absoluta) | ok |
| EF4.1 B medio MQO S4 coef. | 0.08720141147 | 0.08720141147 | 1.2e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B medio MQO S4 EP (CR1) | 0.005858977543 | 0.005858977543 | 4.3e-17 | 1e-06 (absoluta) | ok |
| EF4.1 B superior MQO S4 coef. | 0.05672680763 | 0.05672680763 | 1.9e-16 | 1e-09 (absoluta) | ok |
| EF4.1 B superior MQO S4 EP (CR1) | 0.004166310866 | 0.004166310866 | 3.2e-17 | 1e-06 (absoluta) | ok |
| PNAD 2014 população Total (mil) × SIDRA 262 | 203190.852 | 203191 | 7.3e-07 | 0.005 (absoluta) | ok |
| PNAD 2014 população Branca (mil) × SIDRA 262 | 92405.543 | 92406 | 4.9e-06 | 0.005 (absoluta) | ok |
| PNAD 2014 população Preta (mil) × SIDRA 262 | 17430.338 | 17430 | 1.9e-05 | 0.005 (absoluta) | ok |
| PNAD 2014 população Parda (mil) × SIDRA 262 | 91530.577 | 91531 | 4.6e-06 | 0.005 (absoluta) | ok |
| EF4.2 2016 medio Δ0 todos | 0.1676304037 | 0.1676304037 | 4.6e-15 | 1e-09 (absoluta) | ok |
| EF4.2 2016 medio Δ0 corresidentes | 0.1646458628 | 0.1646458628 | 3.6e-15 | 1e-09 (absoluta) | ok |
| EF4.2 2016 superior Δ0 todos | 0.1673408046 | 0.1673408046 | 1.3e-15 | 1e-09 (absoluta) | ok |
| EF4.2 2016 superior Δ0 corresidentes | 0.1920904076 | 0.1920904076 | 5.3e-16 | 1e-09 (absoluta) | ok |
| EF4.2 2025 medio Δ0 todos | 0.1083042091 | 0.1083042091 | 2.2e-15 | 1e-09 (absoluta) | ok |
| EF4.2 2025 medio Δ0 corresidentes | 0.09049436179 | 0.09049436179 | 2.4e-15 | 1e-09 (absoluta) | ok |
| EF4.2 2025 superior Δ0 todos | 0.1825852189 | 0.1825852189 | 2.5e-15 | 1e-09 (absoluta) | ok |
| EF4.2 2025 superior Δ0 corresidentes | 0.1956018439 | 0.1956018439 | 3.3e-16 | 1e-09 (absoluta) | ok |

### EF4 (EF4.3) (201 de 201 ok; `r8_f5_ef43_verificacao.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| D residencial UF 11 | 0.1422024408 | 0.1422024408 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D residencial UF 12 | 0.1452378056 | 0.1452378056 | 8.3e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 13 | 0.1828699526 | 0.1828699526 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 14 | 0.1440164947 | 0.1440164947 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 15 | 0.1739045549 | 0.1739045549 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 16 | 0.1303365613 | 0.1303365613 | 8.3e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 17 | 0.1654272283 | 0.1654272283 | 8.3e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 21 | 0.1768569221 | 0.1768569221 | 8.3e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 22 | 0.172867407 | 0.172867407 | 1.1e-16 | 1e-09 (absoluta) | ok |
| D residencial UF 23 | 0.1825443108 | 0.1825443108 | 1.1e-16 | 1e-09 (absoluta) | ok |
| D residencial UF 24 | 0.1401332036 | 0.1401332036 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 25 | 0.1577552652 | 0.1577552652 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 26 | 0.1709199004 | 0.1709199004 | 1.7e-16 | 1e-09 (absoluta) | ok |
| D residencial UF 27 | 0.1437400376 | 0.1437400376 | 1.4e-16 | 1e-09 (absoluta) | ok |
| D residencial UF 28 | 0.1621211437 | 0.1621211437 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D residencial UF 29 | 0.2241232466 | 0.2241232466 | 1.9e-16 | 1e-09 (absoluta) | ok |
| D residencial UF 31 | 0.2119156443 | 0.2119156443 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 32 | 0.2371338031 | 0.2371338031 | 1.4e-16 | 1e-09 (absoluta) | ok |
| D residencial UF 33 | 0.2518162554 | 0.2518162554 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 35 | 0.2516374859 | 0.2516374859 | 2.2e-16 | 1e-09 (absoluta) | ok |
| D residencial UF 41 | 0.2065752037 | 0.2065752037 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 42 | 0.2171884302 | 0.2171884302 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 43 | 0.2434137147 | 0.2434137147 | 1.4e-16 | 1e-09 (absoluta) | ok |
| D residencial UF 50 | 0.1857419515 | 0.1857419515 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 51 | 0.2029933998 | 0.2029933998 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 52 | 0.1607421359 | 0.1607421359 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D residencial UF 53 | 0.2630669029 | 0.2630669029 | 2.8e-16 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 11 | 13.00273899 | 13.00273899 | 2.3e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 12 | 16.97646065 | 16.97646065 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 13 | 29.37935103 | 29.37935103 | 0.0e+00 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 14 | 18.92442933 | 18.92442933 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 15 | 18.21325383 | 18.21325383 | 0.0e+00 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 16 | 14.73342 | 14.73342 | 2.3e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 17 | 17.11084432 | 17.11084432 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 21 | 17.40644569 | 17.40644569 | 0.0e+00 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 22 | 20.24193296 | 20.24193296 | 2.5e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 23 | 23.47742539 | 23.47742539 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 24 | 18.83799867 | 18.83799867 | 3.6e-15 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 25 | 19.84048081 | 19.84048081 | 1.8e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 26 | 27.68391953 | 27.68391953 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 27 | 20.70361551 | 20.70361551 | 3.6e-15 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 28 | 19.94115985 | 19.94115985 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 29 | 37.43966244 | 37.43966244 | 7.1e-15 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 31 | 25.43596379 | 25.43596379 | 0.0e+00 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 32 | 28.77533372 | 28.77533372 | 0.0e+00 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 33 | 47.17575734 | 47.17575734 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 35 | 39.92394923 | 39.92394923 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 41 | 20.41434732 | 20.41434732 | 2.1e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 42 | 15.93856961 | 15.93856961 | 0.0e+00 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 43 | 24.92098538 | 24.92098538 | 0.0e+00 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 50 | 25.4740851 | 25.4740851 | 3.6e-15 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 51 | 24.9022205 | 24.9022205 | 4.3e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 52 | 18.61423852 | 18.61423852 | 2.5e-14 | 1e-09 (absoluta) | ok |
| renda do setor dentro do mun. UF 53 | 66.04158972 | 66.04158972 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D residencial nacional = média das UFs (D4.4 publicado) | 0.2126052065 | 0.2126052065 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D escolar UF 11 | 0.183886387 | 0.183886387 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 12 | 0.2258919767 | 0.2258919767 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 13 | 0.2996786059 | 0.2996786059 | 1.7e-16 | 1e-09 (absoluta) | ok |
| D escolar UF 14 | 0.1917939999 | 0.1917939999 | 1.1e-16 | 1e-09 (absoluta) | ok |
| D escolar UF 15 | 0.2853403776 | 0.2853403776 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 16 | 0.2287299462 | 0.2287299462 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 17 | 0.1959362063 | 0.1959362063 | 8.3e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 21 | 0.2643679494 | 0.2643679494 | 1.1e-16 | 1e-09 (absoluta) | ok |
| D escolar UF 22 | 0.2749820004 | 0.2749820004 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 23 | 0.2719049224 | 0.2719049224 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 24 | 0.2166442921 | 0.2166442921 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 25 | 0.274797283 | 0.274797283 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D escolar UF 26 | 0.2441566526 | 0.2441566526 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D escolar UF 27 | 0.2440768472 | 0.2440768472 | 1.1e-16 | 1e-09 (absoluta) | ok |
| D escolar UF 28 | 0.2551229571 | 0.2551229571 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D escolar UF 29 | 0.3204460817 | 0.3204460817 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 31 | 0.229763707 | 0.229763707 | 2.8e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 32 | 0.2379798961 | 0.2379798961 | 1.1e-16 | 1e-09 (absoluta) | ok |
| D escolar UF 33 | 0.2717556948 | 0.2717556948 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 35 | 0.2460926833 | 0.2460926833 | 8.3e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 41 | 0.2144003914 | 0.2144003914 | 8.3e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 42 | 0.2478747482 | 0.2478747482 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D escolar UF 43 | 0.2607766731 | 0.2607766731 | 2.2e-16 | 1e-09 (absoluta) | ok |
| D escolar UF 50 | 0.2179973579 | 0.2179973579 | 8.3e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 51 | 0.3932045903 | 0.3932045903 | 1.1e-16 | 1e-09 (absoluta) | ok |
| D escolar UF 52 | 0.2580321027 | 0.2580321027 | 5.6e-17 | 1e-09 (absoluta) | ok |
| D escolar UF 53 | 0.2972918764 | 0.2972918764 | 3.3e-16 | 1e-09 (absoluta) | ok |
| D escolar nacional = média das UFs (E7 publicado) | 0.26391611 | 0.26391611 | 5.6e-17 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 11 | 6.926975709 | 6.926975709 | 6.4e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 12 | 14.96807814 | 14.96807814 | 2.1e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 13 | 9.227763125 | 9.227763125 | 1.1e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 14 | 8.364764861 | 8.364764861 | 1.8e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 15 | 12.04210014 | 12.04210014 | 9.2e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 16 | 9.941071256 | 9.941071256 | 1.4e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 17 | 13.24416176 | 13.24416176 | 7.1e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 21 | 11.74449364 | 11.74449364 | 3.4e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 22 | 12.32828656 | 12.32828656 | 1.1e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 23 | 13.6066866 | 13.6066866 | 1.6e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 24 | 14.28636481 | 14.28636481 | 1.4e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 25 | 14.2802433 | 14.2802433 | 2.8e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 26 | 12.06644452 | 12.06644452 | 5.0e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 27 | 13.91232205 | 13.91232205 | 2.8e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 28 | 12.59515456 | 12.59515456 | 6.4e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 29 | 10.01833329 | 10.01833329 | 1.4e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 31 | 12.44864201 | 12.44864201 | 1.4e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 32 | 9.928827972 | 9.928827972 | 1.3e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 33 | 14.63699232 | 14.63699232 | 1.3e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 35 | 14.31353425 | 14.31353425 | 2.3e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 41 | 16.50664368 | 16.50664368 | 1.1e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 42 | 12.53727819 | 12.53727819 | 1.2e-13 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 43 | 16.89347217 | 16.89347217 | 5.0e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 50 | 14.41041219 | 14.41041219 | 5.0e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 51 | 12.8654521 | 12.8654521 | 4.3e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 52 | 11.98936674 | 11.98936674 | 9.2e-14 | 1e-09 (absoluta) | ok |
| Δ0 medio UF 53 | 13.88792375 | 13.88792375 | 5.7e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 11 | 12.56152277 | 12.56152277 | 4.4e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 12 | 15.32152164 | 15.32152164 | 2.3e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 13 | 15.25759051 | 15.25759051 | 3.9e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 14 | 10.87458244 | 10.87458244 | 6.2e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 15 | 11.7316904 | 11.7316904 | 1.4e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 16 | 12.47744701 | 12.47744701 | 2.8e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 17 | 12.06342559 | 12.06342559 | 2.8e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 21 | 10.56309335 | 10.56309335 | 4.8e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 22 | 14.40007279 | 14.40007279 | 5.0e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 23 | 12.67478715 | 12.67478715 | 6.6e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 24 | 10.10908217 | 10.10908217 | 5.3e-15 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 25 | 12.82010272 | 12.82010272 | 5.3e-15 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 26 | 13.9342714 | 13.9342714 | 3.7e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 27 | 12.46367298 | 12.46367298 | 1.1e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 28 | 13.6903669 | 13.6903669 | 4.4e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 29 | 14.12276672 | 14.12276672 | 3.6e-15 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 31 | 16.65934114 | 16.65934114 | 2.1e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 32 | 17.45904801 | 17.45904801 | 7.5e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 33 | 21.42078651 | 21.42078651 | 2.1e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 35 | 21.3126662 | 21.3126662 | 9.6e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 41 | 17.6273683 | 17.6273683 | 2.1e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 42 | 16.32769354 | 16.32769354 | 7.5e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 43 | 15.68093458 | 15.68093458 | 1.8e-15 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 50 | 17.37024597 | 17.37024597 | 1.1e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 51 | 16.59637393 | 16.59637393 | 2.8e-14 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 52 | 15.25457759 | 15.25457759 | 5.3e-15 | 1e-09 (absoluta) | ok |
| Δ0 superior UF 53 | 24.666054 | 24.666054 | 2.8e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 11 (lstsq) | 9.005042684 | 9.005042684 | 2.2e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 12 (lstsq) | 11.1693292 | 11.1693292 | 1.1e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 13 (lstsq) | 4.870758174 | 4.870758174 | 1.5e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 14 (lstsq) | 5.804169651 | 5.804169651 | 1.2e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 15 (lstsq) | 8.631009523 | 8.631009523 | 2.7e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 16 (lstsq) | 8.145597416 | 8.145597416 | 6.6e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 17 (lstsq) | 11.17328587 | 11.17328587 | 1.6e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 21 (lstsq) | 9.177153003 | 9.177153003 | 5.5e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 22 (lstsq) | 8.931172462 | 8.931172462 | 1.2e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 23 (lstsq) | 12.31357869 | 12.31357869 | 1.8e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 24 (lstsq) | 12.30857848 | 12.30857848 | 1.6e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 25 (lstsq) | 12.31603424 | 12.31603424 | 3.9e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 26 (lstsq) | 11.39824818 | 11.39824818 | 5.3e-15 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 27 (lstsq) | 11.42392431 | 11.42392431 | 9.9e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 28 (lstsq) | 10.08504615 | 10.08504615 | 1.1e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 29 (lstsq) | 10.69255824 | 10.69255824 | 7.6e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 31 (lstsq) | 13.3071576 | 13.3071576 | 3.2e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 32 (lstsq) | 13.24669982 | 13.24669982 | 1.4e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 33 (lstsq) | 14.95445871 | 14.95445871 | 2.7e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 35 (lstsq) | 15.97081292 | 15.97081292 | 4.4e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 41 (lstsq) | 16.41063358 | 16.41063358 | 1.4e-13 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 42 (lstsq) | 15.99354228 | 15.99354228 | 3.0e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 43 (lstsq) | 18.92168939 | 18.92168939 | 5.7e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 50 (lstsq) | 14.749822 | 14.749822 | 9.4e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 51 (lstsq) | 14.403688 | 14.403688 | 6.4e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 52 (lstsq) | 11.69216775 | 11.69216775 | 5.2e-14 | 1e-09 (absoluta) | ok |
| Δ cond. médio completo UF 53 (lstsq) | 14.2732989 | 14.2732989 | 1.5e-13 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 11 (lstsq) | 13.41233009 | 13.41233009 | 3.0e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 12 (lstsq) | 13.06396599 | 13.06396599 | 3.6e-15 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 13 (lstsq) | 13.37190542 | 13.37190542 | 6.9e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 14 (lstsq) | 9.652536969 | 9.652536969 | 2.8e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 15 (lstsq) | 10.14831788 | 10.14831788 | 3.6e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 16 (lstsq) | 11.50181257 | 11.50181257 | 2.8e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 17 (lstsq) | 10.00691674 | 10.00691674 | 5.0e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 21 (lstsq) | 9.411241918 | 9.411241918 | 7.1e-15 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 22 (lstsq) | 12.48460692 | 12.48460692 | 3.9e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 23 (lstsq) | 11.43340435 | 11.43340435 | 5.9e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 24 (lstsq) | 8.771657616 | 8.771657616 | 4.6e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 25 (lstsq) | 11.51055431 | 11.51055431 | 4.3e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 26 (lstsq) | 13.01418896 | 13.01418896 | 7.1e-15 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 27 (lstsq) | 11.10158862 | 11.10158862 | 4.1e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 28 (lstsq) | 11.49275528 | 11.49275528 | 1.2e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 29 (lstsq) | 14.05444801 | 14.05444801 | 1.8e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 31 (lstsq) | 16.55262146 | 16.55262146 | 1.1e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 32 (lstsq) | 18.085118 | 18.085118 | 4.6e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 33 (lstsq) | 20.75635815 | 20.75635815 | 1.8e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 35 (lstsq) | 22.02353796 | 22.02353796 | 3.2e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 41 (lstsq) | 16.59976687 | 16.59976687 | 8.9e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 42 (lstsq) | 17.70767855 | 17.70767855 | 1.4e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 43 (lstsq) | 16.37352237 | 16.37352237 | 0.0e+00 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 50 (lstsq) | 16.94785397 | 16.94785397 | 2.5e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 51 (lstsq) | 17.17179631 | 17.17179631 | 8.5e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 52 (lstsq) | 14.18992102 | 14.18992102 | 2.1e-14 | 1e-09 (absoluta) | ok |
| Δ cond. superior completo UF 53 (lstsq) | 24.57252421 | 24.57252421 | 1.5e-13 | 1e-09 (absoluta) | ok |
| EP Δ0 médio completo UF 11 (Taylor reescrito) | 1.667860923 | 1.667860923 | 2.7e-16 | 1e-06 (absoluta) | ok |
| EP Δ0 médio completo UF 29 (Taylor reescrito) | 1.260169752 | 1.260169752 | 0.0e+00 | 1e-06 (absoluta) | ok |
| EP Δ0 médio completo UF 35 (Taylor reescrito) | 0.6714583732 | 0.6714583732 | 0.0e+00 | 1e-06 (absoluta) | ok |
| EP Δ0 médio completo UF 43 (Taylor reescrito) | 1.148061214 | 1.148061214 | 0.0e+00 | 1e-06 (absoluta) | ok |
| EP Δ0 médio completo UF 53 (Taylor reescrito) | 0.9759805929 | 0.9759805929 | 1.1e-16 | 1e-06 (absoluta) | ok |
| EP Δ0 superior completo UF 11 (Taylor reescrito) | 1.550268687 | 1.550268687 | 0.0e+00 | 1e-06 (absoluta) | ok |
| EP Δ0 superior completo UF 29 (Taylor reescrito) | 1.293914951 | 1.293914951 | 0.0e+00 | 1e-06 (absoluta) | ok |
| EP Δ0 superior completo UF 35 (Taylor reescrito) | 0.8040515344 | 0.8040515344 | 0.0e+00 | 1e-06 (absoluta) | ok |
| EP Δ0 superior completo UF 43 (Taylor reescrito) | 0.868438323 | 0.868438323 | 0.0e+00 | 1e-06 (absoluta) | ok |
| EP Δ0 superior completo UF 53 (Taylor reescrito) | 1.582470753 | 1.582470753 | 0.0e+00 | 1e-06 (absoluta) | ok |

### EF5 (135 de 135 ok; `r8_f5_ef5_verificacao.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| R1(a) razão N÷B RO | 2.503812292 | 2.503812292 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B AC | 7.273085063 | 7.273085063 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B AM | 5.757280569 | 5.757280569 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B RR | 2.330508714 | 2.330508714 | 1.9e-16 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B PA | 5.352865382 | 5.352865382 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B AP | 2.59267444 | 2.59267444 | 1.7e-16 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B TO | 3.314076678 | 3.314076678 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B MA | 3.578404812 | 3.578404812 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B PI | 4.670298765 | 4.670298765 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B RN | 2.295767573 | 2.295767573 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B PB | 5.849196222 | 5.849196222 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B PE | 3.20111837 | 3.20111837 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B AL | 9.906715646 | 9.906715646 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B SE | 3.963996145 | 3.963996145 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B BA | 3.51405303 | 3.51405303 | 1.3e-16 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B MG | 1.850397045 | 1.850397045 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B ES | 2.747710513 | 2.747710513 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B RJ | 2.057077308 | 2.057077308 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B SP | 1.553078493 | 1.553078493 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B PR | 0.9315154281 | 0.9315154281 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B SC | 1.016890574 | 1.016890574 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B RS | 1.142323587 | 1.142323587 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B MS | 1.821510649 | 1.821510649 | 1.2e-16 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B MT | 2.104901158 | 2.104901158 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B GO | 2.508916529 | 2.508916529 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) taxa Negra por mil (25 UFs) | 53.28792945 | 53.28792945 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) taxa Branca por mil (25 UFs) | 24.24288702 | 24.24288702 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(a) razão N÷B nacional | 2.198085129 | 2.198085129 | 4.0e-16 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil RO | 63.48599292 | 63.48599292 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B RO | 1.450254701 | 1.450254701 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil AC | 56.70307083 | 56.70307083 | 1.3e-16 | 1e-09 (relativa) | ok |
| R2 razão N÷B AC | 2.409313479 | 2.409313479 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil AM | 109.0891563 | 109.0891563 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B AM | 3.158097509 | 3.158097509 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil RR | 66.16615645 | 66.16615645 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B RR | 4.347381144 | 4.347381144 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil PA | 78.63922729 | 78.63922729 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B PA | 2.977487287 | 2.977487287 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil AP | 140.421393 | 140.421393 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B AP | 11.7762997 | 11.7762997 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil TO | 64.24796164 | 64.24796164 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B TO | 2.522535594 | 2.522535594 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil MA | 57.93781048 | 57.93781048 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B MA | 2.94157506 | 2.94157506 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil PI | 57.65217879 | 57.65217879 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B PI | 2.62200551 | 2.62200551 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil CE | 101.0464243 | 101.0464243 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B CE | 5.005029668 | 5.005029668 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil RN | 113.9023148 | 113.9023148 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B RN | 6.396061652 | 6.396061652 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil PB | 72.61281102 | 72.61281102 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B PB | 4.139628955 | 4.139628955 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil PE | 101.2061229 | 101.2061229 | 1.4e-16 | 1e-09 (relativa) | ok |
| R2 razão N÷B PE | 2.237423796 | 2.237423796 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil AL | 120.7002824 | 120.7002824 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B AL | 36.08938445 | 36.08938445 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil SE | 106.1483629 | 106.1483629 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B SE | 8.263650055 | 8.263650055 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil BA | 145.5015261 | 145.5015261 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B BA | 3.503372351 | 3.503372351 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil MG | 35.1019958 | 35.1019958 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B MG | 2.444991428 | 2.444991428 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil ES | 91.95393653 | 91.95393653 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B ES | 3.627372616 | 3.627372616 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil RJ | 78.81958543 | 78.81958543 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B RJ | 2.622313049 | 2.622313049 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil SP | 14.5381719 | 14.5381719 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B SP | 1.575728119 | 1.575728119 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil PR | 52.03969035 | 52.03969035 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B PR | 1.253695146 | 1.253695146 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil SC | 12.26833128 | 12.26833128 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B SC | 0.9231857169 | 0.9231857169 | 1.2e-16 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil RS | 45.91360025 | 45.91360025 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B RS | 1.322799115 | 1.322799115 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil MS | 36.66250004 | 36.66250004 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B MS | 1.853961523 | 1.853961523 | 1.2e-16 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil MT | 65.73410975 | 65.73410975 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B MT | 1.85367268 | 1.85367268 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil GO | 57.50711708 | 57.50711708 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B GO | 1.969854687 | 1.969854687 | 1.1e-16 | 1e-09 (relativa) | ok |
| R2 taxa Negra 100 mil DF | 29.0637425 | 29.0637425 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B DF | 2.651876471 | 2.651876471 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Negra nacional | 68.79581365 | 68.79581365 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 taxa Branca nacional | 22.12630798 | 22.12630798 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 razão N÷B nacional | 3.109231496 | 3.109231496 | 1.4e-16 | 1e-09 (relativa) | ok |
| R2 correlação 1 (WLS) | -0.4063499362 | -0.4063499362 | 0.0e+00 | 1e-09 (relativa) | ok |
| R2 correlação 2 (WLS) | -0.4354321715 | -0.4354321715 | 6.4e-16 | 1e-09 (relativa) | ok |
| R1(b) Branca | 0.3373177757 | 0.3373177757 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(b) Negra | 0.4150064834 | 0.4150064834 | 0.0e+00 | 1e-09 (relativa) | ok |
| R1(b) EP dif. | 0.00746055699 | 0.00746055699 | 0.0e+00 | 1e-06 (relativa) | ok |
| R1(c) horas Negra | 6.725887041 | 6.725887041 | 1.8e-15 | 1e-09 (relativa) | ok |
| R1(c) horas Branca | 6.022427967 | 6.022427967 | 1.3e-15 | 1e-09 (relativa) | ok |
| R1(c) % fez Negra | 0.6271663191 | 0.6271663191 | 8.9e-16 | 1e-09 (relativa) | ok |
| R3 transição EF→EM (15–17) branca_urbana | 0.9679233474 | 0.9679233474 | 1.1e-16 | 1e-09 (relativa) | ok |
| R3 transição EF→EM (15–17) negra_urbana | 0.9636901803 | 0.9636901803 | 1.6e-15 | 1e-09 (relativa) | ok |
| R3 transição EF→EM (15–17) branca_rural | 0.9497390696 | 0.9497390696 | 5.8e-16 | 1e-09 (relativa) | ok |
| R3 transição EF→EM (15–17) negra_rural | 0.9424551506 | 0.9424551506 | 4.7e-16 | 1e-09 (relativa) | ok |
| R3 transição EF→EM (15–17) D | 0.003050751856 | 0.003050751856 | 5.5e-13 | 1e-09 (relativa) | ok |
| R3 transição EF→EM (15–17) EP(D) | 0.008489141965 | 0.008489141965 | 6.0e-11 | 1e-06 (relativa) | ok |
| R3 N2 EM completo aos 19 branca_urbana | 0.8242242097 | 0.8242242097 | 8.1e-16 | 1e-09 (relativa) | ok |
| R3 N2 EM completo aos 19 negra_urbana | 0.7026386659 | 0.7026386659 | 3.5e-15 | 1e-09 (relativa) | ok |
| R3 N2 EM completo aos 19 branca_rural | 0.6747743817 | 0.6747743817 | 8.2e-16 | 1e-09 (relativa) | ok |
| R3 N2 EM completo aos 19 negra_rural | 0.5603876267 | 0.5603876267 | 1.2e-15 | 1e-09 (relativa) | ok |
| R3 N2 EM completo aos 19 D | -0.007198788806 | -0.007198788806 | 7.7e-14 | 1e-09 (relativa) | ok |
| R3 N2 EM completo aos 19 EP(D) | 0.02527486889 | 0.02527486889 | 4.4e-11 | 1e-06 (relativa) | ok |
| R4 τ1 EF completo aos 16 τ Branca t1 | 0.8329038264 | 0.8329038264 | 1.1e-15 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 τ Negra t1 | 0.7919191421 | 0.7919191421 | 7.0e-16 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 τ Branca t2 | 0.9179943811 | 0.9179943811 | 8.5e-16 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 τ Negra t2 | 0.8628376898 | 0.8628376898 | 9.0e-16 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 τ Branca t3 | 0.9345566269 | 0.9345566269 | 1.2e-16 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 τ Negra t3 | 0.9370298864 | 0.9370298864 | 2.4e-16 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 bruta | 0.06130539618 | 0.06130539618 | 9.2e-15 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 dentro | 0.03685752537 | 0.03685752537 | 9.2e-15 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 W÷B | 0.6012117638 | 0.6012117638 | 1.8e-16 | 1e-09 (relativa) | ok |
| R4 τ1 EF completo aos 16 EP(W÷B) | 0.1084290251 | 0.1084290251 | 5.3e-11 | 1e-06 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 τ Branca t1 | 0.701665667 | 0.701665667 | 4.7e-16 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 τ Negra t1 | 0.6607709826 | 0.6607709826 | 1.7e-16 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 τ Branca t2 | 0.817239268 | 0.817239268 | 8.2e-16 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 τ Negra t2 | 0.7615214601 | 0.7615214601 | 0.0e+00 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 τ Branca t3 | 0.8823663483 | 0.8823663483 | 6.3e-16 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 τ Negra t3 | 0.8684852672 | 0.8684852672 | 0.0e+00 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 bruta | 0.08103043025 | 0.08103043025 | 0.0e+00 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 dentro | 0.03930984891 | 0.03930984891 | 1.4e-15 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 W÷B | 0.485124524 | 0.485124524 | 1.4e-15 | 1e-09 (relativa) | ok |
| R4 τ2 EM / EF, aos 19 EP(W÷B) | 0.1285556537 | 0.1285556537 | 1.6e-11 | 1e-06 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 τ Branca t1 | 0.3014143126 | 0.3014143126 | 7.4e-16 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 τ Negra t1 | 0.2037203171 | 0.2037203171 | 4.1e-16 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 τ Branca t2 | 0.4156177875 | 0.4156177875 | 2.1e-15 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 τ Negra t2 | 0.301302404 | 0.301302404 | 1.3e-15 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 τ Branca t3 | 0.6485233812 | 0.6485233812 | 1.0e-15 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 τ Negra t3 | 0.5045913082 | 0.5045913082 | 1.3e-15 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 bruta | 0.180405178 | 0.180405178 | 5.2e-15 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 dentro | 0.1202312741 | 0.1202312741 | 7.7e-15 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 W÷B | 0.6664513482 | 0.6664513482 | 2.3e-15 | 1e-09 (relativa) | ok |
| R4 τ3 ingresso / EM, 18–24 EP(W÷B) | 0.02248129007 | 0.02248129007 | 1.8e-10 | 1e-06 (relativa) | ok |

### EF6 (46 de 46 ok; `r8_f5_ef6_verif.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| EF6 2016 L3 (SQL) | 0.4826668048 | 0.4826668048 | 6.9e-15 | 1e-09 (absoluta) | ok |
| EF6 2016 L4 (SQL) | 0.2014191291 | 0.2014191291 | 1.6e-15 | 1e-09 (absoluta) | ok |
| EF6 2016 s3 (SQL) | 0.7055645803 | 0.7055645803 | 4.6e-15 | 1e-09 (absoluta) | ok |
| EF6 2016 EP s3 (Taylor reescrito) | 0.01649619777 | 0.01649619777 | 8.4e-16 | 1e-06 (relativa) | ok |
| EF6 2016 EP L3 + L4 (Taylor reescrito) | 0.02440149745 | 0.02440149745 | 3.8e-15 | 1e-06 (relativa) | ok |
| EF6 2025T3-2026T2 L3 (SQL) | 0.4248085357 | 0.4248085357 | 2.6e-15 | 1e-09 (absoluta) | ok |
| EF6 2025T3-2026T2 L4 (SQL) | 0.1799288333 | 0.1799288333 | 1.3e-15 | 1e-09 (absoluta) | ok |
| EF6 2025T3-2026T2 s3 (SQL) | 0.7024678107 | 0.7024678107 | 2.8e-15 | 1e-09 (absoluta) | ok |
| EF6 2025T3-2026T2 EP s3 (Taylor reescrito) | 0.01991986976 | 0.01991986976 | 5.1e-15 | 1e-06 (relativa) | ok |
| EF6 2025T3-2026T2 EP L3 + L4 (Taylor reescrito) | 0.0218974962 | 0.0218974962 | 1.6e-16 | 1e-06 (relativa) | ok |
| EF6 ingressantes Branca 2014 Total = E6 publicado | 949070 | 949070 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Negra 2014 Total = E6 publicado | 768699 | 768699 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Branca 2014 Pública federal = E6 publicado | 103575 | 103575 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Negra 2014 Pública federal = E6 publicado | 120129 | 120129 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Branca 2014 Privada = E6 publicado | 788513 | 788513 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Negra 2014 Privada = E6 publicado | 606180 | 606180 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Branca 2023 Total = E6 publicado | 2143040 | 2143040 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Negra 2023 Total = E6 publicado | 1748638 | 1748638 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Branca 2023 Pública federal = E6 publicado | 151604 | 151604 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Negra 2023 Pública federal = E6 publicado | 166451 | 166451 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Branca 2023 Privada = E6 publicado | 1897022 | 1897022 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 ingressantes Negra 2023 Privada = E6 publicado | 1502503 | 1502503 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 D 2014 todas as modalidades | 0.09566962474 | 0.09566962474 | 6.9e-17 | 1e-09 (absoluta) | ok |
| EF6 D 2014 só presencial | 0.09487605827 | 0.09487605827 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 D 2023 todas as modalidades | 0.05110436361 | 0.05110436361 | 2.1e-17 | 1e-09 (absoluta) | ok |
| EF6 D 2023 só presencial | 0.08774402243 | 0.08774402243 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 alto retorno 2023 % dos ingressantes negros | 14.09782928 | 14.09782928 | 1.8e-15 | 1e-09 (absoluta) | ok |
| EF6 alto retorno 2023 % dos ingressantes brancos | 15.09635844 | 15.09635844 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_N central | 0.4067323434 | 0.4067323434 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_B central | 0.4436278106 | 0.4436278106 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_N/R_B central | 0.9168323845 | 0.9168323845 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_N N+ | 0.2881816332 | 0.2881816332 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_B N+ | 0.4436278106 | 0.4436278106 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_N/R_B N+ | 0.6496022709 | 0.6496022709 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_N B+ | 0.4067323434 | 0.4067323434 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_B B+ | 0.3107983923 | 0.3107983923 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte t 2014 R_N/R_B B+ | 1.308669393 | 1.308669393 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_N central | 0.451395382 | 0.451395382 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_B central | 0.4782814654 | 0.4782814654 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_N/R_B central | 0.9437860646 | 0.9437860646 | 1.1e-16 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_N N+ | 0.3122643147 | 0.3122643147 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_B N+ | 0.4782814654 | 0.4782814654 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_N/R_B N+ | 0.6528881784 | 0.6528881784 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_N B+ | 0.451395382 | 0.451395382 | 5.6e-17 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_B B+ | 0.3334254269 | 0.3334254269 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EF6 pseudo-coorte agregado R_N/R_B B+ | 1.353812114 | 1.353812114 | 0.0e+00 | 1e-09 (absoluta) | ok |

### EF7 (61 de 61 ok; `r8_f5_ef7_verif.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| (i) 2025T3-2026T2 Sem instrução PPML (%) publicado × SQL | 49.26857723 | 49.26857723 | 1.6e-13 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Sem instrução PPML (%) GLM Poisson × SQL | 49.26857723 | 49.26857723 | 1.4e-13 | 1e-09 (absoluta) | ok |
| (ii) 2025T3-2026T2 Sem instrução log (lp) publicado × SQL | 0.3670440459 | 0.3670440459 | 8.9e-16 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Fundamental incompleto PPML (%) publicado × SQL | 30.5264938 | 30.5264938 | 4.7e-13 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Fundamental incompleto PPML (%) GLM Poisson × SQL | 30.5264938 | 30.5264938 | 1.5e-13 | 1e-09 (absoluta) | ok |
| (ii) 2025T3-2026T2 Fundamental incompleto log (lp) publicado × SQL | 0.2651773617 | 0.2651773617 | 1.6e-14 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Fundamental completo PPML (%) publicado × SQL | 31.70341151 | 31.70341151 | 2.0e-13 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Fundamental completo PPML (%) GLM Poisson × SQL | 31.70341151 | 31.70341151 | 4.3e-14 | 1e-09 (absoluta) | ok |
| (ii) 2025T3-2026T2 Fundamental completo log (lp) publicado × SQL | 0.2257763184 | 0.2257763184 | 8.0e-15 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Médio incompleto PPML (%) publicado × SQL | 23.57377895 | 23.57377895 | 2.2e-13 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Médio incompleto PPML (%) GLM Poisson × SQL | 23.57377895 | 23.57377895 | 1.1e-13 | 1e-09 (absoluta) | ok |
| (ii) 2025T3-2026T2 Médio incompleto log (lp) publicado × SQL | 0.2456009661 | 0.2456009661 | 6.3e-15 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Médio completo PPML (%) publicado × SQL | 27.7573684 | 27.7573684 | 0.0e+00 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Médio completo PPML (%) GLM Poisson × SQL | 27.7573684 | 27.7573684 | 8.9e-14 | 1e-09 (absoluta) | ok |
| (ii) 2025T3-2026T2 Médio completo log (lp) publicado × SQL | 0.2215406149 | 0.2215406149 | 6.2e-15 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Superior incompleto PPML (%) publicado × SQL | 25.46453596 | 25.46453596 | 2.0e-13 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Superior incompleto PPML (%) GLM Poisson × SQL | 25.46453596 | 25.46453596 | 6.8e-14 | 1e-09 (absoluta) | ok |
| (ii) 2025T3-2026T2 Superior incompleto log (lp) publicado × SQL | 0.2033610431 | 0.2033610431 | 7.0e-15 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Superior completo PPML (%) publicado × SQL | 42.98371263 | 42.98371263 | 9.2e-14 | 1e-09 (absoluta) | ok |
| (i) 2025T3-2026T2 Superior completo PPML (%) GLM Poisson × SQL | 42.98371263 | 42.98371263 | 8.5e-14 | 1e-09 (absoluta) | ok |
| (ii) 2025T3-2026T2 Superior completo log (lp) publicado × SQL | 0.3133469513 | 0.3133469513 | 7.2e-15 | 1e-09 (absoluta) | ok |
| (iii) 2025T3-2026T2 h(C4) PPML (%) | 35.87451947 | 35.87451947 | 1.1e-13 | 1e-09 (absoluta) | ok |
| (iii) 2025T3-2026T2 h(C4) log (lp) | 0.2555266942 | 0.2555266942 | 4.5e-15 | 1e-09 (absoluta) | ok |
| (iv) 2025T3-2026T2 PPML Σ sequencial = h0 − h4 | 31.74581054 | 31.74581054 | 0.0e+00 | 1e-12 (absoluta) | ok |
| (iv) 2025T3-2026T2 PPML Σ Shapley = h0 − h4 | 31.74581054 | 31.74581054 | 3.6e-15 | 1e-12 (absoluta) | ok |
| (iv) 2025T3-2026T2 log Σ sequencial = h0 − h4 | 0.1906886764 | 0.1906886764 | 2.2e-16 | 1e-12 (absoluta) | ok |
| (iv) 2025T3-2026T2 log Σ Shapley = h0 − h4 | 0.1906886764 | 0.1906886764 | 2.2e-16 | 1e-12 (absoluta) | ok |
| (vi) 2025T3-2026T2 EP h(C0) log, gradiente × influência | 0.006547134883 | 0.006547134881 | 2.8e-10 | 1e-06 (relativa) | ok |
| (vii) 2025T3-2026T2 % sobrequalificado Branca | 24.68575055 | 24.68575055 | 3.6e-15 | 1e-09 (absoluta) | ok |
| (vii) 2025T3-2026T2 % sobrequalificado Negra | 30.98190523 | 30.98190523 | 3.9e-14 | 1e-09 (absoluta) | ok |
| (i) 2016 Sem instrução PPML (%) publicado × SQL | 49.85139119 | 49.85139119 | 4.3e-14 | 1e-09 (absoluta) | ok |
| (i) 2016 Sem instrução PPML (%) GLM Poisson × SQL | 49.85139119 | 49.85139119 | 2.1e-14 | 1e-09 (absoluta) | ok |
| (ii) 2016 Sem instrução log (lp) publicado × SQL | 0.3269403433 | 0.3269403433 | 9.4e-16 | 1e-09 (absoluta) | ok |
| (i) 2016 Fundamental incompleto PPML (%) publicado × SQL | 32.80958586 | 32.80958586 | 4.3e-14 | 1e-09 (absoluta) | ok |
| (i) 2016 Fundamental incompleto PPML (%) GLM Poisson × SQL | 32.80958586 | 32.80958586 | 4.3e-14 | 1e-09 (absoluta) | ok |
| (ii) 2016 Fundamental incompleto log (lp) publicado × SQL | 0.2944853159 | 0.2944853159 | 2.4e-14 | 1e-09 (absoluta) | ok |
| (i) 2016 Fundamental completo PPML (%) publicado × SQL | 27.69425662 | 27.69425662 | 2.0e-13 | 1e-09 (absoluta) | ok |
| (i) 2016 Fundamental completo PPML (%) GLM Poisson × SQL | 27.69425662 | 27.69425662 | 8.9e-14 | 1e-09 (absoluta) | ok |
| (ii) 2016 Fundamental completo log (lp) publicado × SQL | 0.237618889 | 0.237618889 | 7.0e-15 | 1e-09 (absoluta) | ok |
| (i) 2016 Médio incompleto PPML (%) publicado × SQL | 29.27308664 | 29.27308664 | 1.5e-13 | 1e-09 (absoluta) | ok |
| (i) 2016 Médio incompleto PPML (%) GLM Poisson × SQL | 29.27308664 | 29.27308664 | 2.1e-14 | 1e-09 (absoluta) | ok |
| (ii) 2016 Médio incompleto log (lp) publicado × SQL | 0.244397996 | 0.244397996 | 4.4e-15 | 1e-09 (absoluta) | ok |
| (i) 2016 Médio completo PPML (%) publicado × SQL | 30.07774323 | 30.07774323 | 6.8e-14 | 1e-09 (absoluta) | ok |
| (i) 2016 Médio completo PPML (%) GLM Poisson × SQL | 30.07774323 | 30.07774323 | 2.5e-14 | 1e-09 (absoluta) | ok |
| (ii) 2016 Médio completo log (lp) publicado × SQL | 0.2459701573 | 0.2459701573 | 3.5e-14 | 1e-09 (absoluta) | ok |
| (i) 2016 Superior incompleto PPML (%) publicado × SQL | 34.27366775 | 34.27366775 | 2.1e-14 | 1e-09 (absoluta) | ok |
| (i) 2016 Superior incompleto PPML (%) GLM Poisson × SQL | 34.27366775 | 34.27366775 | 8.5e-14 | 1e-09 (absoluta) | ok |
| (ii) 2016 Superior incompleto log (lp) publicado × SQL | 0.263309597 | 0.263309597 | 2.7e-15 | 1e-09 (absoluta) | ok |
| (i) 2016 Superior completo PPML (%) publicado × SQL | 45.97616123 | 45.97616123 | 3.8e-13 | 1e-09 (absoluta) | ok |
| (i) 2016 Superior completo PPML (%) GLM Poisson × SQL | 45.97616123 | 45.97616123 | 1.7e-13 | 1e-09 (absoluta) | ok |
| (ii) 2016 Superior completo log (lp) publicado × SQL | 0.3349296837 | 0.3349296837 | 1.9e-14 | 1e-09 (absoluta) | ok |
| (iii) 2016 h(C4) PPML (%) | 36.78041127 | 36.78041127 | 0.0e+00 | 1e-09 (absoluta) | ok |
| (iii) 2016 h(C4) log (lp) | 0.2694401282 | 0.2694401282 | 1.1e-14 | 1e-09 (absoluta) | ok |
| (iv) 2016 PPML Σ sequencial = h0 − h4 | 40.49739335 | 40.49739335 | 0.0e+00 | 1e-12 (absoluta) | ok |
| (iv) 2016 PPML Σ Shapley = h0 − h4 | 40.49739335 | 40.49739335 | 7.1e-15 | 1e-12 (absoluta) | ok |
| (iv) 2016 log Σ sequencial = h0 − h4 | 0.2247955446 | 0.2247955446 | 1.7e-16 | 1e-12 (absoluta) | ok |
| (iv) 2016 log Σ Shapley = h0 − h4 | 0.2247955446 | 0.2247955446 | 1.9e-16 | 1e-12 (absoluta) | ok |
| (vi) 2016 EP h(C0) log, gradiente × influência | 0.009861894411 | 0.009861894387 | 2.4e-09 | 1e-06 (relativa) | ok |
| (vii) 2016 % sobrequalificado Branca | 20.68154029 | 20.68154029 | 2.8e-14 | 1e-09 (absoluta) | ok |
| (vii) 2016 % sobrequalificado Negra | 26.19643991 | 26.19643991 | 1.4e-14 | 1e-09 (absoluta) | ok |
| (v) âncora 2026T2 18+ PPML (%) × R8.3.1 | 65.66342923 | 65.66342923 | 7.1e-14 | 1e-09 (absoluta) | ok |

### EF8 (135 de 135 ok; `r8_f5_ef8_verif.csv`)

| Item | Publicado | Independente | Dif. | Tolerância | Resultado |
|---|---|---|---|---|---|
| 2016/T0/dif | 0.4278513117 | 0.4278513117 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/T0/dif_ic_inf | 0.2868097749 | 0.2868097749 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/T0/dif_ic_sup | 0.5688928484 | 0.5688928484 | 1.1e-16 | 1e-09 (absoluta) | ok |
| 2016/T0/ln_razao | 0.004317541679 | 0.004317541679 | 6.2e-17 | 1e-09 (absoluta) | ok |
| 2016/T0/ln_ic_inf | 0.002894944654 | 0.002894944654 | 9.7e-17 | 1e-09 (absoluta) | ok |
| 2016/T0/ln_ic_sup | 0.005740138704 | 0.005740138704 | 2.6e-17 | 1e-09 (absoluta) | ok |
| 2016/T0/classe_ef1 | igual | igual | — | idêntico (absoluta) | ok |
| 2016/τ1/dif | 14.04908281 | 14.04908281 | 1.8e-15 | 1e-09 (absoluta) | ok |
| 2016/τ1/dif_ic_inf | 12.46665646 | 12.46665646 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ1/dif_ic_sup | 15.63150916 | 15.63150916 | 1.8e-15 | 1e-09 (absoluta) | ok |
| 2016/τ1/ln_razao | 0.1905852712 | 0.1905852712 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ1/ln_ic_inf | 0.1691021182 | 0.1691021182 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/τ1/ln_ic_sup | 0.2120684243 | 0.2120684243 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/τ1/classe_ef1 | difere | difere | — | idêntico (absoluta) | ok |
| 2016/τ2/dif | 13.47676715 | 13.47676715 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ2/dif_ic_inf | 11.57378862 | 11.57378862 | 1.8e-15 | 1e-09 (absoluta) | ok |
| 2016/τ2/dif_ic_sup | 15.37974569 | 15.37974569 | 1.8e-15 | 1e-09 (absoluta) | ok |
| 2016/τ2/ln_razao | 0.2019616969 | 0.2019616969 | 2.8e-17 | 1e-09 (absoluta) | ok |
| 2016/τ2/ln_ic_inf | 0.1733162418 | 0.1733162418 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/τ2/ln_ic_sup | 0.2306071519 | 0.2306071519 | 8.3e-17 | 1e-09 (absoluta) | ok |
| 2016/τ2/classe_ef1 | difere | difere | — | idêntico (absoluta) | ok |
| 2016/τ3/dif | 17.49452561 | 17.49452561 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ3/dif_ic_inf | 16.26437993 | 16.26437993 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ3/dif_ic_sup | 18.7246713 | 18.7246713 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ3/ln_razao | 0.4503976602 | 0.4503976602 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ3/ln_ic_inf | 0.4200302854 | 0.4200302854 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/τ3/ln_ic_sup | 0.480765035 | 0.480765035 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/τ3/classe_ef1 | difere | difere | — | idêntico (absoluta) | ok |
| 2016/τ4/dif | 12.51907146 | 12.51907146 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ4/dif_ic_inf | 10.69413375 | 10.69413375 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ4/dif_ic_sup | 14.34400917 | 14.34400917 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ4/ln_razao | 0.2014191291 | 0.2014191291 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ4/ln_ic_inf | 0.171165457 | 0.171165457 | 2.8e-17 | 1e-09 (absoluta) | ok |
| 2016/τ4/ln_ic_sup | 0.2316728011 | 0.2316728011 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/τ4/classe_ef1 | difere | difere | — | idêntico (absoluta) | ok |
| 2016/P/dif | 1.525238378 | 1.525238378 | 2.2e-16 | 1e-09 (absoluta) | ok |
| 2016/P/dif_ic_inf | 1.056816763 | 1.056816763 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/P/dif_ic_sup | 1.993659993 | 1.993659993 | 4.4e-16 | 1e-09 (absoluta) | ok |
| 2016/P/ln_razao | 0.01596145536 | 0.01596145536 | 6.9e-18 | 1e-09 (absoluta) | ok |
| 2016/P/ln_ic_inf | 0.01105714656 | 0.01105714656 | 3.6e-17 | 1e-09 (absoluta) | ok |
| 2016/P/ln_ic_sup | 0.02086576416 | 0.02086576416 | 8.0e-17 | 1e-09 (absoluta) | ok |
| 2016/P/classe_ef1 | igual | igual | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/T0/dif | 0.03794220869 | 0.03794220869 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/T0/dif_ic_inf | -0.06898506436 | -0.06898506436 | 1.1e-16 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/T0/dif_ic_sup | 0.1448694817 | 0.1448694817 | 1.1e-16 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/T0/ln_razao | 0.0003815991625 | 0.0003815991625 | 6.2e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/T0/ln_ic_inf | -0.0006937601733 | -0.0006937601733 | 6.8e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/T0/ln_ic_sup | 0.001456958498 | 0.001456958498 | 9.2e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/T0/classe_ef1 | igual | igual | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ1/dif | 6.999107236 | 6.999107236 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ1/dif_ic_inf | 5.591009847 | 5.591009847 | 8.9e-16 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ1/dif_ic_sup | 8.407204625 | 8.407204625 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ1/ln_razao | 0.08078241665 | 0.08078241665 | 4.2e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ1/ln_ic_inf | 0.06457133151 | 0.06457133151 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ1/ln_ic_sup | 0.09699350179 | 0.09699350179 | 2.8e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ1/classe_ef1 | difere | difere | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ2/dif | 10.80385329 | 10.80385329 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ2/dif_ic_inf | 8.973968741 | 8.973968741 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ2/dif_ic_sup | 12.63373783 | 12.63373783 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ2/ln_razao | 0.1379079135 | 0.1379079135 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ2/ln_ic_inf | 0.1143794499 | 0.1143794499 | 2.8e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ2/ln_ic_sup | 0.1614363771 | 0.1614363771 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ2/classe_ef1 | difere | difere | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ3/dif | 17.77014244 | 17.77014244 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ3/dif_ic_inf | 16.56028724 | 16.56028724 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ3/dif_ic_sup | 18.97999764 | 18.97999764 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ3/ln_razao | 0.4303696773 | 0.4303696773 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ3/ln_ic_inf | 0.401520226 | 0.401520226 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ3/ln_ic_sup | 0.4592191286 | 0.4592191286 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ3/classe_ef1 | difere | difere | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ4/dif | 11.78325457 | 11.78325457 | 1.8e-15 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ4/dif_ic_inf | 9.921155669 | 9.921155669 | 1.8e-15 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ4/dif_ic_sup | 13.64535347 | 13.64535347 | 1.8e-15 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ4/ln_razao | 0.1799288333 | 0.1799288333 | 2.8e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ4/ln_ic_inf | 0.1508041191 | 0.1508041191 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ4/ln_ic_sup | 0.2090535476 | 0.2090535476 | 8.3e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ4/classe_ef1 | difere | difere | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/P/dif | 0.5650266376 | 0.5650266376 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/P/dif_ic_inf | -0.4802908576 | -0.4802908576 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/P/dif_ic_sup | 1.610344133 | 1.610344133 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/P/ln_razao | 0.005874689886 | 0.005874689886 | 7.4e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/P/ln_ic_inf | -0.004968879505 | -0.004968879505 | 9.6e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/P/ln_ic_sup | 0.01671825928 | 0.01671825928 | 4.2e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/P/classe_ef1 | igual | igual | — | idêntico (absoluta) | ok |
| 2016/S/dif | 77.27780462 | 77.27780462 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/S/dif_log | 0.4942356728 | 0.4942356728 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/S/dif_ic_inf | 71.38524971 | 71.38524971 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/S/dif_ic_sup | 83.17035954 | 83.17035954 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/S/dif_log_ic_inf | 0.4751783604 | 0.4751783604 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/S/dif_log_ic_sup | 0.5132929852 | 0.5132929852 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/S/R_log | 0.4548347215 | 0.4548347215 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/S/fator_R | 0.5240494803 | 0.5240494803 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/S/fator_classe | A maior parte acompanha a trilha | A maior parte acompanha a trilha | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/S/dif | 67.62033001 | 67.62033001 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/S/dif_log | 0.4462153707 | 0.4462153707 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/S/dif_ic_inf | 64.55235103 | 64.55235103 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/S/dif_ic_sup | 70.68830899 | 70.68830899 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/S/dif_log_ic_inf | 0.4335812971 | 0.4335812971 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/S/dif_log_ic_sup | 0.4588494443 | 0.4588494443 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/S/R_log | 0.427346723 | 0.427346723 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/S/fator_R | 0.4694713933 | 0.4694713933 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/S/fator_classe | A maior parte fica dentro do nível | A maior parte fica dentro do nível | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ2/fator_R | 0.5713685389 | 0.5713685389 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ2/fator_fonte | EF4 | EF4 | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ2/classe_evidencia | associacional | associacional | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ3/fator_R | 0.6664513482 | 0.6664513482 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ3/fator_fonte | EF5 R4 | EF5 R4 | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ3/classe_evidencia | associacional | associacional | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ1/classe_evidencia | não identificada | não identificada | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ4/fator_R | 0.638349104 | 0.638349104 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2025T3-2026T2/τ4/fator_fonte | EF4 | EF4 | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/τ4/classe_evidencia | associacional | associacional | — | idêntico (absoluta) | ok |
| 2016/τ2/fator_R | 0.5713685389 | 0.5713685389 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ2/fator_fonte | EF4 | EF4 | — | idêntico (absoluta) | ok |
| 2016/τ2/classe_evidencia | associacional | associacional | — | idêntico (absoluta) | ok |
| 2016/τ1/fator_R | 0.3822662756 | 0.3822662756 | 5.6e-17 | 1e-09 (absoluta) | ok |
| 2016/τ1/fator_fonte | EF3 | EF3 | — | idêntico (absoluta) | ok |
| 2016/τ1/classe_evidencia | associacional | associacional | — | idêntico (absoluta) | ok |
| 2016/τ3/fator_R | 0.551227195 | 0.551227195 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ3/fator_fonte | EF5 R4 | EF5 R4 | — | idêntico (absoluta) | ok |
| 2016/τ3/classe_evidencia | associacional | associacional | — | idêntico (absoluta) | ok |
| 2016/τ4/fator_R | 0.638349104 | 0.638349104 | 0.0e+00 | 1e-09 (absoluta) | ok |
| 2016/τ4/fator_fonte | EF4 | EF4 | — | idêntico (absoluta) | ok |
| 2016/τ4/classe_evidencia | associacional | associacional | — | idêntico (absoluta) | ok |
| 2016/T0/classe_evidencia | descritiva | descritiva | — | idêntico (absoluta) | ok |
| 2016/P/classe_evidencia | descritiva | descritiva | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/T0/classe_evidencia | descritiva | descritiva | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/P/classe_evidencia | descritiva | descritiva | — | idêntico (absoluta) | ok |
| 2012/dominante | τ3 | τ3 | — | idêntico (absoluta) | ok |
| 2012/dominante_decidido | True | True | — | idêntico (absoluta) | ok |
| 2016/dominante | τ3 | τ3 | — | idêntico (absoluta) | ok |
| 2016/dominante_decidido | True | True | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/dominante | τ3 | τ3 | — | idêntico (absoluta) | ok |
| 2025T3-2026T2/dominante_decidido | True | True | — | idêntico (absoluta) | ok |
| decisao/ic_inf_dominante | 0.2613123406 | 0.2613123406 | 0.0e+00 | 1e-09 (absoluta) | ok |

## Outras checagens

- Contagens SIM/SINASC (`.dbc` lidos com pyreaddbc) × TabNet: 648 células, 0 diferenças (`r8_f5_tabnet_conferencia.csv`).
- EP por replicados do IBGE ÷ Taylor (EF1, 2025T2 e 2026T2): 0,952–1,043; 12 de 12 dentro de ±10% (Desvio 41).
- Reprodução do E1 publicado pelo EF1: 4 de 4 a 1e-9.
- `_meta.json` com "-modificado" em `data/processed`: 0.
- Somas de parcelas e de Shapley iguais ao total são checagens por construção, não verificação.

## O que NÃO tem segundo cálculo

- **EF1:** Janela 2012 (só 2016 e 2025T3–2026T2 têm segundo cálculo); inclinações por coorte da H4; partições/Shapley das sensibilidades (30–34, Preta, Parda, Indígena); soma das parcelas = 1 é checagem por construção, não verificação.
- **EF2:** EPs por Rao–Wu do EF2.2 e IC dos contrastes do painel (EF2.3; os pontos têm segundo cálculo); atrito do painel; motivos do EF2.4 além de "trabalho" (afazeres/cuidado).
- **EF3:** Transição EF → EM aos 15–17 (fora de publicação até ser verificada); sensibilidades de filtro da parte B; série com `V2009` (exploratória).
- **EF4:** DFL do EF4.2 (PNADC, Visita 5); EP do Δ condicional por UF do EF4.3; Spearman do EF4.3 (descritivo).
- **EF5:** IC de Poisson das taxas por UF, IC de Fisher z das correlações, sensibilidades de 2016 e com π da Negra.
- **EF6:** Faixas de estabilidade do D, limites cruzados, variantes k ± 1 e "ausente = 0", recortes por rede, t e k.
- **EF7:** Shapley e sequencial por elo (só a soma), EPs de Rao–Wu, quantis, reponderados por faixa × sexo × região, Preta e Parda.
- **EF8:** Nada estimado de novo; o mapa é refeito em DuckDB célula a célula. Os números de origem herdam o que ficou sem segundo cálculo nas fichas acima.
