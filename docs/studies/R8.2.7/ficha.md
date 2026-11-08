# Ficha de pesquisa — `R8.2.7` · Medida de renda: habitual × efetiva, principal × todos, topo

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.7` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.7) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar.

## 1. Pergunta

Quanto cada escolha de medida de renda mexe no hiato de 2012T1 e de 2026T2 e na queda entre eles?

## 2. Tipo

`D` (sensibilidade).

## 3. Estimando

H e D = H_2012T1 − H_2026T2 em cada medida: (a) referência `VD4016`; (b) efetiva `VD4017`; (c) todos os trabalhos `VD4019`; (d) todos efetiva `VD4020`; (e) renda ≤ P99 e (f) ≤ P99,9 (por trimestre); (g) cauda de Pareto; (h) log-pontos (média de ln). Deflator do conceito.

## 4. População

P1 com a própria variável > 0 (a população muda em c, d).

## 5. Método

- **Cauda de Pareto:** acima de P99, α por Hill com ponderação; a média do topo é substituída por u·α/(α−1) (se α ≤ 1, não publica). Limiar P95 como sensibilidade. **Topcoding:** máximo, % no valor máximo e heaping nos 20 maiores valores por trimestre.
- **Incerteza:** Rao-Wu, 500 réplicas, independente nos dois trimestres.
- **Família FDR:** comparações pareadas (medida − referência) em H_2012T1, H_2026T2 e D, por BH.
- **Decisão:** "a medida mexe" se q < 0,05 **e** |Δ| ≥ 1 p.p. Pode dar os dois resultados.
- **EMD:** diferença pareada em H no mesmo trimestre tem EP menor que o EP de H; entre (a) e (b), ≈ 0,5–1 p.p. [suposição].
- **Supressão:** α ≤ 1.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | VD4016, VD4017, VD4019, VD4020, V1028, V2009, V2010, VD4002, UPA, Estrato, deflatores | 2012T1, 2026T2 | `pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A queda depende do topo** | D muda ≥ 1 p.p. com o corte em P99 ou cauda de Pareto |
| H2 | **A queda não depende da medida** | todas as medidas com |Δ D| < 1 p.p. |
| H3 | **Conceito (habitual × efetiva)** | D muda ≥ 1 p.p. entre (a) e (b) |

## 8. O que refutaria

H1, se (e), (f), (g) tiverem |Δ D| < 1 p.p. H2, se alguma tiver ≥ 1 p.p. com q < 0,05. H3, se |Δ D| < 1 p.p. entre (a) e (b).

## 9. Armadilhas

- A pesquisa domiciliar **subcapta o topo**: o P99 não representa a cauda real; Pareto só corrige a forma, não a cobertura.
- Trimestres isolados: efetiva oscila com 13º e sazonalidade (2012T1 e 2026T2 têm T1 e T2 distintos). Por isso, a comparação usa também os mesmos trimestres (T1 2012 × T1 2026).
- Valores de corte por trimestre mudam com a própria distribuição.

## 10. Resultados

*(preencher depois de rodar)*

## 11. Afirmações permitidas

*(preencher depois de rodar)*

## 12. Afirmações proibidas

- "O hiato real no topo é X" (a pesquisa não mede o topo).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
