# IR2 com o S3 — Desvio IR2-3 (16/12/2026)

Aprovado em 16/12/2026 ("aprovado o desvio, pode rodar o completo"). `src/auditoria/ir2_reforma.py` passou a rodar os
cenários de `ir1_f3_bfm.CENARIOS` (S0, S1, S2, S3a, S3b) e a separar o nome do cenário no primeiro "_". S3a/S3b:
composição racial da faixa acima de R$ 1,2 mi do painel do IRPF de 2026 (Desvio IR1-6 (a)), "não informado" todo
branco (S3a) ou todo negro (S3b), aplicada à PNADC 2024. τ_PJ segue calibrado no S0. Bootstrap completo, 500 réplicas.
Números em `ir2_resultados.csv` (linhas com cenario = S3a/S3b).

## Conferências

- Validação IR2 passa; `ir2_validacao.csv` e `ir2_sensibilidades.csv` iguais byte a byte.
- As 66 linhas S0–S2 de `ir2_resultados.csv` iguais às de antes.

## Resultados (PNADC 2024, M1, regra da Lei 15.270)

| Medida | S0 | S3a | S3b |
|---|---:|---:|---:|
| Parte negra no alívio − parte na população (p.p.) | −16,7 [−17,9; −15,6] | −16,7 [−17,9; −15,6] | −16,8 [−17,9; −15,6] |
| Imposto mínimo sobre brancos (%) | 80,2 [72,1; 88,4] | 91,6 [88,7; 94,6] | 54,4 [48,9; 59,9] |
| Δ hiato de renda líquida (p.p.) | −0,71 [−1,08; −0,35] | −1,18 [−1,40; −0,95] | +0,18 [+0,02; +0,34] |

Regras fixadas antes:
- (i) Imposto mínimo: S3b fica abaixo de 75% → H3 depende do "não informado"; proposta de troca da §11 (abaixo).
- (ii) Alívio: a diferença não muda (o alívio fica abaixo do topo) → H2 mantida, sem ressalva.
- (iii) Hiato líquido: S3a e S3b ficam abaixo de 1,5 p.p. em módulo → "menos de 1,5 p.p." fica; o sinal continua
  dependendo da raça do topo (negativo em S3a, positivo em S3b), como a §11 já diz.

## Proposta para a §11 (aprovada e aplicada em 16/12/2026)

Trocar a 2ª frase por: "Se o topo que a pesquisa não vê tiver a composição racial do 0,1% mais rico da PNADC, cerca
de 80% do imposto mínimo recai sobre pessoas brancas; com a composição do painel do IRPF, fica entre 54% (com o 'não
informado' negro) e 92% (com ele branco)." 1ª e 3ª frases ficam.
