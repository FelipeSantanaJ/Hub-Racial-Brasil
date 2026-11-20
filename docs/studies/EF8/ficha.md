# Ficha de pesquisa — `EF8` · Síntese: mapa do funil educacional e pontos de parada

| Campo | Valor |
|---|---|
| ID no plano | `EF8` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Não estima nada novo: monta o mapa a partir das saídas
> de EF1–EF7 com regras fixadas aqui.

## 1. Pergunta

Em cada elo do funil (acesso → permanência → conclusão do EF → EM → ingresso no superior → conclusão → salário), qual é a
diferença Branca × Negra, com que incerteza, com que tipo de evidência, qual fator observado mais a acompanha, e onde a
cadeia de porquês para por falta de dado?

## 2. Tipo

`M`/síntese. Organiza resultados das fichas EF1–EF7; não acrescenta estimação.

## 3. Estimando

Uma tabela (e um diagrama gerado por script a partir dela) com uma linha por elo e as colunas:

| Coluna | Origem |
|---|---|
| Elo | EF1 (T0, P, T1–T4) e EF7 (salário) |
| Diferença Branca − Negra (p.p. ou %) e IC | EF1 / EF7 |
| ln-razão da transição e classificação ("difere/igual/indeterminado") | EF1 |
| Classe da evidência | regra abaixo |
| Fator mais associado | EF2–EF6 (o de maior redução da diferença pela regra da ficha de origem; "nenhum testado" se não houver) |
| Ponto de parada | a última pergunta "por quê?" com dado, e o dado que faltaria para a seguinte |
| Pendências de dado novo | lista (com o pedido que seria necessário) |

**Cadeia de porquês (regra 10)** para cada elo que "difere": nível 1 (o quê, EF1) → nível 2 (onde, EF3/EF6) → nível 3
(acompanhado de quê: EF2, EF4, EF5) → nível 4 (por que esse fator difere por raça) → … até o dado acabar. Cada nível com
pergunta, dado, hipótese, o que refutaria e resultado; o último nível registrado como **"limite do dado"**.

## 4. População

A de cada ficha de origem.

## 5. Método

- **Classe da evidência (regra pré-fixada):** **descritiva** (diferença sem condicionamento); **associacional**
  (diferença condicional ou reponderada com regra decidida); **quase-causal** (só se houver desenho com variação
  exógena e saída decidida — nesta fase só o G1, e com C3 = C ele é **não identificado**); **não identificada** (dado
  existe, mas a regra não decide ou o desenho não identifica).
- **Consistência (aceite):** cada número do mapa é lido por script do parquet/CSV da ficha de origem (nada digitado);
  conflitos entre fichas (p. ex. EF1 diz "igual" num elo e EF6 diz "evasão domina") são listados numa seção
  "Conflitos" com as duas leituras, sem resolver por escolha.
- **Verificação independente:** o mapa é regenerado duas vezes por caminhos distintos (script de síntese × leitura
  direta dos arquivos de origem em DuckDB) e comparado célula a célula (1e-9).
- Sem FDR próprio (herda das fichas).

## 6. Dados

Saídas de EF1–EF7 em `docs/auditoria/r8_f5_*` e `data/processed`.

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Um elo concentra a diferença** | um elo dominante no EF1 com classe ≥ associacional |
| H2 | **A diferença é difusa** ao longo do funil | nenhum elo dominante; vários "difere" |

## 8. O que refutaria

H1 refutada se o EF1 der "empate" ou nenhum elo dominante; H2 refutada se der um elo dominante. Conflito não resolvido
entre fichas sobre o elo dominante impede decidir e é dito assim.

## 9. Armadilhas

- **Somar parcelas de fichas diferentes** (escalas e populações distintas): proibido; cada linha na escala da origem.
- **Dar "fator mais associado" como causa.**
- **Pontos de parada como fim da explicação** (regra 10).

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "Isso é racismo" ou "isso não é racismo" como fecho de qualquer ramo (regra 10).
- "O funil explica o hiato de renda".
- Juntar elos de escalas diferentes numa só porcentagem.
- Omitir a coluna de ponto de parada ou a de classe da evidência em qualquer versão pública do mapa.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de gerar o mapa** (L1–L10 abaixo). Não é pré-registro cego: EF1–EF7 já rodaram e têm a §11 aprovada; os números de origem são conhecidos. Por isso a L7 manda mostrar ao lado o resultado da leitura alternativa. |

**Leituras fixadas em 20/11/2026 (antes de gerar o mapa; nada estimado de novo):**

- **L1 · Linhas e janelas.** Sete linhas, nesta ordem: T0 acesso (frequenta, 6–14), P permanência (frequenta \| EF
  completo e EM incompleto, 15–17), τ1 conclusão do EF aos 16, τ2 EM \| EF aos 19, τ3 ingresso \| EM aos 18–24, τ4
  conclusão \| ingresso aos 25–29 (as seis do EF1, `tipo` = "elo no tempo", `comparacao` = "Branca / Negra") e S salário
  (EF7, P1 da manchete, 25–64). Janela principal 2025T3–2026T2; 2016 em linhas próprias (mesmas colunas). Sem 2012 (o
  EF7 não roda 2012).
- **L2 · Colunas numéricas, sempre na escala da origem.** Elos do EF1: diferença Branca − Negra em p.p. (`dif_pp`,
  IC = ± 1,959964 × `ep_dif_pp`), ln-razão (`estimativa`, IC da origem) e a classe "difere/igual/indeterminado" da
  origem. S: hiato PPML em % (`h0`, IC de `Negra|PPML|h|0` em `r8_f5_ef7_caminhos.csv`) e em log (lp, idem), razão da
  trilha R nas duas escalas. Nenhuma soma entre linhas.
- **L3 · Elo dominante.** Do EF1 (`particao_principal`, 25–29, ingresso c3, rival Negra): `dominante`, e
  `dif_maior_segunda` ± 1,959964 × `ep_dif`. Dominante "decidido" se esse IC exclui 0; senão "empate". Lido nas três
  janelas; a decisão usa a principal; as outras vão como consistência.
- **L4 · Análises ligadas a cada elo (fixo).** Tipo de desfecho entre parênteses.
  - T0, P: nenhuma (EF1 "igual").
  - τ1: EF3 "dentro de rede × área × UF" anos iniciais e anos finais (distorção, precursor); EF5 R4 τ1 (o próprio elo).
  - τ2: EF3 "dentro" médio (precursor); EF5 R4 τ2 (o próprio elo); EF5 R3 transição EF→EM e N2 aos 19 (rural ×
    urbano; o próprio elo); EF4 médio (nível acumulado, 25–64, PNAD 2014).
  - τ3: EF5 R4 τ3 (o próprio elo); EF6 acesso × evasão e segmentação por tipo (onde, não fator).
  - τ4: EF6 pseudo-coorte (evasão; o próprio elo); EF4 superior (nível acumulado, 25–64, PNAD 2014).
  - S: EF7 regra §5 (R) e Shapley.
  - Fora da seleção de fator, listadas em "outros testados" da linha: EF2 (trabalho 14–19 → linhas P e τ2), EF3 regra B
    (ecológica → τ1 e τ2), EF5 R1 (gravidez/cuidado → τ2), EF5 R2 (homicídio → τ2, descritivo), EF4.3 (território por
    UF → τ2 e τ4, sem regra), G1 (cotas → τ3, saída C, não identificado).
- **L5 · Fator mais associado.** Entre as análises da L4 com **classe decidida** pela regra da origem (não
  "indeterminado", "não identificado…" nem "sem diferença bruta detectada") **e** que dão uma razão R = diferença
  condicional (ou reponderada) ÷ bruta, a de menor R na janela principal (EF5 R4 usa 2025 = principal; EF4 = 2014,
  única; EF4 com o menor R entre as versões A e B). Sem nenhuma: "nenhum decidido" e as candidatas listadas. Classe
  "não relevante" (R3) é decidida mas não dá R: vai em "outros testados". O fator é "associado a", nunca causa.
- **L6 · Classe da evidência da linha.** A diferença em si é sempre descritiva (coluna própria). Classe da linha:
  **associacional** se a L5 achou fator decidido; **não identificada** se há análise ligada na L4 e nenhuma decidiu;
  **descritiva** se não há análise ligada; **quase-causal** nunca nesta fase (G1 com C3 = C fica como "não
  identificado" em "outros testados").
- **L7 · Conflitos e decisão H1/H2.** Conflito = duas fichas que, na mesma janela, apontam elos ou sentidos diferentes
  para a mesma pergunta. Checagens fixas: (c1) dominante do EF1 × maior Shapley do EF7 PPML e log (2016 e 2025T3–2026T2);
  (c2) EF1 H3 (τ3 + τ4 ≥ 50% de ln N4) × EF7 log (τ1 + τ2 > τ3 + τ4); (c3) EF1 τ3 dominante × EF6 "acesso domina";
  (c4) EF1 τ1 "difere" × EF3 série de aparecimento; (c5) EF1 P "igual" × EF2 trabalho precede saída. Todas listadas
  com as duas leituras, sem escolher. **Decisão (§8):** H2 refutada se o dominante da janela principal é decidido; H1
  não refutada se, além disso, a linha dele tem classe ≥ associacional; dominante decidido com classe abaixo → "H1 não
  decidida pela classe". "Conflito sobre o elo dominante" que impede decidir = outra ficha aponta, **na janela
  principal e para a pergunta do EF1 (diferença de escolaridade)**, outro elo dominante; a pergunta do EF7 (renda) é
  outra, então c1/c2 entram em Conflitos mas não bloqueiam. **Leitura alternativa** (qualquer conflito de c1–c2 em
  qualquer janela bloqueia) calculada e mostrada ao lado.
- **L8 · Ponto de parada e dado novo.** O texto do ponto de parada de cada linha é o item "Ponto de parada" da §11
  aprovada das fichas de origem, copiado por script: τ1 ← EF3 + EF5; τ2 ← EF3 + EF4 + EF5; τ3 ← EF5 + EF6; τ4 ← EF6 + EF4; S ← EF7. T0 e P (EF1 não tem o item): "a PNADC não vê o que vem antes do fundamental
  (pré-escola, alfabetização) nem a frequência efetiva; para T0/P seria preciso registro escolar com frequência por
  aluno". A lista "dado novo" é a união dos "seria preciso/faltam" desses itens, cada um com o pedido.
- **L9 · Cadeia de porquês (regra 10).** Para τ1–τ4 e S (as que "diferem"): nível 1 o quê (EF1/EF7), nível 2 onde
  (EF3/EF6), nível 3 acompanhado de quê (EF2/EF4/EF5), nível 4 por que o fator difere por raça (sem dado nesta trilha →
  "limite do dado"). Cada nível: pergunta, dado, hipótese, o que refutaria, resultado (resultado lido dos JSON/CSV).
- **L10 · Verificação (regra 3) e diagrama.** O mapa sai de `src/auditoria/r8_f5_ef8.py` (pandas sobre os JSON/CSV)
  e é refeito por `r8_f5_ef8_verif.py` lendo os mesmos arquivos em DuckDB SQL (`read_csv_auto`, `read_json`), sem
  importar o primeiro; comparação célula a célula: números a 1e-9, textos idênticos. Diagrama = Mermaid na §10, gerado
  do CSV do mapa, com classe e ponto de parada em cada nó (§12).

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
