# Relatório — Fase 5 do Rumo ao 8 (Trilha educacional, EF1–EF8)

Gerado por `src/auditoria/r8_f5_relatorio.py` a partir dos CSV/JSON `r8_f5_*`, do git e das fichas; nenhum número digitado à mão. Branch `rumo8/fase5`, a partir de `rumo8/fase4` (Desvio 37), sem push. Fichas: `docs/studies/EF1`–`EF8` (§11 das oito aprovadas pelo Felipe, ver §14 de cada uma). Verificações: [verificacoes_fase5.md](verificacoes_fase5.md) — **877 de 877 ok**.

## Critérios do anexo C nesta fase

| Critério | Resultado |
|---|---|
| **C6, educação** (proibido "explicado por" e "devido à escolaridade") | **cumprido** nas §10–§11 das 8 fichas: 0 uso(s) afirmativo(s); 2 ocorrência(s) só citam a regra ("nunca", "proibido") |
| C3, cotas | usado no EF6 só como a saída C da Fase 4 (Desvio 51 (a)); nenhuma frase afirma efeito das cotas |
| C1, C2, C4, C5 | não tocados nesta fase |

## O que foi feito

| Ficha | Dados | Resultado da regra pré-registrada |
|---|---|---|
| EF1 — níveis e transições | PNADC trimestral (τ1–τ4, P, T0; coortes) | H1 refutada (8 de 10 elos 'difere'); partição 25–29 (2025T3-2026T2) τ3+τ4 = 79,8% [78,1; 81,4] → H3 (elos do superior ≥ 50%); elo dominante τ3; H4 refutada: τ3 e/ou τ4 também convergem |
| EF2 — trabalho precoce | PNADC trimestral, Visita 5, Trimestre 2, painel | EF2.2 18–19: 2016 'parcial', 2025 'sem diferença bruta detectada'; 14–17 2025 'persiste'. H5 refutada pelo sinal (trabalho como motivo −2,3 e −1,4 p.p.) |
| EF3 — fluxo escolar | PNADC (parte A) + Censo Escolar 2024 por escola (parte B, ecológica) | Regra A: 3º EF em 2016 (H1), 6º EF em 2025T3-2026T2 (H2, frágil); H4 não refutada (6 de 6 'dentro do município') |
| EF4 — origem e território | PNAD 2014 (mobilidade), PNADC, D4.4/E7 por UF | 'persiste' em médio e superior (R 0,57–0,65); sobra médio 6,4–11,9 p.p., superior 4,2–9,3 p.p.; corresidência não detectada (EMD 3,6–6,1); EF4.3 descritivo por UF |
| EF5 — rivais R1–R6 | SINASC, SIM, Censo 2022, PNADC Trimestre 2 e Visita 5 | R1 relevante (fecundidade 15–19 N÷B 2,20); R3 transição 'não relevante', EM aos 19 'indeterminado'; R4 τ3 'não suficiente' (W÷B 0,67); R5 citado; R6 não testável |
| EF6 — superior | PNADC 25–29; Censo da Educação Superior 2014–2023 | acesso domina (s3 0,70); segmentação baixa (D 2023 0,051); evasão: não identificado pela declaração (R_N÷R_B 0,65–1,35) |
| EF7 — escola → salário | PNADC 25–29/25–64 (P1 da manchete) | a maior parte fica dentro do nível nas duas escalas: R PPML 0,469 [0,453; 0,486], log 0,427 [0,416; 0,438]; maior elo τ3; 2016 PPML 0,524 |
| EF8 — mapa do funil | só CSV/JSON de EF1–EF7 | elo dominante τ3 decidido nas 3 janelas; H1 não refutada; H2 refutada (elo dominante decidido); leitura alternativa da L7: não decidido (conflito em c1 2016, c2 2016, c2 2025T3-2026T2) |

Leituras e classes completas, com IC, na §10 de cada ficha; frases aprovadas na §11. Todas as classes acima são associacionais ou descritivas: nenhuma linha do mapa é quase-causal (G1 = saída C).

## Números antes e depois

| Número | Antes | Depois |
|---|---|---|
| E1: N2 EM completo aos 19, Branca (2025T3-2026T2) | 81,1 | 81,1 (reproduzido; dif. 8,5e-14) |
| E1: N2 EM completo aos 19, Negra (2025T3-2026T2) | 68,3 | 68,3 (reproduzido; dif. 1,4e-13) |
| E1: N4 superior completo aos 25–29, Branca (2025T3-2026T2) | 34,8 | 34,8 (reproduzido; dif. 9,2e-14) |
| E1: N4 superior completo aos 25–29, Negra (2025T3-2026T2) | 16,3 | 16,3 (reproduzido; dif. 6,0e-14) |
| E6: Medicina, ingressantes negros ÷ brancos (2023) | 0,68 (palavra-chave) | 0,50 pela CINE 0912 (a palavra-chave pega Biomedicina; pendencias_textuais) |
| Hiato da manchete, 2026T2 18+ (âncora do EF7) | 65,66% (R8.3.1) | 65,66% (EF7) |
| Onde a diferença de escolaridade se forma | não medido (só níveis, E1) | elo dominante τ3 (ingresso no superior dado o EM); 79,8% nos elos do superior aos 25–29 |
| Parte do hiato de renda dentro do nível (PPML) | não medido | 46,9% (hiato 67,6% → 35,9% com a distribuição de escolaridade dos brancos) |

## Testes de aceitação (FASE_5)

| Critério | Situação |
|---|---|
| Fichas EF commitadas antes dos resultados, com refutação e frases proibidas | **passou**: as 8 fichas em `d056ab8` (só fichas; §1–9 e §12), antes do primeiro resultado (2026-11-19 16:18); tabela abaixo |
| Nenhuma frase diz "explicado por" nem "devido à escolaridade" | **passou** (lint das §10–§11; ver C6 acima) |
| EF8 contém o ponto de parada de cada ramo e a lista do que exige dado novo | **passou**: 7 elos no mapa, todos com ponto de parada; 8 itens de dado novo |
| Qualidade do campo raça (Censo Escolar, SIM, SINASC) documentada antes dos resultados | **passou**: `r8_f5_qualidade_raca.md` em `f09b3e0` (2026-11-19 14:46); 846/560/560 linhas (Censo Escolar/SIM/SINASC) |
| Verificação independente de ≥ 10 números da trilha | **passou**: 877 de 877 dentro da tolerância |

| Ficha | Pré-registro | Data | 1º resultado | Data | Antes? |
|---|---|---|---|---|---|
| EF1 | d056ab8 | 2026-11-19 10:34 | 47e8c0b | 2026-11-19 16:18 | sim |
| EF2 | d056ab8 | 2026-11-19 10:34 | f7a99f5 | 2026-11-19 18:26 | sim |
| EF3 | d056ab8 | 2026-11-19 10:34 | fbc7939 | 2026-11-19 21:31 | sim |
| EF4 | d056ab8 | 2026-11-19 10:34 | 7ee949b | 2026-11-19 23:26 | sim |
| EF5 | d056ab8 | 2026-11-19 10:34 | c424c27 | 2026-11-20 00:06 | sim |
| EF6 | d056ab8 | 2026-11-19 10:34 | fd2a8c5 | 2026-11-20 09:21 | sim |
| EF7 | d056ab8 | 2026-11-19 10:34 | f728ec8 | 2026-11-20 10:10 | sim |
| EF8 | d056ab8 | 2026-11-19 10:34 | a13b496 | 2026-11-20 10:26 | sim |

Régua (02_REGUA): **Cobertura** — trilha E → superior → salário completa (EF1–EF7) e Preta × Parda como sensibilidade em EF1/EF7; Indígena com cortes próprios em EF1 e EF4.1 (só níveis; n_kish ≥ 30 e CV ≤ 30%), suprimido onde não passa; saúde, habitação e violência ficam para a Fase 6. **Hipóteses rivais** — R1–R4 do EF5 rodadas com refutação; R5 citado de R8.3.3/E7; R6 (discriminação na escola) registrada como lacuna do dado, não como ausência. [INFERIDO]

Outros: `_meta.json` com "-modificado" em `data/processed`: 0. Contagens SIM/SINASC × TabNet: 648 células, 0 diferenças. Replicados do IBGE ÷ Taylor (EF1): 0,952–1,043, 12 de 12 dentro de ±10%.

## O que ficou sem verificação

Ver [verificacoes_fase5.md](verificacoes_fase5.md), seção final. O principal: a DFL do EF4.2, a transição EF → EM do EF3 (fora de publicação até ter segundo cálculo), os EPs por Rao–Wu e o Shapley por elo do EF7 têm uma implementação só.

## O que exige decisão do Felipe

1. **Aprovação da Fase 5** ("aprovo a Fase 5"). As §11 de EF1–EF8 já estão aprovadas, uma a uma (§14 de cada ficha); a regra do gate pede aprovação ficha a ficha, o que já ocorreu.
2. Desvio 37 (informativo): Fase 4 sem merge em `main`; `rumo8/fase5` parte de `rumo8/fase4`. O merge é seu.
3. Herdado da Fase 4: a §11 nova do G1 (adendo 10c) segue proposta; até lá o EF6 usa só a saída C (Desvio 51 (a)).
4. Leitura alternativa da L7 do EF8 ("não decidido") fica registrada na §10, fora da §11.
5. `pendencias_textuais.md`, seção "Fase 5, EF6" (Medicina do E6 pega Biomedicina): só na Fase 8.
6. `docs/auditoria/r8_f5_ef4_rodada1_descartada/r8_f5_ef4_41_replicas.csv.gz` fica fora do commit (pesado; rodada descartada).
