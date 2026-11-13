# Ficha de pesquisa — `R8.3.4` · I1: o critério que falhou, a correlação disatenuada e os cortes de renda

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.4` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.4; Anexo A, problema 10; Passada B, P8; refaz a leitura do `I1`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). **Não é pré-registro cego:** os números já existem. Publicado:
> Brasil Censo 69,7% × PNADC 66,4% (+3,3 p.p.; IC −1,2 a 7,9); correlação entre UFs 0,59 (Passada B: 0,586; Spearman
> 0,60; disatenuada 0,78 com confiabilidade Censo 0,94 e PNADC 0,60). Cortes de renda [VERIFICADO pela Passada B]:
> R$ 10 mil 39,1/40,2; 20 mil 53,4/53,8; 30 mil 60,3/59,4; 50 mil 64,8/64,0 (Censo/PNADC). Esta ficha não testa
> hipótese nova; ela **aplica o critério pré-registrado do I1** e acrescenta duas medidas descritivas, com o segundo
> cálculo do Hub.

## 1. Pergunta

Pelo critério que o próprio I1 fixou, as fontes concordam? E, fora do critério, o que a correlação corrigida pelo ruído
amostral e o hiato por corte de renda dizem sobre a convergência Censo × PNADC?

## 2. Tipo

`D` (validação externa). Não permite dizer qual fonte está certa.

## 3. Estimando

- **Critério do I1 (inalterado, seção 8 do I1):** H1 refutada se a diferença Brasil > 10 p.p. **ou** a correlação
  entre UFs < 0,6.
- **Correlação de Pearson** entre UFs do hiato Branca × Negra (razão − 1), e Spearman.
- **Disatenuada:** r* = r / √(λ_C · λ_P), com λ_f = 1 − média_UF(EP_f²) / Var_UF(hiato_f) (confiabilidade de cada fonte;
  EP da linearização de cada uma).
- **Cortes de renda:** hiato (razão − 1) Censo e PNADC com renda de todos os trabalhos truncada (renda > c vira c)
  em c ∈ {R$ 10 mil, 20 mil, 30 mil, 50 mil}, e sem corte; diferença Censo − PNADC com IC (PNADC por linearização;
  Censo com o EP aproximado do I1). Truncar (winsorizar) — e não excluir — foi a leitura do "corte" da Passada B [a
  confirmar no recálculo: se o número dela só bater excluindo, registro como desvio e uso o que bate, dizendo qual].

## 4. População

A do I1 (20+, ocupados com renda de todos os trabalhos > 0; Censo 2022 amostra pública; PNADC 2022T3).

## 5. Método

- Código do I1 (`bloco_integracao.py`, `--so i1`), acrescido das medidas acima.
- **EMD da regra nacional:** com EP da diferença ≈ 2,3, a menor discordância detectável a 5%/80% é ≈ 2,8 × EP [a
  calcular]; reportado ao lado da regra.
- **Família FDR:** a do I1 (diferenças por UF × medida); os 4 cortes entram como família própria (BH).
- **Verificação independente:** correlações por `scipy.stats` sobre a tabela publicada (1e-9); disatenuada recalculada
  em SQL dos EPs (1e-9); cortes recalculados em DuckDB direto do microdado, sem o código do Hub (1e-9).

## 6. Dados

Os do I1: Censo 2022 (amostra, acesso público) e PNADC 2022T3 (`pnadc_extraido_v2`).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 (do I1) | **As fontes concordam** | diferença Brasil ≤ 10 p.p. **e** correlação entre UFs ≥ 0,6 |
| H5 (descritiva) | **A convergência nacional não depende da cauda** | em todos os 4 cortes, \|Censo − PNADC\| ≤ 5 p.p. |

## 8. O que refutaria

- H1: o critério do I1, sem reinterpretação. Se r < 0,6, a ficha diz **"H1 refutada pelo critério"**; a disatenuada e
  os cortes entram **como ressalva**, à parte, nunca como "validada".
- H5 refutada se em algum corte |Censo − PNADC| > 5 p.p.
- Nada nesta ficha muda o critério do I1 nem cria um novo limiar para a correlação disatenuada.

## 9. Armadilhas

- Correlação entre 27 UFs com a PNADC de um trimestre: o ruído amostral por UF atenua r (por isso a disatenuada).
- λ estimado com EP aproximado do Censo (sem desenho completo no arquivo público).
- Os cortes mudam o estimando (média truncada): é diagnóstico, não substituto da manchete.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "O Censo valida a PNADC" sem dizer que o critério pré-registrado do I1 foi refutado nas UFs.
- Usar a disatenuada (0,78) como se cumprisse algum limiar.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
