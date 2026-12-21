# Ficha de pesquisa — `R8.4.9` · G4: a PNAD anual 2002–2015 dá poder ao desenho do salário mínimo?

| Campo | Valor |
|---|---|
| ID no plano | `R8.4.9` (`docs/rumo8/FASE_4_causal_g1.md`, tarefa 4.9; fichas `G4` e `G6`) |
| Onda | Rumo ao 8, Fase 4 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-14 / 2026-11-14 |
| Estado de publicação | **Bloqueado (por poder)** — EMD pior caso 1,43 > 1 (§10) |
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
  [SIDRA 1736, `sidra_1736_inpc_setembro_2002_2015.json`, como no G4].
- **EMD:** método da G6 (estimador linear; resíduos de um modelo só com EF de UF e ano; AR(1) por UF; grade de ρ
  {0; 0,5; 0,8} e ρ estimado; pior caso), conferido por simulação.

## 4. População

Ocupados 18+, Branca e Negra, com renda do trabalho principal > 0. **Cobertura:** até 2003 a PNAD não cobria a área
rural de RO, AC, AM, RR, PA e AP [conferido no dado: 2004 é o primeiro ano com a área rural do Norte]; principal sem a área rural do Norte em todos os anos (área comparável);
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
- Pesos da PNAD reponderados após o Censo 2010 em algumas edições [2001–2012 reponderados pela projeção de 2013, nota técnica do IBGE]; conferir vintage.
- Mudança de questionário (2004: área rural do Norte [VERIFICADO: release da PNAD 2004 do IBGE]; 2007: trabalho infantil 5+ anos [NÃO CONFIRMADO: 5–9 anos investigado desde 1992; em 2007 só muda o código `V4705`→`V4805`, ainda 10+]).
- Cor/raça da PNAD anual com a mesma pergunta da PNADC, mas reclassificação no período (B2).

## 10. Resultados

Rodado em 14/11/2026 (código 2148282, antes de rodar; `src/auditoria/r8_f4_g4.py`; saídas
`docs/auditoria/r8_f4_g4_emd.csv` e `r8_f4_g4_painel.csv`). Dado: 13 edições baixadas do FTP do IBGE (MANIFEST,
seção da Fase 4); 2002–2012 com os pesos reponderados após o Censo 2010 (`reponderacao_2001_2012`), 2013–2015 da
pasta do ano. Ingestão `src/ingestion/pnad_anual.py`.

**Implementação (fixada antes de rodar o EMD):** ocupação na semana = `V4705` em 2002–2006 e `V4805` de 2007 em
diante [VERIFICADO: dicionários; o input SAS de 2013–2015 rotula `V4805` como "365 dias", o dicionário diz "semana de
referência"]; renda = `V4718` (999 999 999 999 → ausente); SM nominal de setembro {200, 240, 260, 300, 350, 380, 415,
465, 545, 622, 678, 724, 788} [VERIFICADO: é a moda ponderada de `V4718` entre 0,5 e 2 SM nos 13 anos]; INPC de
setembro, SIDRA tabela 1736 (número-índice). Peso das UFs = população de P1 (Branca + Negra) no ano da exposição.
Na sensibilidade "todas as áreas" a exposição é de 2004 (primeiro ano com a área rural do Norte), não de 2002.

| Especificação | UF × ano válidos | ρ̂ | EMD ρ = 0 | EMD ρ̂ | EMD ρ = 0,5 | EMD ρ = 0,8 | **Pior caso** | Regra |
|---|---|---|---|---|---|---|---|---|
| Principal (área comparável; E 2002) | 350 de 351 | 0,207 | 0,85 | 1,00 | 1,25 | 1,43 | **1,43** | H2 |
| E 2002–2003 (área comparável) | 350 de 351 | 0,207 | 0,91 | 1,07 | 1,33 | 1,52 | **1,52** | H2 |
| Todas as áreas, 2004–2015 (E 2004) | 297 de 297 | 0,221 | 1,36 | 1,58 | 1,89 | 2,06 | **2,06** | H2 |
| PNADC 2012–2026 (G6, publicado) | — | 0,507 | 1,45 | 2,31 | 2,30 | 3,41 | **3,41** | não roda |

**Pela regra da §5 (pior caso da grade de ρ), H2: a PNAD anual não dá poder; o G4 segue "Bloqueado (por poder)".**
[VERIFICADO] A PNAD anual reduz o EMD do pior caso de 3,41 para 1,43 (−58%), mas não chega a 1. Com o ρ estimado
(0,21), o EMD é 1,0003, encostado no limiar; com erros independentes (ρ = 0), 0,85. A regra usa o pior caso e não foi
trocada depois de ver.

Verificação (regra 3; `r8_f4_verif.csv`, itens R8.4.9): hiato UF × ano de 2002 e 2015 recalculado em DuckDB direto do
texto bruto, com as posições do dicionário em Excel (máx. |dif| 5,6e-13 e 2,3e-13; tolerância 1e-9); DP pela fórmula
AR(1) contra 2.000 simulações nas 12 combinações (máx. 2,4%; tolerância 25%); SM nos 13 anos (exato). 27 de 27.

Não verificado: a vintage de 2013–2015 (pesos originais) é a mesma projeção da reponderação de 2002–2012
[INFERIDO: nota técnica da reponderação 2001–2012 (projeção de 2013) e release da PNAD 2013, que saiu com a mesma projeção; 2014–2015 sem reponderação própria]. Nenhum β foi estimado.

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).
- "Com a PNAD anual 2002–2015, o menor efeito detectável do salário mínimo sobre o hiato seria de 1,4 (pior caso),
  contra 3,4 na PNAD Contínua; o desenho segue sem poder pelo critério pré-fixado (≤ 1)."
- "O G4 não foi estimado: não detectar não seria evidência de ausência de efeito."

## 12. Afirmações proibidas

- Qualquer β do G4 nesta fase.
- "O salário mínimo reduziu o hiato" (o G4 é `C`).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-14 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-14 | Claude Code | §10 e §11 (proposta) depois de rodar; estado segue Bloqueado (por poder) |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): INPC pela SIDRA 1736 (arquivo do G4); área rural do Norte só a partir de 2004, conferido no dado |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2b, fonte externa): vintage: reponderação 2001–2012 pela projeção de 2013 (nota técnica do IBGE) e PNAD 2013 com a mesma projeção (release do IBGE); 2014–2015 segue INFERIDO |
| 2026-12-21 | Claude Code | Marca "a confirmar" de 2004 retirada (nova busca): o release da PNAD 2004 do IBGE confirma a inclusão do rural de RO, AC, AM, RR, PA e AP; 2007 segue a confirmar |
| 2026-12-21 | Claude Code | Marca "a confirmar" de 2007 trocada por NÃO CONFIRMADO (nova busca): o IBGE lista o trabalho de 5 a 9 anos como tema da PNAD desde 1992; nos input SAS, a condição de ocupação muda de `V4705` (2006) para `V4805` (2007) com o mesmo rótulo "10 ou +"; nenhuma fonte achada para mudança em 2007 |

## 14. Decisões do Felipe

- 14/11/2026, antes de rodar: "decisoes: a  e a" — Desvio 33 (a): baixar as edições 2002–2015 (sem 2010) do FTP do IBGE e escrever a ingestão; só o EMD nesta fase.
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
