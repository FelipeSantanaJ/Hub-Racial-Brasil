# Ficha de pesquisa — `EF6` · Superior: a diferença é de acesso, de tipo de curso/IES ou de evasão?

| Campo | Valor |
|---|---|
| ID no plano | `EF6` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-20 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Conheço os resultados publicados do E6 (2014 e 2023) e do
> G1/R8.4.1 (C3 = C). Nenhuma pseudo-coorte nem índice de segmentação foi calculado.

## 1. Pergunta

Entre quem concluiu o médio, a diferença Branca × Negra no superior completo é sobretudo de **acesso** (ingressar), de
**tipo** (rede, modalidade, área e curso em que se ingressa) ou de **evasão** (ingressar e não concluir)?

## 2. Tipo

`D`. Duas fontes: PNADC (pessoas; acesso e conclusão em corte repetido, via τ3 e τ4 do EF1) e Censo da Educação Superior
(contagens administrativas por curso; tipo e pseudo-coorte). Sem desenho causal; as cotas só entram com os limites da
Fase 4.

## 3. Estimando

- **Acesso × evasão (PNADC):** do EF1, parcelas de ln(τ3_B/τ3_N) e ln(τ4_B/τ4_N) na soma das duas (aos 25–29).
- **Tipo (Censo Superior):** entre ingressantes de 2014 e de 2023 com cor/raça declarada, índice de dissimilaridade de
  Duncan D entre Negros e Brancos na distribuição por célula rede (federal, estadual/municipal, privada) × modalidade
  (presencial, EaD) × área CINE geral; e % em três cursos de alto retorno (Medicina, Direito, Engenharias; definição do
  E6). D também só entre presenciais.
- **Evasão por pseudo-coorte (Censo Superior):** razão R_r = concluintes da raça r no curso em t+k ÷ ingressantes da
  raça r no mesmo curso em t, com k = duração padrão do curso [variável a confirmar] arredondada, t = 2014–2017;
  agregada por rede × modalidade; razão R_N ÷ R_B. **Não é taxa de conclusão:** mistura transferências, retenção e a
  mudança de declaração de cor entre ingresso e conclusão; dito em toda tabela.
- **Declaração:** % não declarada entre ingressantes e entre concluintes por ano e rede; a pseudo-coorte é calculada
  também com Y1b/Y1c-like (não declarados todos como negros / todos como não negros) para dar limites.
- **Ligação com G1:** frase do C3 com os dois limites, sem efeito.

## 4. População

- PNADC: como EF1 (25–29; base = EM completo).
- Censo Superior: cursos de graduação, todas as IES; ingressantes e concluintes por cor/raça [`QT_ING_*`, `QT_CONC_*` a
  confirmar no dicionário de cada ano].

## 5. Método

- **Incerteza:** PNADC por linearização (do EF1). Censo Superior é censo: sem EP amostral; D com bootstrap de cursos
  (1.000 réplicas) só como estabilidade, dito assim.
- **Regra (pré-fixada):**
  - **"Acesso domina"** se a parcela de τ3 ≥ 0,6 com IC excluindo 0,5; **"evasão domina"** se a de τ4 ≥ 0,6 com IC
    excluindo 0,5; senão **"acesso e evasão comparáveis"**.
  - **"Segmentação relevante"** se D ≥ 0,20 em 2023; **"baixa"** se D < 0,10; senão "moderada" (limiares fixados
    aqui, sem referência externa).
  - **"Evasão maior entre negros no registro"** se R_N ÷ R_B < 0,9 **nos dois limites** de declaração; **"menor"** se >
    1,1 nos dois; senão **"não identificado pela declaração"**.
- **Família de testes (FDR):** só os testes da PNADC (já na família do EF1); o resto é censo.
- **EMD:** da PNADC, herdado do EF1.
- **Supressão:** cursos com < 30 ingressantes declarados de cada raça fora da pseudo-coorte.
- **Verificação independente:** D de 2023 recalculado em DuckDB direto do CSV do INEP (1e-9); R_N e R_B de 2014→ em
  SQL (1e-9); totais de ingressantes por raça de 2014 e 2023 iguais aos do E6 publicado (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| Censo da Educação Superior | curso, IES, rede, modalidade, área CINE, ingressantes e concluintes por cor/raça, duração [a confirmar] | 2014–2023 | `data/raw/externos/inep/microdados_censo_da_educacao_superior_*.zip` | público |
| PNADC | do EF1 | — | — | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Acesso** | "acesso domina" |
| H2 | **Evasão** | "evasão domina" e R_N ÷ R_B < 0,9 nos dois limites |
| H3 | **Tipo de curso/IES** | D ≥ 0,20 em 2023 |

## 8. O que refutaria

H1 refutada se "evasão domina"; H2 refutada se "acesso domina" ou se R_N ÷ R_B ≥ 0,9 em algum limite; H3 refutada se
D < 0,10. As três podem coexistir (acesso + segmentação).

## 9. Armadilhas

- **Mudança de declaração** entre ingresso e conclusão e entre anos (R8.4.1: Y3 caiu de 55% para 15% nas federais).
- **Transferência e reingresso** contam como evasão na pseudo-coorte.
- **EaD** cresceu muito no período; a composição muda o D.
- **PNADC × Censo Superior** medem populações diferentes (residentes × matrículas).
- **Cotas:** nenhuma frase de efeito (C3 = C).

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "Estudantes negros evadem mais" a partir da pseudo-coorte sem os dois limites de declaração.
- "As cotas aumentaram (ou não) a conclusão" (G2 Bloqueado por dado).
- "Taxa de conclusão" para R_r.
- "Explicado pelo tipo de curso".

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |
| 2026-11-20 | Claude Code | **Leituras fixadas antes de rodar** (nenhum D, R_r, % por raça ou parcela do EF6 calculado; já vistos: E6 publicado 2014/2023, R8.4.1, EF1–EF5 aprovados). Vistos agora, só estrutura: cabeçalhos de `MICRODADOS_CADASTRO_CURSOS` 2014–2023, dicionário xlsx de 2023, códigos distintos, unicidade de linhas, persistência de `CO_CURSO` e totais gerais de ingressantes/concluintes (sem raça). Ver itens L1–L12 abaixo. |

**Leituras fixadas em 20/11/2026 (antes de rodar):**

- **L1 · Estrutura do arquivo.** Uma linha = curso (presencial) ou curso × município de oferta (EaD: 30 a 60 linhas por
  curso; `(CO_CURSO, CO_MUNICIPIO)` quase único). As contagens do EaD são **repartidas** entre os municípios (só 10–20%
  dos cursos EaD multi-linha têm `QT_ING` igual em todas as linhas; uma linha com `QT_CURSO` = 1 por curso). Regra:
  **somar as linhas por `CO_CURSO`** antes de qualquer razão. Rede, grau, modalidade e CINE detalhada são constantes
  dentro de `CO_CURSO` nos 10 anos (0 exceções). [VERIFICADO: leitura estrutural de 20/11/2026]
- **L2 · Universo.** `TP_NIVEL_ACADEMICO` = 1 (graduação), como o E6. Cor: Negra = `PRETA` + `PARDA`; Branca = `BRANCA`;
  "declarada" = total − `CORND`; `AMARELA` e `INDIGENA` fora do D e das razões (entram só no total declarado).
- **L3 · Rede.** `TP_CATEGORIA_ADMINISTRATIVA`: 1 = federal; 2, 3 = estadual/municipal; 4, 5, 6, 7, 8, 9 = privada
  (7 "Especial" vai para privada, como no E6; nos dados 2014–2023 aparecem só 1, 2, 3, 4, 5, 7).
- **L4 · D (tipo).** Células = rede (3) × modalidade (`TP_MODALIDADE_ENSINO` 1 presencial, 2 EaD) × área geral CINE
  (`CO_CINE_AREA_GERAL` 00–10, 11 áreas) = 66; D = ½ Σ_c |N_c/N − B_c/B| com ingressantes declarados. Regra da §5
  aplicada ao **D de 2023, todas as modalidades**; 2014 e "só presencial" (33 células) ao lado, fora da regra.
  Estabilidade: 1.000 réplicas reamostrando `CO_CURSO` com reposição dentro do ano (semente 20261120), percentis 2,5–97,5,
  dito "estabilidade", não IC.
- **L5 · Cursos de alto retorno.** Definição do E6 (`NO_CURSO` em maiúsculas contém MEDICINA e não VETERIN; DIREITO;
  ENGENHARIA). **Observação antes de rodar:** a cadeia "MEDICINA" também pega "BIOMEDICINA" (rótulo CINE 0914B01);
  sensibilidade com Medicina = `CO_CINE_AREA_DETALHADA` 0912 ao lado; nenhuma regra usa esse número. Registrado em
  `pendencias_textuais.md` como possível defeito do E6.
- **L6 · k da pseudo-coorte (Desvio 50 (a)).** Os arquivos 2014–2023 não têm duração do curso. k por
  `TP_GRAU_ACADEMICO`: 1 bacharelado = 5 (Medicina, CINE detalhada 0912 = 6); 2 licenciatura = 4; 3 tecnológico = 3;
  4 bacharelado e licenciatura = 5; grau ausente/0 (área básica de ingresso) **fora** da pseudo-coorte. Sensibilidades
  k − 1 e k + 1, só com pares t + k ≤ 2023.
- **L7 · Pseudo-coorte.** t = 2014–2017 (principal; para k + 1 com Medicina, t ≤ 2016). Para cada `CO_CURSO`, par
  (ingressantes em t, concluintes em t + k). Supressão: fora o curso-ano com < 30 ingressantes Brancos **ou** < 30
  Negros declarados em t. Curso ausente em t + k (persistência de `CO_CURSO` de 2014 em 2019: 82%): **fora** na
  principal; sensibilidade com ausente = 0 concluintes. R_r = Σ concluintes_r(t + k) ÷ Σ ingressantes_r(t) sobre os
  pares mantidos. A **regra da §5 é aplicada ao agregado** (t = 2014–2017 somados, todas as redes e modalidades, k
  principal); por rede × modalidade e por t, descritivo.
- **L8 · Limites de declaração.** Central: só declarados. Limite N+: `CORND` (ingresso e conclusão) somado a Negra.
  Limite B+: `CORND` somado a Branca. A regra "nos dois limites" usa N+ e B+. Sensibilidade (fora da regra, fixada agora):
  limites cruzados (`CORND` do ingresso para uma raça e o da conclusão para a outra), o pior caso para R_N ÷ R_B.
  A supressão usa sempre a contagem declarada (central).
- **L9 · Declaração.** % `CORND` entre ingressantes e entre concluintes, 2014–2023, por rede.
- **L10 · PNADC (acesso × evasão).** s3 = L3 ÷ (L3 + L4), L_k = ln(τk_B/τk_N) aos 25–29 (c3 principal do EF1), EP
  delta com a matriz de covariância dos totais do EF1 (`r8_f5_ef1.totais_janela`). Janela principal 2025T3–2026T2;
  2016 ao lado, com a regra aplicada também. "Acesso domina": s3 ≥ 0,6 e IC inferior > 0,5. "Evasão domina":
  s3 ≤ 0,4 e IC superior < 0,5. Se o IC de L3 + L4 incluir 0, a parcela não é definida: "acesso e evasão comparáveis".
  Sem teste novo na família FDR (§5).
- **L11 · Ligação com o G1.** Só a frase da §11 aprovada de R8.4.1 (C3 = C, os dois limites juntos), copiada sem
  mudança.
- **L12 · Verificação (regra 3).** (i) D 2014 e 2023 (todas e presencial) em DuckDB SQL direto do CSV extraído do zip,
  1e-9; (ii) R_N, R_B e R_N ÷ R_B de t = 2014 e do agregado (central, N+, B+) em SQL, 1e-9; (iii) ingressantes
  Brancos e Negros 2014 e 2023 (Total, federal, privada) iguais ao `e6_superior_composicao` publicado, 1e-9; (iv) %
  em alto retorno 2023 em SQL, 1e-9; (v) s3 por totais SQL (`r8_f5_ef1_verif.soma_sql`), 1e-9, e EP por linearização
  reescrita linha a linha, 1e-6 relativa, nas duas janelas.

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
