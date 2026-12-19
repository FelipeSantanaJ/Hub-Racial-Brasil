# Verificações — Fase 3 do Rumo ao 8

Regra 3 do mestre. Gerado por `src/auditoria/r8_f3_relatorio.py` a partir de `r8_f3_verif.csv`; segundo cálculo em
`src/auditoria/r8_f3_verif.py` (SQL no DuckDB direto do microdado, `statsmodels`, `scipy` ou reescrita à mão, sem
importar o código das análises). Resultado: **180 de 183 ok**; as 3 falhas são da verificação
original do EP de r_d (R8.3.3), substituída pelo Rao–Wu por decisão do Felipe (Desvio 28 b) e mantida no registro.

Tolerâncias: pontuais 1e-9; EP entre implementações da mesma fórmula 1e-6; EP por bootstrap contra linearização 10%
(relativa, pré-registrada nas fichas). Em itens "máx. dif.", publicado e independente trazem o valor de referência e
a coluna Dif. traz a maior diferença do conjunto.


### R8.3.1 (8 de 8 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| E0 PPML = ln(M_B/M_N) 2026T2 (SQL) | 0.5047880094 | 0.5047880094 | 3.1e-15 | 1e-09 (absoluta) | ok |
| E0 PPML = ln(M_B/M_N) 2012T1 (SQL) | 0.5552924031 | 0.5552924031 | 1.9e-15 | 1e-09 (absoluta) | ok |
| β Negra PPML E0 2026T2 (statsmodels) | 0.5047880094 | 0.5047880094 | 0.0e+00 | 1e-09 (absoluta) | ok |
| β Negra PPML E4 + territorio 2026T2 (statsmodels) | 0.2135985601 | 0.2135985601 | 0.0e+00 | 1e-09 (absoluta) | ok |
| β Negra PPML E8 + atividade 2026T2 (statsmodels) | 0.1460624089 | 0.1460624089 | 1.7e-16 | 1e-09 (absoluta) | ok |
| EP Negra PPML E8 2026T2 (score/hessian statsmodels + SQL) | 0.0071703445 | 0.0071703445 | 6.0e-16 | 1e-06 (relativa) | ok |
| log-OLS E0 2026T2 = d1_aninhada publicado | 0.4221822285 | 0.4221822285 | 2.5e-14 | 1e-09 (absoluta) | ok |
| log-OLS E8 + atividade 2026T2 = d1_aninhada publicado | 0.0900115111 | 0.0900115111 | 1.3e-14 | 1e-09 (absoluta) | ok |

### R8.3.2 (6 de 6 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| β Negra PT1 log-OLS 2012 (statsmodels WLS) | 0.4717384580 | 0.4717384580 | 3.3e-14 | 1e-09 (absoluta) | ok |
| δ Oster (1,3·R̃) 2012 (à mão, R² do WLS) | -92.5806365097 | -92.5806365097 | 7.8e-14 | 1e-09 (relativa) | ok |
| RV (q = 1) 2012 (t²/(t² + gl)) | 0.2422261064 | 0.2422261064 | 5.6e-16 | 1e-09 (absoluta) | ok |
| β Negra PT1 log-OLS 2025T3-2026T2 (statsmodels WLS) | 0.4307254576 | 0.4307254576 | 4.6e-15 | 1e-09 (absoluta) | ok |
| δ Oster (1,3·R̃) 2025T3-2026T2 (à mão, R² do WLS) | -188.5087312785 | -188.5087312786 | 7.6e-13 | 1e-09 (relativa) | ok |
| RV (q = 1) 2025T3-2026T2 (t²/(t² + gl)) | 0.2257983389 | 0.2257983389 | 4.2e-16 | 1e-09 (absoluta) | ok |

### R8.3.3 (16 de 19 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| (d) 5º ano EF LP em DP (statsmodels WLS) | 0.0816296410 | 0.0816296410 | 1.9e-14 | 1e-09 (absoluta) | ok |
| EP r_d 5º ano EF LP: delta × bootstrap de escolas no estrato | 0.0112894462 | 0.0112904449 | 8.8e-05 | 0.1 (relativa) | ok |
| EP r_d 5º ano EF LP: delta × bootstrap Rao–Wu (Desvio 28 b) | 0.0112894462 | 0.0109398046 | 3.1e-02 | 0.1 (relativa) | ok |
| (d) 5º ano EF MT em DP (statsmodels WLS) | 0.0852064864 | 0.0852064864 | 1.2e-15 | 1e-09 (absoluta) | ok |
| EP r_d 5º ano EF MT: delta × bootstrap de escolas no estrato | 0.0117683683 | 0.0115712065 | 1.7e-02 | 0.1 (relativa) | ok |
| EP r_d 5º ano EF MT: delta × bootstrap Rao–Wu (Desvio 28 b) | 0.0117683683 | 0.0119688698 | 1.7e-02 | 0.1 (relativa) | ok |
| (d) 9º ano EF LP em DP (statsmodels WLS) | 0.2067385197 | 0.2067385197 | 3.4e-14 | 1e-09 (absoluta) | ok |
| EP r_d 9º ano EF LP: delta × bootstrap de escolas no estrato | 0.0101659681 | 0.0088932317 | 1.3e-01 | 0.1 (relativa) | **falha** |
| EP r_d 9º ano EF LP: delta × bootstrap Rao–Wu (Desvio 28 b) | 0.0101659681 | 0.0097079506 | 4.5e-02 | 0.1 (relativa) | ok |
| (d) 9º LP × Passada B (0,207, arredondado) | 0.2067385197 | 0.2070000000 | 2.6e-04 | 0.0005 (absoluta) | ok |
| (d) 9º ano EF MT em DP (statsmodels WLS) | 0.1524409269 | 0.1524409269 | 4.3e-14 | 1e-09 (absoluta) | ok |
| EP r_d 9º ano EF MT: delta × bootstrap de escolas no estrato | 0.0117522279 | 0.0105253067 | 1.0e-01 | 0.1 (relativa) | **falha** |
| EP r_d 9º ano EF MT: delta × bootstrap Rao–Wu (Desvio 28 b) | 0.0117522279 | 0.0113509528 | 3.4e-02 | 0.1 (relativa) | ok |
| (d) 3ª/4ª série EM LP em DP (statsmodels WLS) | 0.1968645038 | 0.1968645038 | 2.3e-14 | 1e-09 (absoluta) | ok |
| EP r_d 3ª/4ª série EM LP: delta × bootstrap de escolas no estrato | 0.0204311921 | 0.0175658397 | 1.4e-01 | 0.1 (relativa) | **falha** |
| EP r_d 3ª/4ª série EM LP: delta × bootstrap Rao–Wu (Desvio 28 b) | 0.0204311921 | 0.0205330377 | 5.0e-03 | 0.1 (relativa) | ok |
| (d) 3ª/4ª série EM MT em DP (statsmodels WLS) | 0.1487436774 | 0.1487436774 | 1.3e-14 | 1e-09 (absoluta) | ok |
| EP r_d 3ª/4ª série EM MT: delta × bootstrap de escolas no estrato | 0.0216277472 | 0.0203030103 | 6.1e-02 | 0.1 (relativa) | ok |
| EP r_d 3ª/4ª série EM MT: delta × bootstrap Rao–Wu (Desvio 28 b) | 0.0216277472 | 0.0219375634 | 1.4e-02 | 0.1 (relativa) | ok |

### R8.3.4 (21 de 21 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| Pearson entre UFs (scipy) | 0.5855030894 | 0.5855030894 | 2.2e-16 | 1e-09 (absoluta) | ok |
| Spearman entre UFs (scipy) | 0.6043956044 | 0.6043956044 | 0.0e+00 | 1e-09 (absoluta) | ok |
| correlação disatenuada (SQL) | 0.7826114604 | 0.7826114604 | 1.1e-16 | 1e-09 (absoluta) | ok |
| hiato Censo — sem corte (SQL) | 69.6773397349 | 69.6773397349 | 1.2e-12 | 1e-09 (absoluta) | ok |
| hiato PNADC — sem corte (SQL) | 66.3542045527 | 66.3542045527 | 1.6e-12 | 1e-09 (absoluta) | ok |
| hiato Censo exclusão R$ 10 mil (SQL) | 39.0818804264 | 39.0818804264 | 4.0e-13 | 1e-09 (absoluta) | ok |
| hiato PNADC exclusão R$ 10 mil (SQL) | 40.1821017365 | 40.1821017365 | 1.8e-12 | 1e-09 (absoluta) | ok |
| hiato Censo exclusão R$ 20 mil (SQL) | 53.4399730548 | 53.4399730548 | 1.8e-12 | 1e-09 (absoluta) | ok |
| hiato PNADC exclusão R$ 20 mil (SQL) | 53.7885445375 | 53.7885445375 | 1.1e-12 | 1e-09 (absoluta) | ok |
| hiato Censo exclusão R$ 30 mil (SQL) | 60.3150409299 | 60.3150409299 | 1.5e-12 | 1e-09 (absoluta) | ok |
| hiato PNADC exclusão R$ 30 mil (SQL) | 59.3544231068 | 59.3544231068 | 1.2e-12 | 1e-09 (absoluta) | ok |
| hiato Censo exclusão R$ 50 mil (SQL) | 64.8438768681 | 64.8438768681 | 3.5e-12 | 1e-09 (absoluta) | ok |
| hiato PNADC exclusão R$ 50 mil (SQL) | 64.0445681990 | 64.0445681990 | 1.4e-12 | 1e-09 (absoluta) | ok |
| hiato Censo truncamento R$ 10 mil (SQL) | 50.7089117827 | 50.7089117827 | 1.8e-12 | 1e-09 (absoluta) | ok |
| hiato PNADC truncamento R$ 10 mil (SQL) | 51.2023964204 | 51.2023964204 | 7.1e-13 | 1e-09 (absoluta) | ok |
| hiato Censo truncamento R$ 20 mil (SQL) | 61.0773303662 | 61.0773303662 | 1.3e-12 | 1e-09 (absoluta) | ok |
| hiato PNADC truncamento R$ 20 mil (SQL) | 60.6619506890 | 60.6619506890 | 1.1e-12 | 1e-09 (absoluta) | ok |
| hiato Censo truncamento R$ 30 mil (SQL) | 64.4191821120 | 64.4191821120 | 5.7e-14 | 1e-09 (absoluta) | ok |
| hiato PNADC truncamento R$ 30 mil (SQL) | 63.8831159005 | 63.8831159005 | 1.3e-12 | 1e-09 (absoluta) | ok |
| hiato Censo truncamento R$ 50 mil (SQL) | 66.5613001841 | 66.5613001841 | 1.1e-12 | 1e-09 (absoluta) | ok |
| hiato PNADC truncamento R$ 50 mil (SQL) | 66.0188274389 | 66.0188274389 | 1.4e-12 | 1e-09 (absoluta) | ok |

### R8.3.5 (54 de 54 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| D1 T2 Branca % que transita (H4.2 publicado) | 15.0479698297 | 15.0479698297 | 3.6e-15 | 1e-09 (absoluta) | ok |
| D1 T2 Negra % que transita (H4.2 publicado) | 12.2494083995 | 12.2494083995 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D1 T2 Indígena % que transita (H4.2 publicado) | 10.4863747276 | 10.4863747276 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D1 T2 Negra − Branca diferença bruta (p.p (H4.2 publicado) | -2.7985614301 | -2.7985614301 | 3.6e-15 | 1e-09 (absoluta) | ok |
| D1 T2 Indígena − Branca diferença bruta (p.p (H4.2 publicado) | -4.5615951021 | -4.5615951021 | 1.8e-15 | 1e-09 (absoluta) | ok |
| D1 T2 Negra − Branca diferença com idade, (H4.2 publicado) | 0.4559653293 | 0.4559653293 | 1.9e-14 | 1e-09 (absoluta) | ok |
| D1 T2 Indígena − Branca diferença com idade, (H4.2 publicado) | -0.9638463741 | -0.9638463741 | 5.9e-14 | 1e-09 (absoluta) | ok |
| D1 T3 Branca % que transita (H4.2 publicado) | 6.6396737238 | 6.6396737238 | 8.9e-16 | 1e-09 (absoluta) | ok |
| D1 T3 Negra % que transita (H4.2 publicado) | 7.9583401392 | 7.9583401392 | 8.9e-16 | 1e-09 (absoluta) | ok |
| D1 T3 Indígena % que transita (H4.2 publicado) | 7.8900259789 | 7.8900259789 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D1 T3 Negra − Branca diferença bruta (p.p (H4.2 publicado) | 1.3186664154 | 1.3186664154 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D1 T3 Indígena − Branca diferença bruta (p.p (H4.2 publicado) | 1.2503522551 | 1.2503522551 | 8.9e-16 | 1e-09 (absoluta) | ok |
| D1 T3 Negra − Branca diferença com idade, (H4.2 publicado) | 0.1812300779 | 0.1812300779 | 7.8e-15 | 1e-09 (absoluta) | ok |
| D1 T3 Indígena − Branca diferença com idade, (H4.2 publicado) | 0.3447143633 | 0.3447143633 | 1.7e-13 | 1e-09 (absoluta) | ok |
| D2 T2 Branca taxa (SQL) | 13.1671699040 | 13.1671699040 | 5.3e-15 | 1e-09 (absoluta) | ok |
| D2 T2 Negra taxa (SQL) | 10.5412634040 | 10.5412634040 | 8.9e-15 | 1e-09 (absoluta) | ok |
| D2 T2 Indígena taxa (SQL) | 9.4590723794 | 9.4590723794 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D2 T2 Negra − Branca bruta (SQL) | -2.6259065000 | -2.6259065000 | 1.4e-14 | 1e-09 (absoluta) | ok |
| D2 T2 Negra − Branca Manski inf. (à mão) | -17.2577461199 | -17.2577461199 | 4.6e-14 | 1e-09 (absoluta) | ok |
| D2 T2 Negra − Branca Manski sup. (à mão) | 14.6518336560 | 14.6518336560 | 1.2e-13 | 1e-09 (absoluta) | ok |
| D2 T2 Indígena − Branca bruta (SQL) | -3.7080975246 | -3.7080975246 | 7.1e-15 | 1e-09 (absoluta) | ok |
| D2 T2 Indígena − Branca Manski inf. (à mão) | -18.3218558757 | -18.3218558757 | 5.7e-14 | 1e-09 (absoluta) | ok |
| D2 T2 Indígena − Branca Manski sup. (à mão) | 15.3574863404 | 15.3574863404 | 5.3e-15 | 1e-09 (absoluta) | ok |
| D2 T2 Negra − Branca condicional (WLS) | 0.1599935930 | 0.1599935930 | 4.0e-14 | 1e-09 (absoluta) | ok |
| D2 T2 Indígena − Branca condicional (WLS) | -0.6140657733 | -0.6140657733 | 6.7e-13 | 1e-09 (absoluta) | ok |
| D2 T3 Branca taxa (SQL) | 6.9855835021 | 6.9855835021 | 3.6e-15 | 1e-09 (absoluta) | ok |
| D2 T3 Negra taxa (SQL) | 8.4446469539 | 8.4446469539 | 3.4e-14 | 1e-09 (absoluta) | ok |
| D2 T3 Indígena taxa (SQL) | 8.4317601090 | 8.4317601090 | 1.8e-15 | 1e-09 (absoluta) | ok |
| D2 T3 Negra − Branca bruta (SQL) | 1.4590634519 | 1.4590634519 | 3.0e-14 | 1e-09 (absoluta) | ok |
| D2 T3 Negra − Branca Manski inf. (à mão) | -13.0334050400 | -13.0334050400 | 4.5e-13 | 1e-09 (absoluta) | ok |
| D2 T3 Negra − Branca Manski sup. (à mão) | 17.2107977889 | 17.2107977889 | 2.5e-13 | 1e-09 (absoluta) | ok |
| D2 T3 Indígena − Branca bruta (SQL) | 1.4461766069 | 1.4461766069 | 1.8e-15 | 1e-09 (absoluta) | ok |
| D2 T3 Indígena − Branca Manski inf. (à mão) | -13.2661547846 | -13.2661547846 | 4.5e-13 | 1e-09 (absoluta) | ok |
| D2 T3 Indígena − Branca Manski sup. (à mão) | 19.6102532341 | 19.6102532341 | 1.8e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Branca taxa (SQL) | 13.8040371855 | 13.8040371855 | 1.4e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Negra taxa (SQL) | 11.0032410687 | 11.0032410687 | 3.4e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Indígena taxa (SQL) | 9.7532898376 | 9.7532898376 | 1.8e-15 | 1e-09 (absoluta) | ok |
| D3 T2 Negra − Branca bruta (SQL) | -2.8007961168 | -2.8007961168 | 2.0e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Negra − Branca Manski inf. (à mão) | -17.4177528759 | -17.4177528759 | 9.2e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Negra − Branca Manski sup. (à mão) | 14.4918269000 | 14.4918269000 | 7.8e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Indígena − Branca bruta (SQL) | -4.0507473479 | -4.0507473479 | 1.4e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Indígena − Branca Manski inf. (à mão) | -18.6260761791 | -18.6260761791 | 7.5e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Indígena − Branca Manski sup. (à mão) | 15.0532660369 | 15.0532660369 | 2.1e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Negra − Branca condicional (WLS) | 0.2244303380 | 0.2244303380 | 4.9e-14 | 1e-09 (absoluta) | ok |
| D3 T2 Indígena − Branca condicional (WLS) | -0.7542752095 | -0.7542752095 | 7.4e-13 | 1e-09 (absoluta) | ok |
| D3 T3 Branca taxa (SQL) | 7.1475503489 | 7.1475503489 | 1.2e-14 | 1e-09 (absoluta) | ok |
| D3 T3 Negra taxa (SQL) | 8.6816382658 | 8.6816382658 | 1.2e-14 | 1e-09 (absoluta) | ok |
| D3 T3 Indígena taxa (SQL) | 8.6747939687 | 8.6747939687 | 3.6e-15 | 1e-09 (absoluta) | ok |
| D3 T3 Negra − Branca bruta (SQL) | 1.5340879169 | 1.5340879169 | 0.0e+00 | 1e-09 (absoluta) | ok |
| D3 T3 Negra − Branca Manski inf. (à mão) | -12.9737370208 | -12.9737370208 | 5.2e-14 | 1e-09 (absoluta) | ok |
| D3 T3 Negra − Branca Manski sup. (à mão) | 17.2704658081 | 17.2704658081 | 3.6e-15 | 1e-09 (absoluta) | ok |
| D3 T3 Indígena − Branca bruta (SQL) | 1.5272436198 | 1.5272436198 | 8.9e-15 | 1e-09 (absoluta) | ok |
| D3 T3 Indígena − Branca Manski inf. (à mão) | -13.2078158801 | -13.2078158801 | 5.9e-14 | 1e-09 (absoluta) | ok |
| D3 T3 Indígena − Branca Manski sup. (à mão) | 19.6685921386 | 19.6685921386 | 1.4e-14 | 1e-09 (absoluta) | ok |

### R8.3.6 (53 de 53 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| preço FOGAO (SQL) | 583.2900000000 | 583.2900000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço FREEZER (SQL) | 1516.9500000000 | 1516.9500000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço GELADEIRA DE 1 PORTA (SQL) | 1646.9000000000 | 1646.9000000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço GELADEIRA DE 2 PORTAS (SQL) | 1646.9000000000 | 1646.9000000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço CHUVEIRO ELETRICO (SQL) | 54.1300000000 | 54.1300000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço FILTRO DE AGUA (SQL) | 78.9100000000 | 78.9100000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço PURIFICADOR DE AGUA (SQL) | 409.5600000000 | 409.5600000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço MAQUINA DE LAVAR LOUCAS (SQL) | 1289.5500000000 | 1289.5500000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço FORNO DE MICRO-ONDAS (SQL) | 378.2700000000 | 378.2700000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço FORNO ELETRICO (SQL) | 385.9500000000 | 385.9500000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço FERRO ELETRICO (SQL) | 69.2600000000 | 69.2600000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço MAQUINA DE LAVAR ROUPAS (SQL) | 1225.3400000000 | 1225.3400000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço TELEVISAO EM CORES (TUBO (SQL) | 816.7000000000 | 816.7000000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço TELEVISAO DE LED, PLASMA (SQL) | 1352.5100000000 | 1352.5100000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço EQUIPAMENTO DE SOM (SQL) | 594.0800000000 | 594.0800000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço RADIO PORTATIL (SQL) | 88.6000000000 | 88.6000000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço APARELHO DE DVD OU BLU R (SQL) | 132.6800000000 | 132.6800000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço ANTENA PARABOLICA (SQL) | 404.8500000000 | 404.8500000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço MICROCOMPUTADOR OU NOTEB (SQL) | 1703.8700000000 | 1703.8700000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço TABLET (SQL) | 369.6900000000 | 369.6900000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço AR-CONDICIONADO (SQL) | 1189.4900000000 | 1189.4900000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço VENTILADOR OU CIRCULADOR (SQL) | 118.9600000000 | 118.9600000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço CAMA DE CASAL (SQL) | 739.8000000000 | 739.8000000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço CAMA DE SOLTEIRO (SQL) | 404.7200000000 | 404.7200000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço ARMARIO PARA ROUPAS (SQL) | 753.1700000000 | 753.1700000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço ARMARIO DE COPA/COZINHA (SQL) | 679.2400000000 | 679.2400000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço MESA E/OU CADEIRAS DE CO (SQL) | 551.7200000000 | 551.7200000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço SOFA OU SOFA-CAMA (SQL) | 1092.9000000000 | 1092.9000000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço POLTRONAS E/OU CADEIRAS  (SQL) | 337.3400000000 | 337.3400000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço AUTOMOVEL (SQL) | 33933.0200 | 33933.0200 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço MOTOCICLETA (SQL) | 6991.8700000000 | 6991.8700000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| preço BICICLETA (SQL) | 421.7500000000 | 421.7500000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| novo média Branca (SQL) | 15316.0827 | 15316.0827 | 2.4e-16 | 1e-09 (relativa) | ok |
| novo média Negra (SQL) | 9416.4515339155 | 9416.4515339155 | 0.0e+00 | 1e-09 (relativa) | ok |
| novo média Indígena (SQL) | 8379.7712772497 | 8379.7712772497 | 0.0e+00 | 1e-09 (relativa) | ok |
| novo Branca ÷ Negra (SQL) | 1.6265238192 | 1.6265238192 | 6.7e-16 | 1e-09 (absoluta) | ok |
| novo Branca ÷ Indígena (SQL) | 1.8277447206 | 1.8277447206 | 1.1e-15 | 1e-09 (absoluta) | ok |
| dep média Branca (SQL) | 8035.5515008730 | 8035.5515008730 | 3.4e-16 | 1e-09 (relativa) | ok |
| dep média Negra (SQL) | 4919.2609427482 | 4919.2609427482 | 0.0e+00 | 1e-09 (relativa) | ok |
| dep média Indígena (SQL) | 4421.4163023586 | 4421.4163023586 | 0.0e+00 | 1e-09 (relativa) | ok |
| dep Branca ÷ Negra (SQL) | 1.6334875491 | 1.6334875491 | 4.4e-16 | 1e-09 (absoluta) | ok |
| dep Branca ÷ Indígena (SQL) | 1.8174157219 | 1.8174157219 | 4.4e-16 | 1e-09 (absoluta) | ok |
| semv média Branca (SQL) | 5860.0714241371 | 5860.0714241371 | 4.7e-16 | 1e-09 (relativa) | ok |
| semv média Negra (SQL) | 4346.1032363642 | 4346.1032363642 | 0.0e+00 | 1e-09 (relativa) | ok |
| semv média Indígena (SQL) | 4118.5129441186 | 4118.5129441186 | 0.0e+00 | 1e-09 (relativa) | ok |
| semv Branca ÷ Negra (SQL) | 1.3483507191 | 1.3483507191 | 4.4e-16 | 1e-09 (absoluta) | ok |
| semv Branca ÷ Indígena (SQL) | 1.4228609946 | 1.4228609946 | 6.7e-16 | 1e-09 (absoluta) | ok |
| novo EP Branca ÷ Negra (Rao–Wu) | 0.0179970239 | 0.0196982403 | 9.5e-02 | 0.1 (relativa) | ok |
| novo EP Branca ÷ Indígena (Rao–Wu) | 0.1311119000 | 0.1296651346 | 1.1e-02 | 0.1 (relativa) | ok |
| dep EP Branca ÷ Negra (Rao–Wu) | 0.0213510648 | 0.0230828803 | 8.1e-02 | 0.1 (relativa) | ok |
| dep EP Branca ÷ Indígena (Rao–Wu) | 0.1435352565 | 0.1409001096 | 1.8e-02 | 0.1 (relativa) | ok |
| semv EP Branca ÷ Negra (Rao–Wu) | 0.0100232498 | 0.0107741043 | 7.5e-02 | 0.1 (relativa) | ok |
| semv EP Branca ÷ Indígena (Rao–Wu) | 0.0695397766 | 0.0671422263 | 3.4e-02 | 0.1 (relativa) | ok |

### R8.3.7 (17 de 17 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| (i) comum setor D dentro (SQL) | 0.2181744505 | 0.2181744505 | 5.6e-17 | 1e-09 (absoluta) | ok |
| (i) comum setor renda dentro (SQL) | 28.4790133954 | 28.4790133954 | 1.1e-13 | 1e-09 (absoluta) | ok |
| (i) comum subdistrito D dentro (SQL) | 0.0797373302 | 0.0797373302 | 8.3e-17 | 1e-09 (absoluta) | ok |
| (i) comum subdistrito renda dentro (SQL) | 7.9671879196 | 7.9671879196 | 0.0e+00 | 1e-09 (absoluta) | ok |
| (i) comum distrito D dentro (SQL) | 0.0680594987 | 0.0680594987 | 1.4e-17 | 1e-09 (absoluta) | ok |
| (i) comum distrito renda dentro (SQL) | 6.2608485363 | 6.2608485363 | 0.0e+00 | 1e-09 (absoluta) | ok |
| (iii) ≥ 1 mi setor D dentro (SQL) | 0.2959501718 | 0.2959501718 | 2.8e-16 | 1e-09 (absoluta) | ok |
| (iii) ≥ 1 mi setor renda dentro (SQL) | 73.3423530249 | 73.3423530249 | 1.7e-13 | 1e-09 (absoluta) | ok |
| (iii) ≥ 1 mi subdistrito D dentro (SQL) | 0.1879271453 | 0.1879271453 | 5.6e-17 | 1e-09 (absoluta) | ok |
| (iii) ≥ 1 mi subdistrito renda dentro (SQL) | 30.8826810644 | 30.8826810644 | 0.0e+00 | 1e-09 (absoluta) | ok |
| (iii) ≥ 1 mi distrito D dentro (SQL) | 0.0902959528 | 0.0902959528 | 0.0e+00 | 1e-09 (absoluta) | ok |
| (iii) ≥ 1 mi distrito renda dentro (SQL) | 14.3218719612 | 14.3218719612 | 2.3e-14 | 1e-09 (absoluta) | ok |
| todos os mun setor D dentro (SQL) | 0.2126052065 | 0.2126052065 | 0.0e+00 | 1e-09 (absoluta) | ok |
| todos os mun setor renda dentro (SQL) | 29.7752040478 | 29.7752040478 | 3.6e-15 | 1e-09 (absoluta) | ok |
| setor D dentro (d44 publicado) | 0.2126052065 | 0.2126052065 | 2.8e-17 | 1e-09 (absoluta) | ok |
| setor D aleatório (d44 publicado, mesma semente) | 0.0390381992 | 0.0390381992 | 6.2e-17 | 1e-09 (absoluta) | ok |
| setor renda dentro (d44 publicado) | 29.7752040478 | 29.7752040478 | 3.6e-15 | 1e-09 (absoluta) | ok |

### R8.3.8 (5 de 5 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| n_kish UF × Indígena/Amarela × sexo × faixa 2026T2 (364 células; máx. dif.) | 1755.3359203471 | 1755.3359203471 | 0.0e+00 | 1e-09 (absoluta) | ok |
| CV da razão hiato_regional_pretaparda 2026T2 (27 células; sql; máx. dif. relativa) | 1.0000000000 | 1.0000000000 | 6.7e-16 | 1e-06 (absoluta) | ok |
| CV da razão hiato_regional_pretaparda 2026T2 (27 células; numpy; máx. dif. relativa) | 1.0000000000 | 1.0000000000 | 4.4e-16 | 1e-06 (absoluta) | ok |
| CV da razão hiato_regional_indigena 2026T2 (5 células; sql; máx. dif. relativa) | 1.0000000000 | 1.0000000000 | 1.3e-15 | 1e-06 (absoluta) | ok |
| CV da razão hiato_regional_indigena 2026T2 (5 células; numpy; máx. dif. relativa) | 1.0000000000 | 1.0000000000 | 1.8e-15 | 1e-06 (absoluta) | ok |

## Falhas registradas (Desvio 28)

- R8.3.3 EP r_d 9º ano EF LP: delta × bootstrap de escolas no estrato: delta 0.0101659681 × bootstrap 0.0088932317 (dif. relativa 12,5%)
- R8.3.3 EP r_d 9º ano EF MT: delta × bootstrap de escolas no estrato: delta 0.0117522279 × bootstrap 0.0105253067 (dif. relativa 10,4%)
- R8.3.3 EP r_d 3ª/4ª série EM LP: delta × bootstrap de escolas no estrato: delta 0.0204311921 × bootstrap 0.0175658397 (dif. relativa 14,0%)

Diagnóstico: o SAEB tem mediana de 2 escolas por estrato; em estrato de escola única o bootstrap dentro do estrato
não varia e subestima. Opção (b), decidida pelo Felipe em 14/11/2026: bootstrap reescalado de Rao–Wu com estratos de
escola única colapsados; passa em 6 de 6 (itens "Rao–Wu" acima). Troca de método depois do resultado, marcada como tal.

## Outras checagens

- Aceite "nenhuma ficha usa 'controle de confusão' para mediadora": busca textual em `docs/studies` por "confus",
  "controlando", "controle de", "controlar por" em 14/11/2026. Nenhuma ocorrência trata mediadora como confusão (C4 e
  C6 dizem o contrário: controlar pode absorver efeito; D4 fala de estratificar por UF) [VERIFICADO].
- Aceite da 3.8: `tests/test_supressao_kish.py` (62/62); suíte completa 253 passed em 14/11/2026.
- Correção do ESTADO: o checkpoint da 3.6 diz "54/54"; o registro tem 53 itens
  (32 preços, 9 médias, 6 razões, 6 EPs), todos ok. Erro de contagem no checkpoint, não na verificação.

## O que NÃO tem segundo cálculo

- **R8.3.1:** Shapley nas duas escalas (256 regressões por amostra; só a identidade Σ = bruto − E8 confere) — é dele
  que sai "H3 refutada" (território cai à metade em PPML); β PPML de 2012; IC da diferença PPML − log (função de
  influência, uma implementação).
- **R8.3.2:** IC da redução PT2 (influência); limites "k× idade/sexo" de Cinelli-Hazlett (só o RV foi verificado); PT1
  em PPML.
- **R8.3.3:** (b), (c), (e), (f) e as razões r_b, r_f; só (d) e o EP de r_d têm segundo cálculo. (a), (b) e (f)
  coincidem com o E3 publicado no arredondamento (conferência, não verificação). p-valores BH da família nova.
- **R8.3.4:** λ de confiabilidade (entra na disatenuada, verificada em SQL com os mesmos λ); EP e IC dos cortes.
- **R8.3.5:** Manski limitada (½–2×) e IC de Imbens–Manski: pontuais pela fórmula, sem segundo caminho; EPs.
- **R8.3.6:** correspondência de códigos do Cadastro de Produtos (conferida à mão, uma vez); depreciação.
- **R8.3.7:** D aleatório de subdistrito e distrito (só o do setor reproduz o publicado, com a mesma semente); D na
  exploratória por bairro.
- **R8.3.8:** n_kish e CV fora das tabelas verificadas (364 + 32 células); o teste de aceite cobre a marca nas 62.
- Citações de método (Oster, Cinelli-Hazlett, Gelbach, Rao–Wu, Manski, Imbens–Manski) ficaram *(a confirmar)* nas fichas nesta fase e foram conferidas depois na revisão de 17/12/2026 (T9, `tests/test_referencias_conferidas.py`).
