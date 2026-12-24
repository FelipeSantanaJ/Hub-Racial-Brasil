# Ficha de pesquisa — `SA3` · Acesso à saúde e autoavaliação por raça (PNS 2013 e 2019)

| Campo | Valor |
|---|---|
| ID no plano | `SA3` (`docs/rumo8/FASE_6_saude_habitacao_violencia.md`, Saúde) |
| Onda | Rumo ao 8, Fase 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-20 / 2026-11-20 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); sem conteúdo de 21/11/2026 (aprovação da Fase 6: "nada vira conteúdo") a 24/12/2026, quando entrou no README, seção "Saúde, moradia e violência" (decisão do Felipe: "faça todos os estudos. siga suas sugestões"); SA0, HB0 e VI0 só como nota de método; com reprodução independente de código (F3, 24/12/2026); sem revisor humano |
| PR | `rumo8/fase6` |

> Seções 1–9 e 12 escritas **antes** de baixar a PNS (20/11/2026). Edições 2013 e 2019 (Desvio 55, aceito). Os nomes de
> variável marcados como pendentes foram fixados na §13 a partir do dicionário, **antes** de rodar.

## 1. Pergunta

Negros e brancos diferem em autoavaliação de saúde, consulta médica e cobertura de plano de saúde, e a diferença
persiste entre pessoas de mesma idade, sexo e UF?

## 2. Tipo

`D`/`C`. Pesquisa amostral; diferenças ajustadas são padronizações, não efeitos.

## 3. Estimando

Para adultos 18+ (morador selecionado quando o quesito é do questionário individual), por raça g ∈ {Branca, Preta,
Parda, Negra, Indígena}, Brasil, 2019 (principal) e 2013:

- **A1:** % com autoavaliação de saúde "ruim" ou "muito ruim" [`N001`, módulo N; fixado na §13].
- **A2:** % que consultou médico nos últimos 12 meses [módulo J; quesito fixado na §13].
- **A3:** % com plano de saúde médico [módulo I; quesito fixado na §13].
- **Diferença Negra − Branca** (p.p.): bruta (Δ_b) e padronizada por idade (faixas de 10 anos) × sexo × UF (Δ_p, método
  direto com a população adulta total da PNS como padrão). À parte, padronizada também por escolaridade e renda
  domiciliar per capita (mediadoras: só "associado a").
- **2013 × 2019:** só para os quesitos com redação igual nos dois dicionários (conferido na §13 antes de rodar).

## 4. População

Moradores 18+ de domicílios particulares (PNS); A1 e A2 no morador selecionado se o quesito for do questionário
individual, com o peso do morador selecionado [nome fixado na §13]; A3 em todos os moradores 18+ com o peso do domicílio.

## 5. Método

- **Incerteza:** linearização de Taylor com estrato e UPA da PNS [`V0024` e `UPA_PNS`; §13], domínio = raça, como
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
  por cor/raça (SIDRA, tabelas fixadas na §13) como âncora externa, com a tolerância do arredondamento publicado.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNS | cor/raça, idade, sexo, UF, quesitos A1–A3, escolaridade, renda, pesos, estrato, UPA [nomes fixados na §13] | 2013, 2019 | FTP `ftp.ibge.gov.br/PNS/<ano>/Microdados/` (baixar; MANIFEST) | público |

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

<!-- r8f6:sa3:inicio -->
**Rodada em 20/11/2026** (`src/auditoria/r8_f6_sa3.py`; leituras da §13 em 50cf0ad; código em 3fb4242). Linhas
válidas 2019: A1 88.531 adultos selecionados; A2/A3
207.845 moradores 18+; nenhuma resposta ignorada nos três
quesitos. Nenhum estrato de UPA única.

**Regras pré-fixadas (2019, Negra − Branca, padronização direta por idade × sexo × UF)** [VERIFICADO]:

| quesito (2019, 18+) | % Negra | % Branca | Δ_b [IC] (p.p.) | Δ_p [IC] (p.p.) | R = Δ_p ÷ Δ_b [IC] | q (BH, 3) | EMD (p.p.) | saída |
|---|---|---|---|---|---|---|---|---|
| A1 autoavaliação ruim/muito ruim | 6,7 | 4,7 | 2,0 [1,5; 2,5] | 1,9 [1,4; 2,5] | 0,96 [0,82; 1,10] | 4.8e-12 | 0,69 | **persiste** |
| A2 consultou médico (12 meses) | 73,9 | 79,3 | −5,5 [−6,2; −4,8] | −1,9 [−2,5; −1,2] | 0,34 [0,26; 0,43] | 1.9e-08 | 0,95 | **acompanha a composição** |
| A3 plano de saúde médico | 18,6 | 37,1 | −18,6 [−19,6; −17,5] | −13,9 [−14,8; −12,9] | 0,75 [0,72; 0,77] | 4.4e-182 | 1,56 | **persiste** |

- **A1:** 6,7% dos adultos negros avaliam a saúde como ruim ou muito ruim, contra 4,7% dos brancos; a
  diferença quase não muda com idade, sexo e UF (R 0,96) → **"persiste"**, H1 não refutada. É percepção
  declarada (viés de reporte possível), não estado de saúde medido.
- **A2:** a diferença de consulta médica (−5,5 p.p.) cai a −1,9 p.p. entre pessoas de mesma idade,
  sexo e UF (R 0,34, IC abaixo de 0,5) → **"acompanha a composição"**, H2 não refutada; a diferença
  padronizada que sobra ainda exclui 0.
- **A3:** plano de saúde médico: 18,6% × 37,1%; −18,6 → −13,9 p.p. (R 0,75)
  → **"persiste"**.
- **H3** (descritiva): |Δ_p| do plano (13,9 p.p.) é 7 vezes o da consulta
  (1,9 p.p.) — o padrão que H3 prevê; não identifica o papel do SUS.

**Preta, Parda e Indígena ÷ Branca** (fora da regra) [VERIFICADO]:

| ano | quesito | grupo (÷ Branca) | % | Δ_b (p.p.) | Δ_p (p.p.) | publicável |
|---|---|---|---|---|---|---|
| 2019 | A1 | Preta | 7,2 | 2,5 | 2,7 | sim |
| 2019 | A1 | Parda | 6,5 | 1,9 | 1,7 | sim |
| 2019 | A1 | Indígena | 9,2 | 4,5 | 3,8 | sim |
| 2019 | A2 | Preta | 75,1 | −4,2 | −1,2 | sim |
| 2019 | A2 | Parda | 73,5 | −5,8 | −2,0 | sim |
| 2019 | A2 | Indígena | 75,5 | −3,8 | 1,2 | sim |
| 2019 | A3 | Preta | 18,9 | −18,2 | −14,2 | sim |
| 2019 | A3 | Parda | 18,5 | −18,6 | −13,8 | sim |
| 2019 | A3 | Indígena | 14,4 | −22,8 | −16,7 | sim |
| 2013 | A1 | Preta | 7,6 | 2,9 | 1,9 | sim |
| 2013 | A1 | Parda | 6,7 | 2,0 | 1,9 | sim |
| 2013 | A1 | Indígena | 11,2 | 6,5 | 5,3 | sim |
| 2013 | A2 | Preta | 69,8 | −5,0 | −1,6 | sim |
| 2013 | A2 | Parda | 68,6 | −6,3 | −1,8 | sim |
| 2013 | A2 | Indígena | 73,9 | −1,0 | 4,1 | sim |
| 2013 | A3 | Preta | 22,9 | −16,5 | −12,2 | sim |
| 2013 | A3 | Parda | 20,2 | −19,1 | −14,2 | sim |
| 2013 | A3 | Indígena | 19,8 | −19,6 | −9,9 | sim |

**Com escolaridade e quintil de renda domiciliar per capita (mediadoras; fora da regra)** — a diferença fica **associada a**
escolaridade e renda; o que sobra não é discriminação medida nem ausência dela [VERIFICADO]:

| ano | quesito | Δ_b | Δ_p (idade × sexo × UF) | com escolaridade e renda [IC] | estratos fora |
|---|---|---|---|---|---|
| 2019 | A1 | 2,0 | 1,9 | 0,6 [0,2; 1,0] | 3317 |
| 2019 | A2 | −5,5 | −1,9 | −0,1 [−0,7; 0,5] | 2480 |
| 2019 | A3 | −18,6 | −13,9 | −3,3 [−4,0; −2,6] | 2480 |
| 2013 | A1 | 2,2 | 1,9 | 0,2 [−0,3; 0,7] | 3498 |
| 2013 | A2 | −6,1 | −1,8 | 0,3 [−0,5; 1,0] | 2710 |
| 2013 | A3 | −18,7 | −13,8 | −3,6 [−4,5; −2,8] | 2710 |

**2013 × 2019** (só A1, redação igual): Δ_p 1,9 p.p. (2013) e 1,9 p.p. (2019); os ICs se
sobrepõem — não se afirma mudança. A2 e A3 de 2013 aparecem nas tabelas só como descrição (quesitos diferentes; A3 2013 =
plano "médico ou odontológico").

Verificação independente (`r8_f6_verif_sa3.csv`): **24 de 24** dentro da tolerância (maior diferença 4.6e-02). Inclui 16 âncoras do IBGE (SIDRA 4756, 5061, 7573; cópia da resposta em
`docs/auditoria/r8_f6_sa3_sidra.json`), todas dentro de 0,05 p.p. do valor publicado.
<!-- r8f6:sa3:fim -->

## 11. Afirmações permitidas

<!-- r8f6:sa3:s11:inicio -->
Aprovada pelo Felipe em 20/11/2026 ("as propostas que precisão da minha aprovação estão aprovadas"; ver seção 14). Texto público só na Fase 8.

1. "Na PNS 2019, 7% dos adultos negros e 5% dos brancos avaliavam a própria saúde como
   ruim ou muito ruim; a diferença se mantém entre pessoas de mesma idade, sexo e UF." (sempre "avaliavam"; nunca
   "têm saúde pior")
2. "19% dos adultos negros e 37% dos brancos tinham plano de saúde médico em 2019; entre pessoas de
   mesma idade, sexo e UF, a diferença ainda é de 14 pontos."
3. "A diferença na consulta ao médico nos últimos 12 meses (5,5 pontos) cai para 1,9
   entre pessoas de mesma idade, sexo e UF." (sem "o SUS iguala")
4. Com escolaridade e renda: só "associado a", ao lado, nunca como explicação.
<!-- r8f6:sa3:s11:fim -->

## 12. Afirmações proibidas

- "Negros têm saúde pior" a partir só da autoavaliação (é percepção declarada).
- "A diferença é explicada pela renda/escolaridade".
- Tendência 2013 → 2019 em quesito com redação diferente.
- "O SUS elimina a desigualdade" (H3 é descritiva).

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-20 | Claude Code | criação (pré-registro) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma proporção por raça calculada; lidos só os dicionários `dicionario_PNS_microdados_{2013,2019}.xls`, os `input_PNS_*.sas` e os metadados do SIDRA). **Leitura:** largura fixa pelas posições do `input_PNS_<ano>.sas` (como a SA0). **Comuns:** UF = `V0001`; estrato = `V0024`; UPA = `UPA_PNS`; sexo = `C006` (1, 2); idade = `C008` (anos), adultos = `C008` ≥ 18; faixas 18–29, 30–39, 40–49, 50–59, 60–69, 70+; raça = `C009`: 1 Branca, 2 Preta, 4 Parda, 5 Indígena, Negra = {2, 4}; 3 e 9 ficam no universo (entram no padrão) e fora dos domínios. Escolaridade (mediadora) = `VDD004A` 1–7 (vazio = categoria própria); renda (mediadora) = quintis ponderados de `VDF003` no universo de cada A e ano, ausente = categoria própria. **A1** (autoavaliação ruim/muito ruim) = `N001` ∈ {4, 5} ÷ `N001` ∈ {1,…,5}; universo = morador selecionado (`M001` = 1, `V00291` não nulo), 18+, peso `V00291`; `N001` 9/vazio fora (contado). **Redação de N1 igual em 2013 e 2019 → comparação 2013 × 2019 permitida só para A1.** **A2** (consultou médico em 12 meses) = `J011` (2013) / `J01101` (2019) = 1 ÷ {1,…,5}; universo = todos os moradores 18+ com `V00281` não nulo, peso `V00281` (módulo J é do domicílio, não do selecionado); 9/vazio fora. As categorias mudam de rótulo ("Nos doze últimos meses" × "Até 1 ano") → pela regra da §3 (redação igual), **sem comparação 2013 × 2019** (o IBGE trata como a mesma série na tabela 5061; registrado, não usado). **A3** (plano de saúde médico) = `I00102` = 1 ÷ {1, 2} (2019); universo como A2. Em 2013 só existe `I001` "médico ou odontológico" → A3 2013 descritivo com essa definição, **sem comparação**. **Padronização direta:** estratos idade (6) × sexo × UF; padrão w_s = soma de pesos do universo da A (todas as cores, resposta válida) no estrato ÷ total; estrato sem N ou sem B sai e os pesos são renormalizados (contados). Δ_b = p_N − p_B; Δ_p = Σ w_s (p_N,s − p_B,s); com mediadoras, estratos idade × sexo × UF × escolaridade × quintil de renda (fora da regra). **Incerteza:** linearização de Taylor estrato/UPA com `variancia.variancia_linearizada` (UPA única: política padrão do módulo): para a pessoa i da célula (g, s), z_i = W_i (y_i − p_g,s) ÷ X_g,s, com X = soma dos pesos na célula; z de Δ_p = Σ_s w_s (z_N,s − z_B,s) (w_s fixos); z de Δ_b idem com uma célula por raça; R = Δ_p ÷ Δ_b com z_R = (z_p − R z_b) ÷ Δ_b; Var(R) da mesma soma. **Regra (2019):** "sem diferença bruta detectada" se o IC de Δ_b incluir 0; "persiste" se o IC de Δ_p excluir 0, q_BH < 0,05 e |Δ_p| ≥ 0,5 |Δ_b| (R ≥ 0,5); "acompanha a composição" se R < 0,5 com o IC de R abaixo de 0,5; senão "indeterminado". p = p de z = Δ_p ÷ EP. **FDR:** BH nos 3 p (A1–A3 2019). **EMD:** 2,80 × EP(Δ_b). **Supressão:** n_kish do domínio ≥ 30 nos dois grupos e CV da razão p_g ÷ p_B ≤ 30% (`precisao.publicavel_hiato`; CV por linearização). Preta, Parda, Indígena ÷ Branca: Δ_b e Δ_p ao lado, fora da regra. **Verificação:** A1–A3 Negra e Branca 2019 e Δ_p de A1 recalculados em DuckDB SQL escrito à parte (1e-9); EP de Δ_p de A1 por segunda implementação (totais por UPA em pandas `groupby`, fórmula reescrita; 1e-6). **Âncoras SIDRA** (tolerância 0,05 p.p., arredondamento publicado): tabela 4756 var. 4738 (% 18+ com autoavaliação boa ou muito boa, Branca/Preta/Parda, 2019 e 2013, `N001` ∈ {1, 2}); 5061 var. 5362 (% que consultou médico em 12 meses, todas as idades, 2019); 7573 var. 10908 (% com plano médico, todas as idades, 2019) — calculadas com o mesmo leitor no universo da tabela. |
| 2026-11-20 | Claude Code | Rodada (3fb4242 + commit desta data). Antes de qualquer resultado, corrigido só o delimitador da leitura linha a linha na verificação (`r8_f6_sa3_verif.py`: `chr(1)` no lugar do texto ``). Nada acrescentado depois de ver resultados. |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): quesitos, nomes de variáveis e tabelas do SIDRA já fixados na §13 (20/11/2026) |

## 14. Decisões do Felipe

- 20/11/2026 — "as propostas que precisão da minha aprovação estão aprovadas" → §11 aprovada como redigida (texto gerado por `r8_f6_fichas.py`, `APROVADA["SA3"]`). Texto público só na Fase 8.
