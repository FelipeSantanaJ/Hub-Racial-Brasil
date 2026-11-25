# Ficha de pesquisa — `R8.2.9` · Indígena: 117% no Censo × 40% na PNADC

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.9` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.9; anexo C, C5; problema 9 do anexo A) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. Conheço I1: 116,84 (Censo) × 39,97 (PNADC 2022T3, 20+, `VD4019`, n = 958).

## 1. Pergunta

Por que o hiato Branca × Indígena é 117% no Censo e 40% na PNADC?

## 2. Tipo

`C`. Decomposição sequencial, dependente da ordem.

## 3. Estimando

H = razão de médias − 1. Discrepância Δ₀ = H_Censo − H_PNADC, em p.p. Parcela de cada passo: variação de H ao harmonizar.

## 4. População

Censo: ocupados 20+ com renda de todos os trabalhos > 0 (como I1). PNADC: idem, 2022T3.

## 5. Método

Passos pré-fixados, nessa ordem, cada um aplicado sobre o anterior; ordem inversa como sensibilidade:

1. **Amostra PNADC:** n = 958 em um trimestre → 2022T1–T4 (e 2021–2023). Mede **tamanho de amostra**.
2. **Universo:** 20+ e 18+; P1 com `VD4016` × `VD4019` (na PNADC). Censo só tem todos os trabalhos (P1080).
3. **Imputação:** só renda não imputada no Censo (MP1080 = 0).
4. **Topo:** ≤ P99,9 nas duas fontes (como I1).
5. **Quesito:** no Censo, P0210 = 5 × P0220 = 1 (Pessoa indígena; ingestão nova de P0220 e P0250).
6. **Situação e território:** Censo urbano × rural; **o microdado público não traz flag de terra indígena** [VERIFICADO no layout, 08/11/2026], então **não se separa TI diretamente**. Proxy: situação do domicílio (D0140), setor (D0120), língua indígena (P0250), e composição por UF. Reponderação do Censo para a distribuição de UF × situação da PNADC.
7. **Composição:** reponderar Censo Indígena para sexo × idade × UF da PNADC.
8. **Pesos:** Kish e influência do topo na PNADC; retirar as 5 maiores rendas indígenas.

- **Incerteza:** Censo: `variancia` com domicílio/UF, como I1; PNADC: Taylor. Passos sem EP próprio são diferenças de estimativas.
- **Família FDR:** não se aplica (decomposição descritiva); o resíduo final tem IC.
- **Decisão (regra do C5):** **explicada** só se, ao fim dos passos que a PNADC e o Censo permitem medir, (a) |resíduo| ≤ 25% de Δ₀ e (b) IC95 do resíduo contém 0 e (c) o passo que mais reduz não for proxy, ou a redução por passos não proxy for ≥ 50% de Δ₀. Caso contrário, **não explicada** e a PNADC **fica fora de toda peça sobre renda indígena**; o Censo é a referência, com a limitação (UF) dita.
- **EMD:** EP de H Indígena na PNADC ≈ 10–12 p.p. (n ≈ 958). Com 12 trimestres (ainda com sobreposição), ≈ 4–6 p.p. **O resíduo pode "conter 0" por falta de poder;** por isso (a) também é exigida.
- **Supressão:** n < 30 ou n_kish < 30 em célula UF × situação.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | V2009, V2010, VD4002, VD4016, VD4019, UF, V1022, V2007, V1028, UPA, Estrato | 2021T1–2023T4 | `pnadc_extraido_v2` | público |
| Censo 2022 (microdados públicos) | P0020, P0100, P0110, P0130, P0150, P0180, P0210, P0220, P0250, P0950, P1080, MP1080; D0120, D0140 | 2022 | zips em `data/raw/externos/censo_2022/microdados`; ingestão nova de P0220, P0250, D0120, D0140 | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Ruído da amostra** | PNADC agregada sobe para perto do Censo |
| H2 | **Cobertura de indígenas rurais e em território** | H do Censo cai ao restringir a urbano; ao reponderar UF × situação, cai para perto de 40% |
| H3 | **Quesito** | P0210 = 5 × P0220 = 1 mexe muito em H |
| H4 | **Renda** | universo, topo e imputação mexem muito |
| H5 | **Não explicável** | resíduo > 25% de Δ₀ |

## 8. O que refutaria

H1, se a PNADC agregada ficar com IC sem H_Censo e distante. H2, se H_Censo urbano não cair ≥ 25% de Δ₀. H3, se o passo 5 mexer < 10% de Δ₀. H4, se os passos 2–4 somarem < 25% de Δ₀. H5, se a regra (a)–(c) passar.

## 9. Armadilhas

- **Explicar não é o mesmo que tornar utilizável:** mesmo explicada por cobertura, a PNADC não representa indígenas de TI, e isso fica dito.
- Censo imputa renda e amostra de 2022 é outra data de referência (jul/2022).
- Peso do Censo público é amostral da versão de acesso público.
- Ordem altera parcelas: reportar as duas ordens.
- Quesito de cor na PNADC não traz "se considera indígena" em localidades indígenas.

## 10. Resultados

**Regra pré-fixada: NÃO explicada → C5 dispara: a PNADC fica fora de toda peça sobre renda indígena; o Censo é a referência, com a limitação (UF) dita.** Resíduo 12,2 (IC 1,1 a 23,3): (a) ≤ 25% de Δ₀ passa; (b) IC contém 0 falha; (c) não proxy 47,0% < 50% falha. [VERIFICADO: H por SQL em todos os passos da ordem direta]

| Passo (ordem direta) | H Censo | H PNADC | Discrepância | % de Δ₀ |
|---|---|---|---|---|
| 0 base (I1) | 116,8 | 40,0 | 76,9 | — |
| amostra: 12 trimestres (2021–2023) | 116,8 | 67,4 | 49,4 | 35,7 |
| renda só não imputada no Censo | 112,8 | 67,4 | 45,4 | 5,2 |
| topo até P99,9 nas duas fontes | 107,7 | 66,4 | 41,3 | 5,3 |
| UF × situação da PNADC no Censo (proxy de cobertura) | 79,2 | 66,4 | 12,8 | 37,1 |
| sexo × UF × idade da PNADC no Censo | 78,6 | 66,4 | 12,2 | 0,8 |

**A decisão depende da ordem.** Na inversa, o resíduo é 6,4, e a regra passaria. Vale a ordem pré-fixada; fica ao Felipe saber disso. O 40% de um trimestre é em boa parte ruído: sem as 5 maiores rendas, sobe; 12 trimestres dão 67,4.

| Sensibilidade lateral | H Censo | H PNADC |
|---|---|---|
| quesito P0220 = 1 no Censo, em vez de P0210 = 5 | 115,8 | 40,0 |
| Censo só urbano (D0140 = 1) | 90,6 | 33,6 |
| Censo só rural (D0140 = 2) | 91,9 | 107,5 |
| Censo indígena sem língua indígena declarada (P0250 ≠ 1) | 103,6 | 40,0 |
| PNADC 18+ e VD4016 (universo P1); 12 trimestres | 116,8 | 65,9 |
| PNADC 2022T3 sem as 5 maiores rendas indígenas | 116,8 | 71,7 |

H1 passa em parte; H2 parcial, por proxy (o layout público não marca TI); H3 refutada; H4 refutada; H5 confirmada pela regra.

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- A PNADC não é usada para renda indígena. O Censo 2022 mostra 117% para Branca × Indígena, entre ocupados 20+ com renda, com detalhamento só por UF.

## 12. Afirmações proibidas

- Usar a PNADC para renda indígena em qualquer peça, se a regra não passar.
- "Indígenas têm hiato menor" a partir da PNADC.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
- 13/11/2026: "restante está aprovado" — ordem pré-fixada mantida (resíduo 12,2; não explicada); C5 vale: PNADC fora de toda peça sobre renda indígena.
