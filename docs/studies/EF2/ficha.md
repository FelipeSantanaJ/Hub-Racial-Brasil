# Ficha de pesquisa — `EF2` · Trabalho precoce e a escolha estudar × trabalhar (14–19 anos)

| Campo | Valor |
|---|---|
| ID no plano | `EF2` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Nenhum número de trabalho de 14–19 anos por raça foi visto
> nesta fase; os módulos Educação (Trimestre 2) e Trabalho de crianças e adolescentes (Visita 5) ainda não foram
> baixados.

## 1. Pergunta

Jovens negros de 14–19 anos trabalham mais e mais cedo do que brancos? A diferença persiste entre jovens de domicílios
com a mesma renda per capita e pais com a mesma escolaridade? E, no painel da PNADC, começar a trabalhar precede sair da
escola, ou o contrário?

## 2. Tipo

`D`/`C`. Proporções, diferenças condicionais e ordem temporal no painel de 5 visitas. Trabalho na adolescência é
**mediadora** e pode ser consequência do abandono (causalidade reversa); a ordem temporal no painel não identifica efeito
(pode haver um choque comum, p. ex. perda de renda do domicílio, que precede as duas coisas).

## 3. Estimando

- **EF2.1 — situação de 14–19:** % que só estuda, estuda e trabalha, só trabalha, nem estuda nem trabalha
  (`V3002`; ocupado `VD4002` = 1), por raça × sexo × idade simples; horas habituais (`V4039`) e renda do trabalho
  (`VD4019`, real) entre os que trabalham. Janelas 2016 e 2025T3–2026T2; série anual dos 2º trimestres.
- **EF2.2 — diferença condicional:** diferença Negra − Branca em Pr(trabalha) aos 14–17 e aos 18–19, bruta e
  condicional a (i) décimo de renda domiciliar per capita **sem a renda do próprio jovem** (T4, recalculado), (ii)
  escolaridade máxima de responsável/cônjuge (4 grupos, H1; só corresidentes), (iii) (i)+(ii)+UF+área (`V1022`,
  `V1023`)+idade+sexo. Estimador: reponderação DFL (dá aos negros a distribuição de covariáveis dos brancos) e,
  como segunda especificação, MQO linear com as mesmas covariáveis. Razão R = condicional ÷ bruta.
- **EF2.3 — ordem temporal (painel, pares de visitas consecutivas, 2016T1–2019T4 e 2022T2–2026T2):** entre jovens de
  14–17 que **frequentam e não trabalham** em t: a = Pr(começa a trabalhar em t+1); entre os que frequentam em t:
  b1 = Pr(sai da escola em t+1 | trabalha em t), b0 = Pr(sai | não trabalha em t), contraste b1 − b0; entre os que **não**
  frequentam e não trabalham em t, c = Pr(começa a trabalhar em t+1). Por raça.
- **EF2.4 — motivo declarado (Trimestre 2, 2016–19, 2022–25):** entre 14–29 que não frequentam e não concluíram o
  médio, distribuição do motivo principal de não frequentar (precisa trabalhar/procurar trabalho; afazeres domésticos ou
  cuidado; gravidez; não tem interesse; outros) [`V3034` 2016–18 e `V3034C` 2019–25; §13 e Desvio 43], por raça ×
  sexo. Diferença Negra − Branca em "trabalho" em p.p.
- **EF2.5 — trabalho infantil (Visita 5, 2016–19, 2022–25):** % de 5–17 em trabalho infantil segundo o conceito do
  módulo [`SD06004`, Nota técnica 01/2020; §13], por raça e faixa (5–13, 14–15, 16–17).

## 4. População

- **Universo:** pessoas de 14–19 (EF2.1–EF2.3), 14–29 fora da escola sem médio (EF2.4), 5–17 (EF2.5); PNADC
  trimestral, Trimestre 2 e Visita 5 com os pesos de cada arquivo.
- **Raça:** Branca × Negra; Preta, Parda, Indígena secundárias.
- **Exclusões:** EF2.2 (ii) só corresidentes (14–17: quase todos; 18–19: menos) — viés de corresidência quantificado
  como no H1 (% corresidente por raça e idade; desfecho entre corresidentes × não).

## 5. Método

- **Incerteza:** linearização Estrato/UPA; DFL com EP por bootstrap de Rao–Wu (200 réplicas, reestimando os pesos de
  reponderação em cada réplica); painel com cluster na UPA.
- **Regra (EF2.2, pré-fixada, aos 14–17 e aos 18–19 separadamente):**
  - **"some com renda e origem"** se o IC 95% da diferença condicional (iii) incluir 0 **e** R ≤ 0,25;
  - **"persiste"** se o IC excluir 0 **e** R ≥ 0,5;
  - **"parcial"** nos demais casos.
  - A bruta precisa ter IC excluindo 0; senão, "sem diferença bruta detectada" e o resto é descritivo.
- **Regra (EF2.3):** **"trabalho precede saída"** se b1 − b0 > 0 com IC excluindo 0 em ambos os grupos raciais;
  **"sem ordem detectada"** se IC incluir 0; a diferença racial em b1 − b0 é descritiva. Reverso: c > a com IC excluindo 0
  indica que começar a trabalhar segue a saída ao menos tanto quanto a precede. As duas leituras podem valer juntas.
- **Família de testes (FDR):** EF2.2 {bruta, condicional (iii)} × {14–17, 18–19} × {2016, 2025–26} = 8; EF2.3
  {b1 − b0 por raça, c − a por raça} × {pré-2020, pós-2022} = 8; total 16, BH.
- **EMD:** 2,80 × EP realizado, ao lado de cada diferença.
- **Supressão:** n_kish ≥ 30 e CV ≤ 30%.
- **Verificação independente:** EF2.1 (4 proporções × 2 raças, janela recente) em DuckDB SQL (1e-9); DFL contra o MQO
  com pesos de probabilidade calculado em `statsmodels` (ponto da reponderação reproduzido por segunda implementação em
  numpy, 1e-9); EF2.3 a e b em SQL a partir dos pares (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNADC trimestral | `V2009`, `V2010`, `V2007`, `V2005`, `V3002`, `VD3004`, `VD4002`, `V4039`, `VD4019`, `VD5008`/`VD5011` [renda sem o jovem pelo `VD5007`, décimos pelo `VD5008`; §13], `V1022`, `V1023`, `UF` | 2016–2026 | `pnadc_extraido_v2` | público |
| Painel PNADC (pares) | as mesmas + chave de pessoa (`V1008`, `V1014`, `V2003`, data de nascimento) | 2016T1–2019T4, 2022T2–2026T2 | a montar (como `pnadc_pares_*`) | público |
| PNADC anual Trimestre 2 (Educação) | motivo de não frequentar (`V3034`/`V3034C`; §13) | 2016–19, 2022–25 | baixar (FTP IBGE; MANIFEST) | público |
| PNADC anual Visita 5 (Trabalho de crianças e adolescentes) | módulo (`SD06004`; §13) | 2016–19, 2022–25 | baixar (FTP IBGE; MANIFEST) | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Pobreza do domicílio:** jovens negros trabalham mais porque vêm de domicílios mais pobres e com pais menos escolarizados | regra EF2.2 dá "some com renda e origem" |
| H2 | **Diferença além de renda e origem observadas** | regra EF2.2 dá "persiste" |
| H3 | **Trabalho precede a saída da escola** | b1 − b0 > 0 (IC excluindo 0) |
| H4 | **Saída precede o trabalho (reversa)** | c > a (IC excluindo 0) e b1 − b0 com IC incluindo 0 |
| H5 | **Motivo declarado:** "precisa trabalhar" pesa mais para negros entre quem saiu sem o médio | diferença Negra − Branca em "trabalho" > 0 com IC excluindo 0 |

## 8. O que refutaria

- H1 refutada se EF2.2 der "persiste"; H2 refutada se der "some com renda e origem". "Parcial" não refuta nenhuma
  e é dito assim.
- H3 refutada se b1 − b0 tiver IC incluindo 0 nas duas janelas; H4 refutada se c ≤ a (IC).
- H5 refutada se o IC da diferença incluir 0 ou se o sinal for oposto.
- Se o motivo de não frequentar não existir no dicionário do Trimestre 2 com a granularidade acima, EF2.4 fica
  "Bloqueado (por dado)" e o desvio é registrado; não se substitui por outro item.

## 9. Armadilhas

- **Causalidade reversa e choque comum:** perda de renda ou de um responsável pode causar ao mesmo tempo trabalho e
  saída; a ordem t → t+1 (trimestral) não separa.
- **Renda do próprio jovem** entra na renda domiciliar: por isso a per capita é recalculada sem ela (senão o controle é
  mecânico).
- **Atrito do painel diferencial por raça** (R8.3.5: sinal não identificado sem suposições sobre o atrito); relatar a
  taxa de atrito por raça e não estender limites aqui (fora do escopo; vai como limitação).
- **Regime de respostas repetidas 2020T1–2021T4** (Desvio 23): pares dessa janela excluídos.
- **Trabalho não remunerado, afazeres e autoconsumo** não entram em `VD4002`; só a Visita 5 os vê para 5–17.
- **Proxy:** respostas de jovens dadas por outro morador; motivo declarado é percepção de quem responde.
- **Corresidência** aos 18–19 seleciona (H1).

## 10. Resultados

<!-- r8f5:ef2:inicio -->
Rodado em 19/11/2026 (`src/auditoria/r8_f5_ef2.py`; verificação `src/auditoria/r8_f5_ef2_verif.py`; tabelas em
`docs/auditoria/r8_f5_ef2_*.csv`; regras em `r8_f5_ef2_decisao.json`). Leituras fixadas antes de rodar: seção 13
(0e6fdf3). Desvios 42 (EF2.2 na Visita 5, 2016 e 2025) e 43 (EF2.4 em duas séries), decididos pelo Felipe antes de
qualquer resultado. Proporções em %, diferenças Negra − Branca em p.p.; EMD = 2,80 × EP.

**Hipóteses (§7–§8)**

| Hipótese | Resultado pela regra |
|---|---|
| H1 (pobreza do domicílio) | **refutada em 2025 14–17 (células: 2016 14–17: sem diferença bruta detectada; 2016 18–19: parcial; 2025 14–17: persiste; 2025 18–19: sem diferença bruta detectada)** |
| H2 (além de renda e origem) | **não refutada em nenhuma célula** |
| H3 (trabalho precede saída) | **não refutada: b1 − b0 > 0 (IC excluindo 0) nas duas raças em 2 de 2 janelas** |
| H4 (saída precede trabalho) | **c > a (IC excluindo 0) em 4 de 4 raça × janela; a outra parte da previsão (b1 − b0 com IC incluindo 0) não ocorre: as duas ordens coexistem** |

**EF2.1 — situação aos 14–17 e 18–19 (PNADC trimestral; sexo total)**

| Janela | Idade | Medida | Branca | Negra | N − B | IC 95% | EMD |
|---|---|---|---|---|---|---|---|
| 2016 | 14–17 | só estuda | 81,4 | 79,4 | −2,0 | [−2,8; −1,2] | 1,1 |
| 2016 | 14–17 | estuda e trabalha | 9,5 | 9,4 | −0,0 | [−0,6; 0,6] | 0,9 |
| 2016 | 14–17 | só trabalha | 2,6 | 2,7 | 0,0 | [−0,3; 0,3] | 0,4 |
| 2016 | 14–17 | nem estuda nem trabalha | 6,5 | 8,5 | 2,1 | [1,6; 2,5] | 0,7 |
| 2016 | 14–17 | horas habituais (trabalho principal), quem trabalha | 28,7 | 27,3 | −1,4 | [−2,0; −0,7] | 0,9 |
| 2016 | 14–17 | renda real do trabalho (VD4019), quem trabalha | 1036,8 | 842,3 | −194,5 | [−227,5; −161,4] | 47,2 |
| 2016 | 18–19 | só estuda | 31,1 | 30,3 | −0,8 | [−2,1; 0,5] | 1,8 |
| 2016 | 18–19 | estuda e trabalha | 14,8 | 12,2 | −2,7 | [−3,6; −1,8] | 1,3 |
| 2016 | 18–19 | só trabalha | 25,0 | 23,4 | −1,6 | [−2,7; −0,4] | 1,6 |
| 2016 | 18–19 | nem estuda nem trabalha | 29,1 | 34,1 | 5,1 | [3,8; 6,3] | 1,7 |
| 2016 | 18–19 | horas habituais (trabalho principal), quem trabalha | 37,5 | 35,9 | −1,5 | [−2,0; −1,1] | 0,7 |
| 2016 | 18–19 | renda real do trabalho (VD4019), quem trabalha | 1530,8 | 1295,6 | −235,2 | [−275,5; −195,0] | 57,5 |
| 2025T3–2026T2 | 14–17 | só estuda | 84,4 | 83,7 | −0,6 | [−1,6; 0,3] | 1,4 |
| 2025T3–2026T2 | 14–17 | estuda e trabalha | 10,1 | 9,6 | −0,5 | [−1,2; 0,2] | 1,0 |
| 2025T3–2026T2 | 14–17 | só trabalha | 1,5 | 2,1 | 0,6 | [0,3; 0,8] | 0,4 |
| 2025T3–2026T2 | 14–17 | nem estuda nem trabalha | 4,0 | 4,5 | 0,6 | [−0,1; 1,3] | 1,0 |
| 2025T3–2026T2 | 14–17 | horas habituais (trabalho principal), quem trabalha | 26,9 | 27,0 | 0,2 | [−0,7; 1,0] | 1,2 |
| 2025T3–2026T2 | 14–17 | renda real do trabalho (VD4019), quem trabalha | 1136,9 | 986,9 | −150,0 | [−196,2; −103,9] | 66,0 |
| 2025T3–2026T2 | 18–19 | só estuda | 31,0 | 26,3 | −4,8 | [−6,3; −3,2] | 2,2 |
| 2025T3–2026T2 | 18–19 | estuda e trabalha | 18,5 | 13,0 | −5,5 | [−6,9; −4,1] | 2,0 |
| 2025T3–2026T2 | 18–19 | só trabalha | 27,4 | 32,1 | 4,6 | [3,1; 6,1] | 2,2 |
| 2025T3–2026T2 | 18–19 | nem estuda nem trabalha | 23,1 | 28,7 | 5,7 | [4,3; 7,0] | 1,9 |
| 2025T3–2026T2 | 18–19 | horas habituais (trabalho principal), quem trabalha | 36,6 | 36,6 | −0,0 | [−0,5; 0,5] | 0,7 |
| 2025T3–2026T2 | 18–19 | renda real do trabalho (VD4019), quem trabalha | 1699,0 | 1553,6 | −145,4 | [−193,2; −97,5] | 68,4 |

Por sexo, 18–19:

| Janela | Sexo | Situação | Branca | Negra | N − B | IC 95% |
|---|---|---|---|---|---|---|
| 2016 | Homem | estuda e trabalha | 15,9 | 15,0 | −1,0 | [−2,2; 0,3] |
| 2016 | Homem | só trabalha | 29,7 | 29,1 | −0,5 | [−2,2; 1,1] |
| 2016 | Homem | nem estuda nem trabalha | 24,5 | 26,8 | 2,3 | [0,6; 3,9] |
| 2016 | Mulher | estuda e trabalha | 13,8 | 9,3 | −4,5 | [−5,7; −3,2] |
| 2016 | Mulher | só trabalha | 20,5 | 17,6 | −2,9 | [−4,5; −1,3] |
| 2016 | Mulher | nem estuda nem trabalha | 33,5 | 41,7 | 8,2 | [6,4; 10,0] |
| 2025T3–2026T2 | Homem | estuda e trabalha | 17,3 | 12,7 | −4,6 | [−6,8; −2,4] |
| 2025T3–2026T2 | Homem | só trabalha | 33,8 | 38,7 | 4,9 | [2,6; 7,3] |
| 2025T3–2026T2 | Homem | nem estuda nem trabalha | 20,7 | 24,8 | 4,0 | [2,3; 5,8] |
| 2025T3–2026T2 | Mulher | estuda e trabalha | 19,5 | 13,3 | −6,2 | [−8,1; −4,4] |
| 2025T3–2026T2 | Mulher | só trabalha | 21,9 | 24,5 | 2,6 | [0,7; 4,6] |
| 2025T3–2026T2 | Mulher | nem estuda nem trabalha | 25,1 | 33,3 | 8,1 | [6,2; 10,1] |

**EF2.2 — diferença em Pr(trabalha), bruta e condicional (Visita 5; DFL com EP Rao–Wu, 200 réplicas)**

| Ano | Idade | Universo | Espec. | Estimador | N − B (p.p.) | IC 95% | EMD | R | MQO (p.p.) | q BH |
|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 14–17 | todos | bruta | razão de totais | 0,76 | [−0,26; 1,78] | 1,45 | — | — |  |
| 2016 | 14–17 | todos | (i) | DFL | 0,83 | [−0,33; 1,99] | 1,66 | 1,09 | 0,36 |  |
| 2016 | 14–17 | corresidentes | bruta | razão de totais | 0,82 | [−0,26; 1,89] | 1,54 | — | — | 0,156 |
| 2016 | 14–17 | corresidentes | (ii) | DFL | 0,09 | [−1,01; 1,18] | 1,56 | 0,11 | −0,34 | 0,156 |
| 2016 | 14–17 | corresidentes | (iii) | DFL | 1,43 | [−0,26; 3,13] | 2,42 | 1,75 | 0,44 | 0,121 |
| 2016 | 18–19 | todos | bruta | razão de totais | −2,99 | [−5,33; −0,66] | 3,34 | — | — |  |
| 2016 | 18–19 | todos | (i) | DFL | −3,58 | [−6,27; −0,89] | 3,84 | 1,19 | −4,79 |  |
| 2016 | 18–19 | corresidentes | bruta | razão de totais | −3,28 | [−5,93; −0,62] | 3,79 | — | — | 0,025 |
| 2016 | 18–19 | corresidentes | (ii) | DFL | −5,79 | [−8,74; −2,84] | 4,22 | 1,77 | −6,81 | 0,025 |
| 2016 | 18–19 | corresidentes | (iii) | DFL | −2,48 | [−5,86; 0,89] | 4,82 | 0,76 | −3,17 | 0,159 |
| 2025 | 14–17 | todos | bruta | razão de totais | 1,02 | [−0,27; 2,30] | 1,84 | — | — |  |
| 2025 | 14–17 | todos | (i) | DFL | 0,96 | [−0,48; 2,39] | 2,05 | 0,94 | 1,08 |  |
| 2025 | 14–17 | corresidentes | bruta | razão de totais | 1,36 | [0,01; 2,70] | 1,92 | — | — | 0,070 |
| 2025 | 14–17 | corresidentes | (ii) | DFL | 0,38 | [−0,98; 1,75] | 1,95 | 0,28 | 0,33 | 0,070 |
| 2025 | 14–17 | corresidentes | (iii) | DFL | 2,65 | [0,96; 4,34] | 2,41 | 1,95 | 2,48 | 0,004 |
| 2025 | 18–19 | todos | bruta | razão de totais | −2,50 | [−5,43; 0,44] | 4,19 | — | — |  |
| 2025 | 18–19 | todos | (i) | DFL | −2,33 | [−5,56; 0,90] | 4,61 | 0,93 | −2,56 |  |
| 2025 | 18–19 | corresidentes | bruta | razão de totais | −3,17 | [−6,53; 0,19] | 4,80 | — | — | 0,086 |
| 2025 | 18–19 | corresidentes | (ii) | DFL | −3,72 | [−7,31; −0,12] | 5,13 | 1,17 | −4,62 | 0,086 |
| 2025 | 18–19 | corresidentes | (iii) | DFL | 1,31 | [−2,31; 4,93] | 5,17 | −0,41 | 0,86 | 0,478 |

Regra §5 (sobre (iii) e a bruta dos corresidentes):

| Ano | Idade | Bruta | IC | Condicional (iii) | IC | R | Classe |
|---|---|---|---|---|---|---|---|
| 2016 | 14–17 | 0,82 | [−0,26; 1,89] | 1,43 | [−0,26; 3,13] | 1,75 | **sem diferença bruta detectada** |
| 2016 | 18–19 | −3,28 | [−5,93; −0,62] | −2,48 | [−5,86; 0,89] | 0,76 | **parcial** |
| 2025 | 14–17 | 1,36 | [0,01; 2,70] | 2,65 | [0,96; 4,34] | 1,95 | **persiste** |
| 2025 | 18–19 | −3,17 | [−6,53; 0,19] | 1,31 | [−2,31; 4,93] | −0,41 | **sem diferença bruta detectada** |

Viés de corresidência (% corresidente e Pr(trabalha) entre corresidentes × não):

| Ano | Idade | Raça | % corresidente | Trabalha (cores.) | Trabalha (não cores.) | Dif. ± 1,96 EP |
|---|---|---|---|---|---|---|
| 2016 | 14–17 | Branca | 86,7 | 11,1 | 13,6 | −2,6 ± 2,4 |
| 2016 | 14–17 | Negra | 83,3 | 11,9 | 13,6 | −1,7 ± 1,7 |
| 2016 | 18–19 | Branca | 77,5 | 38,4 | 41,7 | −3,3 ± 4,5 |
| 2016 | 18–19 | Negra | 73,1 | 35,1 | 38,9 | −3,8 ± 3,3 |
| 2025 | 14–17 | Branca | 85,6 | 10,2 | 14,6 | −4,5 ± 3,2 |
| 2025 | 14–17 | Negra | 83,4 | 11,5 | 13,4 | −1,8 ± 2,2 |
| 2025 | 18–19 | Branca | 76,7 | 43,0 | 49,6 | −6,7 ± 5,4 |
| 2025 | 18–19 | Negra | 72,6 | 39,8 | 47,9 | −8,1 ± 3,8 |

EP da bruta (corresidentes), Rao–Wu ÷ linearização: 0,977, 1,078, 0,998, 1,020.

**EF2.3 — ordem temporal no painel (14–17 em t; pares t → t+1)**

| Janela | Raça | Medida | % | EP | n | Publicável |
|---|---|---|---|---|---|---|
| pré-2020 (2016T1–2019T4) | Branca | a: começa a trabalhar \| frequenta e não trabalha | 4,85 | 0,10 | 105489 | sim |
| pré-2020 (2016T1–2019T4) | Branca | b1: sai da escola \| frequenta e trabalha | 7,79 | 0,32 | 13792 | sim |
| pré-2020 (2016T1–2019T4) | Branca | b0: sai da escola \| frequenta e não trabalha | 3,64 | 0,09 | 105489 | sim |
| pré-2020 (2016T1–2019T4) | Branca | c: começa a trabalhar \| não frequenta e não trabalha | 10,56 | 0,47 | 8126 | sim |
| pré-2020 (2016T1–2019T4) | Negra | a: começa a trabalhar \| frequenta e não trabalha | 5,31 | 0,08 | 201224 | sim |
| pré-2020 (2016T1–2019T4) | Negra | b1: sai da escola \| frequenta e trabalha | 7,99 | 0,28 | 23674 | sim |
| pré-2020 (2016T1–2019T4) | Negra | b0: sai da escola \| frequenta e não trabalha | 3,84 | 0,06 | 201224 | sim |
| pré-2020 (2016T1–2019T4) | Negra | c: começa a trabalhar \| não frequenta e não trabalha | 10,52 | 0,33 | 18986 | sim |
| pós-2022 (2022T2–2026T2) | Branca | a: começa a trabalhar \| frequenta e não trabalha | 4,78 | 0,11 | 90900 | sim |
| pós-2022 (2022T2–2026T2) | Branca | b1: sai da escola \| frequenta e trabalha | 5,74 | 0,30 | 11842 | sim |
| pós-2022 (2022T2–2026T2) | Branca | b0: sai da escola \| frequenta e não trabalha | 2,33 | 0,09 | 90900 | sim |
| pós-2022 (2022T2–2026T2) | Branca | c: começa a trabalhar \| não frequenta e não trabalha | 10,92 | 0,76 | 3816 | sim |
| pós-2022 (2022T2–2026T2) | Negra | a: começa a trabalhar \| frequenta e não trabalha | 5,20 | 0,09 | 166769 | sim |
| pós-2022 (2022T2–2026T2) | Negra | b1: sai da escola \| frequenta e trabalha | 5,99 | 0,25 | 18481 | sim |
| pós-2022 (2022T2–2026T2) | Negra | b0: sai da escola \| frequenta e não trabalha | 2,41 | 0,05 | 166769 | sim |
| pós-2022 (2022T2–2026T2) | Negra | c: começa a trabalhar \| não frequenta e não trabalha | 14,10 | 0,54 | 9259 | sim |

| Janela | Raça | Contraste | p.p. | IC 95% | EMD | q BH |
|---|---|---|---|---|---|---|
| pré-2020 (2016T1–2019T4) | Branca | b1 − b0 | 4,15 | [3,50; 4,81] | 0,93 | 0,000 |
| pré-2020 (2016T1–2019T4) | Branca | c − a | 5,70 | [4,77; 6,64] | 1,33 | 0,000 |
| pré-2020 (2016T1–2019T4) | Negra | b1 − b0 | 4,15 | [3,60; 4,70] | 0,79 | 0,000 |
| pré-2020 (2016T1–2019T4) | Negra | c − a | 5,21 | [4,55; 5,87] | 0,95 | 0,000 |
| pós-2022 (2022T2–2026T2) | Branca | b1 − b0 | 3,41 | [2,79; 4,04] | 0,90 | 0,000 |
| pós-2022 (2022T2–2026T2) | Branca | c − a | 6,15 | [4,62; 7,67] | 2,18 | 0,000 |
| pós-2022 (2022T2–2026T2) | Negra | b1 − b0 | 3,58 | [3,08; 4,08] | 0,72 | 0,000 |
| pós-2022 (2022T2–2026T2) | Negra | c − a | 8,89 | [7,82; 9,96] | 1,53 | 0,000 |

| Janela | Trabalho precede saída (b1 − b0 > 0 nas duas raças) | b1 − b0 | c − a |
|---|---|---|---|
| pré-2020 (2016T1–2019T4) | sim | Branca: exclui 0; Negra: exclui 0 | Branca: c > a; Negra: c > a |
| pós-2022 (2022T2–2026T2) | sim | Branca: exclui 0; Negra: exclui 0 | Branca: c > a; Negra: c > a |

Atrito (pessoas de 14–17 em t com visita ≤ 4, pareadas em t+1):

| Janela | Raça | n em t | % pareado (n) | % pareado (peso) |
|---|---|---|---|---|
| pré-2020 (2016T1–2019T4) | Branca | 151066 | 86,4 | 86,9 |
| pré-2020 (2016T1–2019T4) | Negra | 298763 | 83,6 | 83,9 |
| pós-2022 (2022T2–2026T2) | Branca | 123635 | 87,6 | 87,6 |
| pós-2022 (2022T2–2026T2) | Negra | 231075 | 85,7 | 85,5 |

**EF2.4 — motivo de não frequentar (14–29, fora da escola, sem médio; Trimestre 2; Desvio 43)**

| Série | Sexo | Motivo | Branca | Negra | N − B | IC 95% |
|---|---|---|---|---|---|---|
| 2016–18 (V3034) | Total | trabalho | 40,2 | 37,9 | −2,3 | [−3,3; −1,3] |
| 2016–18 (V3034) | Total | afazeres/cuidado | 15,4 | 18,6 | 3,2 | [2,5; 3,9] |
| 2016–18 (V3034) | Total | gravidez | 1,5 | 1,8 | 0,3 | [0,1; 0,6] |
| 2016–18 (V3034) | Total | sem interesse | 27,8 | 28,9 | 1,1 | [0,2; 2,0] |
| 2016–18 (V3034) | Total | outros | 15,0 | 12,7 | −2,3 | [−3,1; −1,6] |
| 2016–18 (V3034) | Mulher | trabalho | 25,5 | 20,3 | −5,3 | [−6,5; −4,0] |
| 2016–18 (V3034) | Mulher | afazeres/cuidado | 35,2 | 41,9 | 6,7 | [5,3; 8,1] |
| 2016–18 (V3034) | Mulher | gravidez | 3,6 | 4,2 | 0,7 | [0,1; 1,2] |
| 2016–18 (V3034) | Mulher | sem interesse | 21,6 | 21,4 | −0,1 | [−1,4; 1,1] |
| 2016–18 (V3034) | Mulher | outros | 14,1 | 12,2 | −2,0 | [−3,0; −0,9] |
| 2019–25 (V3034C) | Total | trabalho | 46,8 | 45,4 | −1,4 | [−2,4; −0,4] |
| 2019–25 (V3034C) | Total | afazeres/cuidado | 12,6 | 16,2 | 3,5 | [2,8; 4,2] |
| 2019–25 (V3034C) | Total | gravidez | 1,2 | 1,4 | 0,2 | [0,0; 0,4] |
| 2019–25 (V3034C) | Total | sem interesse | 24,0 | 24,4 | 0,4 | [−0,5; 1,2] |
| 2019–25 (V3034C) | Total | outros | 15,3 | 12,6 | −2,7 | [−3,5; −2,0] |
| 2019–25 (V3034C) | Mulher | trabalho | 30,5 | 25,6 | −4,9 | [−6,3; −3,5] |
| 2019–25 (V3034C) | Mulher | afazeres/cuidado | 30,6 | 38,0 | 7,4 | [5,9; 8,8] |
| 2019–25 (V3034C) | Mulher | gravidez | 3,0 | 3,5 | 0,4 | [−0,1; 1,0] |
| 2019–25 (V3034C) | Mulher | sem interesse | 19,6 | 20,4 | 0,8 | [−0,4; 1,9] |
| 2019–25 (V3034C) | Mulher | outros | 16,3 | 12,6 | −3,7 | [−4,9; −2,6] |

H5 ("trabalho" pesa mais para negros):

| Série | N − B em trabalho (p.p.) | IC 95% | H5 |
|---|---|---|---|
| 2016–18 (V3034) | −2,30 | [−3,30; −1,30] | **refutada** |
| 2019–25 (V3034C) | −1,44 | [−2,44; −0,43] | **refutada** |

Séries não comparáveis em nível através de 2019 (redação e códigos mudam). `V3034B` (motivo de ter deixado a escola)
só exploratória: `r8_f5_ef2_motivo_v3034b_exploratoria.csv`.

**EF2.5 — trabalho infantil (`SD06004`, Nota técnica 01/2020; Visita 5)**

| Ano | Idade | Branca | Negra | N − B | IC 95% |
|---|---|---|---|---|---|
| 2016 | 5–17 | 4,10 | 5,88 | 1,78 | [1,38; 2,17] |
| 2017 | 5–17 | 4,05 | 5,37 | 1,32 | [0,95; 1,68] |
| 2018 | 5–17 | 4,36 | 5,17 | 0,82 | [0,40; 1,24] |
| 2019 | 5–17 | 3,89 | 4,93 | 1,04 | [0,64; 1,45] |
| 2022 | 5–17 | 4,05 | 5,58 | 1,52 | [1,07; 1,98] |
| 2023 | 5–17 | 3,60 | 4,66 | 1,06 | [0,62; 1,51] |
| 2024 | 5–17 | 3,62 | 4,81 | 1,19 | [0,78; 1,60] |
| 2025 | 5–17 | 3,21 | 4,45 | 1,24 | [0,82; 1,65] |

| Ano | Idade | Branca | Negra | N − B | IC 95% |
|---|---|---|---|---|---|
| 2016 | 14–15 | 6,65 | 9,29 | 2,64 | [1,44; 3,84] |
| 2016 | 16–17 | 13,46 | 17,45 | 3,99 | [2,48; 5,50] |
| 2025 | 14–15 | 4,79 | 6,57 | 1,78 | [0,58; 2,99] |
| 2025 | 16–17 | 12,11 | 15,96 | 3,85 | [1,95; 5,76] |

**Verificação (regra 3):** 92 de 92; pontuais 80/80
(máx. 1,2e−15); EPs 12/12 (máx. rel. 8,4e−16).
<!-- r8f5:ef2:fim -->

## 11. Afirmações permitidas

<!-- r8f5:ef2:s11:inicio -->
Aprovada pelo Felipe em 19/11/2026 ("seção 11 do EF2 aprovada"; ver seção 14). Texto público só na Fase 8.

- "Aos 18–19 anos (PNAD Contínua, 2025T3–2026T2), a parcela de jovens negros que só trabalha é
  4,6 p.p. maior que a de brancos (32,1% × 27,4%) e a que nem estuda nem
  trabalha, 5,7 p.p. maior (28,7% × 23,1%); a que estuda (só estuda ou estuda e
  trabalha) é menor (−10,3 p.p.)." Aos 14–17, as diferenças ficam abaixo de 1 p.p. na janela
  recente (em 2016, nem-nem 2,1 p.p.). Descritivo. [VERIFICADO: SQL independente]
- "Trabalhar não é, de forma robusta, mais frequente entre jovens negros: aos 18–19, negros trabalham menos que brancos
  (diferença bruta −3,3 p.p. em 2016, IC [−5,9; −0,6]); aos 14–17, a diferença bruta é de
  1,4 p.p. em 2025 (IC [0,0; 2,7]; q BH 0,070, não sobrevive à correção) e de
  0,8 p.p. em 2016 (IC inclui 0)." A diferença racial aos 18–19 está em **não estudar**,
  não em trabalhar. [VERIFICADO]
- Regra EF2.2: "persiste" só em 2025, 14–17 (condicional 2,6 p.p., IC
  [1,0; 4,3], R = 1,95): entre jovens de 14–17 com a mesma renda domiciliar per capita (sem a
  renda deles), a mesma escolaridade dos pais, UF, área, idade e sexo, a diferença não diminui. Frase permitida só com a
  bruta frágil ao lado e "no dado disponível"; nunca "não é pobreza". [INFERIDO: associação; covariáveis ligadas à raça
  (regra 4)]
- "No painel, entre quem frequenta a escola aos 14–17, quem trabalha sai da escola no trimestre seguinte com mais
  frequência (3,4 a 4,2 p.p. a mais, nas duas raças e nas duas janelas),
  e quem já está fora da escola começa a trabalhar mais do que quem está dentro (5,2 a
  8,9 p.p.). As duas ordens aparecem juntas; a diferença racial em b1 − b0 é pequena." Proibido
  "abandonam porque trabalham" (choque comum não separado; atrito do painel 2–3 p.p. maior entre negros). [INFERIDO]
- "Entre jovens de 14–29 fora da escola sem o médio, 'precisa trabalhar' é motivo declarado com frequência um pouco
  **menor** entre negros (−2,3 p.p. em 2016–18; −1,4
  p.p. em 2019–25): H5 refutada pelo sinal. Afazeres domésticos e cuidado são mais declarados por negros
  (3,2 a 3,5 p.p.), sobretudo
  por mulheres negras (6,7 a 7,4 p.p.)." Motivo declarado (muitas vezes
  por outro morador) não é causa; liga-se ao R1 do EF5. [VERIFICADO: SQL independente para "trabalho"]
- "O trabalho infantil (conceito da Nota técnica 01/2020 do IBGE) atinge entre 0,82 e
  1,78 p.p. a mais de crianças e adolescentes negros de 5–17 do que brancos, em todos os anos de
  2016 a 2025." [VERIFICADO]
<!-- r8f5:ef2:s11:fim -->

## 12. Afirmações proibidas

- "Jovens negros abandonam a escola **porque** trabalham" (ou o inverso): a ordem temporal não identifica efeito.
- "A diferença é só pobreza, não raça" mesmo com "some com renda e origem": as covariáveis são elas mesmas ligadas à raça
  (regra 4); dizer "no dado disponível, a diferença não persiste entre jovens com a mesma renda e a mesma origem
  observada".
- "Não há diferença" quando o IC incluir 0 sem o EMD ao lado.
- Ler o motivo declarado como causa.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-19 | Claude Code | **Leituras fixadas antes de rodar** (nenhum número do EF2 visto): (1) Desvio 42 (a): EF2.2 na Visita 5 de 2016 e 2025, peso `V1032`; renda sem o jovem = (`VD5007` − `VD4019` − Σ`V500xA2` do jovem, mínimo 0) ÷ moradores fora de `V2005` 17–19 (o jovem conta no denominador); décimos = limiares nacionais ponderados do `VD5008` do ano (todas as pessoas com `VD5008`), aplicados à renda sem o jovem. (2) Escolaridade dos pais = máximo de `VD3004` entre responsável e cônjuge, 4 grupos do H1 (`ORIGEM`); corresidente = `V2005` 04–06 com pais de escolaridade conhecida. (3) R = condicional ÷ bruta **no mesmo universo**: (i) em todos; (ii) e (iii) nos corresidentes; a regra §5 usa (iii) e a bruta dos corresidentes; a bruta de todos vai ao lado. (4) DFL: logit Branca × Negra com efeitos principais (dummies de décimo, origem, UF, `V1022`, `V1023`, idade simples, sexo), ponderado; Negra reponderada por [p/(1−p)]·[P(N)/P(B)]. (5) Trabalha = `VD4002` = 1 (vazio = não ocupado); frequenta = `V3002` = 1. (6) Painel: pares t → t+1 com t de 2016T1 a 2019T3 e de 2022T2 a 2026T1, 14–17 em t, visita ≤ 4, chaves do H4.2; raça e peso de t. (7) EF2.4 (Desvio 43): duas séries, cada uma empilhada com peso ÷ nº de anos; H5 na série inteira, sexo total; `V3034B` exploratória. (8) EF2.5: `SD06004` = 1, peso `V1032`, por ano. |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): motivo (`V3034`/`V3034C`, Desvio 43), trabalho infantil (`SD06004`) e renda sem o jovem já fixados na §13 |

## 14. Decisões do Felipe

- 19/11/2026 (antes de rodar): Desvio 42 → "(a) Visita 5"; Desvio 43 → "duas séries" (2016–18 e 2019–25).
- 19/11/2026: "seção 11 do EF2 aprovada" — as afirmações da seção 11 aprovadas como redigidas.
- 19/11/2026: "Desvio 44: ler como está" — a regra do §5 fica aplicada ao pé da letra (classes de §10 sem mudança),
  com o registro de que o resultado contraria a premissa da ficha e a fragilidade ao BH na célula 2025 14–17.
