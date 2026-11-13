# Ficha de pesquisa — `R8.3.5` · H4.2: formalização com doméstico e público, e limites de Manski para o atrito

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.5` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.5; Passada B, P7; refaz parte do `H4.2`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Bloqueado** (pré-registro) |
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

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "Empregadores discriminam negros na formalização" (é `C`).
- Citar a diferença de T2 em uma só definição.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
