# Relatório — Fase R (reavaliação independente, esforço baixo)

Data: 25/11/2026. Estado avaliado: `main` = tag `v-rumo8` (8aff781). Revisor: Claude Code em sessão nova, sem o
histórico das fases. **Limite de independência:** o revisor é o mesmo modelo que executou as fases. Isso reduz o viés
de "corrigir o próprio trabalho", mas não o elimina. Não substitui um revisor humano externo.

Método: 18 números recalculados do microdado bruto (`data/raw/pnadc_extraido*` e o deflator `.xls` do IBGE) com
DuckDB/pandas, **sem importar nada de `src/`**. Os relatórios `relatorio_fase*.md` só foram lidos depois. Scripts no
scratchpad da sessão (não versionados).

## 0. Recálculo independente (18 números)

| # | Número publicado (README/ficha) | Recalculado | Situação |
|---|---|---|---|
| 1 | 58 trimestres na série | 58 | [VERIFICADO] |
| 2 | Hiato 2012T1 = 74,2% | 74,25% com o deflator habitual **por UF**; 73,73% sem deflator | [VERIFICADO]; ver P10 |
| 3 | Hiato 2026T2 = 65,7% | 65,66% | [VERIFICADO] |
| 4 | Fim de 2020 "~75%" | 75,2% (2020T4) | [VERIFICADO] |
| 5 | Fim de 2021 "~64%" | 62,8% (2021T4) | divergência pequena de texto (1,2 p.p.) |
| 6 | z entre 19,5 e 37,2 nos 58 trimestres | 18,8 a 36,2 (Taylor Estrato/UPA, sem deflator) | [VERIFICADO aprox.]: ordem de grandeza igual; diferença atribuída ao deflator [INFERIDO] |
| 7 | Queda Preta 2012T1→2026T2 = −0,2 p.p. | −0,2 | [VERIFICADO] |
| 8 | Queda Parda = 10,7 p.p. | 10,7 | [VERIFICADO] |
| 9 | Janela 2020T3→2021T4: Preta 14,1, Parda 13,9 | 14,1 / 13,9 | [VERIFICADO] |
| 10 | % Preta em Negra 16,7 → 20,5 | 16,7 → 20,5 | [VERIFICADO] |
| 11 | Mulheres negras ganham 47% de homens brancos | 47,4% (2026T2) | [VERIFICADO] |
| 12 | Domésticas: 14% mulheres negras × 8% brancas | 14,3% × 7,9% | [VERIFICADO] |
| 13 | R$ 3.000 = P58 Branca, P77 Negra | P57,8 / P76,5 | [VERIFICADO] |
| 14 | P10: R$ 1.500 Branca × R$ 766 Negra | 1.500 / 766 | [VERIFICADO] |
| 15 | Topo 10% intra-raça com superior: Negra 37% → 61%, Branca 84% | 37,1 → 60,7; 84,0 **com rateio de empate no P90**; 57,3 / 83,0 sem rateio | [VERIFICADO]; sensível à convenção (P90 Negra = R$ 5.000, valor redondo) |
| 16 | Chance de topo 10% nacional, Negra ≈ 1/3 da Branca | 0,363 | [VERIFICADO] |
| 17 | Setor público 42–59%, mediana 48% | 41,7–58,5, mediana 48,1 (VD4009 05–07) | [VERIFICADO] |
| 18 | Setor privado 55–67%, mediana 60% | 52,9–64,6, mediana 58,2 (VD4009 01–02) | definição de "privado" não reproduzida [INFERIDO: inclui outras posições] |
| 19 | Theil: ~7% entre raças | 6,9% | [VERIFICADO] |
| 20 | Quartis: diferença de superior ~6 p.p. (Q1) e ~30 (Q4) | 4,8 / 31,1 (sem rateio de empate) | [VERIFICADO aprox.] |

Robustez da manchete às pontas: média anual 2012 = 74,9%; média dos últimos 8 trimestres = 66,4%. A queda de ~8,5 p.p.
não depende dos dois trimestres escolhidos [VERIFICADO].

## 1. Conflitos e lacunas

**Conflitos**

1. **A faixa da manchete omite o cenário adverso que o próprio README cita.** O README (l. 35 e 63) traz "a queda fica
   entre 8,1 e 12,5 p.p." e, na l. 107–109, "entre 2,1 e 8,6 p.p. se quem troca ganha como a média da população branca".
   O ESTADO (C1) registra que Manski, "quem troca com a média da origem" e imputação oculta ≥ 5% tornam a queda "não
   afirmável". O leitor da manchete não vê isso [VERIFICADO: texto].
2. **A frase Preta × Parda depende da janela.** O texto público diz que a queda "aparece entre pardas, não entre pretas".
   Na janela de 2021, onde está a queda, as duas caem igual (14,1 × 13,9), e o H Preta de 2012T1 (73,8) está abaixo da
   média de 2012 (76,2). A ficha mostra as três janelas; o README publica só a de maior contraste [VERIFICADO].
3. **Deriva de documentação no README:** (a) diz que a produção lê o extrato v1, mas `agregacoes_pnadc.py:47` lê o v2;
   (b) diz "694 imagens", mas há 622; (c) a tabela "O que é validado" diz que os gráficos estão "Desatualizados até a
   regeneração", mas a Fase 8 regenerou todos; (d) "O achado mais forte da Etapa 1" segue sem incerteza [VERIFICADO].
4. A ficha diz que "Privado 55–67%" usa uma definição que não reproduzi com VD4009 01–02 [INFERIDO: definição diferente,
   não erro].

**Sem verificação (por mim)**

- EP por réplicas do IBGE (não reextraí os replicados), Rao–Wu, bootstraps, Gelbach/Shapley, PPML, G1, Censo, INEP, POF,
  SIM/SINASC: nada disso foi recalculado nesta Fase R.
- A ordem pré-registro → resultado foi lida nos relatórios; não conferi os timestamps no git [INFERIDO].
- A suíte de testes foi rodada (resultado na seção final); a reprodução completa em máquina limpa, não.

## 2–3. Régua e notas

| Dimensão (peso) | Base | Meta | Nota R | Por quê (curto) |
|---|---|---|---|---|
| Estimando e população (15%) | 5,0 | 8 | **7,0** | P1 definido e reproduzido; Indígena fora da PNADC; não resposta e reclassificação limitadas. Faixa da manchete mais estreita que os limites do próprio projeto |
| Inferência (20%) | 5,5 | 8 | **7,0** | EP de média/razão validado por réplicas (0,91–1,05); MC refeito com crítico simulado; FDR. Quantis, Theil, regressões e tendência sem validação por réplicas; vários EPs com uma implementação só |
| Decomposição (15%) | 5,5 | 8 | **6,5** | PPML e log lado a lado, mediadoras separadas, "associado". Shapley de território sem segundo cálculo; mediação não identificável em essência |
| Causal e políticas (15%) | 5,5 | 8 | **5,5** | G1 honesto, mas inconclusivo (−19 a +25); sem HonestDiD; G3 sem dado. Nenhum efeito causal identificado |
| Robustez e validação cruzada (10%) | 7,0 | 8,5 | **7,0** | I1 refutado e dito; muitas verificações independentes. Sensibilidade a empate/heaping e a janela não aparece no texto público |
| Hipóteses rivais e viés (10%) | 4,5 | 8 | **6,0** | Rivais da queda de 2021 testadas, mas a principal (não resposta real) é inobservável e a reclassificação adversa leva a queda a 2,1 p.p. Limitada, não fechada |
| Cobertura (5%) | 6,5 | 8 | **7,5** | Trilha educacional, Preta×Parda, Indígena via Censo, saúde/habitação/violência com qualidade do campo raça |
| Reprodutibilidade (5%) | 5,5 | 8,5 | **6,5** | 0 metas "-modificado", MANIFEST, lock. Golden real fora do CI, sem máquina limpa, README em deriva, arquivo não rastreado em `docs/auditoria/` |
| Comunicação de incerteza (5%) | 6,5 | 8,5 | **6,0** | Lint léxico funciona; os problemas restantes são semânticos (conflitos 1–3) |

**Ponderada: 6,6** (0,15·7 + 0,20·7 + 0,15·6,5 + 0,15·5,5 + 0,10·7 + 0,10·6 + 0,05·7,5 + 0,05·6,5 + 0,05·6 = 6,55).
Linha de base 5,6 → **+1,0**. Meta ≥ 8: **não atingida**.

- **(a) Periódico de economia do trabalho: 5,5** (base 4,5; previsão do próprio plano 6–6,5). O trabalho descritivo é
  cuidadoso, mas um referee pede identificação ou novidade. A queda de 2021 é um fato bem medido sem mecanismo
  identificado, e o único desenho causal é inconclusivo por construção (registro mudou junto com a lei).
- **(b) Divulgação pública: 7,0** (base 6,5). Os números conferem e a linguagem causal foi limpa. Perde pontos pela faixa
  da manchete mais estreita que os limites, pela frase Preta×Parda dependente de janela e por um README longo e em
  deriva.
- **Diferença entre (a) e (b):** (b) premia números corretos, bem rotulados e com incerteza; isso o projeto entrega.
  (a) premia identificação e contribuição nova, e a única tentativa causal termina em "não identificado".

## 4. Por que não chegamos a 10

| Dimensão | Lacuna principal | Classe |
|---|---|---|
| Estimando | A renda ausente/imputada e quem troca de cor não são observados; a manchete depende de suposição | estrutural (+ corrigível no texto) |
| Inferência | Sem réplicas para quantis/Theil/tendência; EPs com implementação única | corrigível com os dados atuais |
| Decomposição | Mediadoras endógenas: "associado" é o teto | estrutural |
| Causal | Sem segundo desenho; HonestDiD não rodado | exige dado novo (G3/LAI) + corrigível (HonestDiD) |
| Robustez | Sensibilidade a janela, empate e deflator não está no texto público | corrigível com os dados atuais |
| Rivais | Não resposta real inobservável; reclassificação só limitada | estrutural; parcialmente com dado novo (RAIS) |
| Cobertura | Renda indígena só por UF; topo sub-declarado (sem IRPF) | exige dado novo |
| Reprodutibilidade | Sem execução em máquina limpa; golden real fora do CI | corrigível com os dados atuais |
| Comunicação | Lint léxico não pega omissão seletiva | corrigível (revisão semântica) |

## 5. Os 10 problemas mais graves restantes

| # | Problema | Correção mínima | Teste de aceitação |
|---|---|---|---|
| 1 | Manchete "8,1 a 12,5 p.p." omite os cenários que o ESTADO classifica como "não afirmável" (reclassificação com a média da origem; Manski) | Acrescentar uma frase: "no cenário mais adverso de reclassificação, a queda pode ser de só 2 p.p." | Script lê os limites dos parquets R8.2.0/R8.2.4 e falha se o mínimo publicado no README > mínimo das tabelas |
| 2 | Preta×Parda publicada só na janela de maior contraste | Publicar também a janela de 2021 (as duas caem ~14 p.p.) | Lint: frase sobre Preta×Parda tem de citar as duas janelas |
| 3 | Queda de 2021 sem mecanismo; rival "não resposta/coleta por telefone" inobservável | Declarar no README como aberta; validar com a RAIS desidentificada (tem raça) para formais | Hiato formal RAIS 2020→2022 calculado e comparado; critério pré-fixado |
| 4 | Causal: G1 inconclusivo, sem HonestDiD | Implementar Rambachan–Roth em Python (ou liberar R) | Ficha G1 com intervalos HonestDiD para M̄ ∈ {0; 0,5; 1} |
| 5 | Números públicos com uma implementação só (Shapley território, Rao–Wu, cov. Y1b/Y1c, DFL EF4.2) | Segundo cálculo ou retirar do texto público | `verificacoes_*` = 100% dos números citados no README |
| 6 | EP validado por réplicas só para médias/razões | Réplicas para P10, P90, Theil e o coeficiente de tendência em 2 trimestres | Razão réplicas/método em ±10% ou troca do método |
| 7 | Quantis e topo 10% sensíveis a empate (57,3 × 60,7) | Declarar a convenção no gráfico e dar as duas no `LIMITACOES` | Teste unitário compara as duas convenções e registra a diferença |
| 8 | README em deriva (v1/v2, 694×622, "gráficos desatualizados", "achado mais forte", "~64") | Gerar por script os números e as contagens do README | Teste falha se a contagem de `docs/img` ≠ README ou o caminho do extrato ≠ código |
| 9 | Reprodução completa não verificada | Rodar 1 trimestre de ponta a ponta num ambiente limpo (venv novo, sem cache) | Hash dos parquets do trimestre igual ao versionado |
| 10 | Revisão só por máquina (mesmo modelo) | Um leitor humano externo (economista do trabalho) lê README + 5 fichas | Parecer escrito arquivado; itens viram desvios |

## 6. Viés de confirmação

- **A favor do projeto [VERIFICADO nos relatórios]:** ele publica resultados contra a própria tese: I1 refutado, MC
  publicado falhou (21–28%), G1 inconclusivo, Indígena retirado da PNADC, "não detectado" no lugar de "igual".
- **Contra:** onde há escolha de janela ou de faixa, o texto público pega a versão mais limpa (problemas 1 e 2). A
  faixa 8,1–12,5 virou manchete, e o 2,1 ficou no meio do README. Isso é viés de apresentação, não de estimação.
  [INFERIDO]
- **Estrutural:** quem fixou critérios, executou, verificou e aprovou os aceites foi o mesmo par (Felipe + Claude Code).
  Esta Fase R também é do mesmo modelo. A independência real exige um humano de fora.

## 7. Perguntas não feitas (top 8)

| # | Pergunta | Valor | Viabilidade |
|---|---|---|---|
| 1 | A queda de 2021 aparece na RAIS (formais, com raça, universo administrativo)? | alto: fecha a rival da coleta por telefone | alta (RAIS desidentificada é pública) |
| 2 | Por que o hiato não voltou quando os informais retornaram em 2022–23? | alto | alta (PNADC) |
| 3 | A queda está na renda por hora ou nas horas? (S1.4 faz o nível, não a variação de 2021) | alto | alta |
| 4 | O salário mínimo real (mordida por UF) explica a compressão na base? | médio-alto | alta |
| 5 | A mortalidade diferencial da covid mudou a composição dos ocupados? | médio | média (SIM + PNADC) |
| 6 | Lei 12.990/2014 (cotas em concursos) mudou o hiato no setor público por coorte de ingresso? | alto | baixa-média |
| 7 | Sub-declaração no topo (IRPF) muda o hiato de nível? | médio | baixa (IRPF sem raça) |
| 8 | Com o deflator nacional no lugar do por UF, a queda muda? (2012T1: 73,7 × 74,2) | baixo-médio | alta |

## 8. Veredito

Os números publicados estão certos: 16 de 18 conferem a partir do microdado bruto, e os outros dois diferem por
convenção (empate no P90; definição de "privado"), sem erro de cálculo. O hiato caiu ~8,5 p.p., concentrado em 2021, e
isso não depende das pontas escolhidas. Daí em diante, o projeto é melhor como diagnóstico descritivo honesto do que
como ciência causal: o mecanismo da queda não está identificado, o único desenho de política é inconclusivo e a rival
mais séria (mudança de coleta e de quem responde) é limitada, não fechada. O texto público ainda escolhe a janela e a
faixa mais limpas em dois pontos, e o README tem deriva verificável. Nota ponderada 6,6 (base 5,6), periódico 5,5,
divulgação 7,0: avanço real, abaixo da meta de 8 e coerente com o teto declarado no próprio plano.

## 9. Roteiro de fechamento (em ordem de custo)

1. **Texto (1 sessão):** problemas 1, 2 e 8. Leva (b) a ~7,5 e Comunicação a ~7,5.
2. **Testes que impedem a volta da deriva (1 sessão):** contagens e caminhos do README por script; lint de janela/faixa
   (problemas 1, 2, 8).
3. **Inferência (1–2 sessões):** réplicas para quantis/Theil/tendência; segundo cálculo dos números com implementação
   única (problemas 5, 6, 7). Inferência → ~7,5.
4. **Reprodução limpa de 1 trimestre** (problema 9). Reprodutibilidade → ~7,5.
5. **RAIS para a queda de 2021** (pergunta 1, problema 3): ficha pré-registrada, critério que pode dar os dois lados.
   Maior ganho em Rivais e em (a).
6. **HonestDiD no G1** (problema 4).
7. **Revisor humano externo** (problema 10). Sem ele, (a) não passa de ~6.

Com 1–6 feitos, estimo a ponderada em ~7,3 e (a) em ~6 [HIPÓTESE]. Chegar a 8 depende de dado novo (G3) e de revisão
humana, como o `01_METAS_E_TETO.md` já previa.

## Suíte

`python -m pytest -q` na `.venv`: **352 passed**, 10 warnings, 160 s (25/11/2026) [VERIFICADO].
