# Ficha de pesquisa — `EF2` · Trabalho precoce e a escolha estudar × trabalhar (14–19 anos)

| Campo | Valor |
|---|---|
| ID no plano | `EF2` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Nenhum número de trabalho de 14–19 anos por raça foi visto
> nesta fase; os módulos Educação (Trimestre 2) e Trabalho de crianças e adolescentes (Visita 5) ainda não foram
> baixados.

## 1. Pergunta

Jovens negros de 14–19 anos trabalham mais e mais cedo do que brancos? A diferença persiste entre jovens de domicílios
com a mesma renda per capita e pais com a mesma escolaridade? E, no painel da PNADC, começar a trabalhar precede sair da
escola, ou o contrário?

## 2. Tipo

`D`/`C`. Proporções, diferenças condicionais e ordem temporal no painel de 5 visitas. Trabalho na adolescência é
**mediadora** e pode ser consequência do abandono (causalidade reversa); a ordem temporal no painel não identifica efeito
(pode haver um choque comum, p. ex. perda de renda do domicílio, que precede as duas coisas).

## 3. Estimando

- **EF2.1 — situação de 14–19:** % que só estuda, estuda e trabalha, só trabalha, nem estuda nem trabalha
  (`V3002`; ocupado `VD4002` = 1), por raça × sexo × idade simples; horas habituais (`V4039`) e renda do trabalho
  (`VD4019`, real) entre os que trabalham. Janelas 2016 e 2025T3–2026T2; série anual dos 2º trimestres.
- **EF2.2 — diferença condicional:** diferença Negra − Branca em Pr(trabalha) aos 14–17 e aos 18–19, bruta e
  condicional a (i) décimo de renda domiciliar per capita **sem a renda do próprio jovem** (T4, recalculado), (ii)
  escolaridade máxima de responsável/cônjuge (4 grupos, H1; só corresidentes), (iii) (i)+(ii)+UF+área (`V1022`,
  `V1023`)+idade+sexo. Estimador: reponderação DFL (dá aos negros a distribuição de covariáveis dos brancos) e,
  como segunda especificação, MQO linear com as mesmas covariáveis. Razão R = condicional ÷ bruta.
- **EF2.3 — ordem temporal (painel, pares de visitas consecutivas, 2016T1–2019T4 e 2022T2–2026T2):** entre jovens de
  14–17 que **frequentam e não trabalham** em t: a = Pr(começa a trabalhar em t+1); entre os que frequentam em t:
  b1 = Pr(sai da escola em t+1 | trabalha em t), b0 = Pr(sai | não trabalha em t), contraste b1 − b0; entre os que **não**
  frequentam e não trabalham em t, c = Pr(começa a trabalhar em t+1). Por raça.
- **EF2.4 — motivo declarado (Trimestre 2, 2016–19, 2022–25):** entre 14–29 que não frequentam e não concluíram o
  médio, distribuição do motivo principal de não frequentar (precisa trabalhar/procurar trabalho; afazeres domésticos ou
  cuidado; gravidez; não tem interesse; outros) [nomes e códigos a confirmar no dicionário do Trimestre 2], por raça ×
  sexo. Diferença Negra − Branca em "trabalho" em p.p.
- **EF2.5 — trabalho infantil (Visita 5, 2016–19, 2022–25):** % de 5–17 em trabalho infantil segundo o conceito do
  módulo [variáveis e conceito a confirmar no dicionário da Visita 5], por raça e faixa (5–13, 14–15, 16–17).

## 4. População

- **Universo:** pessoas de 14–19 (EF2.1–EF2.3), 14–29 fora da escola sem médio (EF2.4), 5–17 (EF2.5); PNADC
  trimestral, Trimestre 2 e Visita 5 com os pesos de cada arquivo.
- **Raça:** Branca × Negra; Preta, Parda, Indígena secundárias.
- **Exclusões:** EF2.2 (ii) só corresidentes (14–17: quase todos; 18–19: menos) — viés de corresidência quantificado
  como no H1 (% corresidente por raça e idade; desfecho entre corresidentes × não).

## 5. Método

- **Incerteza:** linearização Estrato/UPA; DFL com EP por bootstrap de Rao–Wu (200 réplicas, reestimando os pesos de
  reponderação em cada réplica); painel com cluster na UPA.
- **Regra (EF2.2, pré-fixada, aos 14–17 e aos 18–19 separadamente):**
  - **"some com renda e origem"** se o IC 95% da diferença condicional (iii) incluir 0 **e** R ≤ 0,25;
  - **"persiste"** se o IC excluir 0 **e** R ≥ 0,5;
  - **"parcial"** nos demais casos.
  - A bruta precisa ter IC excluindo 0; senão, "sem diferença bruta detectada" e o resto é descritivo.
- **Regra (EF2.3):** **"trabalho precede saída"** se b1 − b0 > 0 com IC excluindo 0 em ambos os grupos raciais;
  **"sem ordem detectada"** se IC incluir 0; a diferença racial em b1 − b0 é descritiva. Reverso: c > a com IC excluindo 0
  indica que começar a trabalhar segue a saída ao menos tanto quanto a precede. As duas leituras podem valer juntas.
- **Família de testes (FDR):** EF2.2 {bruta, condicional (iii)} × {14–17, 18–19} × {2016, 2025–26} = 8; EF2.3
  {b1 − b0 por raça, c − a por raça} × {pré-2020, pós-2022} = 8; total 16, BH.
- **EMD:** 2,80 × EP realizado, ao lado de cada diferença.
- **Supressão:** n_kish ≥ 30 e CV ≤ 30%.
- **Verificação independente:** EF2.1 (4 proporções × 2 raças, janela recente) em DuckDB SQL (1e-9); DFL contra o MQO
  com pesos de probabilidade calculado em `statsmodels` (ponto da reponderação reproduzido por segunda implementação em
  numpy, 1e-9); EF2.3 a e b em SQL a partir dos pares (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNADC trimestral | `V2009`, `V2010`, `V2007`, `V2005`, `V3002`, `VD3004`, `VD4002`, `V4039`, `VD4019`, `VD5008`/`VD5011` [a confirmar qual dá a renda domiciliar per capita sem o jovem], `V1022`, `V1023`, `UF` | 2016–2026 | `pnadc_extraido_v2` | público |
| Painel PNADC (pares) | as mesmas + chave de pessoa (`V1008`, `V1014`, `V2003`, data de nascimento) | 2016T1–2019T4, 2022T2–2026T2 | a montar (como `pnadc_pares_*`) | público |
| PNADC anual Trimestre 2 (Educação) | motivo de não frequentar [a confirmar] | 2016–19, 2022–25 | baixar (FTP IBGE; MANIFEST) | público |
| PNADC anual Visita 5 (Trabalho de crianças e adolescentes) | módulo [a confirmar] | 2016–19, 2022–25 | baixar (FTP IBGE; MANIFEST) | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Pobreza do domicílio:** jovens negros trabalham mais porque vêm de domicílios mais pobres e com pais menos escolarizados | regra EF2.2 dá "some com renda e origem" |
| H2 | **Diferença além de renda e origem observadas** | regra EF2.2 dá "persiste" |
| H3 | **Trabalho precede a saída da escola** | b1 − b0 > 0 (IC excluindo 0) |
| H4 | **Saída precede o trabalho (reversa)** | c > a (IC excluindo 0) e b1 − b0 com IC incluindo 0 |
| H5 | **Motivo declarado:** "precisa trabalhar" pesa mais para negros entre quem saiu sem o médio | diferença Negra − Branca em "trabalho" > 0 com IC excluindo 0 |

## 8. O que refutaria

- H1 refutada se EF2.2 der "persiste"; H2 refutada se der "some com renda e origem". "Parcial" não refuta nenhuma
  e é dito assim.
- H3 refutada se b1 − b0 tiver IC incluindo 0 nas duas janelas; H4 refutada se c ≤ a (IC).
- H5 refutada se o IC da diferença incluir 0 ou se o sinal for oposto.
- Se o motivo de não frequentar não existir no dicionário do Trimestre 2 com a granularidade acima, EF2.4 fica
  "Bloqueado (por dado)" e o desvio é registrado; não se substitui por outro item.

## 9. Armadilhas

- **Causalidade reversa e choque comum:** perda de renda ou de um responsável pode causar ao mesmo tempo trabalho e
  saída; a ordem t → t+1 (trimestral) não separa.
- **Renda do próprio jovem** entra na renda domiciliar: por isso a per capita é recalculada sem ela (senão o controle é
  mecânico).
- **Atrito do painel diferencial por raça** (R8.3.5: sinal não identificado sem suposições sobre o atrito); relatar a
  taxa de atrito por raça e não estender limites aqui (fora do escopo; vai como limitação).
- **Regime de respostas repetidas 2020T1–2021T4** (Desvio 23): pares dessa janela excluídos.
- **Trabalho não remunerado, afazeres e autoconsumo** não entram em `VD4002`; só a Visita 5 os vê para 5–17.
- **Proxy:** respostas de jovens dadas por outro morador; motivo declarado é percepção de quem responde.
- **Corresidência** aos 18–19 seleciona (H1).

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "Jovens negros abandonam a escola **porque** trabalham" (ou o inverso): a ordem temporal não identifica efeito.
- "A diferença é só pobreza, não raça" mesmo com "some com renda e origem": as covariáveis são elas mesmas ligadas à raça
  (regra 4); dizer "no dado disponível, a diferença não persiste entre jovens com a mesma renda e a mesma origem
  observada".
- "Não há diferença" quando o IC incluir 0 sem o EMD ao lado.
- Ler o motivo declarado como causa.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-19 | Claude Code | **Leituras fixadas antes de rodar** (nenhum número do EF2 visto): (1) Desvio 42 (a): EF2.2 na Visita 5 de 2016 e 2025, peso `V1032`; renda sem o jovem = (`VD5007` − `VD4019` − Σ`V500xA2` do jovem, mínimo 0) ÷ moradores fora de `V2005` 17–19 (o jovem conta no denominador); décimos = limiares nacionais ponderados do `VD5008` do ano (todas as pessoas com `VD5008`), aplicados à renda sem o jovem. (2) Escolaridade dos pais = máximo de `VD3004` entre responsável e cônjuge, 4 grupos do H1 (`ORIGEM`); corresidente = `V2005` 04–06 com pais de escolaridade conhecida. (3) R = condicional ÷ bruta **no mesmo universo**: (i) em todos; (ii) e (iii) nos corresidentes; a regra §5 usa (iii) e a bruta dos corresidentes; a bruta de todos vai ao lado. (4) DFL: logit Branca × Negra com efeitos principais (dummies de décimo, origem, UF, `V1022`, `V1023`, idade simples, sexo), ponderado; Negra reponderada por [p/(1−p)]·[P(N)/P(B)]. (5) Trabalha = `VD4002` = 1 (vazio = não ocupado); frequenta = `V3002` = 1. (6) Painel: pares t → t+1 com t de 2016T1 a 2019T3 e de 2022T2 a 2026T1, 14–17 em t, visita ≤ 4, chaves do H4.2; raça e peso de t. (7) EF2.4 (Desvio 43): duas séries, cada uma empilhada com peso ÷ nº de anos; H5 na série inteira, sexo total; `V3034B` exploratória. (8) EF2.5: `SD06004` = 1, peso `V1032`, por ano. |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
