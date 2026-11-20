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
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhuma proporção por raça calculada; lidos só os dicionários `dicionario_PNS_microdados_{2013,2019}.xls`, os `input_PNS_*.sas` e os metadados do SIDRA). **Leitura:** largura fixa pelas posições do `input_PNS_<ano>.sas` (como a SA0). **Comuns:** UF = `V0001`; estrato = `V0024`; UPA = `UPA_PNS`; sexo = `C006` (1, 2); idade = `C008` (anos), adultos = `C008` ≥ 18; faixas 18–29, 30–39, 40–49, 50–59, 60–69, 70+; raça = `C009`: 1 Branca, 2 Preta, 4 Parda, 5 Indígena, Negra = {2, 4}; 3 e 9 ficam no universo (entram no padrão) e fora dos domínios. Escolaridade (mediadora) = `VDD004A` 1–7 (vazio = categoria própria); renda (mediadora) = quintis ponderados de `VDF003` no universo de cada A e ano, ausente = categoria própria. **A1** (autoavaliação ruim/muito ruim) = `N001` ∈ {4, 5} ÷ `N001` ∈ {1,…,5}; universo = morador selecionado (`M001` = 1, `V00291` não nulo), 18+, peso `V00291`; `N001` 9/vazio fora (contado). **Redação de N1 igual em 2013 e 2019 → comparação 2013 × 2019 permitida só para A1.** **A2** (consultou médico em 12 meses) = `J011` (2013) / `J01101` (2019) = 1 ÷ {1,…,5}; universo = todos os moradores 18+ com `V00281` não nulo, peso `V00281` (módulo J é do domicílio, não do selecionado); 9/vazio fora. As categorias mudam de rótulo ("Nos doze últimos meses" × "Até 1 ano") → pela regra da §3 (redação igual), **sem comparação 2013 × 2019** (o IBGE trata como a mesma série na tabela 5061; registrado, não usado). **A3** (plano de saúde médico) = `I00102` = 1 ÷ {1, 2} (2019); universo como A2. Em 2013 só existe `I001` "médico ou odontológico" → A3 2013 descritivo com essa definição, **sem comparação**. **Padronização direta:** estratos idade (6) × sexo × UF; padrão w_s = soma de pesos do universo da A (todas as cores, resposta válida) no estrato ÷ total; estrato sem N ou sem B sai e os pesos são renormalizados (contados). Δ_b = p_N − p_B; Δ_p = Σ w_s (p_N,s − p_B,s); com mediadoras, estratos idade × sexo × UF × escolaridade × quintil de renda (fora da regra). **Incerteza:** linearização de Taylor estrato/UPA com `variancia.variancia_linearizada` (UPA única: política padrão do módulo): para a pessoa i da célula (g, s), z_i = W_i (y_i − p_g,s) ÷ X_g,s, com X = soma dos pesos na célula; z de Δ_p = Σ_s w_s (z_N,s − z_B,s) (w_s fixos); z de Δ_b idem com uma célula por raça; R = Δ_p ÷ Δ_b com z_R = (z_p − R z_b) ÷ Δ_b; Var(R) da mesma soma. **Regra (2019):** "sem diferença bruta detectada" se o IC de Δ_b incluir 0; "persiste" se o IC de Δ_p excluir 0, q_BH < 0,05 e |Δ_p| ≥ 0,5 |Δ_b| (R ≥ 0,5); "acompanha a composição" se R < 0,5 com o IC de R abaixo de 0,5; senão "indeterminado". p = p de z = Δ_p ÷ EP. **FDR:** BH nos 3 p (A1–A3 2019). **EMD:** 2,80 × EP(Δ_b). **Supressão:** n_kish do domínio ≥ 30 nos dois grupos e CV da razão p_g ÷ p_B ≤ 30% (`precisao.publicavel_hiato`; CV por linearização). Preta, Parda, Indígena ÷ Branca: Δ_b e Δ_p ao lado, fora da regra. **Verificação:** A1–A3 Negra e Branca 2019 e Δ_p de A1 recalculados em DuckDB SQL escrito à parte (1e-9); EP de Δ_p de A1 por segunda implementação (totais por UPA em pandas `groupby`, fórmula reescrita; 1e-6). **Âncoras SIDRA** (tolerância 0,05 p.p., arredondamento publicado): tabela 4756 var. 4738 (% 18+ com autoavaliação boa ou muito boa, Branca/Preta/Parda, 2019 e 2013, `N001` ∈ {1, 2}); 5061 var. 5362 (% que consultou médico em 12 meses, todas as idades, 2019); 7573 var. 10908 (% com plano médico, todas as idades, 2019) — calculadas com o mesmo leitor no universo da tabela. |

## 14. Decisões do Felipe

_(só com o que ele disser)_
