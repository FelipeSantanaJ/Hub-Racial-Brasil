# IR5 com o S3 por região — Desvio IR5-2 (16/12/2026)

Opção (a) aprovada em 16/12/2026 ("aprovado o desvio IR5-2, pode rodar o completo"). S3a/S3b: composição racial de quem
declarou mais de R$ 1,2 mi **na própria região** (painel do IRPF, exercício 2026), "não informado" todo branco (S3a) ou
todo negro (S3b), fixa em 2022–2024. O Brasil usa o S3 nacional (Desvio IR1-6). 500 réplicas. Sensibilidade descritiva.
Composição em `ir5_s3_f1_composicao.csv`; resultados em `ir5_resultados.csv` (linhas S = S3a/S3b).

## Conferências

- Soma das regiões (com o exterior) = coleta nacional em cada raça × faixa, com a folga do arredondamento que o painel
  faz nas células pequenas (`ir5_s3_f1_conferencia.csv`).
- Validação do IR5 passa e `ir5_validacao.csv` é igual byte a byte; as 174 linhas S0–S2 de `ir5_resultados.csv` são
  iguais às de antes.

## Efeito da correção no hiato (Δ, p.p., IC 95%)

| Região | Ano | S0 | S3a | S3b |
|---|---|---:|---:|---:|
| Norte | 2022 | +25,0 [+15,3; +34,6] | +43,4 [+33,2; +53,6] | +17,9 [+8,4; +27,3] |
| Norte | 2023 | +15,6 [+6,4; +24,8] | +33,8 [+23,6; +44,0] | +8,7 [−0,2; +17,5] |
| Norte | 2024 | +17,9 [+7,8; +28,0] | +35,6 [+24,6; +46,6] | +11,1 [+1,3; +20,9] |
| Nordeste | 2022 | +24,5 [+7,3; +41,8] | +29,6 [+11,8; +47,4] | +21,1 [+4,1; +38,0] |
| Nordeste | 2023 | +32,2 [+22,9; +41,4] | +45,6 [+35,9; +55,3] | +23,2 [+14,2; +32,2] |
| Nordeste | 2024 | +29,5 [+21,2; +37,8] | +42,4 [+33,7; +51,0] | +21,0 [+12,9; +29,0] |
| Sudeste | 2022 | +47,5 [+39,0; +56,0] | +59,8 [+50,6; +69,0] | +8,5 [+1,8; +15,2] |
| Sudeste | 2023 | +60,2 [+50,2; +70,3] | +77,3 [+66,2; +88,5] | +8,8 [+1,0; +16,6] |
| Sudeste | 2024 | +45,7 [+34,4; +57,0] | +55,2 [+43,3; +67,1] | +14,4 [+4,9; +23,8] |
| Sul | 2022 | +25,5 [+13,8; +37,2] | +31,0 [+18,6; +43,4] | −19,7 [−26,8; −12,6] |
| Sul | 2023 | +41,3 [+36,5; +46,2] | +48,6 [+43,4; +53,8] | −15,5 [−19,3; −11,7] |
| Sul | 2024 | +37,8 [+31,1; +44,5] | +43,3 [+36,2; +50,3] | −7,4 [−11,8; −3,0] |
| Centro-Oeste | 2022 | +51,4 [+38,0; +64,8] | +58,6 [+47,1; +70,1] | +12,9 [+4,3; +21,6] |
| Centro-Oeste | 2023 | +43,4 [+31,8; +55,1] | +47,7 [+37,1; +58,4] | +11,9 [+2,4; +21,3] |
| Centro-Oeste | 2024 | +25,8 [+9,9; +41,7] | +30,4 [+14,8; +45,9] | +9,7 [−3,9; +23,4] |

Regra (i): em S3a o hiato aumenta nas 15 combinações. Em S3b, o IC inclui 0 no Norte em 2023 e no Centro-Oeste em 2024.
**Não previsto na regra:** em S3b o Sul muda de sinal nos três anos, isto é, a correção reduz o hiato. A 1ª frase da §11
("em todas as regiões") não vale em S3b.

## Diferença para o Brasil (Δ da região − Δ nacional, p.p.)

| Região | Ano | S0 | S3a | S3b |
|---|---|---:|---:|---:|
| Norte | 2022 | −9,7 [−22,9; +3,5] | +3,8 [−8,9; +16,4] | −0,1 [−11,8; +11,5] |
| Norte | 2023 | −41,7 [−57,2; −26,2] | −34,8 [−45,8; −23,8] | −5,9 [−15,2; +3,4] |
| Norte | 2024 | −18,6 [−33,5; −3,8] | −11,0 [−24,0; +2,0] | −4,0 [−15,7; +7,6] |
| Nordeste | 2022 | −10,1 [−24,8; +4,6] | −10,0 [−24,6; +4,5] | +3,1 [−11,3; +17,4] |
| Nordeste | 2023 | −25,1 [−40,1; −10,2] | −23,0 [−33,1; −12,9] | +8,7 [−0,6; +18,0] |
| Nordeste | 2024 | −7,0 [−20,5; +6,4] | −4,3 [−15,1; +6,5] | +5,8 [−4,1; +15,8] |
| Sudeste | 2022 | +12,8 [+4,1; +21,5] | +20,1 [+11,5; +28,8] | −9,5 [−16,7; −2,4] |
| Sudeste | 2023 | +2,9 [−7,9; +13,7] | +8,7 [+1,4; +16,1] | −5,8 [−11,4; −0,1] |
| Sudeste | 2024 | +9,1 [−0,4; +18,6] | +8,6 [+0,2; +16,9] | −0,8 [−8,0; +6,5] |
| Sul | 2022 | −9,1 [−22,1; +3,8] | −8,7 [−21,6; +4,3] | −37,7 [−46,5; −29,0] |
| Sul | 2023 | −16,0 [−30,3; −1,7] | −19,9 [−27,9; −12,0] | −30,1 [−36,0; −24,2] |
| Sul | 2024 | +1,3 [−11,7; +14,3] | −3,4 [−13,4; +6,7] | −22,6 [−30,6; −14,5] |
| Centro-Oeste | 2022 | +16,7 [+4,4; +29,0] | +18,9 [+6,2; +31,7] | −5,1 [−15,4; +5,2] |
| Centro-Oeste | 2023 | −13,9 [−26,8; −1,0] | −20,9 [−32,2; −9,5] | −2,7 [−12,5; +7,1] |
| Centro-Oeste | 2024 | −10,7 [−26,3; +4,8] | −16,3 [−31,7; −0,8] | −5,4 [−19,1; +8,2] |

Regra (ii): em 2023, Norte e Nordeste seguem abaixo do Brasil além de 10 p.p. em S3a, mas não em S3b → ressalva na 2ª
frase.

## H2: menor Δ de Sul/Sudeste − maior Δ de Norte/Nordeste (p.p.)

| Região | Ano | S0 | S3a | S3b |
|---|---|---:|---:|---:|
| Sul/Sudeste − Norte/Nordeste | 2022 | +0,6 [−15,3; +16,4] | −12,4 [−28,1; +3,3] | −40,8 [−54,8; −26,8] |
| Sul/Sudeste − Norte/Nordeste | 2023 | +9,2 [−1,5; +19,9] | +3,0 [−8,1; +14,1] | −38,8 [−48,7; −28,8] |
| Sul/Sudeste − Norte/Nordeste | 2024 | +8,3 [−2,2; +18,8] | +0,9 [−10,0; +11,8] | −28,4 [−37,4; −19,5] |

Regra (iii): em S3a, inconclusiva. Em S3b o IC exclui 0 nos três anos, mas **do lado contrário ao de H2** (efeito menor
no Sul/Sudeste); a regra não previa a direção. H2 não se sustenta em nenhum cenário com o painel.

## Leitura

- S3b é um limite, não uma estimativa: no Sul, supõe que os 51% que não informaram são todos negros, quando entre os
  que informaram os negros são 2%. Como não se sabe quem deixa de informar, o dado não permite descartar S3b nem
  escolher um ponto entre S3a e S3b.
- Limites do Desvio IR5-2: raça só no exercício 2026; corte de R$ 1,2 mi igual no país; domicílio fiscal, não residência.

## Proposta para a §11 (aprovada e aplicada em 16/12/2026)

1. "Em S0, a correção do topo aumenta o hiato racial de renda em todas as regiões, de 16 a 60 p.p., entre 2022 e 2024.
   Com a composição racial do painel do IRPF em cada região, o aumento vai de 30 a 77 p.p. se o 'não informado' for
   todo branco; se for todo negro, fica entre 8 e 23 p.p. fora do Sul (sem precisão no Norte em 2023 e no Centro-Oeste
   em 2024), e no Sul o hiato diminui."
2. "Em 2023, o aumento foi menor no Norte e no Nordeste do que no Brasil como um todo em S0 e com o painel do IRPF se o
   'não informado' for todo branco; se for todo negro, não dá para afirmar essa diferença."
3. "Não dá para dizer que o efeito é maior no Sul e no Sudeste do que no Norte e no Nordeste: em S0 a ordem vai nessa
   direção, mas sem precisão; com o painel do IRPF, ela não aparece se o 'não informado' for todo branco e se inverte se
   for todo negro, como em S2."
