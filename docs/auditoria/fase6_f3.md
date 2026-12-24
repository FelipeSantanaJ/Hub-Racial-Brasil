# Fase 6, F3: validação independente dos números de saúde, moradia e violência

<!-- Gerado por `python -m src.auditoria.fase6_f3_comparar`; não editar à mão. -->

Desenho, regras de independência, tolerâncias e leituras fixadas antes de rodar: [fase6_f3_desenho.md](fase6_f3_desenho.md) (§2, §5 e §10). Blocos feitos até aqui: 1 e 1b (DATASUS e população); 2 (Censo 2022); 4 (PNS 2019). Os blocos 3 (PNADC Visita 1) e 5 (POF) ainda não foram feitos.

## Resumo

- Bloco 1: **35 de 38** itens dentro da tolerância; o texto do README sai igual em **35 de 35** números. Os 3 de fora têm causa achada: as fichas não fixam o universo (seção Divergências); nas segundas leituras, acrescentadas depois da comparação, 3 de 3 reproduzem.
- Bloco 2: **26 de 26** itens dentro da tolerância; o texto do README sai igual em **19 de 19** números, sem segunda leitura.
- Bloco 4: **33 de 33** itens dentro da tolerância; o texto do README sai igual em **7 de 7** números, sem segunda leitura.
- Cobertura das 35 linhas do README dos estudos SA0, VI0, SA1, SA2, VI1, VI2, HB0, HB2 e SA3: 77 números; 61 conferidos aqui, 15 constantes do texto (15, 29, 1, 2, 7, 12, 95, 100; leitura 11 do bloco 1, leitura 1 do bloco 2 e leitura 8 do bloco 4; o 7 entrou depois da 1ª rodada do bloco 1) e 1 do HB0 na PNADC, que fica no bloco 3. Nenhum número sem destino.
- Nenhum resultado do Hub foi mudado.

## Entrada

- 7 `.dbc` (SIM 2022–2024; SINASC 2015 e 2022–2024): SHA-256 conferido contra `datasus/_downloads.csv` (`fase6_f3_dbc.py`); descompressão por `pyreaddbc.dbc2dbf` no venv separado; DBF lido por código próprio. Número de registros igual ao do `_downloads.csv` nos 7: sim.
- SIDRA 9606: consulta nova à API (feita); 7056 valores, iguais ao JSON guardado pelo Hub: sim (0 diferentes).
- UFs fora pela regra dos 10% (calculadas aqui, leitura 4), recortes usados: materno 2022: 12.0 14.0 32.0; materno 2024: 11.0; sinasc_mae 2015: 12.0 23.0 52.0 53.0; sinasc_mae 2022: 23.0; sinasc_mae 2023: 23.0; sinasc_mae 2024: 23.0; todas 2022: 32.0; y35 2022: 21.0; y35 2024: 22.0. Conferem com as fichas (ES fora em todas as causas em 2022; MA e PI no Y35).
- Censo 2022: 27 de 27 zips de microdados e o zip dos agregados por setor (Características do Domicílio, Parte 2) com SHA-256 igual ao `data/raw/MANIFEST.md`: sim; CSV lido por código próprio (`fase6_f3_censo.py`). Setores nos agregados: 458.772; valores não numéricos: X (sigilo, trocado por 1 e por 2, leitura 5).
- VI2 por escolaridade: óbitos do SIM 15–29 (2022–2024) gravados pelo script do bloco 1 (63.499, igual ao `obitos_validos_cor_conhecida` da VI2) e população do Censo por escolaridade; IC pela variância de Poisson dos óbitos mais um bootstrap de Poisson por domicílio, 200 réplicas, semente própria (leitura 8); por isso o IC é comparado com a tolerância analítica.
- PNS 2019: zip dos microdados e do dicionário com SHA-256 igual ao MANIFEST: sim; posições do `input_PNS_2019.sas` lidas por código próprio (`fase6_f3_pns.py`); 293.726 linhas; válidas: A1 88.531, A2 e A3 207.845 (iguais às da §10 da SA3); nenhum estrato de UPA única. A saída da regra é comparada como código (1 persiste, 2 acompanha a composição, 3 sem diferença bruta, 4 indeterminado).

## Itens

| Bloco | Alvo | Estudo | Item | Linha | Hub | Independente | Dif. | Tolerância | Veredito | README | Texto |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | A1 | SA0 | máximo da % sem cor, grupos de causa e nascidos vivos, 2022 | L166 | 2,595942 | 2,595942 | 0 | rel ≤ 1e-06 | reproduz | 2,6 | igual |
| 1 | A1 | SA0 | % sem cor, óbitos de menores de 1 ano, 2022 | L167 | 6,079301 | 6,079301 | 0 | rel ≤ 1e-06 | reproduz | 6,1 | igual |
| 1 | A2 | VI0 | % de homicídios sem cor, 2022 | L171 | 1,441531 | 1,441531 | 1.54e-16 | rel ≤ 1e-06 | reproduz | 1,4 | igual |
| 1 | A3 | SA1 | externas: R_as Negra ÷ Branca | L172 | 1,304730 | 1,304730 | 0 | rel ≤ 1e-06 | reproduz | 30 | igual |
| 1 | A3 | SA1 | externas: R_asu Negra ÷ Branca | L172 | 1,267873 | 1,267873 | 0 | rel ≤ 1e-06 | reproduz | 27 | igual |
| 1 | A3 | SA1 | externas: R_as Parda ÷ Branca | L173 | 1,437140 | 1,437140 | 1.55e-16 | rel ≤ 1e-06 | reproduz | 44 | igual |
| 1 | A3 | SA1 | por UF, todas as causas: menor R_as publicável | L174 | 0,537865 | 0,537865 | 0 | rel ≤ 1e-06 | reproduz | 0,54 | igual |
| 1 | A3 | SA1 | por UF, todas as causas: maior R_as publicável | L174 | 1,656492 | 1,656492 | 1.34e-16 | rel ≤ 1e-06 | reproduz | 1,66 | igual |
| 1 | A3 | SA1 | regra: < 1 em todas do Sul e Sudeste, > 1 em todas do Nordeste | L174 | 1,000000 | 1,000000 | 0 | igual | reproduz |  |  |
| 1 | A4 | SA2 | 7+ consultas 2024, mães negras (%) | L175 | 76,626234 | 76,626250 | 2.13e-07 | rel ≤ 1e-06 | reproduz | 77 | igual |
| 1 | A4 | SA2 | 7+ consultas 2024, mães brancas (%) | L175 | 84,968033 | 84,968033 | 0 | rel ≤ 1e-06 | reproduz | 85 | igual |
| 1 | A4 | SA2 | 7+ consultas 2024, diferença bruta (p.p.) | L176 | 8,341800 | 8,341783 | 1.96e-06 | rel ≤ 1e-06 | investigar | 8,3 | igual |
| 1 | A4 | SA2 | 7+ consultas 2024, diferença padronizada UF × idade (p.p.) | L176 | 4,285645 | 4,285645 | 1.87e-15 | rel ≤ 1e-06 | reproduz | 4,3 | igual |
| 1 | A4 | SA2 | 7+ consultas 2015, diferença bruta (p.p.) | L176 | 17,797330 | 17,797407 | 4.35e-06 | rel ≤ 1e-06 | investigar | 18 | igual |
| 1 | A4 | SA2 | 1º trimestre 2024, mães negras (%) | L177 | 83,440413 | 83,440425 | 1.41e-07 | rel ≤ 1e-06 | reproduz | 83 | igual |
| 1 | A4 | SA2 | 1º trimestre 2024, mães brancas (%) | L177 | 89,474123 | 89,474123 | 0 | rel ≤ 1e-06 | reproduz | 89 | igual |
| 1 | A4 | SA2 | 1º trimestre 2024, diferença padronizada (p.p.) | L178 | 4,035635 | 4,035635 | 4.4e-16 | rel ≤ 1e-06 | reproduz | 4,0 | igual |
| 1 | A4 | SA2 | RMM 2022–24, Negra ÷ Branca | L179 | 1,156299 | 1,156299 | 3.84e-16 | rel ≤ 1e-06 | reproduz | 16 | igual |
| 1 | A4 | SA2 | RMM 2022–24, Preta ÷ Branca | L180 | 1,783159 | 1,783159 | 0 | rel ≤ 1e-06 | reproduz | 78 | igual |
| 1 | A4 | SA2 | regra: RMM Negra ÷ Branca < 1 no Norte e no Nordeste | L180 | 1,000000 | 1,000000 | 0 | igual | reproduz |  |  |
| 1 | A10 | VI1 | homicídio 2022: R_as | L193 | 2,504143 | 2,504143 | 5.32e-16 | rel ≤ 1e-06 | reproduz | 2,5 | igual |
| 1 | A10 | VI1 | homicídio 2022: R_asu | L194 | 2,179838 | 2,179838 | 0 | rel ≤ 1e-06 | reproduz | 2,18 | igual |
| 1 | A10 | VI1 | homicídio 2022: IC 95% da R_asu, inferior | L194 | 2,126839 | 2,126839 | 0 | rel ≤ 0.001 | reproduz | 2,13 | igual |
| 1 | A10 | VI1 | homicídio 2022: IC 95% da R_asu, superior | L194 | 2,234157 | 2,234157 | 0 | rel ≤ 0.001 | reproduz | 2,23 | igual |
| 1 | A10 | VI1 | homicídio 2022: EP de ln R_asu |  | 0,012558 | 0,012558 | 4.7e-15 | rel ≤ 0.001 | reproduz |  |  |
| 1 | A10 | VI1 | homicídio 2022: limite R_asu com Y10–Y34 | L195 | 1,886212 | 1,886212 | 1.18e-16 | rel ≤ 1e-06 | reproduz | 1,9 | igual |
| 1 | A10 | VI1 | homicídio 2022: % sem cor (universo das taxas) | L195 | 1,092980 | 1,092980 | 0 | rel ≤ 1e-06 | reproduz | 1,1 | igual |
| 1 | A10 | VI1 | peso da intenção indeterminada 2022 (%) | L196 | 24,897598 | 25,076685 | 0.00719 | rel ≤ 1e-06 | investigar | 25 | igual |
| 1 | A10 | VI1 | 15–29: R_as | L197 | 3,035375 | 3,035375 | 2.93e-16 | rel ≤ 1e-06 | reproduz | 3,0 | igual |
| 1 | A10 | VI1 | 15–29: R_asu | L197 | 2,562954 | 2,562954 | 1.73e-16 | rel ≤ 1e-06 | reproduz | 2,6 | igual |
| 1 | A10 | VI1 | 15–29: limite R_asu com Y10–Y34 | L198 | 2,450305 | 2,450305 | 0 | rel ≤ 1e-06 | reproduz | 2,5 | igual |
| 1 | A10 | VI1 | 15–29: % sem cor | L198 | 0,975418 | 0,975418 | 0 | rel ≤ 1e-06 | reproduz | 1,0 | igual |
| 1 | A10 | VI1 | homicídio 2022: R_as Parda ÷ Branca | L198 | 2,771922 | 2,771922 | 1.6e-16 | rel ≤ 1e-06 | reproduz | 2,8 | igual |
| 1 | A10 | VI1 | homicídio 2022: R_as Preta ÷ Branca | L198 | 1,435499 | 1,435499 | 4.64e-16 | rel ≤ 1e-06 | reproduz | 1,4 | igual |
| 1 | A10 | VI1 | Y35 2022–24: taxa anual por 100 mil, Negra | L199 | 1,747012 | 1,747012 | 0 | rel ≤ 1e-06 | reproduz | 1,75 | igual |
| 1 | A10 | VI1 | Y35 2022–24: taxa anual por 100 mil, Branca | L199 | 0,533179 | 0,533179 | 0 | rel ≤ 1e-06 | reproduz | 0,53 | igual |
| 1 | A10 | VI1 | Y35 2022–24: razão bruta | L200 | 3,276596 | 3,276596 | 1.36e-16 | rel ≤ 1e-06 | reproduz | 3,3 | igual |
| 1 | A11 | VI2 | % sem escolaridade, homicídios 15–29, 2022–24 | L203 | 13,667932 | 13,667932 | 0 | rel ≤ 1e-06 | reproduz | 14 | igual |
| 2 | A6 | HB0 | Censo: % de moradores com cor ignorada ou imputada | L169 | 0,015606 | 0,015606 | 1.56e-15 | rel ≤ 1e-06 | reproduz | 0,02 | igual |
| 2 | A6 | HB0 | Censo: % de domicílios com morador de outro grupo (“um em cada quatro”) |  | 25,295498 | 25,295498 | 1.4e-16 | rel ≤ 1e-06 | reproduz |  |  |
| 2 | A8 | HB2 | esgoto adequado (I2), responsável negro (%) | L187 | 58,849873 | 58,849873 | 8.45e-16 | rel ≤ 1e-06 | reproduz | 59 | igual |
| 2 | A8 | HB2 | esgoto adequado (I2), responsável branco (%) | L187 | 72,725069 | 72,725069 | 1.56e-15 | rel ≤ 1e-06 | reproduz | 73 | igual |
| 2 | A8 | HB2 | I2: W = parte dentro das áreas ÷ diferença (README: 1 − W, em %) | L188 | 0,280935 | 0,280935 | 1.03e-14 | rel ≤ 1e-06 | reproduz | 72 | igual |
| 2 | A8 | HB2 | I2: W = parte dentro das áreas ÷ diferença (README: W, em %) | L189 | 0,280935 | 0,280935 | 1.03e-14 | rel ≤ 1e-06 | reproduz | 28 | igual |
| 2 | A8 | HB2 | universo, I2: parte entre municípios ÷ diferença, X = 2 (README em %) | L189 | 0,757875 | 0,757875 | 2.93e-16 | rel ≤ 1e-06 | reproduz | 76 | igual |
| 2 | A8 | HB2 | universo, I2: parte entre municípios ÷ diferença, X = 1 (README em %) | L189 | 0,769571 | 0,769571 | 4.33e-16 | rel ≤ 1e-06 | reproduz | 77 | igual |
| 2 | A8 | HB2 | domicílio próprio (I7), responsável negro (%) | L190 | 69,879995 | 69,879995 | 1.83e-15 | rel ≤ 1e-06 | reproduz | 70 | igual |
| 2 | A8 | HB2 | domicílio próprio (I7), responsável branco (%) | L190 | 72,925204 | 72,925204 | 4.87e-15 | rel ≤ 1e-06 | reproduz | 73 | igual |
| 2 | A8 | HB2 | mais de 2 moradores por dormitório (I6), negro (%) | L190 | 13,928021 | 13,928021 | 1.15e-15 | rel ≤ 1e-06 | reproduz | 14 | igual |
| 2 | A8 | HB2 | mais de 2 moradores por dormitório (I6), branco (%) | L190 | 6,997481 | 6,997481 | 2.15e-14 | rel ≤ 1e-06 | reproduz | 7 | igual |
| 2 | A11 | VI2 | L1 (até fundamental): razão Negra ÷ Branca | L202 | 2,632511 | 2,632511 | 9.78e-15 | rel ≤ 1e-06 | reproduz | 2,6 | igual |
| 2 | A11 | VI2 | L2 (médio): razão Negra ÷ Branca | L202 | 2,093435 | 2,093435 | 3.75e-14 | rel ≤ 1e-06 | reproduz | 2,1 | igual |
| 2 | A11 | VI2 | L3 (superior): razão Negra ÷ Branca | L203 | 2,224129 | 2,224129 | 6.99e-15 | rel ≤ 1e-06 | reproduz | 2,2 | igual |
| 2 | A11 | VI2 | razão bruta 15–29 | L203 | 3,168784 | 3,168784 | 2.58e-14 | rel ≤ 1e-06 | reproduz | 3,2 | igual |
| 2 | A11 | VI2 | L1: taxa Negra por 100 mil por ano | L204 | 225,227618 | 225,227618 | 2.02e-15 | rel ≤ 1e-06 | reproduz | 225 | igual |
| 2 | A11 | VI2 | L3: taxa Negra por 100 mil por ano | L204 | 4,812921 | 4,812921 | 9.04e-15 | rel ≤ 1e-06 | reproduz | 4,8 | igual |
| 2 | A11 | VI2 | L1: taxa Branca por 100 mil por ano | L204 | 85,556193 | 85,556193 | 7.97e-15 | rel ≤ 1e-06 | reproduz | 86 | igual |
| 2 | A11 | VI2 | L3: taxa Branca por 100 mil por ano | L204 | 2,163958 | 2,163958 | 1.85e-15 | rel ≤ 1e-06 | reproduz | 2,2 | igual |
| 2 | A11 | VI2 | L2: taxa Negra por 100 mil por ano |  | 35,489359 | 35,489359 | 4.68e-14 | rel ≤ 1e-06 | reproduz |  |  |
| 2 | A11 | VI2 | L2: taxa Branca por 100 mil por ano |  | 16,952689 | 16,952689 | 9.22e-15 | rel ≤ 1e-06 | reproduz |  |  |
| 2 | A11 | VI2 | L1: IC 95% da razão, inferior (bootstrap da população) |  | 2,554316 | 2,553822 | 0.000194 | rel ≤ 0.001 | reproduz |  |  |
| 2 | A11 | VI2 | L2: IC 95% da razão, inferior (bootstrap da população) |  | 2,031501 | 2,031449 | 2.6e-05 | rel ≤ 0.001 | reproduz |  |  |
| 2 | A11 | VI2 | L3: IC 95% da razão, inferior (bootstrap da população) |  | 1,938094 | 1,938057 | 1.88e-05 | rel ≤ 0.001 | reproduz |  |  |
| 2 | A11 | VI2 | regra: IC inferior > 1 em cada nível, no principal e nos dois limites, sem nível suprimido | L202 | 1,000000 | 1,000000 | 0 | igual | reproduz |  |  |
| 4 | A5 | SA3 | A1 % Negra | L181 | 6,668955 | 6,668955 | 2.66e-16 | rel ≤ 1e-06 | reproduz | 7 | igual |
| 4 | A5 | SA3 | A1 % Branca | L181 | 4,665891 | 4,665891 | 1.9e-16 | rel ≤ 1e-06 | reproduz | 5 | igual |
| 4 | A5 | SA3 | A1 Δ_b (p.p.) |  | 2,003064 | 2,003064 | 0 | rel ≤ 1e-06 | reproduz |  |  |
| 4 | A5 | SA3 | A1 Δ_p idade × sexo × UF (p.p.) |  | 1,919899 | 1,919899 | 2.31e-16 | rel ≤ 1e-06 | reproduz |  |  |
| 4 | A5 | SA3 | A1 R = Δ_p ÷ Δ_b |  | 0,958481 | 0,958481 | 3.47e-16 | rel ≤ 1e-06 | reproduz |  |  |
| 4 | A5 | SA3 | A1 EP de Δ_b |  | 0,246282 | 0,246282 | 2.92e-14 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A1 EP de Δ_p |  | 0,275528 | 0,275528 | 1.29e-14 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A1 EP de R |  | 0,070286 | 0,070286 | 5.92e-16 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A1 EMD (p.p.) |  | 0,689589 | 0,689589 | 1.21e-14 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A1 q (BH, 3) |  | 0,000000 | 0,000000 | 1.09e-14 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A1 saída da regra |  | 1,000000 | 1,000000 | 0 | igual | reproduz |  |  |
| 4 | A5 | SA3 | A2 % Negra |  | 73,850255 | 73,850255 | 9.62e-16 | rel ≤ 1e-06 | reproduz |  |  |
| 4 | A5 | SA3 | A2 % Branca |  | 79,337427 | 79,337427 | 5.37e-16 | rel ≤ 1e-06 | reproduz |  |  |
| 4 | A5 | SA3 | A2 Δ_b (p.p.) | L184 | -5,487173 | -5,487173 | 4.21e-15 | rel ≤ 1e-06 | reproduz | 5,5 | igual |
| 4 | A5 | SA3 | A2 Δ_p idade × sexo × UF (p.p.) | L184 | -1,890002 | -1,890002 | 2.11e-15 | rel ≤ 1e-06 | reproduz | 1,9 | igual |
| 4 | A5 | SA3 | A2 R = Δ_p ÷ Δ_b |  | 0,344440 | 0,344440 | 9.51e-15 | rel ≤ 1e-06 | reproduz |  |  |
| 4 | A5 | SA3 | A2 EP de Δ_b |  | 0,340539 | 0,340539 | 2.58e-14 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A2 EP de Δ_p |  | 0,336031 | 0,336031 | 1.12e-14 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A2 EP de R |  | 0,044247 | 0,044247 | 6.27e-16 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A2 EMD (p.p.) |  | 0,953510 | 0,953510 | 4.77e-15 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A2 q (BH, 3) |  | 0,000000 | 0,000000 | 1.79e-13 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A2 saída da regra |  | 2,000000 | 2,000000 | 0 | igual | reproduz |  |  |
| 4 | A5 | SA3 | A3 % Negra | L182 | 18,584796 | 18,584796 | 0 | rel ≤ 1e-06 | reproduz | 19 | igual |
| 4 | A5 | SA3 | A3 % Branca | L182 | 37,137157 | 37,137157 | 3.83e-16 | rel ≤ 1e-06 | reproduz | 37 | igual |
| 4 | A5 | SA3 | A3 Δ_b (p.p.) |  | -18,552361 | -18,552361 | 3.83e-16 | rel ≤ 1e-06 | reproduz |  |  |
| 4 | A5 | SA3 | A3 Δ_p idade × sexo × UF (p.p.) | L183 | -13,853209 | -13,853209 | 1.28e-16 | rel ≤ 1e-06 | reproduz | 14 | igual |
| 4 | A5 | SA3 | A3 R = Δ_p ÷ Δ_b |  | 0,746709 | 0,746709 | 1.49e-16 | rel ≤ 1e-06 | reproduz |  |  |
| 4 | A5 | SA3 | A3 EP de Δ_b |  | 0,555900 | 0,555900 | 1.26e-14 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A3 EP de Δ_p |  | 0,480800 | 0,480800 | 6.7e-15 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A3 EP de R |  | 0,013999 | 0,013999 | 4.09e-15 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A3 EMD (p.p.) |  | 1,556519 | 1,556519 | 2.43e-15 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A3 q (BH, 3) |  | 0,000000 | 0,000000 | 7.22e-15 | rel ≤ 0.001 | reproduz |  |  |
| 4 | A5 | SA3 | A3 saída da regra |  | 1,000000 | 1,000000 | 0 | igual | reproduz |  |  |
| 1 | diag | VI1 | peso da indeterminada, universo das taxas (2ª leitura posterior) |  | 24,897598 | 24,897598 | 0 | rel ≤ 1e-06 | reproduz |  |  |
| 1 | diag | SA2 | 7+ consultas 2024, bruta, mães com idade conhecida (2ª leitura posterior) |  | 8,341800 | 8,341800 | 2.13e-16 | rel ≤ 1e-06 | reproduz |  |  |
| 1 | diag | SA2 | 7+ consultas 2015, bruta, mães com idade conhecida (2ª leitura posterior) |  | 17,797330 | 17,797330 | 7.98e-16 | rel ≤ 1e-06 | reproduz |  |  |

Valores na unidade do cálculo independente (proporções em %, razões como razão). A coluna Texto compara o número independente, arredondado com as casas do README, com o número do README no registro de proveniência; no 0,02 do HB0, que no README é um limite ("menos de 0,02%"), confere se o número independente fica abaixo.

## Divergências e segundas leituras

- SA2, 7+ consultas 2024, diferença bruta (p.p.): Hub 8,341800, independente 8,341783.
- SA2, 7+ consultas 2015, diferença bruta (p.p.): Hub 17,797330, independente 17,797407.
- VI1, peso da intenção indeterminada 2022 (%): Hub 24,897598, independente 25,076685.

**Peso da intenção indeterminada (VI1, 25%).** A leitura 8 do desenho seguiu a VI0, que define o peso sem filtro (todos os registros). O Hub publica o peso no universo das taxas da VI1 (UF válida, sexo e idade conhecidos). Recalculado nesse universo, como 2ª leitura **acrescentada depois** da comparação, o valor é 24,897598 (Hub 24,897598; diferença relativa 0). Causa: as duas fichas definem o peso em universos diferentes; não é defeito de conta. O README diz 25% nas duas leituras.

**Pré-natal, 7+ consultas, 2015, mães negras.** O denominador independente tem 1.560.335 nascidos vivos e o do Hub, 1.560.333 (+2); o de mães brancas é igual. Os extratos são iguais linha a linha (o `parquet_f6` do Hub, lido com ok do Felipe, e o DBF lido aqui, nos campos de data, município, raça, consultas, mês de início e idade da mãe). A diferença está no universo: 2 mãe(s) negra(s) com idade ignorada (`IDADEMAE` 99), que o Hub tira da bruta e das proporções, como na padronização, e a leitura 7 deixou dentro. A §13 da SA2 tira o 99 da padronização, mas não diz o universo da bruta. Só com mães de idade conhecida, como 2ª leitura acrescentada depois da comparação: 17,797330 (Hub 17,797330). O texto do README é o mesmo.

**Pré-natal, 7+ consultas, 2024, mães negras.** O denominador independente tem 1.430.930 nascidos vivos e o do Hub, 1.430.929 (+1); o de mães brancas é igual. Os extratos são iguais linha a linha (o `parquet_f6` do Hub, lido com ok do Felipe, e o DBF lido aqui, nos campos de data, município, raça, consultas, mês de início e idade da mãe). A diferença está no universo: 1 mãe(s) negra(s) com idade ignorada (`IDADEMAE` 99), que o Hub tira da bruta e das proporções, como na padronização, e a leitura 7 deixou dentro. A §13 da SA2 tira o 99 da padronização, mas não diz o universo da bruta. Só com mães de idade conhecida, como 2ª leitura acrescentada depois da comparação: 8,341800 (Hub 8,341800). O texto do README é o mesmo.

## O que isto não confere

- Os números das fichas que não estão no README (EPs não citados, séries, sensibilidades), como no §7 do desenho.
- A reprodução é independente de código, não de pessoa: quem escreveu este cálculo também executou a Fase 6.
- Os blocos 3 e 5. A frase do README sobre reprodução independente só muda com aprovação, depois de todos.
