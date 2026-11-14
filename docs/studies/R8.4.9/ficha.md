# Ficha de pesquisa — `R8.4.9` · G4: a PNAD anual 2002–2015 dá poder ao desenho do salário mínimo?

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.9` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.9; fichas `G4` e `G6`) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Bloqueado** (pré-registro; dado não local — Desvio 33) |
| PR | `rumo8/fase4` |

> Seções 1–9 escritas **antes** de rodar (14/11/2026). Conheço o EMD do G4 com a PNADC 2012–2026 (G6): DP de β
> 0,52–1,22 conforme ρ, EMD 1,45–3,41, pior caso 3,41 > 1 → "não roda". A PNAD anual 2002–2015 **não está** em
> `data/raw` (só PNADC). Nenhum número da PNAD anual foi visto.

## 1. Pergunta

Com a PNAD anual 2002–2015 (período de valorização forte do salário mínimo real), o desenho do G4 teria EMD(β) ≤ 1?

## 2. Tipo

Cálculo de poder (G6), não teste. Se der poder, a saída é a ficha e a viabilidade do G4-PNAD; o G4 continua `C`.

## 3. Estimando

O do G4, trocando a fonte:
- **Painel UF × ano**, 2002–2015 sem 2010 (ano de Censo, sem PNAD): 13 ondas × 27 UFs.
- **Hiato:** média de ln(renda do trabalho principal) Branca − Negra, ocupados 18+ com renda > 0, peso da pessoa.
- **Exposição:** E_u = s_Negra,u − s_Branca,u (% com renda ≤ 1,05 SM) em **2002**; sensibilidade com 2002–2003.
- **Regressor:** E_u × ln(SM real), SM nominal de setembro (mês de referência da PNAD) deflacionado pelo INPC
  [a confirmar a série do Hub; se não houver, a do IBGE].
- **EMD:** método da G6 (estimador linear; resíduos de um modelo só com EF de UF e ano; AR(1) por UF; grade de ρ
  {0; 0,5; 0,8} e ρ estimado; pior caso), conferido por simulação.

## 4. População

Ocupados 18+, Branca e Negra, com renda do trabalho principal > 0. **Cobertura:** até 2003 a PNAD não cobria a área
rural de RO, AC, AM, RR, PA e AP [a confirmar]; principal sem a área rural do Norte em todos os anos (área comparável);
sensibilidade com tudo a partir de 2004.

## 5. Método

- **Regra (a da G6, inalterada):** EMD(β) ≤ 1 → escrever a ficha G4-PNAD e a viabilidade (código, ingestão,
  armadilhas) para uma fase futura, **sem estimar β nesta fase**; EMD > 1 → G4 segue **"Bloqueado (por poder)"** com o
  EMD das duas fontes na ficha.
- **Nada de β aqui:** só o EMD (a regra da G6 decide antes de olhar o efeito).
- **Família de testes (FDR):** não se aplica.
- **Verificação independente (regra 3):** DP do estimador pela fórmula AR(1) contra simulação (±25%, a checagem da
  G6); hiato por UF × ano recalculado em DuckDB direto do microdado (1e-9) em 2 anos.

## 6. Dados

PNAD anual (IBGE), microdados 2002–2009 e 2011–2015 (arquivos de pessoas e dicionários de entrada), FTP do IBGE
[URLs, tamanhos e hashes a registrar no MANIFEST]. **Não local:** exige download e ingestão nova (layout de largura
fixa, diferente da PNADC) — Desvio 33, decisão do Felipe antes de baixar.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê |
|---|---|---|
| H1 | **A PNAD anual dá poder** (variação do SM real muito maior em 2002–2015) | EMD(β) ≤ 1 no pior caso |
| H2 | **Não dá** (27 UFs; exposição pouco variável; só 13 ondas) | EMD > 1 |

## 8. O que refutaria

A regra da seção 5, no pior caso da grade de ρ, sem trocar a grade depois de ver.

## 9. Armadilhas

- 13 pontos no tempo: a variação de ln SM real é quase uma tendência; com EF de ano, o que identifica β é E_u ×
  (desvio do SM em relação à média) — pode ser pouco.
- Pesos da PNAD reponderados após o Censo 2010 em algumas edições [a confirmar]; conferir vintage.
- Mudança de questionário (2004: área rural do Norte; 2007: trabalho infantil 5+ anos) [a confirmar].
- Cor/raça da PNAD anual com a mesma pergunta da PNADC, mas reclassificação no período (B2).

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- Qualquer β do G4 nesta fase.
- "O salário mínimo reduziu o hiato" (o G4 é `C`).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

- 14/11/2026, antes de rodar: "decisoes: a  e a" — Desvio 33 (a): baixar as edições 2002–2015 (sem 2010) do FTP do IBGE e escrever a ingestão; só o EMD nesta fase.
