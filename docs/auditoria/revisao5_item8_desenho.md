# Revisão 5, item 8 — validação independente: desenho (escrito antes do código)

Escrito em 23/12/2026, **antes** de escrever o código de validação e antes de ler o código do Hub que calcula estes
números. Pedido do Felipe: "siga com o item 8" (plano da revisão 5, `revisao5_diagnostico_2212.md`).

## 1. Pergunta

Um segundo cálculo, escrito a partir das fichas (a especificação documentada) e do microdado bruto, sem usar o
código do Hub, chega aos números centrais que o README publica e que a R8.1.6 não cobriu?

A R8.1.6 já reimplementou 15 estatísticas descritivas (médias, hiato %, IC do hiato **absoluto**, Theil, Gini,
composição, P2–P4). Ficam de fora dela, e entram aqui:

| # | Alvo | Número publicado | Ficha | Tabela do Hub para comparar |
|---|---|---|---|---|
| V1 | EP de Taylor do hiato % em 2012T1 e 2026T2, EP da queda D e IC95% "sem limites" | EP 2,37 e 1,82; IC 2,7 a 14,5 | R8.2.0 §0 e §5; R8.1.1 | `a2_metricas_hiato`, `r8_f2_c1_base.json` |
| V2 | Parte associada do hiato na escala da manchete (PPML E0 × E8) e em log (log-OLS), janela 2025T3–2026T2 | 71% (29% ≈ 16% de renda); 78% em log | R8.3.1 §3–5; D1 §3–4 | saídas da R8.3.1 e do D1 |
| V3 | Hiato Branca × Negra no Censo 2022 e na PNADC 2022T3 (Brasil), diferença e correlação entre as 27 UFs | 3,3 p.p.; 0,586 | I1 §3–5 | saídas do I1 |
| V4 | Diferença Branca − Negra de proficiência no 9º ano (SAEB 2023), em desvios-padrão, sem controles | 0,4 DP | E3 §3–5 | saídas do E3 |

O cálculo exato dos alvos (coluna, chave e arquivo do Hub) é lido **depois** de o código independente rodar, na
etapa de comparação.

## 2. Regras de independência

- Código novo em `src/auditoria/revisao5_validacao.py`, rodado como arquivo (`python -I -X utf8`), **sem importar
  nada de `src/`** e sem DuckDB: numpy, pyarrow e scipy apenas. O Polars da R8.1.6 não está instalado neste ambiente
  (o venv `r8_reimpl` não existe nesta máquina); a troca de motor fica registrada.
- As definições saem das fichas citadas (seções 3–5) e do dicionário do IBGE/INEP, não do código do Hub.
- **Declaração de contaminação.** Nesta revisão li `src/inference/variancia.py` e `multiplicidade.py` (docstrings e
  testes), `src/utils/pnadc_core.py` (linhas 235–285, teste t de Welch), `src/reproduzir.py`, os geradores de gráficos
  e decks. **Não li** `r8_f2_c1.py`, `r8_f3_ppml.py`, `bloco_d.py`, `bloco_a.py`, o código do I1 nem o do E3.
  Conheço os números publicados (tabela acima): **não é cego**.
- Convenções que a ficha fixa e que sigo como especificação (não como código): pesos `V1028`; Estrato/UPA; UPA única
  no estrato centrada na média geral (R8.1.1, `centrar_media_geral`); renda real = `VD4016` × deflator habitual.

## 3. Tolerâncias (fixadas antes)

| Quantidade | Reproduz | Investigar |
|---|---|---|
| Médias, hiatos pontuais, correlação | erro relativo ≤ 1e-6 | acima disso |
| EP de Taylor (V1, V3 PNADC) | erro relativo ≤ 1e-3 | acima disso |
| Coeficientes PPML/log-OLS (V2) | erro relativo ≤ 1e-6 se as covariáveis coincidirem | acima disso |
| "% associada" (V2) | ≤ 0,05 p.p. | acima disso |
| Diferença em DP (V4) | erro relativo ≤ 1e-6 | acima disso |

Arredondamento: comparo sem arredondar contra as tabelas do Hub e depois confiro o arredondamento publicado.

## 4. O que acontece numa divergência

Uma divergência é defeito até prova em contrário, de um lado ou do outro. Ela é registrada com a causa provável:
definição ambígua na ficha, defeito do Hub ou defeito meu. **Nenhum resultado do Hub é alterado neste item.** Uma
correção do Hub exige um Desvio novo e aprovação do Felipe. Não ajusto o meu código para "bater": se eu mudar uma
definição depois de ver a comparação, a mudança e o motivo ficam registrados no relatório.

## 5. Fora do escopo

- Os cenários da faixa identificada do C1 (reclassificação, não resposta, bootstrap de Rao–Wu de 500 réplicas): só o
  IC "sem limites" entra em V1.
- O EP de V2 e V4 (só as estimativas pontuais); o EP aproximado do Censo em V3.
- Nada aqui usa dado de acesso restrito.

## 6. Saídas

`docs/auditoria/revisao5_item8.md` (relatório) e `docs/auditoria/revisao5_item8.csv` (uma linha por número:
alvo, valor do Hub, valor independente, erro, veredito).
