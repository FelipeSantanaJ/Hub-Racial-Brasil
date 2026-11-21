# Relatório — Fase 6 do Rumo ao 8 (Saúde, habitação e violência)

Gerado por `src/auditoria/r8_f6_relatorio.py` a partir dos CSV/JSON `r8_f6_*`, do git e das fichas; nenhum número
digitado à mão. Branch `rumo8/fase6`, a partir de `rumo8/fase5` (Desvio 52), sem push. Fichas: `docs/studies/SA0`–`SA3`,
`HB0`–`HB3`, `VI0`–`VI2` (§11 das onze aprovadas pelo Felipe: sim; ver §14 de cada
uma). Verificações: [verificacoes_fase6.md](verificacoes_fase6.md) — **177 de 179 ok** nas conferências de
implementação; concordância entre fontes diferentes relatada à parte.

A fase produz **análise e ficha, não conteúdo** (FASE_6): nenhum texto público foi editado; o que vira conteúdo é
decisão do Felipe no gate.

## Critérios do anexo C nesta fase

| Critério | Resultado |
|---|---|
| **C2 / C6** ("explicado por", "devido à", resíduo como "discriminação") | lint das §10–§11 das 11 fichas: **0 uso(s) afirmativo(s)**; 12 ocorrência(s) só citam a regra ("nunca", "proibido", "não é") |
| C1, C3, C4, C5 | não tocados nesta fase (nenhuma ficha mede renda, cotas ou I1) |

## O que foi feito

| Ficha | Dados | Resultado da regra pré-registrada |
|---|---|---|
| SA0/VI0/HB0 — qualidade do campo raça | SIM, SINASC, PNS, Censo 2022, PNADC | óbitos < 1 ano: nacional não avaliável em 2015–2022 (> 1/3 das UFs com > 10% sem cor); intenção indeterminada > 20% em parte das UF-anos (VI1 usa limites); Censo/PNADC: nenhuma regra dispara |
| SA1 — mortalidade padronizada | SIM 2022 × Censo 2022 (SIDRA 9606) | todas as causas R_asu 0,95 [0,94; 0,95] → H3 (negra abaixo da branca após idade, sexo e UF); externas 1,27 → H1; circulatórias 'persiste, dentro da margem de ±5%' (Desvio 59) |
| SA2 — infantil, materna, pré-natal | SINASC/SIM 2022–2024 | TMI N÷B 0,74 [0,73; 0,76] 'menor entre negros' (raça do RN; sem linkage); RMM 1,16 [1,08; 1,24] 'maior entre negros'; pré-natal 'persiste' |
| SA3 — PNS | PNS 2019 (2013 só onde o quesito é igual) | A1 autoavaliação 'persiste'; A2 consulta 'acompanha a composição'; A3 plano 'persiste' |
| HB1 — revisão de agregacoes_habitacao.py | PNAD Contínua Visita 1 | checklist de 9 itens: 5 passam, 4 falham (corrigidos, salvo o item 4 = EP, falha conservadora, Desvio 64) → 'corrige' |
| HB2 — Censo 2022 por raça do responsável | Censo 2022 amostra + agregados por setor (universo) | H1 não refutada, H2 refutada, H4 refutada; W (parte dentro de UF × situação) I1 0,06, I2 0,28, I3 0,31, I4 0,20 → 'a maior parte é entre'; universo: parte dentro do município I2 0,23–0,24 (X = 1 e 2) |
| HB3 — condição física × riqueza imobiliária | POF 2017–18 | R PPML 0,344, log 0,228 → 'a maior parte acompanha as condições e a localização'; H2 refutada; sem somar HB2 + H3.4 |
| VI1 — homicídio | SIM 2022 × Censo 2022 | R_asu 2,18 [2,13; 2,23] (limite com todos os Y10–Y34 1,89) 'persiste' → H1; 15–29 2,56; Y35 (registro de intervenção legal) 1,75 × 0,53 por 100 mil/ano (bruta) |
| VI2 — homicídio 15–29 × escolaridade | SIM 2022–2024 × Censo 2022 amostra | razão N÷B L1 2,63, L2 2,09, L3 2,22 (bruta 3,17) → 'acima de 1 dentro de cada nível' → H1; descritivo |

Leituras completas, com IC, na §10 de cada ficha; frases aprovadas na §11. Todas as classes acima são descritivas ou
associacionais; nenhuma ficha afirma causa. Escolaridade, território e condição do domicílio entram como mediadoras
(regra 4).

## Números antes e depois

| Número | Antes | Depois |
|---|---|---|
| Habitação (PNADC Visita 1): `esgoto_adequado` | universo = só quem tem banheiro/sanitário (não declarado) | todos; sem banheiro = não adequado (Desvio 62 (b)); hiato em relação à Branca muda 0,3 a 2,2 p.p. nas 16 células (Indígena: 0,4–2,2, Negra: 0,3–1,0); o universo antigo fica como `esgoto_adequado_com_banheiro` |
| Habitação: banheiro exclusivo 2016 | na série de `tem_banheiro_exclusivo` | fora da série (`tem_banheiro_ou_sanitario_2016`, Desvio 63 (a)) |
| Habitação: indicadores com média alterada (células nas duas versões) | — | esgoto_adequado, tem_banheiro_exclusivo |
| Homicídio 15–29 de 2022 (EF5 R2), Negra / Branca por 100 mil | 68,8 / 22,1 | 68,8 / 22,1 (reproduzido na VI1 e em SQL na VI2) |
| Mortalidade, homicídio, saneamento, saúde por raça com padronização e limites | não medidos no repositório | ver tabela acima (todos novos) |

## Testes de aceitação (FASE_6)

| Critério | Situação |
|---|---|
| Ficha de qualidade do campo raça para cada fonte, antes dos resultados | **passou para SIM, SINASC, PNS (r8_f6_q_pns.csv), Censo 2022 e PNADC (HB0)**: SA0/VI0/HB0 com resultado em 2026-11-20 11:50, antes do 1º resultado de análise (2026-11-20 12:11). **POF (HB3): sem ficha de qualidade própria**; a completude saiu com o resultado do HB3 (0 domicílio(s) sem cor da pessoa de referência; 301 amarelos fora) → **passou em parte** |
| Cada estudo com frases permitidas e proibidas; nenhum causal | **passou**: §12 (proibidas) preenchida em 11 de 11; §11 aprovada em 11 de 11; lint 0 uso(s) |
| Verificação independente de ≥ 5 números por tema | **passou**: tabela abaixo |
| Pré-registro antes dos resultados | **passou**: commits de pré-registro só com fichas: sim; ordem na tabela abaixo |

| Tema | Números verificados (implementação) | Mínimo da FASE_6 |
|---|---|---|
| Saúde | 94 de 96 | ≥ 5 |
| Habitação | 44 de 44 | ≥ 5 |
| Violência | 39 de 39 | ≥ 5 |

| Ficha | Pré-registro | Data | 1º resultado | Data | Antes? |
|---|---|---|---|---|---|
| SA0 | cf43bea | 2026-11-20 11:13 | 5095f61 | 2026-11-20 11:36 | sim |
| VI0 | cf43bea | 2026-11-20 11:13 | 5095f61 | 2026-11-20 11:36 | sim |
| HB0 | cf43bea | 2026-11-20 11:13 | 2dd2783 | 2026-11-20 11:50 | sim |
| SA1 | cf43bea | 2026-11-20 11:13 | 0628c65 | 2026-11-20 12:11 | sim |
| SA2 | cf43bea | 2026-11-20 11:13 | 58f0a5c | 2026-11-20 13:01 | sim |
| SA3 | cf43bea | 2026-11-20 11:13 | b29f176 | 2026-11-20 13:15 | sim |
| HB1 | cf43bea | 2026-11-20 11:13 | a7440fb | 2026-11-20 13:53 | sim |
| HB2 | cf43bea | 2026-11-20 11:13 | cd5afe3 | 2026-11-20 19:46 | sim |
| HB3 | cf43bea | 2026-11-20 11:13 | de3d3cc | 2026-11-20 20:28 | sim |
| VI1 | cf43bea | 2026-11-20 11:13 | 88943e7 | 2026-11-20 20:42 | sim |
| VI2 | cf43bea | 2026-11-20 11:13 | 77cd83f | 2026-11-20 22:08 | sim |

Régua (02_REGUA): **Cobertura** — saúde, habitação e violência com fichas e qualidade do campo raça; Preta × Parda
relatadas em SA1/VI1; Indígena só onde passa a supressão (< 20 óbitos ou n_kish). **Hipóteses rivais** — composição
etária/regional (SA1, VI1), reclassificação da causa (VI1), troca de sinal pela alocação dos sem cor (SA0), raça do RN ×
da mãe (SA2), entre × dentro (HB2), escolaridade (VI2): cada uma com regra que podia dar os dois resultados. [INFERIDO]

Outros: `_meta.json` com "-modificado" em `data/processed`: 0. Textos públicos (README, `conteudo/*.md`) não
citam números de saúde, habitação ou violência por raça [VERIFICADO: busca textual]; PPTX não conferidos. Nenhuma
entrada nova em `pendencias_textuais.md`: a pauta F03 (Saneamento) deve usar o universo novo do esgoto quando for
escrita (Fase 8).

## O que ficou sem verificação

Ver [verificacoes_fase6.md](verificacoes_fase6.md), seção final. Divergências de implementação: SA2: Óbitos < 1 ano 2023, ignorada (parquet × TabNet) (1956 × 1957); SA2: Óbitos < 1 ano 2023, total (parquet × TabNet) (32016 × 32017) — conferência com o TabNet (fonte externa, tolerância 0); 1 óbito sem cor em 2023, registrado como diferença de definição (Desvio 61 (a), decidido pelo Felipe); nada regerado.
Concordância amostra × universo do HB2 (fontes diferentes, tolerância 1 p.p.): X=1: 159 de 168, X=2: 116 de 168, pessoas (própria cor) × SIDRA: 9 de 9.

## O que exige decisão do Felipe

1. **Aprovação da Fase 6** ("aprovo a Fase 6"). As §11 das onze fichas já estão aprovadas, uma a uma (§14).
2. **O que (se algo) vira conteúdo** (GATE da FASE_6). Nenhuma peça pública foi escrita.
3. **POF sem ficha de qualidade do campo raça antes do HB3** (aceite em parte): aceitar a completude relatada na §10 do
   HB3 ou pedir uma ficha HB0-POF.
4. Desvio 52 (informativo): Fase 5 sem merge em `main`; `rumo8/fase6` parte de `rumo8/fase5`. O merge é seu.
5. `docs/auditoria/r8_f5_ef4_rodada1_descartada/r8_f5_ef4_41_replicas.csv.gz` segue fora do commit (pesado; rodada
   descartada da Fase 5).
