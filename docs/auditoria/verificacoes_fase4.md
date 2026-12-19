# Verificações — Fase 4 do Rumo ao 8

Regra 3 do mestre. Gerado por `src/auditoria/r8_f4_relatorio.py` a partir de `r8_f4_verif.csv`; segundo cálculo em
`src/auditoria/r8_f4_verif.py` (regressões refeitas no `statsmodels` com dummies montadas pelo pandas, DuckDB direto do
microdado, CDF bivariada contra simulação, função de influência contra bootstrap), sem importar o código das análises.
Resultado: **162 de 162 ok**.

Tolerâncias: pontuais 1e-9; EP entre implementações da mesma fórmula 1e-6; EP por bootstrap contra função de
influência 10% (relativa); curva de poder e retrodesign contra simulação de 10⁶ (0,005–0,01 absoluta); DP do EMD por
fórmula AR(1) contra simulação 25% (relativa). Tolerâncias fixadas nas fichas antes de rodar. Em itens "máx. dif.",
publicado e independente trazem o valor de referência e a coluna Dif. traz a maior diferença do conjunto.


### R8.4.1 (70 de 70 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| δ_k Y1 (statsmodels; máx. \|dif\| em 14 anos) | 0.0000000000 | 0.0000000000 | 1.4e-12 | 1e-09 (absoluta) | ok |
| EP CR1 δ_k Y1 (statsmodels; máx. dif. relativa) | 0.0000000000 | 0.0000000000 | 1.7e-14 | 1e-06 (absoluta) | ok |
| θ Y1 base média 2009–2011 2016–2019 | 4.8853597240 | 4.8853597240 | 8.4e-14 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1 base média 2009–2011 2016–2019 | 3.1909920408 | 3.1909920408 | 9.7e-16 | 1e-06 (relativa) | ok |
| θ Y1 base 2012 2016–2019 | 9.0367330557 | 9.0367330557 | 1.1e-12 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1 base 2012 2016–2019 | 3.2494019688 | 3.2494019688 | 1.7e-14 | 1e-06 (relativa) | ok |
| θ Y1 base 2011 2016–2019 | 6.1853179338 | 6.1853179338 | 2.8e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1 base 2011 2016–2019 | 3.1437646101 | 3.1437646101 | 4.8e-15 | 1e-06 (relativa) | ok |
| δ_k Y1b (statsmodels; máx. \|dif\| em 14 anos) | 0.0000000000 | 0.0000000000 | 6.9e-13 | 1e-09 (absoluta) | ok |
| EP CR1 δ_k Y1b (statsmodels; máx. dif. relativa) | 0.0000000000 | 0.0000000000 | 8.4e-15 | 1e-06 (absoluta) | ok |
| θ Y1b base média 2009–2011 2013–2015 | 1.3725895224 | 1.3725895224 | 1.2e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1b base média 2009–2011 2013–2015 | 9.5625555010 | 9.5625555010 | 2.0e-15 | 1e-06 (relativa) | ok |
| θ Y1b base média 2009–2011 2016–2019 | -3.4395217054 | -3.4395217054 | 8.9e-15 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1b base média 2009–2011 2016–2019 | 7.9902088496 | 7.9902088496 | 3.3e-16 | 1e-06 (relativa) | ok |
| θ Y1b base média 2009–2011 2020–2023 | -8.8027857260 | -8.8027857260 | 6.0e-14 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1b base média 2009–2011 2020–2023 | 8.4143794231 | 8.4143794231 | 0.0e+00 | 1e-06 (relativa) | ok |
| θ Y1b base 2012 2016–2019 | -5.0176468130 | -5.0176468130 | 1.8e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1b base 2012 2016–2019 | 8.3311886077 | 8.3311886077 | 6.4e-15 | 1e-06 (relativa) | ok |
| θ Y1b base 2011 2016–2019 | -1.1713304668 | -1.1713304668 | 4.4e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1b base 2011 2016–2019 | 8.0107786557 | 8.0107786557 | 4.4e-16 | 1e-06 (relativa) | ok |
| δ_k Y1c (statsmodels; máx. \|dif\| em 14 anos) | 0.0000000000 | 0.0000000000 | 3.7e-13 | 1e-09 (absoluta) | ok |
| EP CR1 δ_k Y1c (statsmodels; máx. dif. relativa) | 0.0000000000 | 0.0000000000 | 6.7e-15 | 1e-06 (absoluta) | ok |
| θ Y1c base média 2009–2011 2013–2015 | 7.8027081393 | 7.8027081393 | 6.4e-14 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1c base média 2009–2011 2013–2015 | 5.1911918967 | 5.1911918967 | 1.4e-15 | 1e-06 (relativa) | ok |
| θ Y1c base média 2009–2011 2016–2019 | 14.6323147708 | 14.6323147708 | 1.9e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1c base média 2009–2011 2016–2019 | 5.2197719517 | 5.2197719517 | 1.0e-15 | 1e-06 (relativa) | ok |
| θ Y1c base média 2009–2011 2020–2023 | 3.7363927065 | 3.7363927065 | 8.8e-14 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1c base média 2009–2011 2020–2023 | 6.0040535283 | 6.0040535283 | 1.5e-16 | 1e-06 (relativa) | ok |
| θ Y1c base 2012 2016–2019 | 17.4645383232 | 17.4645383232 | 2.3e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1c base 2012 2016–2019 | 4.1905477855 | 4.1905477855 | 8.5e-16 | 1e-06 (relativa) | ok |
| θ Y1c base 2011 2016–2019 | 16.1976503618 | 16.1976503618 | 1.8e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y1c base 2011 2016–2019 | 5.6785846537 | 5.6785846537 | 4.7e-16 | 1e-06 (relativa) | ok |
| δ_k Y2 (statsmodels; máx. \|dif\| em 14 anos) | 0.0000000000 | 0.0000000000 | 1.4e-12 | 1e-09 (absoluta) | ok |
| EP CR1 δ_k Y2 (statsmodels; máx. dif. relativa) | 0.0000000000 | 0.0000000000 | 7.1e-15 | 1e-06 (absoluta) | ok |
| θ Y2 base média 2009–2011 2016–2019 | 21.7890906407 | 21.7890906407 | 8.2e-14 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y2 base média 2009–2011 2016–2019 | 11.2373852604 | 11.2373852604 | 0.0e+00 | 1e-06 (relativa) | ok |
| θ Y2 base 2012 2016–2019 | 17.0904329537 | 17.0904329537 | 6.0e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y2 base 2012 2016–2019 | 11.1809136050 | 11.1809136050 | 1.6e-15 | 1e-06 (relativa) | ok |
| θ Y2 base 2011 2016–2019 | 12.8321700970 | 12.8321700970 | 1.3e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y2 base 2011 2016–2019 | 13.1314938032 | 13.1314938032 | 1.2e-15 | 1e-06 (relativa) | ok |
| δ_k Y3 (statsmodels; máx. \|dif\| em 14 anos) | 0.0000000000 | 0.0000000000 | 6.6e-13 | 1e-09 (absoluta) | ok |
| EP CR1 δ_k Y3 (statsmodels; máx. dif. relativa) | 0.0000000000 | 0.0000000000 | 5.4e-15 | 1e-06 (absoluta) | ok |
| θ Y3 base média 2009–2011 2016–2019 | -18.0718364762 | -18.0718364762 | 1.2e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y3 base média 2009–2011 2016–2019 | 10.6483042546 | 10.6483042546 | 6.7e-16 | 1e-06 (relativa) | ok |
| θ Y3 base 2012 2016–2019 | -22.4821851362 | -22.4821851362 | 3.8e-13 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y3 base 2012 2016–2019 | 9.2653583022 | 9.2653583022 | 1.9e-15 | 1e-06 (relativa) | ok |
| θ Y3 base 2011 2016–2019 | -17.3689808285 | -17.3689808285 | 7.1e-14 | 1e-09 (absoluta) | ok |
| EP CR1 θ Y3 base 2011 2016–2019 | 11.7711359562 | 11.7711359562 | 9.1e-16 | 1e-06 (relativa) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base média 2009–2011 2013–2015 | 0.0000000000 | 0.0000000000 | 9.8e-15 | 1e-09 (absoluta) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base média 2009–2011 2016–2019 | 0.0000000000 | 0.0000000000 | 0.0e+00 | 1e-09 (absoluta) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base média 2009–2011 2020–2023 | -0.0000000000 | 0.0000000000 | 7.1e-15 | 1e-09 (absoluta) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base 2012 2013–2015 | 0.0000000000 | 0.0000000000 | 3.6e-15 | 1e-09 (absoluta) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base 2012 2016–2019 | -0.0000000000 | 0.0000000000 | 7.1e-15 | 1e-09 (absoluta) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base 2012 2020–2023 | -0.0000000000 | 0.0000000000 | 7.1e-15 | 1e-09 (absoluta) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base 2011 2013–2015 | 0.0000000000 | 0.0000000000 | 1.8e-14 | 1e-09 (absoluta) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base 2011 2016–2019 | 0.0000000000 | 0.0000000000 | 3.6e-15 | 1e-09 (absoluta) | ok |
| identidade θ_Y1b − θ_Y1c − θ_Y3 = 0 (statsmodels) base 2011 2020–2023 | 0.0000000000 | 0.0000000000 | 3.6e-15 | 1e-09 (absoluta) | ok |
| pesos lineares: a'Y1b = θ_Y1b base média 2009–2011 | -3.4395217054 | -3.4395217054 | 2.9e-14 | 1e-09 (absoluta) | ok |
| pesos lineares: a'Y1c = θ_Y1c base média 2009–2011 | 14.6323147708 | 14.6323147708 | 4.8e-14 | 1e-09 (absoluta) | ok |
| pesos lineares: a'Y1b = θ_Y1b base 2012 | -5.0176468130 | -5.0176468130 | 1.3e-12 | 1e-09 (absoluta) | ok |
| pesos lineares: a'Y1c = θ_Y1c base 2012 | 17.4645383232 | 17.4645383232 | 7.1e-13 | 1e-09 (absoluta) | ok |
| pesos lineares: a'Y1b = θ_Y1b base 2011 | -1.1713304668 | -1.1713304668 | 7.4e-14 | 1e-09 (absoluta) | ok |
| pesos lineares: a'Y1c = θ_Y1c base 2011 | 16.1976503618 | 16.1976503618 | 1.4e-13 | 1e-09 (absoluta) | ok |
| curva de poder P_A: CDF bivariada × simulação 10⁶ (máx. \|dif\| em 36 pontos) | 0.0007034891 | 0.0000000000 | 7.0e-04 | 0.005 (absoluta) | ok |
| curva de poder P_B: CDF bivariada × simulação 10⁶ (máx. \|dif\| em 36 pontos) | 0.0002900617 | 0.0000000000 | 2.9e-04 | 0.005 (absoluta) | ok |
| curva de poder P_C: CDF bivariada × simulação 10⁶ (máx. \|dif\| em 36 pontos) | 0.0006912206 | 0.0000000000 | 6.9e-04 | 0.005 (absoluta) | ok |
| retrodesign M: integral × simulação 10⁶ (máx. dif. relativa) | 0.0008328486 | 0.0000000000 | 8.3e-04 | 0.01 (absoluta) | ok |
| retrodesign poder: fórmula × simulação 10⁶ (máx. \|dif\|) | 0.0010073605 | 0.0000000000 | 1.0e-03 | 0.005 (absoluta) | ok |
| g1_cotas_federais × auditoria: estimativa (45 linhas; consistência, não independente) | 0.0000000000 | 0.0000000000 | 3.6e-15 | 1e-09 (absoluta) | ok |
| g1_cotas_federais × auditoria: ep (consistência, não independente) | 0.0000000000 | 0.0000000000 | 1.8e-15 | 1e-09 (absoluta) | ok |

### R8.4.4 (10 de 10 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| ATT(g, t) Y1 co-principal: 2×2 empilhado com EF (statsmodels; 209 células; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 4.0e-13 | 1e-09 (absoluta) | ok |
| agregado pós Y1: ponto (reescrita) | 9.6250496732 | 9.6250496732 | 1.8e-15 | 1e-09 (absoluta) | ok |
| EP agregado pós Y1: bootstrap × função de influência | 2.3033050291 | 2.2423919669 | 2.7e-02 | 0.1 (relativa) | ok |
| ATT(g, t) Y1b co-principal: 2×2 empilhado com EF (statsmodels; 210 células; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 3.3e-13 | 1e-09 (absoluta) | ok |
| agregado pós Y1b: ponto (reescrita) | -5.9453496368 | -5.9453496368 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EP agregado pós Y1b: bootstrap × função de influência | 4.3653854491 | 4.2297526028 | 3.2e-02 | 0.1 (relativa) | ok |
| ATT(g, t) Y1c co-principal: 2×2 empilhado com EF (statsmodels; 210 células; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 1.5e-13 | 1e-09 (absoluta) | ok |
| agregado pós Y1c: ponto (reescrita) | 15.9656493961 | 15.9656493961 | 3.6e-15 | 1e-09 (absoluta) | ok |
| EP agregado pós Y1c: bootstrap × função de influência | 3.6917020590 | 3.6921483747 | 1.2e-04 | 0.1 (relativa) | ok |
| ATT(g, t) Y3 co-principal: 2×2 empilhado com EF (statsmodels; 210 células; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 2.9e-13 | 1e-09 (absoluta) | ok |

### R8.4.6 (41 de 41 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| nº de tratadas (DuckDB) | 73.0000000000 | 73.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| dY1 por instituição (DuckDB; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 1.4e-14 | 1e-09 (absoluta) | ok |
| dY1: faltantes iguais (DuckDB) | 0.0000000000 | 0.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| dY1b por instituição (DuckDB; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 1.4e-14 | 1e-09 (absoluta) | ok |
| dY1b: faltantes iguais (DuckDB) | 0.0000000000 | 0.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| dY3 por instituição (DuckDB; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 2.8e-14 | 1e-09 (absoluta) | ok |
| dY3: faltantes iguais (DuckDB) | 0.0000000000 | 0.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| S por instituição (DuckDB; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 3.6e-15 | 1e-09 (absoluta) | ok |
| S: faltantes iguais (DuckDB) | 0.0000000000 | 0.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| β M1 dY1 dY3 com pesos | -0.8301700333 | -0.8301700333 | 2.2e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M1 dY1 dY3 com pesos | 0.7800103815 | 0.7800103815 | 4.3e-16 | 1e-06 (relativa) | ok |
| β M2 dY1 S com pesos | 4.1900560688 | 4.1900560688 | 3.6e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M2 dY1 S com pesos | 2.5263805838 | 2.5263805838 | 1.1e-15 | 1e-06 (relativa) | ok |
| β M3 dY1 dY3 com pesos | -0.5610065681 | -0.5610065681 | 2.3e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M3 dY1 dY3 com pesos | 0.6422067523 | 0.6422067523 | 1.6e-15 | 1e-06 (relativa) | ok |
| β M3 dY1 S com pesos | 3.6726619010 | 3.6726619010 | 7.5e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M3 dY1 S com pesos | 2.1489821329 | 2.1489821329 | 8.3e-16 | 1e-06 (relativa) | ok |
| β M1 dY1 dY3 sem pesos | -0.6926488205 | -0.6926488205 | 1.8e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M1 dY1 dY3 sem pesos | 0.5146122432 | 0.5146122432 | 2.4e-15 | 1e-06 (relativa) | ok |
| β M2 dY1 S sem pesos | 3.0570392076 | 3.0570392076 | 1.8e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M2 dY1 S sem pesos | 1.4089914604 | 1.4089914604 | 1.1e-15 | 1e-06 (relativa) | ok |
| β M3 dY1 dY3 sem pesos | -0.4586904785 | -0.4586904785 | 1.1e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M3 dY1 dY3 sem pesos | 0.4883624416 | 0.4883624416 | 1.6e-15 | 1e-06 (relativa) | ok |
| β M3 dY1 S sem pesos | 2.7056430210 | 2.7056430210 | 9.8e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M3 dY1 S sem pesos | 1.3704289220 | 1.3704289220 | 6.5e-16 | 1e-06 (relativa) | ok |
| β M1 dY1b dY3 com pesos | 5.4611753075 | 5.4611753075 | 2.7e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M1 dY1b dY3 com pesos | 0.7833696677 | 0.7833696677 | 1.7e-15 | 1e-06 (relativa) | ok |
| β M2 dY1b S com pesos | 1.7631218320 | 1.7631218320 | 8.0e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M2 dY1b S com pesos | 3.6319760860 | 3.6319760860 | 0.0e+00 | 1e-06 (relativa) | ok |
| β M3 dY1b dY3 com pesos | 6.0654110908 | 6.0654110908 | 4.4e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M3 dY1b dY3 com pesos | 0.6230749518 | 0.6230749518 | 0.0e+00 | 1e-06 (relativa) | ok |
| β M3 dY1b S com pesos | 7.9860483388 | 7.9860483388 | 3.6e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M3 dY1b S com pesos | 1.9221444029 | 1.9221444029 | 3.5e-16 | 1e-06 (relativa) | ok |
| β M1 dY1b dY3 sem pesos | 5.7489072091 | 5.7489072091 | 2.7e-15 | 1e-09 (absoluta) | ok |
| EP HC1 M1 dY1b dY3 sem pesos | 0.5673368581 | 0.5673368581 | 1.2e-15 | 1e-06 (relativa) | ok |
| β M2 dY1b S sem pesos | 3.1848348501 | 3.1848348501 | 3.3e-14 | 1e-09 (absoluta) | ok |
| EP HC1 M2 dY1b S sem pesos | 2.6069682044 | 2.6069682044 | 2.2e-15 | 1e-06 (relativa) | ok |
| β M3 dY1b dY3 sem pesos | 6.2003119605 | 6.2003119605 | 0.0e+00 | 1e-09 (absoluta) | ok |
| EP HC1 M3 dY1b dY3 sem pesos | 0.5437684271 | 0.5437684271 | 6.1e-16 | 1e-06 (relativa) | ok |
| β M3 dY1b S sem pesos | 7.1138692071 | 7.1138692071 | 1.6e-14 | 1e-09 (absoluta) | ok |
| EP HC1 M3 dY1b S sem pesos | 1.4232562694 | 1.4232562694 | 1.4e-15 | 1e-06 (relativa) | ok |

### R8.4.7 (14 de 14 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| θ (Y1, Y1b, Y1c) rodada 'principal (limiar 5%, com pesos)' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 1.9e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem tratada 572' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 2.0e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem tratada 586' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 4.6e-14 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem tratada 569' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 3.9e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem tratada 570' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 1.5e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem tratada 588' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 3.6e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem controle 55' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 2.3e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem controle 56' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 3.1e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem controle 3172' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 3.5e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem controle 1036' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 2.3e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'sem controle 550' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 2.9e-13 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'limiar 5%, sem pesos' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 8.9e-14 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'limiar 10%, com pesos' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 6.6e-14 | 1e-09 (absoluta) | ok |
| θ (Y1, Y1b, Y1c) rodada 'limiar 10%, sem pesos' (statsmodels; máx. \|dif\|) | 0.0000000000 | 0.0000000000 | 6.6e-14 | 1e-09 (absoluta) | ok |

### R8.4.9 (27 de 27 ok)

| Número | Publicado | Independente | Dif. | Tol. | Resultado |
|---|---|---|---|---|---|
| hiato UF × 2002: texto bruto em DuckDB, posições do dicionário (máx. \|dif\|, 27 UFs) | 0.0000000000 | 0.0000000000 | 5.6e-13 | 1e-09 (absoluta) | ok |
| hiato UF × 2015: texto bruto em DuckDB, posições do dicionário (máx. \|dif\|, 27 UFs) | 0.0000000000 | 0.0000000000 | 2.3e-13 | 1e-09 (absoluta) | ok |
| DP fórmula × simulação: principal (área comparável; E 2002), ρ = 0 | 0.3036688299 | 0.3068786556 | 1.0e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: principal (área comparável; E 2002), ρ = 0.207 | 0.3570601318 | 0.3617937033 | 1.3e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: principal (área comparável; E 2002), ρ = 0.5 | 0.4454205313 | 0.4536495528 | 1.8e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: principal (área comparável; E 2002), ρ = 0.8 | 0.5099722006 | 0.5224825552 | 2.4e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: E 2002–2003 (área comparável), ρ = 0 | 0.3239213647 | 0.3260582887 | 6.6e-03 | 0.25 (relativa) | ok |
| DP fórmula × simulação: E 2002–2003 (área comparável), ρ = 0.207 | 0.3808735416 | 0.3842738172 | 8.8e-03 | 0.25 (relativa) | ok |
| DP fórmula × simulação: E 2002–2003 (área comparável), ρ = 0.5 | 0.4751270100 | 0.4820660136 | 1.4e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: E 2002–2003 (área comparável), ρ = 0.8 | 0.5439838137 | 0.5554189383 | 2.1e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: todas as áreas, 2004–2015 (E 2004), ρ = 0 | 0.4846593103 | 0.4918644752 | 1.5e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: todas as áreas, 2004–2015 (E 2004), ρ = 0.221 | 0.5637740488 | 0.5718166674 | 1.4e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: todas as áreas, 2004–2015 (E 2004), ρ = 0.5 | 0.6758639850 | 0.6856572729 | 1.4e-02 | 0.25 (relativa) | ok |
| DP fórmula × simulação: todas as áreas, 2004–2015 (E 2004), ρ = 0.8 | 0.7339682697 | 0.7426367661 | 1.2e-02 | 0.25 (relativa) | ok |
| SM de setembro de 2002 = moda ponderada de V4718 entre 0,5 e 2 SM | 200.0000000000 | 200.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2003 = moda ponderada de V4718 entre 0,5 e 2 SM | 240.0000000000 | 240.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2004 = moda ponderada de V4718 entre 0,5 e 2 SM | 260.0000000000 | 260.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2005 = moda ponderada de V4718 entre 0,5 e 2 SM | 300.0000000000 | 300.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2006 = moda ponderada de V4718 entre 0,5 e 2 SM | 350.0000000000 | 350.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2007 = moda ponderada de V4718 entre 0,5 e 2 SM | 380.0000000000 | 380.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2008 = moda ponderada de V4718 entre 0,5 e 2 SM | 415.0000000000 | 415.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2009 = moda ponderada de V4718 entre 0,5 e 2 SM | 465.0000000000 | 465.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2011 = moda ponderada de V4718 entre 0,5 e 2 SM | 545.0000000000 | 545.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2012 = moda ponderada de V4718 entre 0,5 e 2 SM | 622.0000000000 | 622.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2013 = moda ponderada de V4718 entre 0,5 e 2 SM | 678.0000000000 | 678.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2014 = moda ponderada de V4718 entre 0,5 e 2 SM | 724.0000000000 | 724.0000000000 | 0.0e+00 | 0 (absoluta) | ok |
| SM de setembro de 2015 = moda ponderada de V4718 entre 0,5 e 2 SM | 788.0000000000 | 788.0000000000 | 0.0e+00 | 0 (absoluta) | ok |

## Outras checagens

- Aceite "g1_cotas_federais traz as três bases e os dois limites": bases na tabela = 2011, 2012, g−1, média 2009–2011, média pré-adoção; Y1b e Y1c
  presentes: sim. `_meta.json` com "-modificado" em `data/processed`: 0.
- Os itens "g1_cotas_federais × auditoria" conferem consistência entre a tabela regenerada e as saídas da auditoria;
  não são verificação independente.

## O que NÃO tem segundo cálculo

- **R8.4.1:** EPs por bootstrap por instituição (999 réplicas) e a covariância bootstrap conjunta de Y1b e Y1c que
  entra na curva de poder (DP e correlação; a curva foi verificada dado esse insumo); IC de Imbens–Manski; Wald de
  pré-tendência; q do BH da família de 15.
- **R8.4.4:** CS com controle "nunca" e base g−1 (só o co-principal "ainda não", média pré-adoção, tem segundo
  cálculo); Wald de pré-tendência do CS; ATT por tempo de exposição usado na H3.
- **R8.4.5:** não rodada (Bloqueado por ambiente).
- **R8.4.6:** VIF e correlação S × ΔY3 (descritivos); q do BH.
- **R8.4.7:** EP e IC das 14 rodadas (só os θ têm segundo cálculo).
- **R8.4.9:** ρ̂ (AR(1) dos resíduos) e a série do INPC (SIDRA 1736, conferida por leitura); vintage dos pesos de
  2013–2015 [INFERIDO: projeção de 2013, a mesma da reponderação 2001–2012; release da PNAD 2013].
- Texto da Lei 12.711 (art. 8º, implantação de 25%/ano em 4 anos) conferido uma vez, por leitura.
