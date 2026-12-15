# IR1, S3 — F1: painel do IRPF com raça/cor (15/12/2026)

Pedido do Felipe (15/12): "pode fazer o S3 com o painel da Receita"; coleta pela API pública do painel
(opção A) aprovada no mesmo dia. Branch `ir1/s3`, sem commit. Nenhum hiato calculado nesta fase.

## O que foi feito

- **Fonte.** Painel "Perfil do Beneficiário" do IRPF (Receita, Power BI público, lançado em 02/07/2026), o
  único linkado pela notícia da Receita. Não há exportação; o script `src/ingestion/receita_painel_irpf.py`
  faz a mesma consulta que o navegador faz (`public/reports/querydata`), sem filtro (Brasil), por exercício ×
  raça/cor × faixa de rendimento total, com as somas de declarantes, rendimento total e rendimento tributável.
- **Arquivos.** `data/raw/externos/receita_irpf/painel_perfil/2026-12-12/` (data de atualização do painel):
  `consulta.json`, `resposta.json` (dado primário), `painel_perfil.csv`, `_fonte.json`; MANIFEST regenerado
  (`manifest receita`). O painel é atualizado pela Receita: a coleta não é reproduzível depois de uma
  atualização; a resposta bruta fica guardada com SHA-256.
- **Conferência e composição.** `src/auditoria/ir1_s3_f1.py` → `ir1_s3_f1_conferencia.csv` e
  `ir1_s3_f1_composicao.csv`.

## O que o painel tem

- Exercícios 2025 (AC 2024) e 2026 (AC 2025). **Só o exercício 2026 tem raça/cor**; em 2025 é tudo
  "Não Informado" (o campo entrou na declaração de 2026).
- Faixa de rendimento total em **4 faixas só** (até R$ 200 mil; 200–600 mil; 600 mil–1,2 mi; acima de
  R$ 1,2 mi). É a faixa mais fina do modelo (`faixas_rend_total` tem as mesmas 4).
- No exercício 2026, 49,4% não informaram raça/cor; na faixa acima de R$ 1,2 mi, 48,4%.

## Conferência contra os centis (exercício 2025 = AC 2024)

Descritiva: vi os números antes de pensar em critério, então não há "passa/falha".

| Conferência | Painel | Centis AC 2024 | Diferença |
|---|---:|---:|---:|
| Declarantes | 46.962.478 | 41.676.499 | +12,7% |
| Rendimento total (R$ tri) | 6,111 | 6,089 | +0,4% |
| Pessoas acima de R$ 1,2 mi (RB4, Tabela V) | 360.687 | 326.610 | +10,4% |
| Renda acima de R$ 1,2 mi (RB4, R$ tri) | 1,420 | 1,364 | +4,1% |

Leitura: a renda total bate; o painel conta 5,3 milhões de declarantes a mais com quase nenhuma renda
(provavelmente declarações que os centis não contam). No topo, a diferença de 10% em pessoas e 4% em renda
é compatível com o conceito de rendimento do painel não ser o RB4 (o painel deve incluir doações e heranças;
não está documentado). Para o S3 só interessa a **composição** da faixa de cima, não o nível.

Ponto em aberto: o exercício 2026 tem 42,3 milhões de declarantes, 4,6 milhões a menos que o de 2025, com
renda total maior (R$ 6,86 tri). Não sei se o painel de 2026 está completo; se faltam declarações e a falta
for seletiva por raça, a composição muda. Fica como ressalva.

## Composição S3 (exercício 2026, AC 2025)

Grupos do IR1: branca; negra = preta + parda; outra = amarela + indígena.

| Faixa | Não informado | S3a: NI todo branco (branca / negra) | S3b: NI todo negro (branca / negra) | Só quem informou (branca / negra) |
|---|---:|---:|---:|---:|
| Acima de R$ 1,2 mi | 48,4% | 94,5% / 4,3% | 46,1% / 52,7% | 89,4% / 8,4% |
| R$ 600 mil a 1,2 mi | 43,5% | 90,6% / 7,9% | 47,1% / 51,4% | 83,4% / 13,9% |
| Todas | 49,4% | 81,6% / 17,6% | 32,2% / 67,0% | 63,6% / 34,7% |

Comparação: o S0 do IR1 põe 79,7% de brancos nos sintéticos de 2024 (M1) e 79,1% (M2): dentro do intervalo
S3a–S3b, abaixo da composição de quem informou (89,4%).

## Desvio proposto: IR1-6 (decisão do Felipe)

A ficha (§5) previa o S3 como "composição por faixa de renda do painel de jul/2026". O painel só tem o AC 2025
e 4 faixas, e o IR1 vai de 2017 a 2024. Proposta:

- **(a) recomendado:** os sintéticos de **todos os anos** (2017–2024, M1 e M2) recebem a composição da faixa
  **acima de R$ 1,2 mi** do exercício 2026, fixa no tempo, nos dois limites S3a e S3b. É o mesmo papel do S1/S2
  (limites fixos), só que mais estreitos. Descritivo: fora da família FDR, como S1/S2. Os sintéticos estão
  acima do máximo da PNADC (bem acima de R$ 1,2 mi), então a faixa é uma aproximação, provavelmente com
  menos brancos que o topo real.
- (b) só 2024 (o ano mais perto do AC 2025), sem variação 2017→2024.

Com (a), a F2 acrescenta S3a e S3b ao `combinado()` do `ir1_f3_bfm.py` e roda de novo o bootstrap (S0, S1 e S2
devem sair iguais, o sorteio é determinístico); o relatório compara S3a–S3b com S0 e S1–S2.
