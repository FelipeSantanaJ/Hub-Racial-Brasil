# Fase 5 — qualidade do campo cor/raça (antes de qualquer resultado)

Gerado por `src/auditoria/r8_f5_qualidade_raca.py`. Só completude; nenhuma taxa por raça.

## Censo Escolar (matrículas da Educação Básica, por escola)

| Ano | Escolas | Matrículas | % sem declaração | % escolas 100% sem declaração | % escolas em que as categorias somam o total |
|---|---|---|---|---|---|
| 2019 | 180.610 | 47.874.246 | 27,78 | 0,87 | 100,00 |
| 2020 | 179.533 | 47.295.294 | 27,40 | 1,13 | 100,00 |
| 2021 | 178.370 | 46.668.401 | 27,75 | 1,15 | 100,00 |
| 2022 | 178.346 | 47.382.074 | 27,53 | 1,13 | 100,00 |
| 2023 | 178.476 | 47.304.632 | 25,52 | 0,97 | 100,00 |
| 2024 | 179.286 | 47.088.922 | 19,06 | 0,54 | 100,00 |

Por rede (% sem declaração):

| Ano | federal | estadual | municipal | privada |
|---|---|---|---|---|
| 2019 | 28,37 | 25,86 | 26,93 | 33,11 |
| 2020 | 24,85 | 25,17 | 27,17 | 31,99 |
| 2021 | 22,87 | 25,04 | 28,10 | 31,98 |
| 2022 | 21,77 | 23,99 | 28,02 | 32,30 |
| 2023 | 18,33 | 21,61 | 25,54 | 31,63 |
| 2024 | 17,71 | 15,82 | 16,87 | 29,20 |

Filtros do EF3 (B), % das escolas com matrícula que passam (≥ 50% declaradas = principal; ≥ 80% = sensibilidade):

| Ano | Rede | ≥ 50% | ≥ 80% |
|---|---|---|---|
| 2019 | todas | 77,06 | 50,81 |
| 2019 | estadual | 84,04 | 56,16 |
| 2019 | federal | 90,26 | 39,97 |
| 2019 | municipal | 75,59 | 51,97 |
| 2019 | privada | 75,60 | 44,07 |
| 2020 | todas | 77,03 | 51,49 |
| 2020 | estadual | 84,58 | 58,09 |
| 2020 | federal | 93,14 | 45,14 |
| 2020 | municipal | 74,59 | 51,87 |
| 2020 | privada | 77,66 | 45,81 |
| 2021 | todas | 76,75 | 50,59 |
| 2021 | estadual | 84,97 | 59,21 |
| 2021 | federal | 93,53 | 50,72 |
| 2021 | municipal | 73,64 | 50,20 |
| 2021 | privada | 78,69 | 45,30 |
| 2022 | todas | 76,55 | 50,74 |
| 2022 | estadual | 85,92 | 60,43 |
| 2022 | federal | 94,00 | 53,86 |
| 2022 | municipal | 73,24 | 50,35 |
| 2022 | privada | 78,16 | 44,71 |
| 2023 | todas | 78,66 | 54,49 |
| 2023 | estadual | 87,65 | 64,12 |
| 2023 | federal | 94,48 | 62,75 |
| 2023 | municipal | 76,13 | 55,33 |
| 2023 | privada | 78,49 | 45,36 |
| 2024 | todas | 85,53 | 65,22 |
| 2024 | estadual | 92,01 | 73,83 |
| 2024 | federal | 95,34 | 65,11 |
| 2024 | municipal | 85,36 | 69,29 |
| 2024 | privada | 81,33 | 49,02 |

2024 por UF: % sem declaração de 5,92% (RO) a 34,04% (PA); tabela completa no CSV. (O limiar de 10% por UF-ano é regra do EF5 para SIM/SINASC, não se aplica aqui.)

## SIM (óbitos de residentes)

| Ano | Brasil, todas (%) | Brasil, 15-29 (%) | UFs > 10% (15-29) |
|---|---|---|---|
| 2015 | 4,50 | 4,26 | 1 de 27: 23 |
| 2016 | 3,98 | 3,30 | 1 de 27: 23 |
| 2017 | 3,10 | 1,90 | 0 de 27 |
| 2018 | 2,83 | 2,01 | 1 de 27: 27 |
| 2019 | 2,55 | 1,70 | 0 de 27 |
| 2020 | 2,61 | 1,80 | 1 de 27: 32 |
| 2021 | 2,31 | 1,59 | 0 de 27 |
| 2022 | 1,87 | 1,24 | 0 de 27 |
| 2023 | 1,58 | 1,10 | 0 de 27 |
| 2024 | 1,33 | 1,01 | 0 de 27 |

Regra do EF5 (2022): 0 de 27 UFs acima de 10%; abaixo de 1/3 (avaliável).

## SINASC (raça da mãe)

| Ano | Brasil, todas (%) | Brasil, mae 15-19 (%) | UFs > 10% (mae 15-19) |
|---|---|---|---|
| 2015 | 5,13 | 5,01 | 4 de 27: 12, 23, 52, 53 |
| 2016 | 4,72 | 4,69 | 5 de 27: 11, 23, 24, 52, 53 |
| 2017 | 4,22 | 4,20 | 4 de 27: 11, 23, 52, 53 |
| 2018 | 3,62 | 3,62 | 2 de 27: 23, 53 |
| 2019 | 3,50 | 3,55 | 3 de 27: 23, 27, 53 |
| 2020 | 3,36 | 3,46 | 2 de 27: 23, 53 |
| 2021 | 3,33 | 3,49 | 3 de 27: 23, 25, 53 |
| 2022 | 2,60 | 2,63 | 2 de 27: 23, 53 |
| 2023 | 2,07 | 2,21 | 1 de 27: 23 |
| 2024 | 1,91 | 1,96 | 0 de 27 |

Regra do EF5 (2022): 2 de 27 UFs acima de 10%; abaixo de 1/3 (avaliável).

## PNADC (V2010 = 9 ou ausente)

| Módulo | Ano | Pessoas | % ignorado |
|---|---|---|---|
| trimestre2 | 2016 | 570.653 | 0,008 |
| trimestre2 | 2017 | 568.313 | 0,008 |
| trimestre2 | 2018 | 556.186 | 0,009 |
| trimestre2 | 2019 | 551.348 | 0,007 |
| trimestre2 | 2022 | 482.118 | 0,015 |
| trimestre2 | 2023 | 474.575 | 0,010 |
| trimestre2 | 2024 | 479.986 | 0,006 |
| trimestre2 | 2025 | 475.590 | 0,010 |
| visita5 | 2016 | 447.334 | 0,003 |
| visita5 | 2017 | 445.385 | 0,004 |
| visita5 | 2018 | 438.591 | 0,003 |
| visita5 | 2019 | 433.535 | 0,006 |
| visita5 | 2022 | 380.928 | 0,008 |
| visita5 | 2023 | 377.794 | 0,008 |
| visita5 | 2024 | 381.581 | 0,003 |
| visita5 | 2025 | 373.974 | 0,006 |
