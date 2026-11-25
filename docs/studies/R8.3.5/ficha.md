# Ficha de pesquisa — `R8.3.5` · H4.2: formalização com doméstico e público, e limites de Manski para o atrito

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.5` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.5; Passada B, P7; refaz parte do `H4.2`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). **Não é pré-registro cego:** conheço o H4.2 (T2 Negra − Branca
> bruta −2,8 p.p., condicional +0,5; T3 +1,3 e +0,18; atrito 1,6–3,6 p.p. maior para negros; ajuste por células muda
> ≤ 0,05 p.p.) e a Passada B (o estado "outro_ocupado" engole doméstico e público). Não conheço nenhuma taxa com as
> definições novas.
>
> Os pares guardados (`data/raw/pnadc_pares_h42`) só têm o estado agregado; a tarefa exige **regerar os pares** com
> `VD4009` aberto, pela mesma ligação estrita do H4.2.

## 1. Pergunta

A desvantagem bruta de pessoas negras na passagem para o emprego com carteira (T2) e o excesso na perda da carteira
(T3) mudam quando o trabalho doméstico e o setor público entram nas definições, e o que sobra delas sem supor que o
atrito é aleatório?

## 2. Tipo

`C`, com identificação parcial (Manski) para o atrito.

## 3. Estimando

Códigos `VD4009` [VERIFICADO no dicionário]: 01 privado com carteira; 02 privado sem; 03 doméstico com; 04 doméstico
sem; 05 público com carteira; 06 público sem carteira; 07 militar/estatutário; 08 empregador; 09 conta própria;
10 familiar auxiliar.

| Definição | T2: origem → sucesso | T3: origem → perda |
|---|---|---|
| D1 (atual) | 02 → 01 | 01 → {02, 09, desocupado} |
| D2 privado + doméstico | {02, 04} → {01, 03} | {01, 03} → {02, 04, 09, desocupado} |
| D3 D2 + público como destino formal | {02, 04} → {01, 03, 05, 07} | {01, 03} → {02, 04, 06, 09, desocupado} (ir para 05/07 não é perda) |

Taxas ponderadas por raça (Branca, Negra; Indígena com ressalva), período 2012–2026 inteiro, e a diferença Negra −
Branca, bruta e condicional (idade, sexo, instrução, UF, ano; modelo de probabilidade linear, como no H4.2).

**Manski (atrito, MNAR):** entre elegíveis na origem em *t* (visita ≤ 4), quem não é encontrado em *t*+1 tem desfecho
desconhecido. Limites da taxa de cada raça: [p·f, p·f + (1 − f)] (f = fração encontrada, p = taxa entre encontrados).
Limites da diferença Negra − Branca: [L_N − U_B, U_N − L_B]. Também a versão **limitada**: a taxa dos não encontrados
entre ½ e 2 vezes a dos encontrados da mesma raça (suposição declarada, não identificada).

## 4. População

Pessoas 18+ em dois trimestres consecutivos, ligação estrita do H4.2 (UPA, V1008, V1014, V2003, V2007, data de
nascimento; visita avança 1). Elegíveis para o atrito: visita ≤ 4 em *t*.

## 5. Método

- Código do H4.2 (`bloco_integracao.h42`), com `ESTADO_SQL` substituído por `VD4009` aberto e as três definições.
- EP por linearização Estrato/UPA de *t*; condicional por `bloco_d.Sistema`/`ep_de`.
- **Família FDR:** {T2, T3} × {D1, D2, D3} × {bruta, condicional} × {Negra, Indígena}.
- **Verificação independente:** D1 tem de reproduzir o H4.2 publicado (1e-9; garante que a regeração dos pares não
  mudou nada); D2 e D3 recalculadas em DuckDB direto dos pares, sem o código do Hub (1e-9); limites de Manski
  recalculados à mão das frações (1e-9).

## 6. Dados

PNAD Contínua trimestral v2, 2012T1–2026T2 (`pnadc_extraido_v2`), as variáveis do H4.2.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A definição estreita esconde parte da desvantagem** | diferença bruta de T2 em D2 ou D3 mais negativa que em D1 em ≥ 0,5 p.p. |
| H2 | **A definição não importa** | diferenças brutas de T2 em D1, D2, D3 dentro de ±0,5 p.p. umas das outras |
| H3 | **O sinal da desvantagem bruta é identificado sem supor atrito aleatório** | limites de Manski (pior caso) da diferença bruta de T2 excluem zero |
| H4 | **Só com suposição** | Manski pior caso inclui zero, mas a versão limitada (½–2×) exclui |

## 8. O que refutaria

- H1/H2: pela regra de ±0,5 p.p.; se D2 ou D3 for **menos** negativa que D1 por mais de 0,5 p.p., registro "a
  definição estreita exagera" (nenhuma das duas).
- H3 refutada se o intervalo de Manski incluir zero (então H4 é avaliada); H4 refutada se a versão limitada também
  incluir zero ("o sinal não é identificado sem suposições fortes sobre o atrito").
- A leitura condicional do H4.2 ("quase desaparece") só se mantém se a diferença condicional de T2 em D2 e D3 tiver
  |valor| ≤ 1 p.p.; caso contrário, a frase permitida do H4.2 é reescrita.

## 9. Armadilhas

- Erro de classificação entre trimestres gera transições espúrias (H4.2); com mais categorias, mais ruído.
- Regime de coleta de 2020–21 (Desvio 23; R8.2.11): ocupação igual entre entrevistas sobe de ~67% para ~84% — as
  transições ficam artificialmente baixas na janela. Sensibilidade obrigatória: período sem 2020T1–2021T4.
- Manski pior caso com ~15% de atrito dá intervalos de ~15 p.p.: quase certamente inclui zero; é o resultado honesto.
- Público como "destino formal" mistura concurso (estatutário) com contratação; é definição, não juízo.

## 10. Resultados

Rodado em 13/11/2026 (código 120a7d6, commitado antes de rodar; `src/auditoria/r8_f3_h42.py`). Saídas:
`docs/auditoria/r8_f3_h42_transicoes.csv`, `r8_f3_h42_manski.csv`, `r8_f3_h42_decisao.json`. Pares regerados em
`data/raw/pnadc_pares_r835/` (fora do git), com todos os elegíveis de t e o estado em t+1 (nulo = não encontrado).

**10.1 Diferença Negra − Branca, 2012–2026, p.p. (EP; q BH na família de 24)** [VERIFICADO]

| | D1 | D2 | D3 |
|---|---|---|---|
| T2 bruta | −2,80 (0,12) | −2,63 (0,10) | −2,80 (0,10) |
| T2 condicional | +0,46 (0,13; q 0,001) | +0,16 (0,10; q 0,16) | +0,22 (0,10; q 0,04) |
| T3 bruta | +1,32 (0,05) | +1,46 (0,05) | +1,53 (0,05) |
| T3 condicional | +0,18 (0,05) | +0,29 (0,05) | +0,33 (0,05) |

Indígena − Branca, T2 bruta: −4,56 / −3,71 / −4,05 (EP 0,6–0,7); condicionais com IC incluindo 0 nas três.

**10.2 Regra H1/H2:** as três diferenças brutas de T2 ficam a 0,17 p.p. umas das outras → **H2 (a definição não
importa)** [VERIFICADO]. D1 reproduz o H4.2 publicado (diferença ≤ 1e-12): a regeração dos pares não mudou nada.

**10.3 Manski (atrito; T2, Negra − Branca, 2012–2026)** — encontrados ≈ 82–83% dos elegíveis nas duas raças.

| | D1 | D2 | D3 |
|---|---|---|---|
| Pior caso | [−17,97; 15,21] | [−17,26; 14,65] | [−17,42; 14,49] |
| IC 95% Imbens–Manski (acréscimo, fora da regra) | [−18,20; 15,42] | [−17,46; 14,83] | [−17,62; 14,67] |
| Limitada (½–2×, suposição) | [−6,19; 0,54] | [−5,47; 0,15] | [−5,78; 0,10] |

**H3 refutada** (pior caso inclui 0) e **H4 refutada** (a versão limitada também inclui 0, por pouco: o limite
superior fica em 0,10–0,54) → pela regra, **"o sinal não é identificado sem suposições fortes sobre o atrito"**
[VERIFICADO]. Em T3 (sem regra pré-registrada, descritivo): pior caso [−13; 17]; limitada [−0,26; 3,08] em D1.

**10.4 Leitura condicional do H4.2:** |condicional de T2| ≤ 1 p.p. em D2 (0,16) e D3 (0,22) → **mantida**
("com as mesmas características observadas, a diferença quase desaparece") [VERIFICADO]. Em D2 ela deixa de ser
significativa após FDR.

**10.5 Sensibilidade sem 2020–2021** (pares com t em 2020T1–2021T4 excluídos): T2 bruta fica **mais negativa**
(−3,08 / −2,90 / −3,10); condicionais quase iguais (0,46 / 0,12 / 0,19); T3 sobe pouco (1,36 / 1,51 / 1,59).
Nenhuma leitura muda; a limitada de D3 vai a [−6,31; 0,03], ainda com 0 [VERIFICADO]. Que a janela do regime de
coleta atenue a desvantagem bruta é [INFERIDO] (transições mais raras quando a ocupação é repetida; R8.2.11).

**10.6 Verificação** (`r8_f3_verif.py --so 35`): 54 de 54 itens — D1 × `h42_transicoes` publicado (T2, T3; taxas,
brutas, condicionais); taxas e brutas de D2/D3 e limites de Manski em SQL direto dos pares; condicional de T2 em
D2/D3 por `statsmodels` WLS. Maior diferença 7,4e-13. Limitada: pontual, sem EP (não verificada por 2º caminho além
da fórmula).

**Cadeia de porquês (regra 10):** por que negros sem carteira passam menos para a carteira? Nível 1: a diferença
bruta (−2,8) vira +0,2 a +0,5 com idade, sexo, instrução, UF e ano → está associada a esses observáveis (mediadoras;
não "explicada"). Nível 2: por que a composição difere? Instrução e UF são consequências de processos ligados à raça
(R8.3.2); o painel não tem como ir além. **Ponto de parada: limite do dado** (e o atrito de ~17%, que sozinho
comporta diferenças de ±15 p.p.).

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Entre trabalhadores sem carteira, a passagem para a carteira no trimestre seguinte é cerca de 2,6 a 2,8 p.p.
  menor para negros do que para brancos, com ou sem doméstico e setor público na definição (2012–2026, pessoas
  reencontradas na visita seguinte)."
- "Com idade, sexo, instrução, UF e ano iguais, a diferença fica entre +0,2 e +0,5 p.p.; essas características são
  em parte consequência de processos ligados à raça, e o que sobra não é discriminação medida nem ausência dela."
- "Cerca de 17% não são reencontrados; sem supor que essa perda é aleatória, os dados não identificam nem o sinal
  da diferença."

## 12. Afirmações proibidas

- "Empregadores discriminam negros na formalização" (é `C`).
- Citar a diferença de T2 em uma só definição.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-13 | Claude Code | §10 resultados e §11 propostas; acréscimos fora da regra: IC de Imbens–Manski ao lado do pior caso; "sem 2020–2021" = t fora de 2020–2021 |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
