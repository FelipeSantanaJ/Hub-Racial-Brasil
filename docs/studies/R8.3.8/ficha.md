# Ficha de pesquisa — `R8.3.8` · Supressão por n efetivo de Kish e CV do estimando publicado

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.8` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.8; Anexo A, problema 9; Passada A, problema 6; muda `src/inference/precisao.py`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). Conheço o diagnóstico da Passada A: em 2026T2, Indígena e
> Amarela × UF, 24 de 54 células aprovadas, 9 delas com n_kish < 30 (ex.: n = 36, n_kish = 32; n = 31, n_kish = 21)
> [VERIFICADO pela Passada A]. Não é análise com hipótese: é regra de publicação, e o aceite é mecânico.

## 1. Pergunta

Quais células publicadas deixam de ser publicáveis quando a regra passa a exigir n efetivo de Kish ≥ 30 e CV do
estimando que o texto publica (média, proporção, hiato ou razão) ≤ 30%?

## 2. Tipo

Regra de qualidade (pré-requisito de publicação). Não produz número substantivo novo.

## 3. Estimando

- **n_kish** de uma célula = (Σ w)² / Σ w² sobre o **denominador do indicador** (quem entra no cálculo; mesma
  convenção do `n` atual), w = `V1028` (ou o peso da fonte).
- **CV do estimando publicado:**
  - nível (média, proporção, total): CV atual (EP linearizado ÷ estimativa);
  - **hiato publicado como razão − 1 (%)**: CV da **razão** R = M_B / M_g, isto é, EP(R)/R = EP(H)/(1 + H), com EP por
    linearização conjunta das duas médias (mesmo domínio, mesmo desenho);
  - hiato em log-pontos ou p.p.: idem pela razão correspondente (exp(lp) ou p_B/p_g).
- **Escolha confirmada pelo Felipe em 13/11/2026, antes de rodar (§14):** usar o CV da razão, e **não** EP(H)/|H|. Motivo: com H perto
  de zero, EP(H)/|H| explode e a regra suprimiria justamente as células sem hiato — uma censura que puxa o que se
  publica para hiatos grandes. A alternativa (EP(H)/|H|) é registrada como sensibilidade (quantas células mudam).
- **Regra nova:** publicável ⇔ n_kish ≥ 30 **e** CV do estimando publicado ≤ 30% (CV indefinido ⇒ não publicável);
  para um hiato, as duas células (Branca e o grupo) precisam de n_kish ≥ 30.

## 4. População

Todas as tabelas com coluna `publicavel*` ou com hiato por célula geográfica/demográfica. **Passo 0 (mecânico, antes
de mudar código):** inventário em `docs/auditoria/r8_f3_supressao_inventario.csv` com tabela, gerador, indicadores e
se publica nível, hiato ou os dois (19 `_meta.json` com `publicavel` hoje, mais `bloco_c`, `bloco_s`, `bloco_t`,
`bloco_eh`).

## 5. Método

- `precisao.cv_de_totais_upa` passa a somar também Σ w² por célula (n_kish); nova função para o CV da razão a partir
  dos totais por (célula, estrato, UPA) das duas médias (influência z_hj = (z^B_hj/M_B − z^g_hj/M_g)·R).
- Regeneração das tabelas afetadas com árvore limpa (regra 13); antes/depois em
  `docs/auditoria/antes_depois_fase3_supressao.json` (contagem de células publicáveis por tabela, raça e nível
  geográfico; nenhum valor muda, só a marca).
- **Verificação independente:** n_kish e CV da razão recalculados em DuckDB direto do microdado para 2026T2 × UF ×
  {Indígena, Amarela} (1e-9 em n_kish; 1e-6 no CV); CV da razão contra `variancia_linearizada` aplicada à razão
  (1e-6).

## 6. Dados

PNAD Contínua trimestral v2 e as fontes das demais tabelas afetadas.

## 7. Hipóteses concorrentes

Não se aplica (regra). O que se reporta: quantas células saem por n_kish, quantas por CV da razão, e quantas entram
(células que o CV da média do grupo reprovava e o CV da razão aprova).

## 8. O que refutaria

**Aceite da fase:** nenhuma célula com `publicavel = True` e n_kish < 30 em nenhuma tabela regenerada; um teste
(`tests/`) falha se houver. Os 9 casos da Passada A têm de sair.

## 9. Armadilhas

- Células que mudam de status mudam gráficos e textos publicados: só se registram em `pendencias_textuais.md`
  (regra 12); textos só na Fase 8.
- Peso calibrado varia pouco dentro de UF; o n_kish cai sobretudo onde há pesos extremos (rural, indígena).
- Tabelas de trimestres agrupados: n_kish no agregado do período.
- Regenerar tudo leva tempo e pode tocar tabelas da Fase 1 (o antes/depois tem de mostrar só mudança de marca).

## 10. Resultados

Rodado em 14/11/2026. Inventário em 2a33f02 (antes do código); código em 9a20f2b (antes de regenerar); 62 tabelas
regeneradas com árvore limpa (commit 9a20f2b, sem "-modificado") em fd6608c. Números de
`src/auditoria/r8_f3_supressao_antes_depois.py` → `docs/auditoria/antes_depois_fase3_supressao.json`.

**10.1 Escopo.** 62 tabelas: 17 de nível, 5 de nível e diferença (C1, C5, E1, H1, S0.3) e 40 de hiato por célula feito
com `tabela_hiatos_significancia` (antes **sem** marca `publicavel`). Os 3 hiatos nacionais (`hiato_racial`,
`hiato_preta_parda`, `hiato_branca_indigena`) e as tabelas de modelo (regressão, decomposição, C2/C3, Kitagawa)
ficaram fora, como no inventário [VERIFICADO].

**10.2 Aceite.** Nenhuma célula com `publicavel = True` e n_kish < 30 em nenhuma das 62 tabelas;
`tests/test_supressao_kish.py` falha se houver (62/62 passam). Suíte: 253 passed [VERIFICADO].

**10.3 Só a marca muda.** Colunas comuns iguais antes e depois em todas as 62 tabelas (|dif| ≤ 1e-12 ou relativa
≤ 1e-9, linhas alinhadas pelas chaves); 6 tabelas que os blocos regeraram junto (C2, C5 tendência, H1 transmissão,
Theil C1) iguais ao HEAD a ≤ 1,5e-11 [VERIFICADO].

| Tipo | Publicáveis antes | Depois | Saem por n_kish | Saem só pelo CV | Entram |
|---|---|---|---|---|---|
| Nível (17 tabelas, todos os indicadores) | 851.251 | 780.606 | 70.645 | 0 | 0 |
| Nível e diferença (5) | 12.606 | 11.982 | 94 | 530 | 0 |
| Hiato por célula (40; "antes" = todas as linhas) | 19.242 | 17.358 | 1.780 | 104 | 0 |
| **Total** | **883.099** | **809.946** | **72.519** | **634** | **0** |

Nas tabelas de nível nada sai pelo CV porque o CV não mudou (só o n). As 530 de "nível e diferença" que saem pelo
CV são quase todas do E1 (494): diferenças Branca − grupo cuja razão tem CV > 30% (proporções perto de zero) e
proporções iguais a zero, que a regra antiga do bloco EH publicava e a nova não (CV indefinido). Maiores perdas
entre os hiatos: `hiato_arvore` 13.811 → 12.021 (Branca × Indígena: 1.961 de 3.470 publicáveis; Branca × Negra:
10.060 de 10.341) e `hiato_regional_indigena` 290 → 264 [VERIFICADO].

**10.4 Os 9 casos da Passada A.** As 54 células "Indígena e Amarela × UF, 2026T2" não estão em nenhuma tabela
publicada (todas cruzam sexo, idade, geração ou instrução). Recalculadas à parte direto do microdado (renda habitual,
universo do trimestre): 54 células, 24 aprovadas pela regra antiga, **9 com n_kish < 30** (ex.: RS Indígena n = 31,
n_kish = 21,3; RJ Indígena n = 41, n_kish = 8,6), igual à Passada A; pela regra nova ficam **15**, e as 9 saem. Igual em
18+ e 14+ [VERIFICADO; exploratório, fora das tabelas].

**10.5 Sensibilidade pré-registrada (EP(H)/|H| em vez do CV da razão).** Nos hiatos, 10.300 células seriam
publicáveis (contra 17.358) e 6.536 mudariam de marca, concentradas onde o hiato é pequeno, que é a censura que a
escolha do CV da razão quis evitar [VERIFICADO].

**10.6 Verificação independente** (`r8_f3_verif.py --so 38`; registrada em `r8_f3_verif.csv`): n_kish de
`renda.parquet`, 2026T2 × UF × {Indígena, Amarela} × sexo × faixa (364 células), em DuckDB direto do microdado bruto:
dif. máx. 0 (tol. 1e-9). CV da razão de `hiato_regional_pretaparda` (27 UFs) e `hiato_regional_indigena` (5 regiões),
2026T2: variância de z_R por Estrato/UPA em SQL, dif. relativa máx. 1,3e-15, e por `variancia_linearizada` aplicada a
z_R, 1,8e-15 (tol. 1e-6). 5/5 [VERIFICADO].

**10.7 Achado fora da regra.** Nenhum dos 7 scripts de gráfico que leem estas tabelas (`graficos_fase1`,
`graficos_aprofundamentos`, `graficos_arvore`, `graficos_onda1`, `graficos_onda2`, `graficos_onda4`,
`graficos_extremos`) usa `publicavel`; a frase de `LIMITACOES_E_METODOLOGIA.md` ("gráficos e textos filtram por
`publicavel`") não vale para o código atual [VERIFICADO: busca textual]. Registrado em `pendencias_textuais.md`; a
correção dos gráficos é da Fase 8.

**10.8 Mudanças de método no caminho.** (i) n_kish no T4 sobre o peso × fração do décimo (quem está no décimo), na
mesma convenção do `n` atual; (ii) linhas C1 do bloco C (log e R$ HB − k): CV da razão = EP do log da razão
(método delta); (iii) C5: as duas razões entre grupos levam o CV da razão, Kitagawa e contrafactual ficam fora;
(iv) as linhas de diferença de diferenças do H1 (sem n_kish) seguem publicáveis, como antes.

## 11. Afirmações permitidas

Aprovadas como redigidas em 21/11/2026 (Desvio 70 (a); §14).

- "Cada célula publicada tem n efetivo de Kish de pelo menos 30 e CV de até 30% no estimando publicado; nos hiatos, o
  CV é o da razão das duas médias, e os dois grupos precisam de n efetivo ≥ 30." [VERIFICADO]
- "A troca de regra retirou 73.153 das 883.099 células antes publicáveis, sobretudo por n efetivo pequeno; nenhum
  valor mudou." [VERIFICADO]

## 12. Afirmações proibidas

- Publicar, em qualquer peça, célula com `publicavel = False`.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-14 | Claude Code | §10 (resultados) e §11 (propostas); estado segue Bloqueado até a decisão do Felipe |
| 2026-12-19 | Claude Code | Marcas "a confirmar" de dado retiradas (F2a): escolha do CV da razão já decidida pelo Felipe em 13/11/2026 (§14) |

## 14. Decisões do Felipe

- 13/11/2026, antes de rodar: "aceito as sugestões" — CV do hiato pela razão (EP(R)/R); EP(H)/|H| só como
  sensibilidade.
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): §11 aprovada como redigida (Fase 8 aplica nos textos públicos).
