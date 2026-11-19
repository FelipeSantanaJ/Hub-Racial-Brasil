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

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
