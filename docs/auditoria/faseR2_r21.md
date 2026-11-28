# Roteiro 2, R2.1 — data e forma da queda com o erro amostral entre trimestres

Gerado por `python -m src.auditoria.faseR2_r21_quebra --relatorio` a partir de `faseR2_r21.csv`. Desenho e
critérios fixados antes em `faseR2_r21_desenho.md`. Ruído simulado: s ~ N(0, Σ_desenho), Σ_desenho 58 × 58 por
Taylor conjunto (`faseR2_r21_sigma.csv`); 2000 réplicas por simulação.

Conferência: sup-Wald, τ̂ e ΔAIC observados reproduzem a R8.1.3 (329,2; 2021T2; 12,8).

| Teste | Resultado | Regra | Conclusão |
|---|---|---|---|
| T1 mudança de patamar | p_desenho = 0,013 (crítico 95% 127,3 × observado 329,2) | máx(p_desenho; p_AR1) < 0,05 | **existe** |
| T2 data | τ̂ = 2021T2 em 75% das réplicas; IC 95% 2016T3 a 2021T4 | 2022T1 no IC? | 2022T1 fora (H6 segue refutada) |
| T3 forma | D_obs = 12,8; quantil 95% sob degrau = 15,9 (p = 0,073) | D_obs ≥ máx(2; q95) | **forma não identificada** (rampa × degrau) |

Poder do T3 (P(D ≥ limiar) se a verdade for o joinpoint ajustado): 22%: com este erro amostral, a série quase nunca distinguiria uma rampa de um degrau.

## Leitura

- A mudança de patamar de 2021 resiste ao erro amostral persistente (a queda ponta a ponta e a de 2020T3→2021T4,
  com EP de desenho, já não dependiam deste teste).
- A data estimada continua 2021T2, mas o IC deixa de ser um trimestre só: o erro amostral persistente permite
  degraus aparentes anos antes. 2022T1 (a data do modelo antigo) segue fora.
- "Queda gradual" deixa de ser afirmável pela regra: a R8.1.3 escolheu rampa pelo AIC tratando o ruído como AR(1);
  com o ruído de desenho, ΔAIC de 12,8 acontece em mais de 5% das séries geradas por um degrau. O gráfico
  `onda2_b1_rampa_hiato.png` mostra o ajuste da rampa: segue como descrição, não como forma identificada.

