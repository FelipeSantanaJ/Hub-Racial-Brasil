# Ficha de pesquisa — `R8.2.2` · A troca de coleta (presencial, telefone, retorno) mudou a amostra ou a declaração?

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.2` (`docs/rumo8/FASE_2_estimando_e_rivais.md`, Q2.2) |
| Onda | Rumo ao 8, Fase 2 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-08 / 2026-11-08 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase2` |

> Seções 1–9 escritas antes de rodar. **Não é cego:** conheço a rampa de 2020T4–2021T4 (R8.1.3).

## 1. Pergunta

Nas janelas de 2020T2 (entrada do telefone) e de 2021T3 (retorno gradual ao presencial), há descontinuidade em não resposta,
composição ou distribuição de renda maior que a variação sazonal normal?

## 2. Tipo

`D`. **Limite declarado:** o microdado **não traz modo de coleta por pessoa** [VERIFICADO no dicionário oficial, 08/11/2026:
nenhuma variável de modo nem de informante]. O calendário é **proxy**: não separa modo, pandemia e composição.

Calendário [VERIFICADO: IBGE, documentos 2021–22; detalhes de operação a confirmar]: só telefone de mar/2020 a jun/2021;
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

*(preencher depois de rodar)*

## 11. Afirmações permitidas

*(preencher depois de rodar)*

## 12. Afirmações proibidas

- "A queda de 2021 é artefato do telefone" ou "não tem relação com o telefone" sem os dois limites.
- Qualquer afirmação por pessoa sobre modo de coleta.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-08 | Claude Code | criação (seções 1–9) |
