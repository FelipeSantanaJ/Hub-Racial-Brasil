# Ficha de pesquisa — `SA3` · Acesso à saúde e autoavaliação por raça (PNS 2013 e 2019)

| Campo | Valor |
|---|---|
| ID no plano | `SA3` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Saúde) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de baixar a PNS (20/11/2026). Edições 2013 e 2019 (Desvio 55, aceito). Os nomes de
> variável marcados [a confirmar] são fixados na §13 a partir do dicionário, **antes** de rodar.

## 1. Pergunta

Negros e brancos diferem em autoavaliação de saúde, consulta médica e cobertura de plano de saúde, e a diferença
persiste entre pessoas de mesma idade, sexo e UF?

## 2. Tipo

`D`/`C`. Pesquisa amostral; diferenças ajustadas são padronizações, não efeitos.

## 3. Estimando

Para adultos 18+ (morador selecionado quando o quesito é do questionário individual), por raça g ∈ {Branca, Preta,
Parda, Negra, Indígena}, Brasil, 2019 (principal) e 2013:

- **A1:** % com autoavaliação de saúde "ruim" ou "muito ruim" [quesito a confirmar, módulo N].
- **A2:** % que consultou médico nos últimos 12 meses [quesito a confirmar, módulo J].
- **A3:** % com plano de saúde médico [quesito a confirmar, módulo I].
- **Diferença Negra − Branca** (p.p.): bruta (Δ_b) e padronizada por idade (faixas de 10 anos) × sexo × UF (Δ_p, método
  direto com a população adulta total da PNS como padrão). À parte, padronizada também por escolaridade e renda
  domiciliar per capita (mediadoras: só "associado a").
- **2013 × 2019:** só para os quesitos com redação igual nos dois dicionários (conferido na §13 antes de rodar).

## 4. População

Moradores 18+ de domicílios particulares (PNS); A1 e A2 no morador selecionado se o quesito for do questionário
individual, com o peso do morador selecionado [a confirmar nome]; A3 em todos os moradores 18+ com o peso do domicílio.

## 5. Método

- **Incerteza:** linearização de Taylor com estrato e UPA da PNS [nomes a confirmar], domínio = raça, como
  `tabela_hiatos_significancia` (`src/utils/pnadc_core.py`).
- **Regra (pré-fixada, cada A, 2019):** "persiste" se Δ_p tiver IC 95% excluindo 0 e |Δ_p| ≥ 50% de |Δ_b|; "acompanha a
  composição" se |Δ_p| < 50% de |Δ_b| com o IC de Δ_p ÷ Δ_b excluindo 0,5 (delta); "sem diferença bruta detectada" se
  o IC de Δ_b incluir 0; senão "indeterminado".
- **Família de testes (FDR):** 3 regras (A1–A3, 2019), BH a 5%. 2013 e as versões com mediadoras ficam fora
  (descritivas).
- **EMD:** 2,80 × EP de Δ_b (registrado antes de olhar Δ_p).
- **Supressão:** n_kish ≥ 30 e CV ≤ 30% (`precisao.publicavel_hiato`); Indígena só se passar.
- **Verificação independente:** ≥ 5 números (A1–A3 Negra e Branca 2019, e Δ_p de A1) por reescrita em DuckDB SQL
  (pontual, 1e-9) e EP por segunda implementação da linearização (1e-6); um número publicado pelo IBGE para a PNS 2019
  por cor/raça (SIDRA, tabela a confirmar) como âncora externa, com a tolerância do arredondamento publicado.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNS | cor/raça, idade, sexo, UF, quesitos A1–A3, escolaridade, renda, pesos, estrato, UPA [nomes a confirmar] | 2013, 2019 | FTP `ftp.ibge.gov.br/PNS/<ano>/Microdados/` (baixar; MANIFEST) | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | Pior autoavaliação e menor acesso entre negros, além da composição | "persiste" |
| H2 | Diferença acompanha idade, sexo e UF | "acompanha a composição" |
| H3 | Plano de saúde (A3) separa os grupos mais que a consulta (A2): o SUS iguala a consulta | |Δ_p(A3)| > |Δ_p(A2)| (relatado, sem regra) |

## 8. O que refutaria

H1 em cada A: "acompanha a composição" ou "sem diferença bruta detectada". H2: "persiste". Todas possíveis pela regra.

## 9. Armadilhas

- **Autoavaliação** depende de expectativa e referência do grupo (viés de reporte).
- **Consulta médica** mede uso, não necessidade atendida.
- **Renda e escolaridade são mediadoras** (regra 4).
- **2013 × 2019** com questionários e amostras diferentes; nada de tendência sem quesito igual.
- **Peso do morador selecionado** ≠ peso do domicílio; usar o do quesito.

## 10. Resultados

_(a preencher depois de rodar)_

## 11. Afirmações permitidas

_(proposta depois dos resultados; decisão do Felipe)_

## 12. Afirmações proibidas

- "Negros têm saúde pior" a partir só da autoavaliação (é percepção declarada).
- "A diferença é explicada pela renda/escolaridade".
- Tendência 2013 → 2019 em quesito com redação diferente.
- "O SUS elimina a desigualdade" (H3 é descritiva).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |

## 14. Decisões do Felipe

_(só com o que ele disser)_
