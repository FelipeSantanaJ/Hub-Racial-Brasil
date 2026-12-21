# Ficha de pesquisa — `D8` · O resíduo: o que sobra, quão robusto é e o que concluir

| Campo | Valor |
|---|---|
| ID no plano | `D8.1`, `D8.2`, `D8.3` (`docs/PLANO_DE_ANALISE.md`, Bloco D) |
| Onda | 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-10-14 / 2026-10-20 |
| Estado de publicação | **Aprovado com ressalvas** (aprovado pelo Felipe em 20/10/2026) |
| PR | `onda3/d` |

> **Pré-registro (revisão de 17/12/2026, achado 17):** não se aplica: ficha de síntese, escrita depois dos resultados
> de D1–D6 por desenho.

> Ficha de síntese, escrita **depois** dos resultados de D1–D6 (não tem hipóteses próprias; as hipóteses estão nas
> fichas de origem).

## 1. Pergunta

Depois de comparar pessoas com a mesma idade, sexo, instrução, lugar, horas, vínculo, ocupação e atividade, quanto do
hiato sobra, quão robusta é essa sobra a variáveis não observadas e o que ela permite — e não permite — concluir?

## 2. Tipo

`C` (D8.1) e `M` (D8.2–D8.3: organiza evidência externa; o Hub não mede discriminação).

## 3–6. Estimando, população, método, dados

Os de `D1` (E8, Oster, Cinelli-Hazlett), `D2` (hiato condicional por nível), `D3` (efeitos fixos de CBO-4) e `D4`
(por UF). Nenhuma tabela nova.

## 7–9. Hipóteses, refutação, armadilhas

Ver D1 (H6) e D3 (H2'). Armadilha central: tratar o resíduo como medida de discriminação (R5).

## 10. Resultados

**D8.1 — faixa plausível do resíduo (Branca × Negra, ocupados com renda, 2025T3–2026T2, log-pontos)**

> **Revista na Fase 3 (adendo 10B):** as linhas de Oster e Cinelli-Hazlett usam mediadoras e saem da faixa; a escala é log (médias geométricas).

| Comparação | Parte não associada |
|---|---|
| E8 (grupamento de ocupação) | 0,094 (0,089–0,100) |
| E8 com CBO de 4 dígitos | 0,078 (0,072–0,083) |
| Omitida 1× tão forte quanto a instrução (Cinelli-Hazlett) | 0,058 |
| Omitida 2× instrução | 0,022 |
| Omitida 3× instrução, ou 1× território | ≤ 0 |
| Oster: δ que zeraria (R²max = 1,3 R̃) | 0,85 |
| Entre diplomados (D2, sem ocupação) | 0,237 |
| Por UF (D4, sem ocupação) | 0,065 (PB) a 0,186 (DF) |

**Leitura:** entre ocupados com renda, a parte do hiato que não está associada às covariáveis observáveis fica entre
**0 e ~9 log-pontos** (até ≈ 10% de renda), conforme o que se supõe sobre variáveis omitidas. Ela **não é robusta** no
sentido de Oster (δ < 1): uma omitida tão relevante quanto as observadas poderia zerá-la. Também não é desprezível: é
estável desde 2012 (0,101 → 0,094; mudança não distinguível de zero), existe nas 27 UFs, dentro da mesma ocupação
detalhada, e é maior entre diplomados.

**D8.2 — outra forma de medir:** sem RAIS identificada (sem vínculo institucional; decisão do Ponto de parada 0), o
Hub não compara pessoas na mesma firma e função. Evidência externa que mede tratamento diferente diretamente
(experimentos de currículo e estudos de auditoria no Brasil) — **NÃO VERIFICADA nesta onda**: levantar e citar só
depois de conferir as referências [conferida: Dias (2020), *Research in Social Stratification and Mobility* 65, 100477: currículos com foto em SP e RJ; efeito forte para mulheres de pele escura, fraco para homens, apagado por sinal de classe alta].

**D8.3 — o que concluímos.** O resíduo é a parte do hiato que as covariáveis incluídas não capturam. Há quatro
explicações concorrentes, que a PNAD Contínua não separa:

1. **discriminação** no salário, na promoção ou na alocação dentro da ocupação;
2. **qualidade diferente** da educação (escola, curso, instituição — Bloco E);
3. **variáveis omitidas** (origem social, redes, riqueza familiar — Bloco H; experiência efetiva);
4. **erro de medida** (renda declarada, heaping, classificação de cor/raça).

O que os dados mostram com segurança é a **estrutura** do hiato: ~78% está associado a diferenças de instrução, lugar,
ocupação e vínculo — diferenças que são elas mesmas resultado de desigualdades anteriores (D3.4) — e essa estrutura
mudou desde 2012 (menos instrução, mais ocupação), enquanto o resíduo ficou parado.

<!-- r8f3:inicio -->
### 10B. Adendo Rumo ao 8, Fase 3 (14/11/2026): pré-tratamento × mediadoras

**Tabela D8 (tarefa 3.2; `r8_f3_d8_classificacao.csv`)**

| Covariável | Classe | Por quê | O que a queda do coeficiente mede |
|---|---|---|---|
| Idade (faixas de 5 anos) | pré-tratamento | fixada no nascimento | robustez a omitidas |
| Sexo | pré-tratamento | fixado no nascimento | robustez a omitidas |
| Coorte (década de nascimento, V20082) | pré-tratamento | fixada no nascimento | robustez a omitidas |
| Escolaridade dos pais (corresidentes) | pré-tratamento | anterior à trajetória da pessoa; observada só para quem mora com os pais (viés de corresidência, H1) | robustez a omitidas, só na subamostra |
| Instrução própria (VD3004) | mediadora | acesso e permanência escolar dependem de raça e origem | parte associada (decomposição descritiva) |
| Território de residência (UF, urbano, tipo de área) | mediadora | migração e local de moradia dependem de renda e história racial | parte associada (decomposição descritiva) |
| Horas habituais (ln) | mediadora | escolha e restrição no mercado de trabalho | parte associada (decomposição descritiva) |
| Vínculo (posição, previdência) | mediadora | acesso a emprego formal depende de raça | parte associada (decomposição descritiva) |
| Ocupação (VD4011) | mediadora | segregação ocupacional é um dos processos estudados | parte associada (decomposição descritiva) |
| Atividade (VD4010) | mediadora | segregação setorial | parte associada (decomposição descritiva) |

**O que muda no D8.1.** As linhas "Omitida k× instrução", "1× território" e "Oster δ = 0,85" da tabela acima foram
calculadas com mediadoras no modelo. Condicionar em mediadoras não é controle de confusão: a queda do coeficiente é
decomposição descritiva, e uma "omitida tão forte quanto a instrução" não tem leitura de robustez [INFERIDO: regra 4
e R8.3.2]. Essas linhas saem da faixa plausível. A faixa "entre 0 e ~9 lp conforme omitidas" deixa de valer.

**D8.1 revisado (Branca × Negra, ocupados com renda, 2025T3–2026T2)**

| Medida | Valor | Escala |
|---|---|---|
| Parte não associada, E8, PPML | 0,150 lp (16,2% de renda média) | razão de médias (manchete) |
| Parte não associada, E8, log-OLS | 0,094 lp (9,9%) | médias geométricas |
| % do hiato associada às covariáveis | 70,6% (PPML) × 77,9% (log) | — |
| Hiato com só pré-tratamento ÷ bruto (PT1/E0) | 0,986 (PPML) × 1,008 (log) | — |
| RV de Cinelli-Hazlett, modelo pré-tratamento | 22,6% | log |
| Escolaridade dos pais (corresidentes): redução do hiato | 33,2% (PPML) × 28,3% (log) | subamostra |

**Leitura revisada.** A parte não associada às covariáveis incluídas é de cerca de 16% de renda média na
escala da manchete (10% em médias geométricas). Não há teste válido de robustez dessa parte a omitidas,
porque o modelo condiciona em mediadoras. O teste válido é sobre o hiato bruto: idade, sexo e coorte não o reduzem,
e uma omitida precisaria explicar ~23% da variância residual para anulá-lo. Entre quem mora com os
pais, a escolaridade dos pais está associada a cerca de 28–33%
do hiato, o que indica que a origem social, ausente da PNADC para a maioria, pesa [INFERIDO]. As quatro explicações
concorrentes do D8.3 continuam valendo.

**Cadeia de porquês (regra 10).** Por que sobra uma parte não associada? Nível 1: as covariáveis são mediadoras;
parte do que sobra pode ser o caminho da raça por elas, parte o que elas não captam (dado: E8 nas duas escalas;
refutaria: E8 ≈ 0). Nível 2: origem social é candidata (dado: PT2 nos corresidentes; refutaria: redução ≈ 0; não
refutada). Nível 3: discriminação, qualidade da educação ou erro de medida (D8.3); a PNADC não separa. **Ponto de
parada: limite do dado** (sem origem social para não corresidentes, sem RAIS identificada).

**Proposta de nova redação da seção 11** (aguarda decisão do Felipe; a seção 11 abaixo segue valendo até lá; texto público só na Fase 8)

- "Comparando pessoas com as mesmas características observáveis, sobra uma diferença de cerca de 16% na
  renda média (10% em médias geométricas) que não está associada a essas características. Várias delas
  (instrução, ocupação, vínculo, lugar) são em parte consequência de processos ligados à raça. A sobra pode refletir
  discriminação, qualidade da educação, origem social ou erro de medida; os dados da PNAD não separam essas causas,
  e ela não é medida de discriminação nem de sua ausência."
- Sai: "uma diferença de até ≈ 10%" (escala log, sem dizer a escala).
<!-- r8f3:fim -->

## 11. Afirmações permitidas

Redação do adendo 10B, aprovada em 21/11/2026 (§14):

- "Comparando pessoas com as mesmas características observáveis, sobra uma diferença de cerca de 16% na
  renda média (10% em médias geométricas) que não está associada a essas características. Várias delas
  (instrução, ocupação, vínculo, lugar) são em parte consequência de processos ligados à raça. A sobra pode refletir
  discriminação, qualidade da educação, origem social ou erro de medida; os dados da PNAD não separam essas causas,
  e ela não é medida de discriminação nem de sua ausência."

## 12. Afirmações proibidas

- "A discriminação responde por 10% (ou 22%) da diferença salarial."
- "O resíduo prova que não há discriminação" (ou que há).
- "Se a educação se igualasse, o hiato cairia 21%" (decomposição não é contrafactual causal).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-12-21 | Claude Code | Marca de literatura pendente retirada (nova busca): Dias (2020), RSSM 65, 100477, experimento de currículo com foto no Brasil, conferido na página do artigo (eScholarship); Guimarães & Guimarães (2000) só em fonte secundária, não citado |

## 14. Decisões do Felipe
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): proposta do adendo 10B aprovada como redigida (Fase 8 aplica nos textos públicos).
