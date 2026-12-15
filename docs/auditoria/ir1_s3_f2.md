# IR1, S3 — F2: hiato corrigido com a raça do painel do IRPF (15/12/2026)

Desvio IR1-6 (a) aprovado pelo Felipe em 15/12: os sintéticos de todos os anos recebem a composição fixa da faixa
acima de R$ 1,2 mi do painel do IRPF (exercício 2026), com "não informado" todo branco (S3a) ou todo negro
(S3b). Descritivo, fora da família FDR. Branch `ir1/s3`, sem commit. F1: `ir1_s3_f1.md`.

## O que foi feito

- `src/auditoria/ir1_f3_bfm.py`: cenários S3a e S3b no `combinado()` (composição lida de
  `ir1_s3_f1_composicao.csv`), no bootstrap e nas linhas de nível e de variação. Bootstrap completo rodado
  (500 réplicas, mesma semente).
- **S0, S1, S2, sensibilidades, θ, junção e validação (ii) saíram idênticos** aos de antes; `ir1_f3_hiato.csv`
  ganhou 32 linhas (S3a e S3b).
- Roteiro: `receita_painel_irpf` e `ir1_s3_f1` entram na etapa 9 do `reproduzir`, antes do `ir1_f3_bfm`.
- Composição usada (branca / negra / outra): S3a 94,5% / 4,3% / 1,1%; S3b 46,1% / 52,7% / 1,1%. S0 põe cerca de
  80% a 89% de brancos.

## Resultado

Hiato % (média branca ÷ média negra − 1), estimativa pontual:

| Medida | Ano | Sem correção | S0 | S1 (todos brancos) | S2 (todos negros) | S3a | S3b |
|---|---|---:|---:|---:|---:|---:|---:|
| M1 | 2017 | 93,8 | 140,7 | 145,8 | 98,3 | 143,3 | 118,9 |
| M1 | 2019 | 87,0 | 135,2 | 142,7 | 82,2 | 139,3 | 107,9 |
| M1 | 2022 | 72,2 | 106,8 | 114,1 | 71,7 | 111,8 | 90,2 |
| M1 | 2023 | 71,0 | 128,3 | 145,9 | 46,7 | 139,6 | 85,6 |
| M1 | 2024 | 70,9 | 107,5 | 121,0 | 60,7 | 117,5 | 86,1 |
| M1 | queda 2017→2024 | 22,9 | 33,3 | 24,8 | 37,7 | 25,7 | 32,9 |
| M2 | 2017 | 81,1 | 93,0 | 93,6 | 88,4 | 93,4 | 90,8 |
| M2 | 2019 | 73,4 | 85,1 | 85,9 | 79,0 | 85,6 | 82,2 |
| M2 | 2022 | 64,1 | 73,3 | 74,0 | 69,7 | 73,8 | 71,7 |
| M2 | 2023 | 64,2 | 70,9 | 72,1 | 63,9 | 71,7 | 67,7 |
| M2 | 2024 | 65,6 | 71,6 | 73,3 | 64,8 | 72,9 | 68,7 |
| M2 | queda 2017→2024 | 15,5 | 21,4 | 20,3 | 23,6 | 20,5 | 22,1 |

Δ (corrigido − sem correção), p.p., com IC95% Rao–Wu:

| Medida | Ano | S3a | S3b |
|---|---|---|---|
| M1 | 2017 | +49,5 [38,9; 60,0] | +25,2 [15,4; 34,9] |
| M1 | 2019 | +52,4 [47,0; 57,7] | +20,9 [15,8; 26,1] |
| M1 | 2022 | +39,7 [31,8; 47,6] | +18,0 [11,0; 25,0] |
| M1 | 2023 | +68,6 [62,1; 75,1] | +14,5 [9,8; 19,2] |
| M1 | 2024 | +46,6 [38,9; 54,4] | +15,2 [8,2; 22,1] |
| M1 | 2017→2024 | +2,8 [−9,8; 15,4] | +10,0 [−1,5; 21,5] |
| M2 | 2017 | +12,3 [6,8; 17,8] | +9,7 [4,2; 15,2] |
| M2 | 2019 | +12,2 [7,8; 16,6] | +8,8 [4,4; 13,3] |
| M2 | 2022 | +9,7 [6,7; 12,7] | +7,6 [4,6; 10,6] |
| M2 | 2023 | +7,5 [4,3; 10,7] | +3,5 [0,3; 6,7] |
| M2 | 2024 | +7,3 [5,1; 9,6] | +3,1 [0,9; 5,3] |
| M2 | 2017→2024 | +4,9 [−1,0; 10,9] | +6,6 [0,7; 12,5] |

## Leitura

- **Nível:** com a composição do painel, mesmo pondo todos os que não informaram raça como negros (S3b), a
  correção **aumenta** o hiato em todos os anos e nas duas medidas; em M1 o IC inferior fica acima de 8 p.p. O Δ
  negativo de M1 que o S2 dava (2019 em diante) depende de um topo quase todo negro, fora do intervalo do painel.
  Isso estreita a ressalva da H4: o **sinal** do Δ no nível não depende da raça suposta dentro do intervalo do
  painel; o **tamanho** depende (M1 2023: +14,5 a +68,6).
- **Variação 2017→2024:** continua sem resposta. Em M1 os dois ICs cruzam 0; em M2, o S3b fica acima de 0 por
  pouco ([0,7; 12,5]) e o S3a cruza. Fora da FDR, não muda a decisão "inconclusivo".
- **Limites:** composição de um ano só (AC 2025) aplicada a 2017–2024; faixa acima de R$ 1,2 mi como aproximação
  dos sintéticos (que estão acima do máximo da PNADC); metade não informa raça, e quem informa pode ser diferente
  de quem não informa; o painel de 2026 tem 4,6 milhões de declarantes a menos que o de 2025 (completude não
  confirmada).

## §11 da ficha: mudança proposta (decisão do Felipe)

Trocar a ressalva obrigatória (2º item) por:

> Ressalva obrigatória na mesma tela: o resultado depende da raça suposta para os mais ricos que a pesquisa não
> vê. Com a raça declarada no painel do IRPF de 2026 (metade dos declarantes de renda acima de R$ 1,2 milhão não
> informa), a diferença corrigida fica entre 86% e 119% se todos os que não informaram forem negros, e entre 112%
> e 143% se forem brancos: acima dos 71% a 94% só com a PNADC nos dois casos. Renda anual de todas as fontes,
> adultos de 18 anos ou mais; não é o indicador trimestral do hub. Para 2023, a Fazenda publica números que dão
> cerca de 108%; a diferença não está explicada.

O 1º e o 3º itens ficam como estão.
