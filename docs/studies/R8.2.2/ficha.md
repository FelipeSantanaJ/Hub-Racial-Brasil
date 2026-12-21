# Ficha de pesquisa — `R8.2.2` · A troca de coleta (presencial, telefone, retorno) mudou a amostra ou a declaração?

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.2` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.2) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. **Não é cego:** conheço a rampa de 2020T4–2021T4 (R8.1.3).

## 1. Pergunta

Nas janelas de 2020T2 (entrada do telefone) e de 2021T3 (retorno gradual ao presencial), há descontinuidade em não resposta,
composição ou distribuição de renda maior que a variação sazonal normal?

## 2. Tipo

`D`. **Limite declarado:** o microdado **não traz modo de coleta por pessoa** [VERIFICADO no dicionário oficial, 08/11/2026:
nenhuma variável de modo nem de informante]. O calendário é **proxy**: não separa modo, pandemia e composição.

Calendário [VERIFICADO: IBGE, Nota Técnica 04/2022 (só telefone de mar/2020 a jun/2021) e Nota Técnica 03/2021 (presencial flexibilizado a partir de 01/07/2021)]: só telefone de mar/2020 a jun/2021;
presencial retomado "paulatinamente" a partir de jul/2021.

## 3. Estimando

Para cada indicador y: Δ_q = y_q − y_(q−1), e D_q = Δ_q − média(Δ do mesmo par de trimestres em 2013–2019). Janelas
pré-fixadas: **J1** = 2020T1→2020T2; **J2** = 2021T2→2021T3. Placebos: os mesmos pares em 2013–2019 (7 cada).

Indicadores: NR (R8.2.1); % P1 entre 18+; em P1 e por raça (Branca, Negra): idade média; % superior completo; % até
fundamental incompleto; % Nordeste; % Sudeste; % com carteira; % conta própria; ln(média); P10, P50, P90 de `VD4016` real;
H (hiato), e % Negra em P1.

**Grupo de rotação:** dentro de cada trimestre, H e % superior completo na visita 1 × visitas 2–5 (a visita 1 de
2020T2–2021T2 nunca foi presencial, e as seguintes podem ter sido na primeira entrevista). Contraste contra 2019.
Também: n e soma de V1028 por visita e trimestre, como proxy de contato perdido.

## 4. População

18+ (indicadores de P1 em P1). Mesmas definições de R8.2.0.

## 5. Método

- **Incerteza:** `variancia`; D_q soma variâncias dos 2 trimestres e do termo médio. Para quantis e H, Rao-Wu com 200 réplicas.
- **Família FDR:** todos os D_q de J1 e J2 da tabela (BH).
- **Decisão:** "descontinuidade" se q < 0,05 **e** |D_q| > máximo de |D| nos 7 placebos. Um indicador pode passar em uma
  janela e não na outra. Modo "alterou H" se D_q de H passar.
- **Rotação:** "efeito de rotação mudou" se o contraste de 2020T2–2021T2 × 2019 tiver IC sem o zero.
- **EMD:** com EP publicado de 1,8 a 4,1 em H por trimestre, EMD ≈ 7–16 p.p. para saltos em H de um trimestre. **Saltos
  menores não são detectáveis** e "não detectado" não significa ausência. Isso vale em especial para H; os indicadores de
  composição têm EP bem menor.
- **Supressão:** n_kish < 30.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | V1016, V1028, V2007, V2009, V2010, VD3004, VD4009, VD4002, VD4016, UF, UPA, Estrato, deflator | 2013T1–2022T4 | `pnadc_extraido_v2` | público |
| Documentos do IBGE | calendário de coleta | 2020–22 | nota técnica e publicações | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **O telefone mudou quem responde** | J1: descontinuidade em composição (instrução sobe, idade sobe) |
| H2 | **O retorno ao presencial reverteu a amostra e reduziu o hiato** | J2: descontinuidade em composição e em H, com sinal contrário a J1 |
| H3 | **Rampa sem salto no calendário** | sem descontinuidade em H em J1 ou J2, com queda gradual |
| H4 | **Efeito de rotação** | visita 1 × demais muda em 2020T2–2021T2 |

## 8. O que refutaria

H1, se nenhum indicador de composição passar em J1. H2, se nem composição nem H passarem em J2. H3, se H passar em J1 ou J2. H4, se o contraste de rotação tiver IC com o zero.

## 9. Armadilhas

- Pandemia e coleta **coincidem**: J1 mostra os dois juntos. Nunca escrever "o telefone causou".
- A saída de ocupados de baixa renda em 2020T2 é real e também muda composição.
- O retorno foi gradual: um salto em J2 não é esperado com nitidez, e ausência de salto não exclui o efeito (viés contra H2).
- Ajustes de calibração posteriores do IBGE podem suavizar saltos.
- 7 placebos dão pouca resolução no máximo.

## 10. Resultados

**Composição muda nas duas janelas, com sinais opostos; H não mostra descontinuidade** (EMD alto). [VERIFICADO no cálculo; sem leitura causal]

| Janela | Indicador | Grupo | D | IC95% | Máx. placebo |
|---|---|---|---|---|---|
| J1 2020T1→2020T2 | pct_p1_18mais | Branca | −5,202 | −5,951 a −4,453 | 0,330 |
| J2 2021T2→2021T3 | pct_p1_18mais | Branca | 1,774 | 1,032 a 2,515 | 0,579 |
| J1 2020T1→2020T2 | pct_p1_18mais | Negra | −6,616 | −7,238 a −5,994 | 0,583 |
| J2 2021T2→2021T3 | pct_p1_18mais | Negra | 1,914 | 1,292 a 2,535 | 0,879 |
| J1 2020T1→2020T2 | pct_negra_p1 | Total | −1,598 | −2,475 a −0,721 | 0,537 |
| J1 2020T1→2020T2 | pct_superior | Branca | 2,249 | 0,860 a 3,638 | 0,385 |
| J2 2021T2→2021T3 | pct_superior | Branca | −1,945 | −3,275 a −0,615 | 0,406 |
| J1 2020T1→2020T2 | pct_ate_fund_inc | Branca | −1,510 | −2,256 a −0,765 | 0,456 |
| J2 2021T2→2021T3 | pct_ate_fund_inc | Branca | 0,924 | 0,212 a 1,635 | 0,558 |
| J1 2020T1→2020T2 | ln_renda_media | Branca | 0,046 | 0,018 a 0,074 | 0,017 |
| J2 2021T2→2021T3 | ln_renda_media | Branca | −0,042 | −0,067 a −0,017 | 0,015 |
| J1 2020T1→2020T2 | pct_superior | Negra | 1,662 | 0,946 a 2,378 | 0,130 |
| J2 2021T2→2021T3 | pct_superior | Negra | −0,983 | −1,692 a −0,275 | 0,262 |
| J1 2020T1→2020T2 | pct_ate_fund_inc | Negra | −1,437 | −2,209 a −0,666 | 0,450 |
| J2 2021T2→2021T3 | pct_ate_fund_inc | Negra | 1,317 | 0,574 a 2,059 | 0,246 |
| J1 2020T1→2020T2 | pct_com_carteira | Negra | 1,428 | 0,478 a 2,379 | 0,519 |
| J1 2020T1→2020T2 | ln_renda_media | Negra | 0,061 | 0,045 a 0,078 | 0,017 |
| J2 2021T2→2021T3 | ln_renda_media | Negra | −0,024 | −0,040 a −0,007 | 0,020 |
| J1 2020T1→2020T2 | P10 | Negra | 129,526 | 68,264 a 190,788 | 28,461 |

H: J1 D = −2,07 (IC −11,79 a 7,64); J2 D = −3,51 (IC −11,52 a 4,51). H3 não refutada; H1 passa; H2 passa em composição, não em H. "Não detectado" não é ausência.

Rotação: % superior da visita 1 × demais, contraste no telefone = 1,36 (IC 0,30 a 2,43), H4 passa em composição; em H, IC contém 0.

**Exploratório, depois de ver o dado (Desvio 23):** entre entrevistas consecutivas, renda nominal idêntica 36% (2018–19), 78% (pares 2020T1–2021T3) e 31% (depois); mesma ocupação 67% / 84% / 65%; mesma cor/raça 84% / 98% / 99%. O fim do regime de renda repetida (2021T4→2022T1) não coincide com a J2 pré-registrada. Carregamento de respostas é [HIPÓTESE]. Média de H: 74,3 (2012–2019), 70,9 (2020T2–2021T4), 65,8 (2022T1–2026T2): a queda persiste depois do regime de renda repetida.

## 11. Afirmações permitidas

> **Aprovada pelo Felipe em 13/11/2026** ("restante está aprovado"). Aplicação em texto público só na Fase 8.

- Nas janelas de 2020 e 2021, a composição de quem trabalha e declara renda mudou além da variação sazonal, em sentidos opostos. O dado não traz modo de coleta e não separa pandemia de coleta.

## 12. Afirmações proibidas

- "A queda de 2021 é artefato do telefone" ou "não tem relação com o telefone" sem os dois limites.
- Qualquer afirmação por pessoa sobre modo de coleta.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
| 2026-11-08 | Claude Code | resultados e proposta da seção 11 (gerados por `r8_f2_relatorio.py`) |
| 2026-11-13 | Claude Code | decisões do Felipe registradas (seção 14) |
| 2026-12-21 | Claude Code | Marca "a confirmar" retirada (nova busca): calendário da coleta pelas Notas Técnicas 04/2022 e 03/2021 do IBGE |

## 14. Decisões do Felipe

- 13/11/2026: "restante está aprovado" — seção 11 aprovada como proposta.
