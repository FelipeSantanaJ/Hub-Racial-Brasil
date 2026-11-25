# Ficha de pesquisa — `R8.3.4` · I1: o critério que falhou, a correlação disatenuada e os cortes de renda

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.4` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.4; Anexo A, problema 10; Passada B, P8; refaz a leitura do `I1`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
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

Rodado em 13/11/2026 (`src/auditoria/r8_f3_i1.py`; `docs/auditoria/r8_f3_i1_*.csv/json`; verificação em
`r8_f3_verif.csv`, 21/21 itens desta ficha).

**10.1 Critério do I1 — H1 refutada pelo critério.** [VERIFICADO: scipy e SQL]

| Medida | Valor | Limiar do I1 | Resultado |
|---|---|---|---|
| Diferença Brasil (Censo − PNADC) | +3,3 p.p. (IC −1,2 a 7,9; EMD 6,5) | ≤ 10 p.p. | passa |
| Correlação de Pearson entre 27 UFs | **0,586** | ≥ 0,6 | **falha** |

**H1 refutada pelo critério** (correlação < 0,6). Ressalvas, à parte e sem limiar: Spearman 0,604; correlação
disatenuada **0,783** (confiabilidade λ Censo 0,939, PNADC 0,596; a PNADC de um trimestre por UF é ruidosa). Nenhuma
das duas muda o resultado do critério. A diferença nacional não detectada vale só para diferenças ≥ ~6,5 p.p.

**10.2 Cortes de renda (Brasil; hiato Branca × Negra, razão − 1, %).** [VERIFICADO: SQL direto do microdado]

| Corte | Exclusão: Censo / PNADC (dif.; IC) | Truncamento: Censo / PNADC (dif.) |
|---|---|---|
| R$ 10 mil | 39,1 / 40,2 (−1,1; −3,1 a 0,9) | 50,7 / 51,2 (−0,5) |
| R$ 20 mil | 53,4 / 53,8 (−0,3; −3,2 a 2,5) | 61,1 / 60,7 (+0,4) |
| R$ 30 mil | 60,3 / 59,4 (+1,0; −2,5 a 4,4) | 64,4 / 63,9 (+0,5) |
| R$ 50 mil | 64,8 / 64,0 (+0,8; −3,0 a 4,6) | 66,6 / 66,0 (+0,5) |
| sem corte | 69,7 / 66,4 (+3,3; −1,2 a 7,9) | — |

A Passada B usou **exclusão** (reproduzida exatamente; Desvio 29). **H5 não refutada** nas duas leituras: com
qualquer corte de R$ 10 a 50 mil, |Censo − PNADC| ≤ 1,1 p.p.; a diferença de 3,3 p.p. sem corte vem da cauda acima de
R$ 50 mil [VERIFICADO no ponto; INFERIDO que a cauda é a origem]. Nenhuma diferença é significativa (BH, família dos
4 cortes por exclusão).

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Pelo critério fixado antes da comparação, a validação Censo × PNADC falhou nas UFs: a correlação entre os estados
  foi 0,586, abaixo do limiar de 0,6. Parte disso é ruído amostral da PNADC por UF (corrigida pelo ruído, a
  correlação seria 0,78), mas isso não muda o resultado do critério."
- "No Brasil, as duas fontes ficam a 3,3 p.p. uma da outra (sem diferença detectada; menor diferença detectável
  ≈ 6,5 p.p.); entre quem ganha até R$ 50 mil, a distância cai para no máximo 1,1 p.p."
- Proibido: "o Censo valida a PNADC"; usar 0,78 como se cumprisse o limiar.

## 12. Afirmações proibidas

- "O Censo valida a PNADC" sem dizer que o critério pré-registrado do I1 foi refutado nas UFs.
- Usar a disatenuada (0,78) como se cumprisse algum limiar.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-13 | Claude Code | seções 10–11 depois de rodar; cortes por exclusão (Desvio 29) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
