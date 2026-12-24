# Revisão 5, item 8 — validação independente: resultado

*Gerado por `python -m src.auditoria.revisao5_comparar`; desenho em [revisao5_item8_desenho.md](revisao5_item8_desenho.md) (aprovado pelo Felipe em 23/12/2026).*

## Resumo

- **V1 (C1, IC sem limites):** médias, hiato % e EP de Taylor de 2012T1 e 2026T2 reproduzem a tabela do Hub (erro relativo máximo 8.3e-15).
- **Emenda V1b (declarada depois de ver a comparação):** o desenho supôs que o IC publicado usava o EP de Taylor; o código e o R8.2.0 §5 usam bootstrap de Rao–Wu com 500 réplicas. Um Rao–Wu escrito do zero, com 2000 réplicas, dá EP de D = 2,99 e IC de 2,73 a 14,43 p.p.; o Hub publica 2,7 a 14,5 (EP 3,03). A diferença cabe no erro de Monte Carlo de 500 réplicas (cerca de 3% no EP). Conclusão do C1 inalterada; o último dígito do limite superior publicado depende desse ruído.
- **V2 (D1/R8.3.1):** com as faixas de idade do Hub (V2h), os coeficientes de E0 a E8 nas duas escalas reproduzem a tabela do Hub; com as faixas que escolhi antes de ver o código (V2), a parte associada muda no máximo 0,08 p.p. A ficha diz só "faixas de 5 anos"; o Hub usa 18–24, 25–29, …, 65+. Em E8 uma coluna colinear é descartada no meu cálculo (QR com pivoteamento).
- **V3 (I1):** Censo, PNADC, diferença e correlação entre as 27 UFs reproduzem o Hub. A ficha diz 18+, mas o Censo público só traz a idade em faixas de 5 anos; o Hub e esta validação usam 20+. A primeira versão do meu código deixava entrar a categoria 99 de P0180, que não é idade; corrigida depois da comparação.
- **V4 (E3):** DP da série, médias por cor e diferença bruta Branca − Negra do 9º ano reproduzem o Hub. O número publicado (0,4 DP) é o bruto na amostra com INSE válido; em todos os alunos válidos a diferença muda na 4ª casa.
- **Origem dos dados:** V2–V4 leem os parquets extraídos pela ingestão do Hub, que só seleciona colunas (conferido em `ingestion.censo_2022` e `ingestion.externos_educacao`); os zips do IBGE e do INEP não foram lidos nesta sessão. Nada foi simulado nem substituído.

## Comparação número a número

| Alvo | Número | Hub | Independente | Erro relativo | Tolerância | Veredito | Nota |
|---|---|---:|---:|---:|---|---|---|
| V1 | média Branca 2012T1 | 3969.152634 | 3969.152634 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | média Negra 2012T1 | 2277.914261 | 2277.914261 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | hiato % 2012T1 | 74.24504082 | 74.24504082 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | EP Taylor do hiato % 2012T1 | 2.367032692 | 2.367032692 | 0.00e+00 | 0.001 | reproduz |  |
| V1 | média Branca 2026T2 | 4682.981647 | 4682.981647 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | média Negra 2026T2 | 2826.804726 | 2826.804726 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | hiato % 2026T2 | 65.66342923 | 65.66342923 | 0.00e+00 | 1e-06 | reproduz |  |
| V1 | EP Taylor do hiato % 2026T2 | 1.816270359 | 1.816270359 | 3.67e-16 | 0.001 | reproduz |  |
| V1 | queda D | 8.581611586 | 8.581611586 | 8.28e-15 | 1e-06 | reproduz |  |
| V1b | ep_D (Rao–Wu) | 3.02566404 | 2.985127914 | 1.34e-02 | 0,05 (MC) | consistente (Monte Carlo) | independente com B = 2000; Hub com 500 réplicas |
| V1b | LI_sem_limites (Rao–Wu) | 2.651419038 | 2.730868386 | 3.00e-02 | 0,05 (MC) | consistente (Monte Carlo) | independente com B = 2000; Hub com 500 réplicas |
| V1b | LS_sem_limites (Rao–Wu) | 14.51180413 | 14.43235479 | 5.47e-03 | 0,05 (MC) | consistente (Monte Carlo) | independente com B = 2000; Hub com 500 réplicas |
| V1 | ep_D se fosse Taylor (não é o publicado) | 3.02566404 | 2.983568632 | 1.39e-02 | 0,05 (MC) | consistente (Monte Carlo) | o IC publicado usa Rao–Wu (R8.2.0 §5); o desenho supôs Taylor por engano |
| V2h | PPML β Negra E0 | 0.5113478042 | 0.5113478042 | 2.17e-16 | 1e-06 | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | PPML β Negra E4 | 0.2159504868 | 0.2159504868 | 9.00e-16 | 1e-06 | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | PPML β Negra E8 | 0.1502984072 | 0.1502984072 | 2.22e-15 | 1e-06 | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | PPML % associada (E8) | 70.60740147 | 70.60740147 | 5.68e-14 p.p. | 0,05 p.p. | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | PPML não associada em % da renda (E8) | 16.21809941 | 16.21809941 | 2.85e-15 | 1e-06 | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | log-OLS β Negra E0 | 0.4272919099 | 0.4272919099 | 5.83e-14 | 1e-06 | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | log-OLS β Negra E4 | 0.1331372702 | 0.1331372702 | 5.29e-13 | 1e-06 | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | log-OLS β Negra E8 | 0.09436783217 | 0.09436783217 | 5.25e-13 | 1e-06 | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | log-OLS % associada (E8) | 77.91490314 | 77.91490314 | 1.03e-11 p.p. | 0,05 p.p. | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2h | log-OLS não associada em % da renda (E8) | 9.896390586 | 9.896390586 | 5.50e-13 | 1e-06 | reproduz | faixas de idade do Hub (18–24, 25–29, …), lidas depois da comparação |
| V2 | PPML β Negra E0 | 0.5113478042 | 0.5113478042 | 2.17e-16 | 1e-06 | reproduz | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | PPML β Negra E4 | 0.2159504868 | 0.2161744774 | 1.04e-03 | 1e-06 | investigar | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | PPML β Negra E8 | 0.1502984072 | 0.1504519939 | 1.02e-03 | 1e-06 | investigar | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | PPML % associada (E8) | 70.60740147 | 70.5773658 | 3.00e-02 p.p. | 0,05 p.p. | reproduz | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | PPML não associada em % da renda (E8) | 16.21809941 | 16.23595035 | 1.10e-03 | 1e-06 | investigar | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | log-OLS β Negra E0 | 0.4272919099 | 0.4272919099 | 5.83e-14 | 1e-06 | reproduz | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | log-OLS β Negra E4 | 0.1331372702 | 0.1337010013 | 4.23e-03 | 1e-06 | investigar | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | log-OLS β Negra E8 | 0.09436783217 | 0.09472742609 | 3.81e-03 | 1e-06 | investigar | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | log-OLS % associada (E8) | 77.91490314 | 77.83074664 | 8.42e-02 p.p. | 0,05 p.p. | investigar | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V2 | log-OLS não associada em % da renda (E8) | 9.896390586 | 9.935915766 | 3.99e-03 | 1e-06 | investigar | faixas escolhidas antes de ver o Hub (18–19, 20–24, …); a ficha não fixa as faixas |
| V3 | brasil_censo | 69.67733973 | 69.67733973 | 2.04e-16 | 1e-06 | reproduz | 20+ nas duas fontes (o Censo público só tem faixas de 5 anos; a ficha diz 18+, o Hub usa 20+) |
| V3 | brasil_pnadc | 66.35420455 | 66.35420455 | 6.42e-16 | 1e-06 | reproduz | 20+ nas duas fontes (o Censo público só tem faixas de 5 anos; a ficha diz 18+, o Hub usa 20+) |
| V3 | dif_brasil | 3.323135182 | 3.323135182 | 1.71e-14 | 1e-06 | reproduz | 20+ nas duas fontes (o Censo público só tem faixas de 5 anos; a ficha diz 18+, o Hub usa 20+) |
| V3 | pearson | 0.5855030894 | 0.5855030894 | 1.90e-16 | 1e-06 | reproduz | 20+ nas duas fontes (o Censo público só tem faixas de 5 anos; a ficha diz 18+, o Hub usa 20+) |
| V3 | hiato por UF (27 UFs × 2 fontes), pior caso | i1_censo_pnadc | UF 22, PNADC 2022T3 | 2.68e-15 | 1e-06 | reproduz |  |
| V4 | LP DP da série | 51.47111512 | 51.47111512 | 0.00e+00 | 1e-06 | reproduz |  |
| V4 | LP média Branca | 273.6964067 | 273.6964067 | 0.00e+00 | 1e-06 | reproduz |  |
| V4 | LP média Preta | 242.9561153 | 242.9561153 | 0.00e+00 | 1e-06 | reproduz |  |
| V4 | LP média Parda | 254.5428843 | 254.5428843 | 0.00e+00 | 1e-06 | reproduz |  |
| V4 | LP Branca − Negra bruto (pontos) | 21.80501442 | 21.80501442 | 3.42e-15 | 1e-06 | reproduz | amostra com INSE válido, a do número publicado |
| V4 | LP Branca − Negra bruto (DP) | 0.4236359435 | 0.4236359435 | 3.41e-15 | 1e-06 | reproduz | amostra com INSE válido, a do número publicado |
| V4 | MT DP da série | 53.06603552 | 53.06603552 | 0.00e+00 | 1e-06 | reproduz |  |
| V4 | MT média Branca | 271.9432885 | 271.9432885 | 0.00e+00 | 1e-06 | reproduz |  |
| V4 | MT média Preta | 240.8688794 | 240.8688794 | 0.00e+00 | 1e-06 | reproduz |  |
| V4 | MT média Parda | 252.7656944 | 252.7656944 | 0.00e+00 | 1e-06 | reproduz |  |
| V4 | MT Branca − Negra bruto (pontos) | 21.85647332 | 21.85647332 | 7.64e-15 | 1e-06 | reproduz | amostra com INSE válido, a do número publicado |
| V4 | MT Branca − Negra bruto (DP) | 0.4118731144 | 0.4118731144 | 7.68e-15 | 1e-06 | reproduz | amostra com INSE válido, a do número publicado |

## Mudanças feitas depois de ver a comparação

- V1b (bootstrap de Rao–Wu) acrescentado: o IC publicado não usa Taylor.
- V2h acrescentado com as faixas de idade do Hub; V2 (faixas minhas) mantido como estava.
- V3: categoria 99 de P0180 excluída (erro meu).
- V4: diferença na amostra com INSE válido acrescentada (a do número publicado); a de todos os alunos fica no JSON.
- PPML: meio-passo pela verossimilhança e descarte de colunas colineares; critério |Δβ|∞ < 1e-12, aceite até 1e-9 se o passo parar de cair (último passo de cada ajuste no JSON).

**Achados para as fichas (não corrigidos aqui):** a ficha I1 §4 diz 18+, mas o cálculo usa 20+; a ficha D1 §3 não fixa os limites das faixas de idade (o código usa 18–24, …, 65+). Nenhum resultado do Hub foi alterado.
