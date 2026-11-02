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

| 1.4 | `registro_testes.csv.gz`: p de cada teste × parquet de origem (C2 tendência, C4, D4) | linhas com p não nulo do parquet, na ordem | leitura direta do parquet | 1e-12 | passou (asserção no script de conferência das fichas) |
| 1.4 | `q_familia` do registro (BH do `statsmodels` na família) | coluna BH publicada (`p_valor_bh`/`*_bh`) de cada tabela | outro código | 1e-9 | 1ª rodada: 65/67; b4_apc e d4_territorio não batiam porque o `_meta.json` declara família diferente da usada (B4: texto → de fato `modelo`; D4: `periodo+especificacao` → de fato `+recorte`). Com `FAMILIA_EFETIVA`: **passou 67/67** (máx. 1,1e-16) |
| 1.5a | 183 parquets regenerados × `_legado/pre_regen_fase1` | `antes_depois` (`docs/auditoria/antes_depois_fase1.json`) | cópia anterior | 1e-9 (ponto) | passou em 177; ruído ≤ 1e-7 abs em `cv_*` (4 tabelas) e 3e-13 abs em c2; **c4: EP da faixa 35–44 muda** (parquet antigo de código não commitado; explicado no relatório) |
| 1.5a | B1 degraus: \|t\| EWC do crítico simulado | `r8_quebra.ewc_wald` (reimplementação da 1.3) | reescrita independente | 1e-9 | passou (`tests/test_bloco_s.py::test_degraus_simulado_bate_com_reimplementacao_do_ewc`) |
| 1.5b | 0 `_meta.json` com "-modificado" | `grep -l -- -modificado data/processed/*._meta.json` | contagem no shell | 0 | passou (0); `tests/test_proveniencia.py::test_nenhum_parquet_gerado_de_arvore_suja` |
| 1.5c | hiato, Theil, Gini, renda de 2026T2 (parquet publicado) | pipeline rodada só com o bruto de 2026T2 numa pasta temporária | regeneração a partir do microdado real | 1e-9 rel | passou (`tests/test_golden_microdado_real.py`, 4/4; só local) |
| 1.5d | `base_h34` refatorada | `base_h34` de 9399cd0 (antes da refatoração) | código antigo | igualdade exata | passou (178.431 × 62, `assert_frame_equal`) |
| 1.5d | `_parear` refatorado, 2026T1→T2 | `data/raw/pnadc_pares_h42/2026_1.parquet` gravado pelo código antigo | arquivo de produção | igualdade exata | passou (287.240 pares; 0 duplicados) |
| 1.5e | Theil 6,96% (P1, 4 grupos) e 6,67% (14+, `VD4019`, 3 grupos) | `src/auditoria/r8_theil_defs.py` (Polars) | outro motor | 4 casas | passou (6,9641 e 6,6719) |
| 1.6 | 15 estatísticas centrais × 58 trimestres (hiato P1–P4, Theil, Gini, composição, renda Brasil, sensibilidade P1–P4) | `src/auditoria/r8_reimpl.py`: Polars, do bruto, sem ler o SQL | outro motor + outra pessoa-código | 1e-9 rel | **passou em todas as células** (máx. 4,3e-14), exceto IC do hiato P1 |
| 1.6 | IC do hiato P1 (56/58 trimestres diferem até 1,1e-4 rel) | `r8_ic_convencoes.py`: universo só Branca/Negra P1, UPA única "adjust", crítico t de Welch | convenções nomeadas, reimplementadas | 1e-9 | **explicada**: reproduz até 1,7e-15 (ficha R8.1.6 §10) |
