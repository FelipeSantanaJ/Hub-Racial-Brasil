# Ficha de pesquisa — `E3` · Aprendizado: a proficiência no SAEB difere por raça com o mesmo nível socioeconômico e na mesma escola?

| Campo | Valor |
|---|---|
| ID no plano | `E3` (`docs/PLANO_DE_ANALISE.md`, Bloco E) |
| Onda | 4 (parte 2, fontes do INEP) |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-10-20 / 2026-10-20 |
| Estado de publicação | **Aprovado com ressalvas** (aprovado pelo Felipe em 20/10/2026) |
| PR | `onda4/inep-pof` |

> Seções 1–9 escritas **antes** de rodar (20/10/2026). Download autorizado pelo Felipe em 20/10/2026.

## 1. Pergunta

Estudantes brancos, pretos, pardos e indígenas aprendem o mesmo? Quanto da diferença de proficiência em língua
portuguesa e matemática persiste com o mesmo nível socioeconômico (INSE) e dentro da mesma escola, e ela cresce do 5º
ano do fundamental ao fim do médio?

## 2. Tipo

`D`/`C`. Diferenças de proficiência medida (teste padronizado), não de "capacidade". Nada aqui é efeito causal.

## 3. Estimando

- Média da proficiência na escala SAEB (`PROFICIENCIA_LP_SAEB`, `PROFICIENCIA_MT_SAEB`) por cor/raça declarada pelo
  estudante (`TX_RESP_Q04`: A Branca, B Preta, C Parda, D Amarela, E Indígena; F/nulo = não declarada), no 5º e 9º
  anos do fundamental e na 3ª/4ª série do médio. Negra = Preta + Parda.
- Diferença Branca − grupo em **pontos** e em **desvios-padrão** da série (DP ponderado do total).
- Condicional: (a) INSE do aluno (`INSE_ALUNO`, linear + quadrático); (b) + rede pública/privada e localização;
  (c) **dentro da escola** (efeitos fixos de escola, por desvio da média ponderada).
- **Crescimento entre etapas:** diferença em DP no 9º ano − no 5º; no médio − no 9º (coortes diferentes, mesmo ano).

## 4. População

Estudantes com proficiência válida (`IN_PROFICIENCIA_*` = 1) do SAEB 2023, escolas públicas (censitário) e privadas
(amostra). Pesos `PESO_ALUNO_LP` / `PESO_ALUNO_MT`.

## 5. Método

- **Estimador:** médias ponderadas e WLS (`bloco_d.Sistema`); efeitos fixos de escola por Frisch-Waugh-Lovell.
- **Incerteza:** linearização com a **escola como conglomerado** e `ESTRATO` como estrato. A proficiência de cada aluno
  tem erro de medida (`ERRO_PADRAO_*`); não há valores plausíveis nos microdados: o erro de medida infla a variância
  individual mas não vicia as médias.
- **FDR:** família = as diferenças Branca − grupo de uma série × disciplina × especificação (BH).
- **Supressão:** n < 30 ou CV > 30%.

## 6. Dados

INEP, Microdados do SAEB 2023 (`TS_ALUNO_5EF`, `TS_ALUNO_9EF`, `TS_ALUNO_34EM`), baixados em 20/10/2026.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Desvantagem que se acumula** | Diferença Branca − Negra em DP maior no 9º ano que no 5º e maior no médio que no 9º |
| H2 | **É sobretudo nível socioeconômico** | Diferença condicional ao INSE < metade da bruta |
| H3 | **É sobretudo a escola** (segregação entre escolas) | Diferença dentro da escola < metade da condicional ao INSE |
| H4 | **Pretos e pardos diferem** | Diferença Branca − Preta > Branca − Parda, com IC da diferença excluindo zero |

## 8. O que refutaria

H1 refutada se a diferença em DP não crescer entre as etapas (IC da mudança incluindo zero ou negativa). H2 refutada se
a condicional ao INSE for ≥ metade da bruta. H3 refutada se a diferença dentro da escola for ≥ metade da condicional ao
INSE. H4 refutada se o IC da diferença Preta − Parda incluir zero.

## 9. Armadilhas

- **Não resposta** à cor/raça (nulo ou "não quero declarar") e ao questionário (sem INSE): reportar a proporção por série;
  quem não responde pode ser diferente.
- **Autodeclaração de crianças** (5º ano) é menos estável que a de adultos [HIPÓTESE].
- **Seleção por etapa:** no médio, quem evadiu ou atrasou não está na série (E1) — a diferença no médio é entre quem
  chegou lá, o que a **subestima**.
- Coortes diferentes no mesmo ano: o "crescimento" entre etapas é transversal.
- O INSE é construído com o questionário do próprio aluno (bens, escolaridade dos pais).

## 10. Resultados

Tabela: `e3_saeb_proficiencia`. SAEB 2023; 2,09 mi (5º ano), 2,09 mi (9º ano) e 1,53 mi (3ª/4ª série EM) alunos com
proficiência; 84–90% com INSE. Sem cor/raça declarada: 10,3% (5º), 4,6% (9º), 3,4% (EM). 0,2–0,4% dos registros saíram
por falta de peso. Diferenças Branca − grupo em **desvios-padrão da série** (DP ≈ 51–53 pontos); IC 95% com a escola
como conglomerado.

> **Nota da revisão 5 (23/12/2026):** a coluna "Bruta" abaixo é a diferença bruta **na amostra com INSE válido** (na tabela, `especificacao = "bruto (amostra com INSE)"`), para que as quatro colunas usem os mesmos alunos. O `n` de cada linha é o número de alunos do grupo comparado (não Branca + grupo) nessa amostra. O DP que divide é o da série, com todos os alunos com proficiência e peso válidos. Em todos os alunos, sem exigir INSE, a diferença bruta em DP muda a partir da 3ª casa decimal (revisão 5, item 8 (`docs/auditoria/revisao5_item8.md`)). Nenhum número mudou.

**Médias (escala SAEB)**

| Série | Disciplina | Branca | Parda | Preta | Indígena |
|---|---|---|---|---|---|
| 5º ano EF | LP / MT | 225,8 / 237,6 | 214,6 / 224,8 | 194,0 / 204,7 | 199,0 / 207,5 |
| 9º ano EF | LP / MT | 273,7 / 271,9 | 254,5 / 252,8 | 243,0 / 240,9 | 236,9 / 236,5 |
| 3ª/4ª série EM | LP / MT | 292,4 / 287,8 | 272,0 / 268,2 | 264,8 / 260,0 | 247,0 / 250,0 |

**Diferença Branca − Negra (DP)**

| Série | Disciplina | Bruta | + INSE | + INSE, rede, lugar, UF | + INSE, dentro da escola |
|---|---|---|---|---|---|
| 5º ano | LP | 0,29 | 0,16 | 0,11 | 0,09 |
| | MT | 0,32 | 0,16 | 0,11 | 0,08 |
| 9º ano | LP | **0,42** | 0,29 | 0,24 | **0,20** |
| | MT | 0,41 | 0,24 | 0,19 | 0,14 |
| 3ª/4ª EM | LP | 0,42 | 0,30 | 0,25 | 0,18 |
| | MT | 0,42 | 0,26 | 0,21 | 0,14 |

Em pontos, 9º ano LP: bruta 21,8 (21,1–22,5); + INSE 14,7 (14,2–15,2); dentro da escola 10,6 (10,1–11,0).

**Razões:** + INSE ÷ bruta de 0,50 (5º MT; 0,49–0,52) a 0,70 (EM LP; 0,68–0,73); dentro da escola ÷ + INSE de 0,52
(5º MT) a 0,72 (9º LP; 0,70–0,74).

**Crescimento entre etapas (DP, EP conservador):** 9º − 5º: LP +0,13 (0,11–0,15), MT +0,10 (0,07–0,12); médio − 9º: LP
−0,00 (−0,03 a 0,02), MT +0,01 (−0,03 a 0,05).

**Pretos × pardos:** desvantagem adicional dos pretos sobre os pardos (pontos), bruta / com INSE: 5º LP 19,8 / 17,2;
9º LP 11,5 / 11,0; EM LP 6,9 / 6,5 (todos com IC excluindo zero).

**Indígenas:** 9º ano LP, bruta 0,70 DP; dentro da escola, 0,37.

**Leitura das hipóteses**

- **H1 (acúmulo):** **em parte** — a diferença cresce do 5º ao 9º ano (+0,10 a +0,13 DP), mas não do 9º ao médio. A
  estabilidade no médio é compatível com a seleção de quem chega lá (E1: a diferença de etapa adequada aparece aos 15).
- **H2 (é sobretudo nível socioeconômico):** ~~refutada~~ **não refutada com o contexto da escola (adendo 10B)**. Leitura original, só com o INSE do aluno: com o mesmo INSE sobram 50% a 70% da diferença.
- **H3 (é sobretudo a escola):** ~~refutada~~ **não refutada com o contexto da escola (adendo 10B)**. Leitura original, contra o INSE do aluno: dentro da mesma escola sobram 52% a 72% da diferença condicional ao INSE. No 5º ano em matemática as duas razões (0,50 e 0,52) têm IC que inclui a metade: ali H2 e H3 ficam no limite.
- **H4 (pretos e pardos diferem):** **confirmada** — pretos têm proficiência menor que pardos em todas as séries, com o
  mesmo INSE; a distância diminui da 5ª série ao médio (e a não declaração é maior no 5º ano).

<!-- r8f3:inicio -->
### 10B. Adendo Rumo ao 8, Fase 3 (14/11/2026): contexto da escola (INSE médio)

Origem: R8.3.3 (`r8_f3_saeb.csv`, `r8_f3_saeb_decisao.json`). Acrescentadas (d) INSE do aluno + INSE médio da escola,
sem efeito fixo, e (e) (d) + rede, lugar e UF; (f) é o "dentro da escola" desta ficha.

**Diferença Branca − Negra (DP da série)**

| Série × disciplina | (a) bruta | (b) + INSE | (c) + lugar | (d) + INSE escola | (e) (d) + lugar | (f) dentro da escola |
|---|---|---|---|---|---|---|
| 5º ano EF LP | 0,293 | 0,155 | 0,111 | **0,082** | 0,092 | 0,087 |
| 5º ano EF MT | 0,316 | 0,159 | 0,113 | **0,085** | 0,091 | 0,083 |
| 9º ano EF LP | 0,424 | 0,286 | 0,244 | **0,207** | 0,221 | 0,205 |
| 9º ano EF MT | 0,412 | 0,240 | 0,192 | **0,152** | 0,164 | 0,141 |
| 3ª/4ª série EM LP | 0,422 | 0,297 | 0,247 | **0,197** | 0,215 | 0,184 |
| 3ª/4ª série EM MT | 0,420 | 0,258 | 0,212 | **0,149** | 0,172 | 0,136 |

**Razões como limites, não partição.** r_k = (k)/(a); a parte associada a nível socioeconômico fica entre 1 − r_b e
1 − r_d (ex.: 9º LP entre 33% e 51%; 5º LP entre 47% e
72%).

| Série × disciplina | r_b | r_d (EP) | r_f | (f) − (d) DP (EP) | H2 | H3 |
|---|---|---|---|---|---|---|
| 5º ano EF LP | 0,53 | 0,279 (0,011) | 0,30 | 0,006 (0,002) | H2' (r_d < 0,5) | H3' (contexto) |
| 5º ano EF MT | 0,50 | 0,270 (0,012) | 0,26 | −0,002 (0,002) | H2' (r_d < 0,5) | H3' (contexto) |
| 9º ano EF LP | 0,67 | 0,488 (0,010) | 0,48 | −0,002 (0,002) | não distinguível de metade | H3' (contexto) |
| 9º ano EF MT | 0,58 | 0,370 (0,012) | 0,34 | −0,011 (0,002) | H2' (r_d < 0,5) | H3' (contexto) |
| 3ª/4ª série EM LP | 0,70 | 0,467 (0,020) | 0,44 | −0,013 (0,004) | não distinguível de metade | H3' (contexto) |
| 3ª/4ª série EM MT | 0,61 | 0,354 (0,022) | 0,32 | −0,012 (0,003) | H2' (r_d < 0,5) | H3' (contexto) |

**Leitura das hipóteses, com o contexto da escola (substitui "H2 refutada" e "H3 refutada" acima):**

- **H2 (é sobretudo nível socioeconômico): não refutada com o contexto da escola** em 4 de 6 combinações (r_d <
  0,5 com IC abaixo de 0,5); **não distinguível de metade** em 9º LP e EM LP. Com só o INSE do aluno (b), a leitura
  antiga se mantinha; ela dependia de não incluir o nível socioeconômico da escola [VERIFICADO].
- **H3 (é sobretudo a escola): não refutada com o contexto da escola** em 6 de 6 combinações (H3': |(f) − (d)| <
  0,02 DP): comparar alunos da mesma escola dá praticamente o mesmo que considerar o INSE médio da escola. A pergunta "escola × nível socioeconômico" não se separa
  com estes dados: o que a escola capta é, em boa parte, o seu nível socioeconômico [INFERIDO].
- EP de r_d verificado por bootstrap de Rao–Wu (Desvio 28 b; 6/6); a verificação original falhou em 3 (registrada).

**Proposta de redação adicional na seção 11** (aguarda decisão do Felipe; a seção 11 abaixo segue valendo até lá; texto público só na Fase 8)

- "Com o nível socioeconômico do aluno e o médio da escola, a diferença de proficiência entre alunos brancos e negros
  cai para 0,27 a 0,49 da diferença bruta, conforme série e disciplina. O que sobra
  (0,08 a 0,21 DP) não é discriminação medida nem ausência dela."
- "Comparar alunos da mesma escola dá praticamente o mesmo que considerar o nível socioeconômico médio da escola."
- A frase atual do 9º ano (0,4 → 0,2 DP) continua correta ((a) = 0,424; (f) = 0,205 DP).
<!-- r8f3:fim -->

## 11. Afirmações permitidas

- "No 9º ano, estudantes negros têm proficiência em língua portuguesa 0,4 desvio-padrão abaixo da de estudantes brancos;
  com o mesmo nível socioeconômico e na mesma escola, a diferença é 0,2 desvio-padrão (SAEB 2023)."
- "Estudantes pretos têm proficiência menor que pardos com o mesmo nível socioeconômico."

## 12. Afirmações proibidas

- Qualquer leitura de capacidade inata; "negros aprendem menos" sem o contexto.
- "A escola não importa" (a segregação entre escolas é grande — E7; o resultado é que a diferença **também** existe
  dentro da escola).
- Ler o crescimento entre séries como trajetória de uma mesma coorte.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-12-19 | Claude Code | §10, tabela "Diferença Branca − Negra (DP)": 9º ano LP dentro da escola 0,21 → 0,20 ((f) = 0,205 sai do parquet como 0,2050; o 0,21 vinha de arredondar duas vezes). Mesmo número da legenda do deck v9 (`legendas_ondas`) |
| 2026-12-23 | Claude Code | §10: nota dizendo que a "Bruta" é na amostra com INSE e de onde vêm o `n` e o DP; achado da revisão 5, item 8. Sem mudança de número |
| 2026-12-24 | Claude Code | a nota de 23/12 vira o Desvio 91 (`docs/DESVIOS.md`), posterior ao resultado; sem mudança de número nem do registro prévio |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): afirmação sem dado passa a [HIPÓTESE] |

## 14. Decisões do Felipe
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): proposta do adendo 10B aprovada como redigida (Fase 8 aplica nos textos públicos).
