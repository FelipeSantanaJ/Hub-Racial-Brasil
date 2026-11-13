# Ficha de pesquisa — `R8.3.7` · D4.4 em três escalas: setor, subdistrito, distrito

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.7` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.7; Passada B, recálculos; refaz a tabela principal do `D4.4`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). **Não é pré-registro cego:** conheço o D4.4 (D dentro do
> município 0,21; aleatório 0,04; renda do setor +30% dentro do município) e o recálculo da Passada B em "grandes
> municípios", D − aleatório: setor 0,24; subdistrito 0,18; distrito 0,08 [VERIFICADO pela Passada B]; blocos de 10
> setores consecutivos 0,21. A Passada B não diz qual foi o corte de "grandes municípios".

## 1. Pergunta

Quanto da separação residencial Branca × Negra dentro dos municípios e da diferença de renda do entorno depende da
escala da unidade (setor, subdistrito, distrito)?

## 2. Tipo

`D`. Contagens do universo; sem inferência amostral. MAUP: nenhuma escala é "o bairro".

## 3. Estimando

Para cada escala u ∈ {setor, subdistrito (`CD_SUBDIST`), distrito (`CD_DIST`)} do Agregado Básico:

- D de Duncan dentro do município (média ponderada pela população Branca + Negra), o D aleatório (200 réplicas
  binomiais com a composição do município e o tamanho de cada unidade, como no D4.4) e **D − aleatório**;
- razão de renda do entorno dentro do município: R_B/R_N − 1, com a renda média do responsável agregada na unidade
  (média ponderada pelos domicílios dos setores);
- pessoas por unidade (média e mediana).

**Amostras:** (i) **comum** = municípios com ≥ 2 distritos, ≥ 2 subdistritos e ≥ 2 setores (as três escalas
comparáveis nos mesmos municípios; é a tabela principal); (ii) todos os municípios com ≥ 2 unidades em cada escala
(cada escala na sua amostra); (iii) municípios com ≥ 1 milhão de brancos + negros. **Exploratória:** bairro
(`CD_BAIRRO`), onde houver.

## 4. População

Pessoas recenseadas em domicílios, Branca e Negra (preta + parda); setores com cor/raça suprimida ficam fora e são
contados (como no D4.4).

## 5. Método

- Código do D4.4 (`bloco_integracao.py`, `--so d44`), com a agregação por escala.
- **Verificação independente:** D por escala recalculado em DuckDB direto dos CSV, sem o código do Hub (1e-9); a
  escala "setor" na amostra de todos os municípios tem de reproduzir o 0,2126 e o aleatório 0,0390 publicados (1e-9 no
  observado; aleatório com a mesma semente).
- FDR: não se aplica (universo).

## 6. Dados

IBGE, Censo 2022, agregados por setores: Básico (`CD_DIST`, `CD_SUBDIST`, `CD_BAIRRO`, `CD_MUN`), Cor ou raça,
Rendimento do responsável (arquivos do D4.4).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **A separação é local (escala fina)** | D − aleatório cai ≥ 50% do setor ao distrito na amostra comum |
| H2 | **A separação é de grandes áreas** | D − aleatório no distrito ≥ 50% do do setor |
| H3 | **A diferença de renda do entorno sobrevive a unidades maiores** | razão de renda no distrito ≥ metade da do setor |

## 8. O que refutaria

H1 e H2 se excluem pela regra de 50%. H3 refutada se a razão de renda no distrito for < metade da do setor. **Regra de
texto (fixada na tarefa):** a frase permitida sempre cita o setor (com o tamanho médio em pessoas) e a queda com
unidades maiores.

## 9. Armadilhas

- Municípios com um só distrito ou subdistrito têm D = 0 por construção: por isso a amostra comum.
- Subdistrito e distrito são divisões administrativas, não bairros; existem sobretudo em municípios grandes.
- A renda do responsável não é a renda da pessoa (D4.4).
- O aleatório com unidades grandes fica perto de zero: D − aleatório ≈ D.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- Citar um D sem a escala.
- "Bairro" para setor, subdistrito ou distrito sem ressalva.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
