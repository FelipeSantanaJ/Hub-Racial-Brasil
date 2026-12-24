# Fase 6, F3: validação independente dos números de saúde, moradia e violência

<!-- Gerado por `python -m src.auditoria.fase6_f3_comparar`; não editar à mão. -->

Desenho, regras de independência, tolerâncias e leituras fixadas antes de rodar: [fase6_f3_desenho.md](fase6_f3_desenho.md) (§2, §5 e §10). Blocos feitos até aqui: 1 e 1b (DATASUS e população). Os blocos 2 (Censo), 3 (PNADC Visita 1), 4 (PNS) e 5 (POF) ainda não foram feitos.

## Resumo

- Bloco 1: **35 de 38** itens dentro da tolerância; o texto do README sai igual em **35 de 35** números. Os 3 de fora têm causa achada: as fichas não fixam o universo (seção Divergências); nas segundas leituras, acrescentadas depois da comparação, 3 de 3 reproduzem.
- Cobertura das 25 linhas do README dos estudos SA0, VI0, SA1, SA2, VI1 e VI2: 56 números; 35 conferidos aqui, 12 constantes do texto (15, 29, 1, 7, 95, 100; leitura 11; o 7 entrou depois da 1ª rodada) e 9 da VI2 por escolaridade, que dependem da população do Censo (bloco 2). Nenhum número sem destino.
- Nenhum resultado do Hub foi mudado.

## Entrada

- 7 `.dbc` (SIM 2022–2024; SINASC 2015 e 2022–2024): SHA-256 conferido contra `datasus/_downloads.csv` (`fase6_f3_dbc.py`); descompressão por `pyreaddbc.dbc2dbf` no venv separado; DBF lido por código próprio. Número de registros igual ao do `_downloads.csv` nos 7: sim.
- SIDRA 9606: consulta nova à API (feita); 7056 valores, iguais ao JSON guardado pelo Hub: sim (0 diferentes).
- UFs fora pela regra dos 10% (calculadas aqui, leitura 4), recortes usados: materno 2022: 12.0 14.0 32.0; materno 2024: 11.0; sinasc_mae 2015: 12.0 23.0 52.0 53.0; sinasc_mae 2022: 23.0; sinasc_mae 2023: 23.0; sinasc_mae 2024: 23.0; todas 2022: 32.0; y35 2022: 21.0; y35 2024: 22.0. Conferem com as fichas (ES fora em todas as causas em 2022; MA e PI no Y35).

## Itens

| Alvo | Estudo | Item | Linha | Hub | Independente | Dif. | Tolerância | Veredito | README | Texto |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | SA0 | máximo da % sem cor, grupos de causa e nascidos vivos, 2022 | L166 | 2,595942 | 2,595942 | 0 | rel ≤ 1e-06 | reproduz | 2,6 | igual |
| A1 | SA0 | % sem cor, óbitos de menores de 1 ano, 2022 | L167 | 6,079301 | 6,079301 | 0 | rel ≤ 1e-06 | reproduz | 6,1 | igual |
| A2 | VI0 | % de homicídios sem cor, 2022 | L171 | 1,441531 | 1,441531 | 1.54e-16 | rel ≤ 1e-06 | reproduz | 1,4 | igual |
| A3 | SA1 | externas: R_as Negra ÷ Branca | L172 | 1,304730 | 1,304730 | 0 | rel ≤ 1e-06 | reproduz | 30 | igual |
| A3 | SA1 | externas: R_asu Negra ÷ Branca | L172 | 1,267873 | 1,267873 | 0 | rel ≤ 1e-06 | reproduz | 27 | igual |
| A3 | SA1 | externas: R_as Parda ÷ Branca | L173 | 1,437140 | 1,437140 | 1.55e-16 | rel ≤ 1e-06 | reproduz | 44 | igual |
| A3 | SA1 | por UF, todas as causas: menor R_as publicável | L174 | 0,537865 | 0,537865 | 0 | rel ≤ 1e-06 | reproduz | 0,54 | igual |
| A3 | SA1 | por UF, todas as causas: maior R_as publicável | L174 | 1,656492 | 1,656492 | 1.34e-16 | rel ≤ 1e-06 | reproduz | 1,66 | igual |
| A3 | SA1 | regra: < 1 em todas do Sul e Sudeste, > 1 em todas do Nordeste | L174 | 1,000000 | 1,000000 | 0 | igual | reproduz |  |  |
| A4 | SA2 | 7+ consultas 2024, mães negras (%) | L175 | 76,626234 | 76,626250 | 2.13e-07 | rel ≤ 1e-06 | reproduz | 77 | igual |
| A4 | SA2 | 7+ consultas 2024, mães brancas (%) | L175 | 84,968033 | 84,968033 | 0 | rel ≤ 1e-06 | reproduz | 85 | igual |
| A4 | SA2 | 7+ consultas 2024, diferença bruta (p.p.) | L176 | 8,341800 | 8,341783 | 1.96e-06 | rel ≤ 1e-06 | investigar | 8,3 | igual |
| A4 | SA2 | 7+ consultas 2024, diferença padronizada UF × idade (p.p.) | L176 | 4,285645 | 4,285645 | 1.87e-15 | rel ≤ 1e-06 | reproduz | 4,3 | igual |
| A4 | SA2 | 7+ consultas 2015, diferença bruta (p.p.) | L176 | 17,797330 | 17,797407 | 4.35e-06 | rel ≤ 1e-06 | investigar | 18 | igual |
| A4 | SA2 | 1º trimestre 2024, mães negras (%) | L177 | 83,440413 | 83,440425 | 1.41e-07 | rel ≤ 1e-06 | reproduz | 83 | igual |
| A4 | SA2 | 1º trimestre 2024, mães brancas (%) | L177 | 89,474123 | 89,474123 | 0 | rel ≤ 1e-06 | reproduz | 89 | igual |
| A4 | SA2 | 1º trimestre 2024, diferença padronizada (p.p.) | L178 | 4,035635 | 4,035635 | 4.4e-16 | rel ≤ 1e-06 | reproduz | 4,0 | igual |
| A4 | SA2 | RMM 2022–24, Negra ÷ Branca | L179 | 1,156299 | 1,156299 | 3.84e-16 | rel ≤ 1e-06 | reproduz | 16 | igual |
| A4 | SA2 | RMM 2022–24, Preta ÷ Branca | L180 | 1,783159 | 1,783159 | 0 | rel ≤ 1e-06 | reproduz | 78 | igual |
| A4 | SA2 | regra: RMM Negra ÷ Branca < 1 no Norte e no Nordeste | L180 | 1,000000 | 1,000000 | 0 | igual | reproduz |  |  |
| A10 | VI1 | homicídio 2022: R_as | L193 | 2,504143 | 2,504143 | 5.32e-16 | rel ≤ 1e-06 | reproduz | 2,5 | igual |
| A10 | VI1 | homicídio 2022: R_asu | L194 | 2,179838 | 2,179838 | 0 | rel ≤ 1e-06 | reproduz | 2,18 | igual |
| A10 | VI1 | homicídio 2022: IC 95% da R_asu, inferior | L194 | 2,126839 | 2,126839 | 0 | rel ≤ 0.001 | reproduz | 2,13 | igual |
| A10 | VI1 | homicídio 2022: IC 95% da R_asu, superior | L194 | 2,234157 | 2,234157 | 0 | rel ≤ 0.001 | reproduz | 2,23 | igual |
| A10 | VI1 | homicídio 2022: EP de ln R_asu |  | 0,012558 | 0,012558 | 4.7e-15 | rel ≤ 0.001 | reproduz |  |  |
| A10 | VI1 | homicídio 2022: limite R_asu com Y10–Y34 | L195 | 1,886212 | 1,886212 | 1.18e-16 | rel ≤ 1e-06 | reproduz | 1,9 | igual |
| A10 | VI1 | homicídio 2022: % sem cor (universo das taxas) | L195 | 1,092980 | 1,092980 | 0 | rel ≤ 1e-06 | reproduz | 1,1 | igual |
| A10 | VI1 | peso da intenção indeterminada 2022 (%) | L196 | 24,897598 | 25,076685 | 0.00719 | rel ≤ 1e-06 | investigar | 25 | igual |
| A10 | VI1 | 15–29: R_as | L197 | 3,035375 | 3,035375 | 2.93e-16 | rel ≤ 1e-06 | reproduz | 3,0 | igual |
| A10 | VI1 | 15–29: R_asu | L197 | 2,562954 | 2,562954 | 1.73e-16 | rel ≤ 1e-06 | reproduz | 2,6 | igual |
| A10 | VI1 | 15–29: limite R_asu com Y10–Y34 | L198 | 2,450305 | 2,450305 | 0 | rel ≤ 1e-06 | reproduz | 2,5 | igual |
| A10 | VI1 | 15–29: % sem cor | L198 | 0,975418 | 0,975418 | 0 | rel ≤ 1e-06 | reproduz | 1,0 | igual |
| A10 | VI1 | homicídio 2022: R_as Parda ÷ Branca | L198 | 2,771922 | 2,771922 | 1.6e-16 | rel ≤ 1e-06 | reproduz | 2,8 | igual |
| A10 | VI1 | homicídio 2022: R_as Preta ÷ Branca | L198 | 1,435499 | 1,435499 | 4.64e-16 | rel ≤ 1e-06 | reproduz | 1,4 | igual |
| A10 | VI1 | Y35 2022–24: taxa anual por 100 mil, Negra | L199 | 1,747012 | 1,747012 | 0 | rel ≤ 1e-06 | reproduz | 1,75 | igual |
| A10 | VI1 | Y35 2022–24: taxa anual por 100 mil, Branca | L199 | 0,533179 | 0,533179 | 0 | rel ≤ 1e-06 | reproduz | 0,53 | igual |
| A10 | VI1 | Y35 2022–24: razão bruta | L200 | 3,276596 | 3,276596 | 1.36e-16 | rel ≤ 1e-06 | reproduz | 3,3 | igual |
| A11 | VI2 | % sem escolaridade, homicídios 15–29, 2022–24 | L203 | 13,667932 | 13,667932 | 0 | rel ≤ 1e-06 | reproduz | 14 | igual |
| diag | VI1 | peso da indeterminada, universo das taxas (2ª leitura posterior) |  | 24,897598 | 24,897598 | 0 | rel ≤ 1e-06 | reproduz |  |  |
| diag | SA2 | 7+ consultas 2024, bruta, mães com idade conhecida (2ª leitura posterior) |  | 8,341800 | 8,341800 | 2.13e-16 | rel ≤ 1e-06 | reproduz |  |  |
| diag | SA2 | 7+ consultas 2015, bruta, mães com idade conhecida (2ª leitura posterior) |  | 17,797330 | 17,797330 | 7.98e-16 | rel ≤ 1e-06 | reproduz |  |  |

Valores na unidade do cálculo independente (proporções em %, razões como razão). A coluna Texto compara o número independente, arredondado com as casas do README, com o número do README no registro de proveniência.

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
- Os blocos 2 a 5. A frase do README sobre reprodução independente só muda com aprovação, depois de todos.
