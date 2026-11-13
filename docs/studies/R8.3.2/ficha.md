# Ficha de pesquisa — `R8.3.2` · Sensibilidade a omitidas só com pré-tratamento; mediadoras como decomposição descritiva

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.2` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.2; Anexo A, problema 7; refaz `D1.4`/`D8.1`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). **Não é pré-registro cego:** conheço o Oster e o
> Cinelli-Hazlett atuais, feitos com mediadoras (δ = 0,85; RV 7,0%; omitida 1× território leva a −0,051) e o
> diagnóstico da Passada A (o movimento do coeficiente até a E8 mede mediação, não viés).
>
> **Desvio 24 (aguarda o Felipe):** a tarefa pede "idade, região de nascimento, coorte". A PNAD Contínua trimestral
> **não tem** UF nem região de nascimento [VERIFICADO: dicionário `dicionario_PNADC_microdados_trimestral.xls`, busca
> por "nasc", "natural", "migr": só dia, mês e ano de nascimento]. O modelo pré-tratamento principal fica sem região de
> nascimento; uma sensibilidade com a UF de **residência** (não é pré-tratamento: migração depende de renda) entra só
> como exploratória.

## 1. Pergunta

Com um modelo que só contém variáveis determinadas antes da entrada no mercado de trabalho, quanto do hiato Branca ×
Negra sobra, e quão forte teria de ser uma omitida **pré-tratamento** para anulá-lo? E o que Oster e Cinelli-Hazlett
deixam de significar quando o "controle" é uma mediadora?

## 2. Tipo

`C`. Oster e Cinelli-Hazlett medem a robustez de um coeficiente a confundidores omitidos; só fazem sentido quando os
controles são confundidores (pré-tratamento). Para mediadoras, a queda do coeficiente é **decomposição descritiva**
(quanto do hiato passa por diferenças de instrução, lugar, ocupação…), e não diz nada sobre viés de omitida.

## 3. Estimando

- **PT1 (principal):** coeficiente de Negra (Branca = referência) em ln renda (log-OLS) e em PPML (R8.3.1) com idade
  (faixas de 5 anos, como no D1), sexo e **coorte** (década de nascimento, `V20082`; colunas colineares com idade saem
  pelo `montar_x`).
- **PT2 (educação dos pais):** PT1 + escolaridade de origem (maior `VD3004` entre responsável e cônjuge, 4 grupos, como
  no H1) na subamostra **corresidente** (`V2005` 04/05/06), com E0 recalculado na mesma subamostra.
- **Oster:** δ que zeraria o coeficiente e β* com δ = 1, com R²max = min(1,3 R̃, 1) e R²max = 1; curto = E0, longo =
  PT1 (e PT2 na subamostra).
- **Cinelli-Hazlett:** RV (q = 1) do coeficiente em PT1; limites para omitida k = 1, 2, 3 vezes tão forte quanto
  **idade** e quanto **sexo** (os únicos blocos de referência pré-tratamento; não se usa instrução nem território).
- **Tabela D8 nova:** cada covariável classificada como `pré-tratamento` (idade, sexo, coorte, educação dos pais) ou
  `mediadora` (instrução própria, território de residência, horas, vínculo, ocupação, atividade), com a coluna "o que a
  queda do coeficiente mede": robustez a omitidas (pré-tratamento) ou parte associada / decomposição descritiva
  (mediadora).

## 4. População

P1 (ocupados 18+, `VD4016` > 0), Branca × Negra; janelas do D1 (2012; 2025T3–2026T2). PT2: só os corresidentes
(adultos que moram com pai/mãe — sobretudo jovens; seleção forte).

## 5. Método

- Estimadores: `bloco_d.Sistema` (log-OLS), IRLS de Poisson do R8.3.1 (PPML), `bloco_d.oster`,
  `bloco_d.valor_robustez`, `bloco_d.limite_ch` (fórmulas inalteradas, [a confirmar] contra o `sensemakr`).
- Oster em PPML: não se aplica (a aproximação é de MQO); PPML entra só para o coeficiente PT1.
- **Exploratória (fora do FDR):** PT1 + UF de residência ("proxy contaminado" da região de nascimento).
- **Família FDR:** nenhum teste de zero novo; uma regra de decisão (H1/H2 abaixo).
- **Verificação independente:** coeficientes PT1 por `statsmodels` WLS (1e-9); δ de Oster recalculado à mão a partir
  dos R² e β das duas implementações (1e-9); RV pela fórmula fechada em outra reescrita (1e-9).

## 6. Dados

PNAD Contínua trimestral v2: as variáveis do D1 mais `V20082` (ano de nascimento) e `V2005` (condição no domicílio);
escolaridade dos pais pela ligação do H1 (`bloco_eh`).

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **O hiato é robusto a confundidores pré-tratamento observáveis** | coeficiente PT1 ≥ 90% do E0 e δ de Oster (R²max = 1,3 R̃) > 1 |
| H2 | **Parte relevante do hiato acompanha diferenças pré-tratamento** | coeficiente PT1 < 90% do E0, ou δ ≤ 1 |
| H3 | **Origem familiar pesa** (PT2) | na subamostra corresidente, PT2 reduz o coeficiente em ≥ 20% em relação ao E0 da subamostra |

## 8. O que refutaria

- H1 refutada se PT1/E0 < 0,90 ou δ ≤ 1 (então H2). Uma das duas sempre sai.
- H3 refutada se a redução for < 20% ou o IC da redução incluir 20% de forma que não se distinga (então "não
  distinguível").
- **Regra de texto (decidida agora):** Oster e Cinelli-Hazlett deixam de ser citados com mediadoras em qualquer ficha;
  a faixa "0 a ~9 lp" do D8 é reescrita como "decomposição descritiva sob hipóteses sobre mediadoras", não como
  "sensibilidade a omitidas".

## 9. Armadilhas

- Sem região de nascimento (Desvio 24), PT1 é fraco: idade, sexo e coorte quase não mudam o hiato (E1–E2 do D1). Um
  δ alto aqui diz pouco sobre robustez a omitidas de **origem** (riqueza familiar, escola dos pais, região de
  nascimento), que não estão no modelo.
- PT2: corresidência seleciona jovens que ainda moram com os pais (H1: viés de corresidência); o resultado vale só
  para essa subamostra.
- Coorte e idade são quase colineares numa janela de 4 trimestres.
- R²max = 1,3 R̃ é convenção de Oster, não um valor identificado.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "O resíduo é robusto (ou frágil) a omitidas" com base em Oster/RV calculados com mediadoras.
- "Controlando por instrução/ocupação" no sentido de confusão (regra 4).
- "O hiato causal é X" (é `C`).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

- 13/11/2026, antes de rodar: "aceito as sugestões" — Desvio 24 aceito: modelo pré-tratamento = idade, sexo e coorte;
  educação dos pais só na subamostra corresidente; UF de residência só como exploratória.
