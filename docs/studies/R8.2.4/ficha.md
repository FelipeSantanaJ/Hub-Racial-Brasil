# Ficha de pesquisa — `R8.2.4` · Reclassificação racial medida no painel e limites do hiato

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.4` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.4; problema 5 do anexo A) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. Conheço o cenário da Passada A (2,5 p.p. aleatórios = −5,9 p.p.; pobres: hiato 87–93) e a
> variação de −2,75 p.p. em % Branca nas coortes 1950–1990 (2012–2025).

## 1. Pergunta

Entre as mesmas pessoas em entrevistas distintas, quanto `V2010` muda, por tipo de transição, faixa de renda e ano? Quem muda
tem renda diferente? Que faixa de hiato isso permite?

## 2. Tipo

`D` com limites. Não separa mudança de identidade, erro de registro e resposta de outro morador: o dicionário **não traz
informante** [VERIFICADO, 08/11/2026].

## 3. Estimando

- **Bruta:** G_ij,q = % das pessoas com V2010 = i em q que têm V2010 = j em q+1.
- **Líquida acumulada (decide C1):** t = Σ_q (F_BN,q − F_NB,q) / W_q, soma nos 57 pares de trimestres consecutivos, com F em massa
  de pareados e W a massa pareada do par. Calculada em adultos e **em P1 nos dois trimestres** (t_P1, usada no C1).
- **Renda relativa de quem troca:** ρ = (média da renda de B→N em t+1) / M_N,q+1, agregada em 2012–2026, com IC.
- **Tabela de limites:** H_2026T2 e H_2012T1 sob t ∈ {0; 0,5; 1; 1,5; 2; 2,5; 3; t medido; t por coorte} × seleção {ρ medido
  (IC); aleatória (média do grupo de origem); mais pobres (base da distribuição); mais ricos (topo)}.
- **Fórmula:** M_N' = (W_N M_N − τ m_s)/(W_N − τ) e M_B' = (W_B M_B + τ m_s)/(W_B + τ), com τ = t·W_P1.

## 4. População

18+ com V2010 válida (1, 2, 4, 5; 3 e 9 em "outras") nos dois trimestres; pareamento de `bloco_integracao._parear` (mesmas chaves
do H4.2), sem o filtro de raça da origem; peso V1028 de t. Renda: P1 (`VD4016` real). Faixas: quartis de P1 e "fora de P1".

## 5. Método

- **Estimador e EP:** t é soma de razões; influência por pessoa agregada por UPA em **todo o período** (UPA reaparece); variância
  linearizada por Estrato. Bootstrap de Rao-Wu como segundo caminho.
- **Estimativa por coorte (não decide C1):** % Branca por coorte de nascimento de 5 anos, 1950–1990, em 2012 × 2025T3–2026T2; a
  média ponderada dá t_coorte.
- **Tempo:** t por ano; tendência por EWC.
- **Família FDR:** ρ por transição (B→Pa, B→Pr, Pa→B, Pr→B, Pa→Pr, Pr→Pa); tendência à parte.
- **Decisão:** H1 "líquida relevante" se IC de t excluir 0 e |t| ≥ 1 p.p. H2 "seleção nula" se IC de ρ de B→N contiver a média
  da origem, e H3 "só ruído" se as trocas forem simétricas (t com IC contendo 0).
- **EMD:** t soma ~57 taxas; com F ≈ 1% e deff ≈ 2, o EP de cada taxa líquida fica perto de 0,05 p.p. e o de t, perto de 0,3 p.p.
  **Passo de 1 p.p. é detectável; menos que isso, não.** [suposição antes de estimar]
- **Supressão:** n < 30 em célula de transição.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | UF, Estrato, UPA, V1008, V1014, V1016, V1028, V2003, V2007, V2008, V20081, V20082, V2009, V2010, VD4002, VD4016, deflator | 2012T1–2026T2 | `pnadc_extraido_v2`; **não** usa `pnadc_pares_h42` (só tem uma raça) | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Troca líquida relevante Branca→Negra** | t > 0, IC sem zero, |t| ≥ 1 p.p. |
| H2 | **Quem troca é parecido com a média** | ρ entre a média dos dois grupos, sem diferença do previsto sob troca aleatória |
| H3 | **Só ruído simétrico** | G_ij relevantes, t com IC contendo 0 |
| H4 | **Painel subestima o deslocamento** | |t_coorte| > IC_sup de |t| |

## 8. O que refutaria

H1, se t tiver IC com 0 ou |t| < 1. H2, se ρ ficar fora da faixa. H3, se IC de t excluir 0. H4, se |t_coorte| ≤ IC_sup de |t|.

## 9. Armadilhas

- **Fluxos brutos são dominados por ruído** e reversão à média: a taxa bruta não entra no C1, só a líquida.
- Com mudança de informante, o erro de classificação é real, mas não é troca de identidade; **a palavra "reclassificação" aqui inclui as duas coisas.**
- A soma ignora quem nunca é pareado (atrito); deslocamento nos não pareados não é medido.
- ρ em P1 nos dois trimestres é seleção dentro de seleção.
- t_coorte mistura reclassificação, mortalidade e migração diferenciais.
- A tabela vai de 2012T1 para 2026T2 e na direção inversa; a razão não é linear (mostrar as duas).

## 10. Resultados

*(preencher depois de rodar)*

## 11. Afirmações permitidas

*(preencher depois de rodar; deve citar o intervalo compatível com 0–3 p.p. de troca, anexo A)*

## 12. Afirmações proibidas

- "As pessoas mudaram de raça" ou "a identidade mudou" (o dado não separa identidade de registro).
- "A queda é efeito da reclassificação" ou "a reclassificação não importa".

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
