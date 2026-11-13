# Ficha de pesquisa — `R8.3.3` · E3 (SAEB) com o contexto socioeconômico da escola: razões como limites

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.3` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.3; Anexo A, problema 7; Passada B, P6; refaz parte do `E3`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Bloqueado** (pré-registro) |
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

`D/C`. O INSE do aluno é medido com erro (autodeclarado; ICC entre escolas 0,46 segundo a Passada B [a confirmar no
recálculo]) e é em parte **mediador** (renda e escolaridade dos pais são resultado de desigualdade racial anterior;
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

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "A diferença não é sobretudo socioeconômica" sem a especificação com contexto.
- "Explicado pelo nível socioeconômico" ou "devido à escola" (C6).
- Somar as razões como se fossem partes de 100%.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
