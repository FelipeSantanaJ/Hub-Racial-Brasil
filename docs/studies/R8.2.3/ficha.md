# Ficha de pesquisa — `R8.2.3` · Composição × renda na queda de 2020T3 a 2021T4

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.3` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.3; C1, cláusula de composição) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. Conheço a rampa (R8.1.3), o degrau publicado no P4 e as quedas −16% / −9% da Passada A.

## 1. Pergunta

Da queda do hiato entre 2020T3 e 2021T4, quanto acompanha mudança em quem está em P1 e quanto acompanha renda dentro de P1?
A queda persiste em P4 e nas coortes de nascimento?

## 2. Tipo

`C` (contabilidade). A decomposição não identifica causa e depende da ordem e das células.

## 3. Estimando

- Q_obs = H_2020T3 − H_2021T4, em p.p.
- H*_q = hiato de q reponderado, **dentro de cada raça**, para a composição de P1 de 2019 (média de 4 trimestres).
- Q_fixa = H*_2020T3 − H*_2021T4. **Parcela de composição** = 100 × (Q_obs − Q_fixa) / Q_obs; parcela de renda = o restante.

## 4. População

P1 de cada trimestre; base de composição P1 de 2019. P4 = 18+ com não ocupados em 0. Branca × Negra.

## 5. Método

- **Reponderação tipo DFL** (DiNardo, Fortin & Lemieux 1996, *Econometrica* 64(5), 1001–1044): ω = participação da célula em 2019 / participação
  em q, por raça. **Células principais:** sexo × idade (18–29, 30–39, 40–49, 50–59, 60+) × instrução (4) × região (5) = 200.
  Célula vazia em q: colapsa região, depois instrução; a massa reponderada é relatada.
- **Decisão C1 (principal):** parcela de composição pontual ≥ 50% aciona a frase obrigatória (R8.2.0).
- **Sensibilidades (não decidem):** + posição na ocupação (mediadora: mudar a posição é parte do processo); base = 2020T3 (ordem
  inversa); janela 2020T4→2021T4 (data da rampa em R8.1.3); peso de P1 por UF.
- **Fluxos no painel (segundo caminho, não decide):** pares de trimestres consecutivos 2020T3→2021T4 (5 pares; não há pessoa
  nos dois extremos, pois o intervalo excede as 5 visitas). Para cada par, por raça: estáveis (P1 nos dois), entradas e saídas;
  variação da média decomposta em Δ renda dos estáveis, efeito das entradas e efeito das saídas. Encadeamento por soma.
- **Persistência:** Q em P4 (IC sem zero e mesmo sinal); coortes de nascimento 1950–59, 1960–69, 1970–79, 1980–89, 1990–99.
  "Persiste" se o mesmo sinal aparece em ≥ 4 das 5 coortes.
- **Incerteza:** Rao-Wu, 500 réplicas, independente nos dois trimestres e em 2019; IC percentil e EP.
- **Família FDR:** Q por coorte (5).
- **EMD:** Q_obs = 76,68 − 62,83 = 13,9 p.p., EP 4,63 (publicado em `a2_metricas_hiato`, supondo trimestres independentes).
  Se EP(Q_fixa) for parecido, o IC da parcela tem ≈ ±65 p.p. **É provável que nenhum valor plausível se distinga de 50%;**
  por isso o C1 decide pela estimativa pontual, com o IC ao lado. Parte de Q_obs é o pico de 2020T3 (EP 4,05).
- **Supressão:** n_kish < 30 em coorte.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | UPA, V1008, V1014, V1016, V2003, V2007, V2008, V20081, V20082, V2009, V2010, VD3004, VD4002, VD4016, VD4009, V1028, UF, Estrato, deflator | 2019T1–2022T1 | `pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Quase só composição** | parcela de composição ≥ 50% |
| H2 | **Renda dentro de P1** | parcela de composição < 50% |
| H3 | **Queda específica de P1** | Q em P4 com IC contendo 0 |
| H4 | **Queda ampla** | Q em P4 > 0 e mesmo sinal em ≥ 4 de 5 coortes |

## 8. O que refutaria

H1, parcela < 50%. H2, parcela ≥ 50%. H3, Q_P4 com IC sem zero. H4, Q_P4 com IC com zero ou sinal comum em menos de 4 coortes.

## 9. Armadilhas

- **Células não captam tudo:** composição residual dentro da célula fica em "renda". A parcela é **limite inferior da composição
  observada em células**, não a composição total.
- 2020T3 é pandemia: a base de 2019 é fora da janela e pode dar parcela fora de [0; 100]. Reporta-se o valor, sem truncar.
- Parcela é razão com denominador incerto; o IC pode ser largo.
- Reclassificação não é tratada aqui (R8.2.4).
- Instrução e posição são mediadoras: composição não significa "explicação" da queda racial.

## 10. Resultados

**Parcela de composição 17,8% (IC percentil −15,8 a 35,9): < 50%, a frase obrigatória do C1 não dispara.** H2 fica; H1 refutada. [VERIFICADO: pontuais por SQL]

| Especificação | Q_obs | Q_fixa | Composição (%) | IC percentil |
|---|---|---|---|---|
| principal (sexo×idade×instrução×região; base 2019) | 13,86 | 11,40 | 17,8 | −15,8 a 35,9 |
| + posição na ocupação | 13,86 | 10,07 | 27,3 | −6,8 a 51,3 |
| UF em vez de região | 13,86 | 11,28 | 18,6 | −20,8 a 40,2 |
| janela da rampa 2020T4→2021T4 | 12,40 | 8,39 | 32,3 | 8,3 a 61,1 |
| base = 2020T3 | 13,86 | 11,32 | 18,3 | −6,8 a 38,6 |

Persistência: P4 Q = 19,5 (IC 9,4 a 29,6), H3 refutada. Coortes: mesmo sinal em 5 de 5; H4 passa pela regra, mas nenhuma coorte tem q < 0,05:

| Coorte | Q | IC95% | q BH |
|---|---|---|---|
| coorte 1950–59 | 3,9 | −25,7 a 33,5 | 0,798 |
| coorte 1960–69 | 19,0 | −0,6 a 38,7 | 0,144 |
| coorte 1970–79 | 8,8 | −7,2 a 24,8 | 0,467 |
| coorte 1980–89 | 15,6 | 2,6 a 28,7 | 0,095 |
| coorte 1990–99 | 3,9 | −5,3 a 13,1 | 0,510 |

**O segundo caminho não fecha.** Encadeando as mesmas pessoas, a variação de ln(M_B/M_N) soma 0,021 lp (estáveis 0,014; entradas 0,040; saídas −0,032), contra 0,082 lp no corte transversal. Esse caminho está contaminado pelo regime de respostas repetidas (Desvio 23), então não confirma nem refuta a parcela. Maior parte da queda não aparece entre as mesmas pessoas [VERIFICADO no cálculo]; por quê é [HIPÓTESE].

Só células observadas: é limite inferior da composição, e reclassificação não está aqui.

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- Na queda de 2020T3 a 2021T4, a composição por sexo, idade, instrução e região acompanha cerca de 18% (IC −16 a 36%). A composição não observada fica de fora.

## 12. Afirmações proibidas

- "A queda é só composição" ou "é só renda".
- "Explicada por" (usar "acompanha").

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |
| 2026-12-19 | Claude Code | Referências conferidas na web e marcas "a confirmar" retiradas (revisão de 17/12/2026, T9, achado 18) |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
