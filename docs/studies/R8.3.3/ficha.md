# Ficha de pesquisa — `R8.3.3` · E3 (SAEB) com o contexto socioeconômico da escola: razões como limites

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.3` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.3; Anexo A, problema 7; Passada B, P6; refaz parte do `E3`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). **Não é pré-registro cego:** conheço o E3 publicado e o
> recálculo da Passada B para o 9º ano LP: bruta 0,4236 DP; + INSE 0,2857; dentro da escola 0,2050; **+ INSE médio da
> escola (sem efeito fixo) 0,207**. Logo, sei que no 9º LP a razão "com contexto ÷ bruta" fica perto de 0,49 — em cima
> do limiar de 0,5 da H2 original. Não conheço as outras 5 combinações série × disciplina.

## 1. Pergunta

Quanto da diferença de proficiência Branca × Negra no SAEB 2023 persiste quando, além do INSE do aluno, se considera
o nível socioeconômico médio da escola — e o que a sequência bruta → INSE → contexto → efeito fixo permite dizer, como
limites, sobre a parte associada a nível socioeconômico e a escola?

## 2. Tipo

`D/C`. O INSE do aluno é medido com erro (autodeclarado; parcela ponderada da variância do INSE entre escolas 0,46 no 9º ano, como dizia a Passada B, e 0,44 no 5º ano e no
EM; ICC(1) sem peso 0,30 a 0,34; `r8_f3_icc_inse.py`) e é em parte **mediador** (renda e escolaridade dos pais são resultado de desigualdade racial anterior;
regra 4). Por isso as razões são **limites**, não partição: nenhuma especificação isola "o efeito da escola".

## 3. Estimando

Diferença Branca − Negra em DP da série (como no E3), em 6 combinações (5º, 9º EF, 3ª/4ª EM × LP, MT), nas
especificações:

- (a) bruta (amostra com INSE); (b) + INSE do aluno (linear + quadrático); (c) + INSE, rede, localização, UF
  (existente);
- **(d) nova: + INSE do aluno + INSE médio da escola** (média ponderada de `INSE_ALUNO` dos alunos da mesma escola e
  série, linear + quadrático), sem efeito fixo;
- **(e) nova: (d) + rede, localização, UF;**
- (f) + INSE, dentro da escola (efeito fixo; existente).

Razões com EP (método delta, influência conjunta): r_b = (b)/(a); r_d = (d)/(a); r_f = (f)/(a); e (f)/(d).

**Leitura como limites (definida agora):** a parte da diferença bruta associada a nível socioeconômico (aluno e
contexto) está entre **1 − r_b** (só o INSE individual, que subcorrige por erro de medida) e **1 − r_d** (INSE com
contexto); 1 − r_f é o limite que inclui tudo o que é comum à escola (SES do contexto, qualidade, composição).

## 4. População

Estudantes com proficiência válida e INSE, SAEB 2023 (públicas censitário, privadas amostra), como no E3; pesos
`PESO_ALUNO_LP`/`PESO_ALUNO_MT`. INSE médio da escola calculado com todos os alunos da escola e série que têm INSE
(inclusive os sem cor/raça declarada).

## 5. Método

- WLS (`bloco_d.Sistema`/`_coefs` de `bloco_eh_externos`), linearização com escola como conglomerado e `ESTRATO` como
  estrato (como no E3). Efeito fixo por desvio da média ponderada (existente).
- **Família FDR:** as 6 combinações × especificações (d), (e) e as razões (BH), somadas à família do E3.
- **Verificação independente:** (d) no 9º LP contra o 0,207 da Passada B (outro analista, outro código) e, nas 6
  combinações, por `statsmodels` WLS (1e-9 nos pontos); EP de r_d por bootstrap de escolas (200 réplicas; tolerância
  frouxa de 10%, pois são métodos diferentes; delta é o publicado).
- **Sensibilidade (não decide):** INSE médio da escola sem o próprio aluno (leave-one-out).

## 6. Dados

INEP, microdados do SAEB 2023 (`TS_ALUNO_5EF`, `TS_ALUNO_9EF`, `TS_ALUNO_34EM`), já baixados (20/10/2026).

## 7. Hipóteses concorrentes

H2 e H3 do E3 são **substituídas** (a forma antiga lia as razões como partição):

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H2' | **Com o contexto, a maior parte é nível socioeconômico** | r_d < 0,5 com IC inteiro abaixo de 0,5 |
| H2'' | **Mesmo com o contexto, sobra a maior parte** | r_d > 0,5 com IC inteiro acima de 0,5 |
| H3' | **O passo "dentro da escola" é contexto socioeconômico** | IC de (f) − (d) inclui zero ou \|(f) − (d)\| < 0,02 DP |
| H3'' | **A escola tem algo além do SES do contexto** | (f) < (d) com IC excluindo zero e diferença ≥ 0,02 DP |

## 8. O que refutaria

- Para cada combinação: H2' e H2'' se excluem; se o IC de r_d contiver 0,5, a leitura é "**não distinguível** de
  metade" e nenhuma das duas é afirmada.
- H3' refutada (e H3'' confirmada) se (f) < (d) com IC excluindo zero e diferença ≥ 0,02 DP; H3'' refutada se o IC
  incluir zero ou a diferença for < 0,02 DP. Se (f) > (d) com IC excluindo zero, o registro é "contexto e efeito fixo
  divergem" e nenhuma das duas é afirmada.
- **Regra de texto (decidida agora):** a palavra "refutada" para H2/H3 do E3 só fica se H2'' (respectivamente H3'')
  for confirmada na combinação citada; caso contrário a ficha diz "não refutada com o contexto da escola" ou "não
  distinguível".

## 9. Armadilhas

- INSE médio da escola mistura composição (quem estuda lá) e recursos; não é "efeito da escola".
- INSE do aluno e da escola são mediadores parciais (regra 4); a parte "não associada" não é discriminação nem
  ausência dela (C6).
- Escolas privadas são amostra: INSE médio delas com poucos alunos é ruidoso (leave-one-out como sensibilidade).
- Seleção por etapa no médio (E1), não declaração de cor/raça (10% no 5º ano).
- Não se aplica à causalidade: nenhuma especificação diz o que aconteceria se o INSE fosse igualado.

## 10. Resultados

Rodado em 13/11/2026 (`src/auditoria/r8_f3_saeb.py`; `docs/auditoria/r8_f3_saeb.csv` e `r8_f3_saeb_decisao.json`).
Amostra: alunos Branca/Preta/Parda/Indígena com INSE (1,37 a 1,86 milhão por série).

**10.1 Diferença Branca − Negra (DP da série).** [VERIFICADO: (d) por statsmodels nas 6 combinações; 9º LP reproduz a
Passada B: (a) 0,4236, (b) 0,2857, (f) 0,2050, (d) 0,2067 × 0,207]

| Série × disciplina | (a) bruta | (b) + INSE | (c) + lugar | **(d) + INSE escola** | (e) (d) + lugar | (f) dentro da escola |
|---|---|---|---|---|---|---|
| 5º EF LP | 0,293 | 0,155 | 0,111 | **0,082** | 0,092 | 0,087 |
| 5º EF MT | 0,316 | 0,159 | 0,113 | **0,085** | 0,091 | 0,083 |
| 9º EF LP | 0,424 | 0,286 | 0,244 | **0,207** | 0,221 | 0,205 |
| 9º EF MT | 0,412 | 0,240 | 0,192 | **0,152** | 0,164 | 0,141 |
| EM LP | 0,422 | 0,297 | 0,247 | **0,197** | 0,215 | 0,184 |
| EM MT | 0,420 | 0,258 | 0,212 | **0,149** | 0,172 | 0,136 |

**10.2 Razões (limites, não partição) e decisões.**

| Série × disciplina | r_b | r_d (EP) | r_f | (f) − (d) DP (EP) | H2 | H3 |
|---|---|---|---|---|---|---|
| 5º EF LP | 0,53 | 0,279 (0,011) | 0,30 | +0,006 (0,002) | **H2'** | H3' |
| 5º EF MT | 0,50 | 0,270 (0,012) | 0,26 | −0,002 (0,002) | **H2'** | H3' |
| 9º EF LP | 0,67 | 0,488 (0,010) | 0,48 | −0,002 (0,002) | não distinguível de metade | H3' |
| 9º EF MT | 0,58 | 0,370 (0,012) | 0,34 | −0,011 (0,002) | **H2'** | H3' |
| EM LP | 0,70 | 0,467 (0,020) | 0,44 | −0,013 (0,004) | não distinguível de metade | H3' |
| EM MT | 0,61 | 0,354 (0,022) | 0,32 | −0,012 (0,003) | **H2'** | H3' |

- **H2:** em 4 das 6 combinações, com o INSE médio da escola, r_d < 0,5 com IC inteiro abaixo de 0,5 (H2'). Em 9º LP
  e EM LP, o IC contém 0,5 ("não distinguível de metade"). **H2'' não é confirmada em nenhuma** [VERIFICADO].
  Leitura como limites (§3): a parte associada a nível socioeconômico está entre 1 − r_b e 1 − r_d, ou seja, entre
  33% e 51% no 9º LP e entre 47% e 72% no 5º LP.
- **H3:** em todas as combinações, |(f) − (d)| < 0,02 DP → **H3'**: o passo "dentro da escola" fica no tamanho do que
  o contexto socioeconômico da escola já capta. No 5º LP, (f) > (d) com IC excluindo zero, mas a diferença (0,006 DP)
  está abaixo de 0,02, então vale H3'.
- **Regra de texto (§8):** "H2/H3 refutadas" do E3 sai. A ficha do E3 passa a dizer "não refutada com o contexto da
  escola" (H2: 4 combinações; H3: 6) e "não distinguível de metade" (H2: 9º LP, EM LP).
- **Sensibilidade leave-one-out:** r_d muda ≤ 0,0004 em todas as combinações.
- **FDR (família nova):** (d), (e), (f) − (d) e r_d contra 0,5; BH em `r8_f3_saeb.csv`. Não somei à família
  publicada do E3, porque a tabela do E3 não guarda p-valores (limitação; vai para o registro global na Fase 8).
- **EP de r_d por bootstrap (§5):** passa a 10% em 3 combinações e falha nas outras 3 (o bootstrap fica 11–14%
  **menor**). Diagnóstico: mediana de 2 escolas por estrato; 23–45% das escolas estão em estratos com até 3 escolas;
  em estrato de escola única, o bootstrap dentro do estrato não varia. A linearização centra esses estratos na média
  geral. **Desvio 28**; o EP publicado é o delta, maior (conservador).
- **Reverificação (14/11/2026, Desvio 28 opção b; troca de método pós-resultado):** bootstrap reescalado de Rao–Wu
  (n_h − 1 escolas por estrato, peso × n_h/(n_h − 1); estratos de escola única num só pseudoestrato; 200 réplicas;
  código 84fe34c, commitado antes de rodar). **Passa em 6 de 6** a 10%: diferença relativa ao delta 3,1% (5º LP),
  1,7% (5º MT), 4,5% (9º LP), 3,4% (9º MT), 0,5% (EM LP), 1,4% (EM MT) [VERIFICADO]. A verificação original (dentro do
  estrato) fica registrada com as 3 falhas.

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Com o nível socioeconômico do aluno e o médio da escola, a diferença de proficiência entre alunos brancos e negros
  cai a cerca de 27% a 49% da diferença bruta, conforme série e disciplina; o que sobra (0,08 a 0,21 DP) não é
  discriminação medida nem ausência dela."
- "A parte associada a nível socioeconômico (aluno e escola) está entre um terço e metade da diferença no 9º ano LP, e
  é maior nos anos iniciais."
- "Comparar alunos da mesma escola dá praticamente o mesmo que considerar o nível socioeconômico médio da escola."
- Proibido: somar 1 − r_b, r_d − r_f etc. como fatias de 100%; "explicado pelo nível socioeconômico".

## 12. Afirmações proibidas

- "A diferença não é sobretudo socioeconômica" sem a especificação com contexto.
- "Explicado pelo nível socioeconômico" ou "devido à escola" (C6).
- Somar as razões como se fossem partes de 100%.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-13 | Claude Code | seções 10–11 depois de rodar; Desvio 28 (bootstrap) |
| 2026-11-14 | Claude Code | reverificação do EP de r_d por Rao–Wu (Desvio 28 b) |
| 2026-11-14 | Claude Code | §10.1: (c) EM LP 0,247 e (f) EM MT 0,136 (arredondados à mão como 0,248 e 0,137; CSV é a fonte) |
| 2026-12-19 | Claude Code | Marca "a confirmar no recálculo" retirada (F2c das marcas restantes): ICC do INSE recalculado por `src/auditoria/r8_f3_icc_inse.py` (`docs/auditoria/r8_f3_icc_inse.json`), mesma amostra do R8.3.3; parcela ponderada entre escolas 0,46 no 9º ano confirma o 0,46 da Passada B; ICC(1) da ANOVA sem peso 0,30 a 0,34 (o peso pesa); LP e MT dão o mesmo valor |

## 14. Decisões do Felipe

- 14/11/2026, Desvio 28: "refaça a verificação com outro método" → opção (b), bootstrap reescalado de Rao–Wu com
  estratos de escola única colapsados, marcado como troca pós-resultado. §11 segue pendente.
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
