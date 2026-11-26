# Fase R — passo 3 do roteiro (inferência): EP por pesos replicados

Gerado por `python -m src.auditoria.faseR_replicados --relatorio` a partir de `faseR_replicados.csv` e
`faseR_replicados_comparacao.csv`. Réplicas do IBGE (R = 200) em 2012T1, 2019T4, 2025T2 e 2026T2; P1; renda
deflacionada pelo deflator habitual por UF. Critério do projeto: razão EP réplicas / EP publicado em [0,9; 1,1].

## 1. Queda do hiato (segundo método para o Rao–Wu da R8.2.10)

| Item | Valor (p.p.) | EP réplicas | EP Hub | Razão |
|---|---|---|---|---|
| D Negra 2012T1→2026T2 | 8,6 | 2,89 | 2,72 (Rao–Wu 500 (R8.2.10)) | 1,06 |
| D Preta 2012T1→2026T2 | −0,2 | 4,15 | 3,95 (Rao–Wu 500 (R8.2.10)) | 1,05 |
| D Parda 2012T1→2026T2 | 10,7 | 2,93 | 2,80 (Rao–Wu 500 (R8.2.10)) | 1,05 |
| H Negra 2012T1 | 74,2 | 2,23 | 2,37 (Taylor Estrato/UPA (a2)) | 0,94 |
| H Negra 2019T4 | 74,0 | 2,84 | 2,78 (Taylor Estrato/UPA (a2)) | 1,02 |
| H Negra 2025T2 | 65,6 | 1,92 | 2,04 (Taylor Estrato/UPA (a2)) | 0,94 |
| H Negra 2026T2 | 65,7 | 1,84 | 1,82 (Taylor Estrato/UPA (a2)) | 1,01 |

D: 3 de 3 dentro de ±10%; H: 4 de 4. Os IC da R8.2.10 e o EP do ponto da C1 ficam confirmados por um segundo método [VERIFICADO]; os limites LI/LS da C1 usam EPs de cenários com a mesma maquinaria e seguem com uma implementação [INFERIDO: mesma ordem].

## 2. Quantis

| Item | Valor (R$) | EP réplicas | EP bootstrap (a3) | Razão |
|---|---|---|---|---|
| P10 Branca 2025T2 | 1353 | 44,6 | 43,8 | 1,02 |
| P50 Branca 2025T2 | 2677 | 47,7 | 52,6 | 0,91 |
| P90 Branca 2025T2 | 9453 | 517,7 | 379,0 | 1,37 |
| P10 Negra 2025T2 | 724 | 34,1 | 27,6 | 1,23 |
| P50 Negra 2025T2 | 1965 | 34,6 | 37,6 | 0,92 |
| P90 Negra 2025T2 | 5208 | 3,6 | 3,8 | 0,96 |
| P10 Branca 2026T2 | 1500 | 0,0 | 0,0 | ambos 0 |
| P50 Branca 2026T2 | 3000 | 18,8 | 25,1 | 0,75 |
| P90 Branca 2026T2 | 10000 | 0,0 | 0,0 | ambos 0 |
| P10 Negra 2026T2 | 766 | 28,5 | 28,8 | 0,99 |
| P50 Negra 2026T2 | 2000 | 0,0 | 0,0 | ambos 0 |
| P90 Negra 2026T2 | 5000 | 0,0 | 0,0 | ambos 0 |

- Com EP > 0: 5 de 8 dentro de ±10% (razões 0,75 a 1,37). O EP de quantil tem a ordem de grandeza certa, mas **não passa** no critério.
- Em 2026T2, 4 dos 6 quantis caem num valor redondo (P10 Branca R$ 1500, P90 Branca R$ 10000, P50 Negra R$ 2000, P90 Negra R$ 5000): as 200 réplicas repetem o valor, e o EP é 0 nos dois métodos. O IC de Woodruff também degenera, porque o salto da distribuição no valor redondo é maior que ±1,96 EP de F (EP de F entre 0,15 e 0,24 p.p.). **EP 0 não é ausência de incerteza:** a incerteza está na fração de pessoas abaixo do valor, não no valor.

## 3. Theil (publicado sem inferência)

| Trimestre | % entre raças (B+N+I+A) | EP réplicas |
|---|---|---|
| 2012T1 | 7,32 | 0,25 |
| 2019T4 | 7,61 | 0,38 |
| 2025T2 | 6,97 | 0,26 |
| 2026T2 | 6,96 | 0,25 |

O ponto bate com `a4_desigualdade_decomposicao` (que inclui Amarela). Meia-largura do IC95% por trimestre: 0,5 a 0,7 p.p.; "~7%" se sustenta [VERIFICADO].

## 4. Convenção de empate no topo 10% (problema 7)

% com superior completo no topo 10% intra-raça, Negra, 2026T2: **60,7%** com rateio do peso empatado no limiar (convenção do Hub; EP 0,76) × **57,3%** com todos os empatados no topo (EP 0,62). A diferença, 3,4 p.p., é 4,4 EPs: a convenção pesa mais que o erro amostral. Em 2012T1 a diferença é 0,0 p.p. (renda deflacionada não se acumula em valores redondos).

## 5. O que não foi feito neste passo

- **Tendência (B1/R8.1.3):** réplicas em 4 trimestres não validam um EP de série de 58; a validação da tendência segue sendo o Monte Carlo da Fase 1.
- **Segundo cálculo** do Shapley por bloco do D1 (R8.3.1) e da covariância bootstrap Y1b/Y1c do G1 (R8.4.1), ambos citados no README: ficam para o passo 3b.
