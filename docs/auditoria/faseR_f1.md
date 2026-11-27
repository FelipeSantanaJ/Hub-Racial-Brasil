# Fase R, roteiro F1 — fechamento do passo 3 (inferência)

Gerado por `python -m src.auditoria.faseR_f1_relatorio` a partir dos CSVs `faseR_f1_*.csv`. Desenho e critérios
fixados antes de rodar em `faseR_f1_desenho.md`.

## (a) Coeficiente de tendência: erro amostral com covariância entre trimestres

**Propriedade do dado.** As réplicas do IBGE são sorteadas de forma independente em cada trimestre: correlação do multiplicador da mesma UPA entre trimestres de −0,021 a 0,021 (2025T2×2026T2: 3009 UPAs comuns, 2012T1×2019T4: 2913 UPAs comuns, 2019T4×2025T2: 5195 UPAs comuns); o estrato da UPA é o mesmo em 100% dos casos. As réplicas validam a variância de cada trimestre, não a covariância entre trimestres; a covariância fica validada por dois métodos de desenho (Taylor conjunto D e Rao–Wu conjunto D2), não pelo IBGE.

- A1: H_t do microdado × `hiato_racial`, 58 trimestres: diferença máxima 1.1e-13 p.p. (critério 1e-6) [passou].

| Contraste | Valor | EP D (Taylor conjunto) | EP D2 (Rao–Wu conjunto) | EP réplicas IBGE | D2/D | réplicas/D |
|---|---|---|---|---|---|---|
| H 2012T1 | 74,25 | 2,367 | 2,419 | 2,229 | 1,02 | 0,94 |
| H 2019T4 | 74,00 | 2,782 | 2,916 | 2,842 | 1,05 | 1,02 |
| H 2025T2 | 65,56 | 2,041 | 2,060 | 1,920 | 1,01 | 0,94 |
| H 2026T2 | 65,66 | 1,816 | 1,822 | 1,837 | 1,00 | 1,01 |
| D 2012T1→2026T2 | 8,58 | 3,144 | 3,179 | — | 1,01 | — |
| queda 2020T3→2021T4 | 13,86 | 4,338 | 4,233 | — | 0,98 | — |
| inclinação antes 2012T1–2020T4 | 0,05 | 0,419 | 0,416 | — | 0,99 | — |
| inclinação depois 2021T4–2026T2 | 0,66 | 0,601 | 0,619 | — | 1,03 | — |

- A2 (réplicas/D, 4 trimestres): 4 de 4 em [0,9; 1,1].
- A3 (D2/D): 4 de 4 em [0,9; 1,1].

**Inclinações de trecho (p.p./ano)** — regra do desenho: IC conservador = b ± max(t·EP_EWC; 1,96·EP_des); EMD conservador = max(EMD_EWC; 2,80·EP_des):

| Trecho | b | EP EWC (ν) | EP desenho | EP desenho ÷ EWC | IC publicado | IC conservador | EMD publicado | EMD conservador | "estável" (±0,5)? |
|---|---|---|---|---|---|---|---|---|---|
| antes 2012T1–2020T4 | 0,05 | 0,101 (4) | 0,419 | 4,2 | −0,23 a 0,32 | −0,78 a 0,87 | 0,37 | 1,18 | não |
| depois 2021T4–2026T2 | 0,66 | 0,180 (2) | 0,619 | 3,4 | −0,12 a 1,44 | −0,55 a 1,87 | 0,97 | 1,73 | não |

**Leitura.** O erro amostral da inclinação é 4,2× (antes) e 3,4× (depois) o EP da EWC. A EWC olha só o desvio da série em torno da reta, e os erros amostrais de trimestres vizinhos se repetem (até 5 trimestres com as mesmas UPAs e os mesmos domicílios): uma onda amostral lenta parece estabilidade. Pela regra fixada, **"estável de 2012 a 2020" cai** e vira "sem tendência detectada (EMD = 1 p.p./ano)"; o "~1 p.p. por ano" de depois de 2021 vira "~1,7". [VERIFICADO: dois métodos de desenho concordam; a covariância não é validada pelo IBGE]

Fora do escopo desta fase, mas afetado [INFERIDO]: data e forma da queda (sup-Wald, Bai-Perron, AIC da R8.1.3) também tratam a série como sem erro amostral persistente. A queda de 2021 é grande perto desse erro (13,9 ± 4,3 p.p. de 2020T3 a 2021T4), mas "rampa × degrau" e a data merecem refazer com esse erro.

## (b) Segundo cálculo: C1 (R8.2.0)

| Cenário | D_L | D_U | dif. máx. pontual | EP_L réplicas/Rao–Wu | EP_U réplicas/Rao–Wu | LI (réplicas × pub.) | LS (réplicas × pub.) | degrau igual? |
|---|---|---|---|---|---|---|---|---|
| REGRA: P10–P90, t medido, ρ medido, V1028 e V1027 | 8,08 | 12,48 | 4e-12 | 0,94 | 0,98 | 3,39 × 3,09 | 17,12 × 17,20 | sim |
| só não resposta P10–P90 (sem troca, V1028) | 8,08 | 9,58 | 3e-12 | 0,94 | 0,94 | 3,08 × 2,73 | 14,61 × 14,95 | sim |
| (só V1028) P10–P90, t medido, ρ medido | 8,08 | 12,29 | 3e-12 | 0,94 | 0,94 | 3,39 × 3,08 | 16,81 × 17,11 | sim |
| (b) t da coorte, ρ medido | 8,08 | 11,38 | 4e-12 | 0,94 | 0,98 | 3,34 × 3,03 | 16,17 × 16,27 | sim |
| (c) Manski [0; P99 nacional] (pontual; sem IC) | −1,61 | 15,39 | 3e-12 | — | — | — | — | sim (sem IC) |
| (d) P25–P75 | 8,56 | 11,98 | 3e-12 | 0,94 | 0,94 | 3,82 × 3,51 | 16,52 × 16,83 | sim |
| (e) quem troca tem a média da origem (Branca), t = 3 | 1,67 | 9,58 | 3e-12 | 0,94 | 0,94 | −3,29 × −3,58 | 14,27 × 14,57 | sim |
| (e) quem troca tem a média da origem (Branca), t da coorte | 1,52 | 9,58 | 3e-12 | 0,94 | 0,94 | −3,44 × −3,73 | 14,27 × 14,57 | sim |
| (g) 5% de P1 imputado, entre P10 e P90 | −16,54 | 35,42 | 3e-12 | 0,94 | 0,94 | −21,01 × −21,29 | 39,89 × 40,17 | sim |
| (g) 10% de P1 imputado, entre P10 e P90 | −41,15 | 58,92 | 3e-12 | 0,94 | 0,94 | −45,47 × −45,72 | 63,46 × 63,74 | sim |
| (g) 20% de P1 imputado, entre P10 e P90 | −91,02 | 108,53 | 4e-12 | 0,95 | 0,94 | −95,15 × −95,37 | 113,22 × 113,51 | sim |
| (f) janelas anuais: 2012 × 2025T3–2026T2 | 7,61 | 11,97 | 1e-13 | — | — | — | — | sim (sem IC) |

- B1: maior diferença pontual 3.5e-12 p.p. (critério 1e-6) [passou].
- B2: 20 de 20 razões em [0,9; 1,1] (de 0,94 a 0,98).
- B3: com o EP das réplicas, o IC da regra é 3,4 a 17,1 (publicado 3,1 a 17,2); degrau igual em todos os cenários. Pela regra, o README cita o mais conservador: **3,1 a 17,2**. O V1027 usa réplica aproximada (V1027·V1028_r/V1028).

## (b) Segundo cálculo: EF4.2 (DFL na PNADC, corresidentes)

| Ano | Desfecho | n | Δ_DFL (p.p.) | dif. Δ | dif. R | dif. MQO | dif. EP MQO | EP linearização | EP Rao–Wu | razão |
|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | medio | 24859 | 6,45 | 1e-16 | 6e-16 | 7e-16 | 4e-17 | 0,910 | 0,934 | 0,97 |
| 2016 | superior | 11307 | 12,60 | 1e-16 | 2e-16 | 3e-16 | 9e-18 | 1,472 | 1,426 | 1,03 |
| 2025 | medio | 16264 | 3,48 | 2e-16 | 2e-15 | 6e-16 | 2e-17 | 0,761 | 0,809 | 0,94 |
| 2025 | superior | 7778 | 11,97 | 2e-16 | 1e-15 | 7e-17 | 2e-18 | 1,690 | 1,614 | 1,05 |

- E1/E2: n igual em 4 de 4; maior diferença em Δ, R e MQO 2e-15 (1e-9), no EP do MQO 4e-17 (1e-6).
- E3: 4 de 4 razões em [0,9; 1,1]. O README não cita número da EF4.2.

## (c) Pergunta 8: deflator nacional × por UF

| Contraste | D por UF | D nacional | diferença | EP Taylor | EP réplicas | z | muda pela regra? |
|---|---|---|---|---|---|---|---|
| ponta a ponta 2012T1→2026T2 | 8,58 | 8,07 | −0,51 | 0,053 | 0,050 | −9,7 | sim |
| queda de 2021 (2020T3→2021T4) | 13,86 | 13,39 | −0,46 | 0,077 | — | −6,0 | sim |

- Deflator nacional = nominal: diferença máxima 1e-12 p.p. (o escalar cancela).
- Leitura: com deflator nacional, a queda de ponta a ponta é 8,1 p.p. (por UF, 8,6) e a de 2021, 13,4 (13,9). A diferença é pequena (~0,5 p.p.), mas é medida com precisão (z alto, amostra pareada), então a regra (|Δ| ≥ 1 **ou** |z| ≥ 1,96) diz que **muda**: o deflator por UF aumenta a queda em cerca de meio ponto. [INFERIDO, não recalculado: deslocar a faixa da C1 em ~0,5 p.p. deixa o LI acima de 0, no mesmo degrau]

