# Verificações independentes — Fase 1 (Rumo ao 8)

Regra 3 do prompt-mestre: todo número novo publicável tem um segundo cálculo por caminho distinto. Tolerâncias:
pontuais 1e-9 (relativa); EP 1e-6 (relativa) entre implementações da mesma fórmula.

| Tarefa | Valor publicado | Valor independente | Caminho independente | Tolerância | Resultado |
|---|---|---|---|---|---|
| 1.2 | `wls_cluster` (CR1 completo), painel simulado | `statsmodels` WLS `cov_type="cluster"` | outro motor | 1e-6 (EP) | passou (`tests/test_bloco_g.py::test_wls_cluster_bate_com_statsmodels_cr1_completo`) |

| 1.1 | EP Taylor do Hub (`variancia.py`), 33 células × 3 trimestres | `_taylor_independente` (reescrita do zero, pandas groupby) | reescrita independente | 1e-6 | passou (máx. 2,8e-16) |
| 1.1 | EP replicados (numpy, produto matricial em blocos) | somas por SQL no DuckDB | outro motor | 1e-6 | passou (máx. 8,3e-14) |
| 1.1 | θ̂ e EP Taylor recalculados (P1 2012T1/2019T4/2026T2) | `a2_metricas_hiato.parquet` publicado | parquet de produção | 1e-9 (θ̂), 1e-6 (EP) | passou (máx. 3,1e-15) |
| 1.1 | θ̂ e EP Taylor recalculados (P4) | `sensibilidade_hiato_populacao.parquet` | parquet de produção | 1e-9 / 1e-6 | passou (máx. 2,9e-15) |
| 1.1 | **Razão EP replicados / EP Taylor**, 18 células principais | — (é a própria validação) | pesos replicados do IBGE | [0,90; 1,10] | **passou: 0,913 a 1,049** |
| 1.3 | t dos degraus por `tendencia.degraus_ewc` (1.800 séries simuladas) | `ewc_wald` vetorizado (reimplementação do EWC) | reescrita independente | 1e-9 | passou (máx. 8,6e-13) |
| 1.3 | **Tamanho do teste publicado a 5% nominal** | — | Monte Carlo 5.000 réplicas × ρ ∈ {0; 0,5; 0,8} | [4%; 7%] | **falhou: 21,5% / 23,6% / 28,0%** (degrau 2022T1) → crítico simulado adotado |
| 1.3 | Data da quebra (P1) | sup-Wald argmin SSR = 2021T2; Bai-Perron m=1 = 2021T2 | dois procedimentos | igualdade | passou (mesma data) |

| 1.2 | G1 Y1 2016–19, EP CR1 completo regenerado = 3,2494 | Passada B (20/10/2026), refeito fora do Hub: 3,25 | cálculo do revisor | 2 casas (valor publicado pelo revisor) | passou |
| 1.2 | razão CR1 depois/antes nas 45 janelas do G1 | √(fator) teórico: 1,043–1,054 conforme o n de cada desfecho | álgebra | — | passou (1,0432–1,0537) |
| 1.2 | H4.2 condicional: EP depois/antes | √((n−1)/(n−k)) com n ≈ 1–2,7 mi pares | álgebra | — | passou (×1,000011–1,000039) |

*(1.4, 1.5 e 1.6: a preencher na próxima sessão)*
