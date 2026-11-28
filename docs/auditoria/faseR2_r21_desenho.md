# Roteiro 2, R2.1 — data e forma da queda do hiato com o erro amostral entre trimestres: desenho fixado ANTES

Escrito em 28/11/2026, antes de calcular Σ_desenho e antes de qualquer simulação desta etapa. Pedido do Felipe:
"pode seguir com as coisas que ainda tem que fazer" (pendência registrada na F1: a R8.1.3 tratou a série publicada
como se o ruído fosse AR(1) genérico; a F1 mostrou que o erro amostral de H_t é persistente entre trimestres e que o EP
de desenho das inclinações é 3,4–4,2× o da EWC).

## O que já sei (não cego)

R8.1.3: sup-Wald de patamar 329,2 (p conservador 0,006 sob AR(1)); data argmin SSR 2021T2; forma = rampa/segmentos
(joinpoint 2020T4–2021T4), ΔAIC = 12,8 para o melhor modelo de degrau. F1: queda 2020T3→2021T4 = 13,9 p.p. (EP de
desenho 4,3); EP de H_t ≈ 1,8–2,8 p.p. por trimestre.

## Modelo de ruído

Série: H_t P1 Branca × Negra, 58 trimestres (= `hiato_racial`, conferido na F1 a 1e-13).
Σ_desenho (58 × 58): covariância de desenho de (H_1, …, H_58) por linearização de Taylor **conjunta** (variável
linearizada por UPA e trimestre, Estrato/UPA com reposição sobre a união das UPAs; o método D da F1, validado por
réplicas nos 4 trimestres e por Rao–Wu conjunto nos contrastes). Ruído simulado: s ~ N(0, Σ_desenho). Nenhum
componente "macro" a mais (o resíduo da série em torno dos modelos é menor que o erro amostral de um trimestre; somar
outro ruído contaria duas vezes). B = 2.000 réplicas por simulação; semente 20261128.

## Testes e critérios (cada um pode dar os dois lados)

| # | Pergunta | Simulação | Regra |
|---|---|---|---|
| T1 | Existe mudança de patamar? | sob H0: y = a + b·t + s (a, b do ajuste linear) | sup-Wald observado (o da R8.1.3, mesma estatística) contra a distribuição sob H0; p_desenho. **Existe** se max(p_desenho, p_AR1 da R8.1.3) < 0,05. Se não: "não há evidência de mudança de patamar distinguível do erro amostral" |
| T2 | Quando? | modelo v (tendência + degrau em τ̂) ajustado + s | τ̂* = argmin SSR (a mesma regra) em cada réplica; IC 95% = percentis 2,5 e 97,5. H6 (2022T1 no IC?) refeita |
| T3 | Rampa ou degrau? | sob H0 "degrau": modelo v ajustado + s | D = AIC_min(degrau: i, v, vi) − AIC_min(rampa/segmentos: ii, ii-b, iv), cada modelo re-estimado em cada réplica como na R8.1.3 (datas, nós e m por BIC). **Rampa identificada** se D_obs ≥ max(2; quantil 95% de D sob H0 degrau). Senão: "forma não identificada entre rampa e degrau" |

Poder (descreve, não decide): P(D ≥ limiar) sob o joinpoint ajustado + s.

## Como cada resultado muda o texto público (README, R8.1.3, B1)

- T1 não rejeita → a manchete perde "a queda foi …, ao longo de 2021"; entra "a série cai cerca de X p.p. em 2021, mas
  uma mudança de patamar não se distingue do erro amostral, que se repete entre trimestres". (A queda ponta a ponta e a
  de 2020T3→2021T4, com EP de desenho, não dependem deste teste.)
- T3 não identifica a forma → "queda gradual, ao longo de 2021" vira "queda concentrada entre 2020T4 e 2021T4; não dá
  para distinguir uma queda gradual de uma mudança de patamar".
- T2: o IC da data entra no texto se mudar o trimestre citado (2021T2) ou se passar a conter 2022T1 (H6 reabre).
- Tudo confirmado → o texto fica, com a frase de que a data e a forma foram testadas também contra o erro amostral.

## Saídas

`src/auditoria/faseR2_r21_quebra.py` → `docs/auditoria/faseR2_r21_sigma.npy` (não versionado se > 1 MB: CSV longo),
`faseR2_r21.csv`, relatório `faseR2_r21.md` gerado por script; testes em `tests/test_readme_faseR.py`.
