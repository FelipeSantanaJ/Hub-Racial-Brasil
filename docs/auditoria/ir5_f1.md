# IR5 — F1: validação da soma das UFs (12/12/2026)

Script: `src/auditoria/ir5_regioes.py --so-validacao` → `docs/auditoria/ir5_validacao.csv`. Nenhum número da PNADC
nem por raça foi calculado.

## Dados

- A Receita publica os centis por UF (Tabela IV/RB3, abas por UF mais "EX", exterior) só para os AC **2022, 2023 e
  2024**. As páginas de 2017 a 2021 não têm esses arquivos. O IR5 é portanto só de nível, sem tendência (ficha, §9).
- Baixados com `python -m src.ingestion.receita_irpf`, que ganhou a série `centis_uf`. Os hashes estão em
  `_fonte.json` e no MANIFEST (seção da Receita, regenerada).
- A leitura vai para `irpf_centis_uf.parquet`, também com `--parquet`.

## Validação: soma das UFs × Brasil (Tabela IV, ±0,5%)

Testes por ano:
- pessoas e RB3 totais;
- pessoas e RB3 acima de cada limite de colchete do Brasil, do c50 ao dm10, num total de 68 limites. "Acima do colchete k" quer dizer no colchete k ou acima dele.

A soma das UFs usa a interpolação de cada UF (`DistIR`).

| AC | Testes | Fora de ±0,5% | Pior diferença |
|---|---|---|---|
| 2022 | 138 | 1 | pessoas no dm10 (0,01% mais rico): −1,2% |
| 2023 | 138 | 3 | pessoas do dm9 para cima −0,6% e no dm10 −3,1%; RB3 no dm10 −0,66% |
| 2024 | 138 | 1 | pessoas no dm10: −0,7% |

- **O que passa:** os totais de pessoas e de RB3 batem nos três anos. Todos os limites até o dm8 também passam.
- **O que falha:** só os dois últimos colchetes, o 0,02% mais rico (dm9 e dm10) e o 0,01% mais rico (dm10), com 4 mil a 8 mil pessoas no Brasil.
  - Ali, a cauda Pareto de cada UF, estimada só com os poucos declarantes da própria UF, soma de 25 a 126 pessoas a
    menos que a cauda do Brasil.
  - Em renda, a diferença é de até 0,66%.
  - Isso fica dentro da parte sintética do topo (acima do máximo da PNADC), não na região da junção.

## Desvio proposto

**Desvio IR5-1 (tolerância no topo extremo).**
- (a) **[recomendo]** Manter ±0,5% para os totais e para os limites até o dm8. Nos dois últimos (dm9 e dm10, os
  0,02% mais ricos), usar ±5% em pessoas e ±1% em renda, e declarar a diferença. Com isso, os três anos passam.
  O efeito no hiato deve ser pequeno, porque a renda acima desses limites bate a menos de 0,7%.
- (b) Parar o IR5.

Fica declarado também: os declarantes no exterior (aba EX) entram na validação, mas não em nenhuma região.

## Decisão e execução

Desvio IR5-1 (a) aprovado em 12/12/2026. Com ele, a validação passa nos três anos (`ir5_validacao.csv`, coluna
`tol_pct`). Execução completa: 500 réplicas Rao–Wu, 3 anos × 5 regiões + Brasil pareado (`ir5_resultados.csv`).

## Resultados (S0; Δ = hiato corrigido − hiato sem correção, p.p.; IC 95%)

| Região | S0 usado (% branca no topo) | Δ 2022 | Δ 2023 | Δ 2024 |
|---|---|---|---|---|
| Brasil | nacional | 34,7 [25,3; 44,0] | 57,3 [43,5; 71,2] | 36,6 [25,0; 48,1] |
| Norte | empilhado, n=115 (43%) | 25,0 [15,3; 34,6] | 15,6 [6,4; 24,8] | 17,9 [7,8; 28,0] |
| Nordeste | empilhado, n=218 (54%) | 24,5 [7,3; 41,8] | 32,2 [22,9; 41,4] | 29,5 [21,2; 37,8] |
| Sudeste | empilhado, n=185 (85%) | 47,5 [39,0; 56,0] | 60,2 [50,2; 70,3] | 45,7 [34,4; 57,0] |
| Sul | empilhado, n=167 (94%) | 25,5 [13,8; 37,2] | 41,3 [36,5; 46,2] | 37,8 [31,1; 44,6] |
| Centro-Oeste | nacional (n empilhado=81) | 51,4 [38,0; 64,8] | 43,4 [31,8; 55,1] | 25,8 [9,9; 41,7] |

- **Por região (regra IR1-3):** "mexe" em todas as 15 combinações região × ano.
- **Δ da região − Δ do Brasil (H1, ±10 p.p.):** "diferente" só em 2023, no Norte (−41,7 [−57,2; −26,2]) e no
  Nordeste (−25,1 [−40,1; −10,2]). As outras 13 combinações são inconclusivas: o IC cruza a faixa de ±10.
- **H2 (menor Δ de Sul/Sudeste − maior Δ de Norte/Nordeste):** 0,6 [−15,3; 16,4] em 2022, 9,2 [−1,5; 19,9] em
  2023 e 8,3 [−2,2; 18,8] em 2024. O ponto é positivo nos três anos, mas o IC inclui zero.
- **Sensibilidade a S:** em S1, Δ fica entre 31,8 e 84,3 em todas as regiões. Em S2, Sul e Sudeste ficam
  negativos (−49,6 a −20,5), e Norte e Nordeste ficam entre −2,7 e 15,9. A ordem do H2 se inverte em S2.
- **Centro-Oeste** usa o S0 nacional, porque tem n < 100 mesmo empilhado. O Δ dele não reflete a composição racial
  do topo regional.

## Leitura

- **H1 refutada** (o IC exclui ±10 p.p. no Norte e no Nordeste em 2023). Nos outros anos, faltou precisão.
- **H2 inconclusiva:** a ordem vai na direção prevista em S0, mas sem IC que a sustente, e se inverte em S2.
- O Sul tem o topo mais branco (94%), mas não tem o maior Δ. O hiato regional sem correção é menor lá (42–48 p.p.).
