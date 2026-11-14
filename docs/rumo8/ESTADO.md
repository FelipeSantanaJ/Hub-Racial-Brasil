# ESTADO — Rumo ao 8

Este arquivo é a memória do plano entre sessões. O Claude Code atualiza status e checkpoints. **Só o Felipe aprova fases.**

Base: commit 862de5f (20/10/2026). Criado em 01/11/2026.

## Pré-condição

- Anexos B e C revisados e congelados pelo Felipe: **SIM** (01/11/2026; limiares propostos mantidos sem alteração; Felipe: "pode congelar os anexos e copiar os pareceres por mim?")
- Pareceres A e B copiados para `docs/auditoria/pareceres_20-10-2026/`: **SIM** (01/11/2026; origem `~\Downloads`, cópia conferida por SHA-256)

## Fases

Status possíveis: NAO_INICIADA · EM_ANDAMENTO · AGUARDANDO_APROVACAO · APROVADA · BLOQUEADA · DISPENSADA · A_FAZER_FELIPE

| Fase | Conteúdo | Status | Branch / PR | Início | Fim | Aprovação do Felipe (data e mensagem) |
|---|---|---|---|---|---|---|
| P | Pedidos de acesso (LAI, Censo, POF) | A_FAZER_FELIPE | — | | | — |
| 0 | Baseline e ambiente | APROVADA | rumo8/fase0 · PR #17 | 01/11/2026 | 01/11/2026 | 01/11/2026: "aprovo a fase 0" — aprovada por Felipe |
| 1 | Inferência e engenharia | APROVADA | rumo8/fase1 | 01/11/2026 | 02/11/2026 | 02/11/2026: "aprovo a fase 1" — aprovada por Felipe |
| 2 | Estimando, população e rivais da queda de 2021 | APROVADA | rumo8/fase2 | 08/11/2026 | 08/11/2026 | 09/11/2026: "aprovo a Fase 2" — aprovada por Felipe |
| 3 | Decomposição, mediadoras e escala | EM_ANDAMENTO | rumo8/fase3 | 13/11/2026 | | |
| 4 | Desenho causal (G1) | NAO_INICIADA | rumo8/fase4 | | | |
| 5 | Trilha educacional (EF1–EF8) | NAO_INICIADA | rumo8/fase5 | | | |
| 6 | Saúde, habitação e violência | NAO_INICIADA | rumo8/fase6 | | | |
| 7 | Dados que chegam (condicional) | NAO_INICIADA | rumo8/fase7 | | | |
| 8 | Fechamento dos textos públicos | NAO_INICIADA | rumo8/fase8 | | | |
| R | Reavaliação independente (sessão nova) | NAO_INICIADA | — | | | — |

## Integridade (criada na Fase 0; verificada em toda sessão)

| Arquivo | sha256 |
|---|---|
| 00_MESTRE.md | b20860cfe1d90a90800571e72f68bc5ee4aa8c11f3e84ed67ce3ef767d206184 |
| ANEXO_B_ajustes_do_felipe.md | 76f896256b696566698da636b7129c7e303c4676ab395dbc4d472b6d7bccec32 |
| ANEXO_C_criterios_manchete.md | 6aeb4549c17ecb65eb5b4636e63813ea25fb1e981a7dfef25e777681a749ab54 |

Método (01/11/2026): SHA-256 do conteúdo com quebras de linha normalizadas para LF (`bytes.replace(b"\r\n", b"\n")`), porque o repositório usa `core.autocrlf=true` e um checkout no Windows troca LF por CRLF sem mudar o texto. Na data do registro, hash bruto = hash normalizado.

## Dados recebidos (preenchido pelo Felipe)

| Fonte | Pedido enviado em | Resposta em | Arquivo/local | Observação |
|---|---|---|---|---|
| LAI nº 1 (preenchimento cor/raça, SIAPE) | | | | |
| LAI nº 2 (G3, Lei 12.990) | | | | |
| Censo 2022 controlado | | | | |
| Censo 2022 SAR | | | | |
| POF 2024–25 | | | | |

## Checkpoints da fase em andamento

<!-- uma linha por tarefa: data · tarefa · commit · resultado · o que falta -->

Fase 0 (detalhes em `docs/auditoria/baseline_rumo8.md`):
- 01/11/2026 · 0.1 · 01c2cdf · HEAD = 862de5f (esperado); tag `baseline-20261020` criada (local) · nada
- 01/11/2026 · 0.2 · 01c2cdf · pareceres A e B presentes em `docs/auditoria/pareceres_20-10-2026/` · nada
- 01/11/2026 · 0.3 · (ver commit da Fase 0) · `.venv`: 175 passed, 10 warnings, 90,1 s; Python global falha na coleta (sem tqdm) · nada
- 01/11/2026 · 0.4 · idem · Python ok e igual ao lock; R ausente; IBGE ok; INEP 403 no HEAD; DATASUS só FTP · decidido: só Python (Felipe, 01/11/2026)
- 01/11/2026 · 0.5 · idem · replicados: 0 trimestres no extrato local; presentes no bruto (verificado 2012T1 e 2026T2) · extrair com `--pesos-replicados` na Fase 1
- 01/11/2026 · 0.6 · idem · vintage única (republicação de 15/08/2025 + 4 pontuais); sem degrau na população em 2020T1/2022T1 · distribuição dos pesos entre grupos fica para a Fase 2
- 01/11/2026 · 0.7 · idem · 183 parquets; 77 "-modificado" · regenerar na Fase 1
- 01/11/2026 · 0.8 · idem · `pendencias_textuais.md`: 1.108 frases candidatas (varredura léxica) · "por quê" e "frase proposta" nas fases seguintes
- 01/11/2026 · 0.9 · fora do git · `data/raw/MANIFEST.md`: 271 itens, 724 arquivos, 4,43 GB · versionado (Desvio 1)
- 01/11/2026 · 0.10 · (commit pós-aprovação) · linha "Leitura principal em revisão (ver docs/auditoria)" no topo do README, autorizada pelo Felipe ("4 e 5 - pode seguir") · nada
- 01/11/2026 · 0.11 · idem · hashes registrados na seção Integridade · nada

Fase 1 (branch `rumo8/fase1`, a partir de main 9bb0a7c = merge do PR #17):
- 01/11/2026 · pré-registro · 4e66f81 · fichas R8.1.1 (EP replicados), R8.1.3 (tamanho/data/forma da quebra), R8.1.6 (reimplementação + SQL), seções 1–9, commit só das fichas · rodar 1.1, 1.3, 1.6
- 02/11/2026 · 1.2 · a70baa7 (código) + c5b49f4 (parquets) · CR1 completo G/(G−1)×(n−1)/(n−k), k com EF, no G1/G4; (n−1)/(n−k) na regressão do H4.2; teste contra statsmodels; G1 Y1 2016–19 EP 3,10 → 3,25 (= Passada B); g1_cotas_federais, g1_sensibilidade_rr, g1_series_grupos, g6_emd, h42_* regenerados com árvore limpa; suíte 176 passed · nada (ver Desvio 8)
- 02/11/2026 · 1.1 · 5d572de · replicados de 2012T1, 2019T4, 2026T2 extraídos (MANIFEST); 18/18 razões principais em [0,913; 1,049] → **EP de Taylor segue** (regra pré-registrada); verificações independentes ok · nada
- 02/11/2026 · 1.3 · 5d572de · tamanho do teste publicado 21,5/23,6/28,0% (ρ 0/0,5/0,8) → fora de 4–7%, crítico simulado adotado; data estimada 2021T2 (sup-Wald e Bai-Perron); forma = rampa 2020T4→2021T4 (joinpoint, ΔAIC 12,8); antes estável, depois "sem tendência detectada"; P4: degraus deixam de ser significativos · regenerar `b1_degraus_hiato` com o crítico corrigido e árvore limpa (tarefa 1.5a)
- 02/11/2026 · 1.5a (código) · 57b94d0 · `tendencia.degraus_ewc_simulado`: crítico simulado (2.000 sim., ρ ∈ {0; 0,5; 0,8; ρ̂}, máximo) no B1; p/q do B1 = simulados; teste contra a reimplementação da 1.3 · nada
- 02/11/2026 · 1.5a/b · 9399cd0 · regeneração completa de `data/processed` com árvore limpa (74 parquets estavam "-modificado"; ver Desvio 9); **0 "-modificado"**; `test_proveniencia` falha se houver; antes/depois em `docs/auditoria/antes_depois_fase1.json`: pontos idênticos em todas as tabelas (ruído ≤ 1e-7 em `cv_*`); B1: degraus significativos 18 → 2 (nominal), 14 → 0 (FDR); c4: EP da faixa 35–44 muda (parquet antigo de código não commitado) · nada
- 02/11/2026 · 1.5c/d · 2dba076 · golden com microdado real de 2026T2 (local; Desvio 11): 4/4 tabelas a 1e-9; refatoração sem mudança de comportamento em `bloco_integracao` (`_censo_i1`, `_montar_h34`, `_parear`) + 4 testes; base_h34 e pares 2026T1 idênticos; suíte **186 passed** · nada
- 02/11/2026 · 1.5e · bb5ba54 · `LIMITACOES_E_METODOLOGIA.md`: Theil ponderado por parcela de renda; atual (P1, 4 grupos) 6,96% × histórica (14+, `VD4019`, 3 grupos) 6,67%; vale a atual · nada
- 02/11/2026 · 1.6 · 2040a37 + bb5ba54 · reimplementação Polars de 15 estatísticas × 58 trimestres sem ler o SQL: todas as células batem (≤ 4,3e-14), também contra os parquets regenerados; única divergência (IC do hiato P1, ≤ 1,1e-4 rel) explicada por 3 convenções do Hub (Desvio 12); checklist do SQL na ficha R8.1.6 §10 · decisão do Felipe sobre a convenção do IC
- 02/11/2026 · 1.4 · 2040a37 + (commit do fechamento) · `registro_especificacoes.csv` / `registro_testes.csv.gz`: 22.381 testes, 80 tabelas, 26 fichas; BH na família (= publicado em 67/67 tabelas), na ficha e global; D4 "+ território" exploratório (14 testes); adendos em B1, C2, C4, D4, S1.3 · decisões do Felipe nas fichas (relatório §3)
- Fase 1 concluída; relatório em `docs/auditoria/relatorio_fase1.md` · APROVADA em 02/11/2026 ("aprovo a fase 1"). As decisões específicas do relatório §"O que exige decisão do Felipe" (itens 1–7: seções 11 de B1, C2, D4; S1.3; convenção do IC; desvios 9–16) foram aprovadas em 13/11/2026 ("restante está aprovado") e registradas na seção 14 de B1, C2, D4, S1.3, R8.1.3 e R8.1.6. No D4, das duas opções propostas, registrei a primeira (marcar como exploratória). Texto público só na Fase 8

Fase 2 (branch `rumo8/fase2`, a partir de `rumo8/fase1` @ 8621663; ver Desvio 17):
- 08/11/2026 · integridade · — · hashes de 00_MESTRE, ANEXO_B, ANEXO_C conferem · nada
- 08/11/2026 · pré-registro · e4155d3 · fichas R8.2.0 (C1) a R8.2.10, seções 1–9, commit só das fichas; nenhuma análise rodada antes · rodar Q2.1–Q2.10 e avaliar C1
- 08/11/2026 · Q2.1 (parte) · 69c2f4c · `VD4016` ausente entre elegíveis ≈ 0,1% desde 2016 (0,26% Branca, 0,62% Negra em 2012T2); nenhum contraste "mudou" (regra 0,5 p.p.). **Não é a não resposta real** (Desvio 20) · extração de V4033 nos 5 trimestres (H4)
- 08/11/2026 · Q2.2 · 69c2f4c · descontinuidades em % P1, instrução, ln renda nas duas janelas, com sinais opostos em J1 e J2; H sem descontinuidade (EMD 7–16 p.p.); rotação: % superior da visita 1 muda no telefone (+1,36; IC 0,30 a 2,43) · nada
- 08/11/2026 · Q2.4 (parte) · 659a644 · t acumulado B→N = 6,05 (P1) e 6,91 (adultos), **não confiável como deslocamento** (Desvio 21); ρ medido 1,184 (IC 1,171–1,197); coorte 3,06; tabela de limites gravada · decisão sobre o estimador
- 08/11/2026 · Q2.5 · 69c2f4c · regra (a) **falha**: saltos no fator de calibração em 2020T2 e 2024T2, parecidos entre grupos raciais; (b) passa: Δ queda V1027 × V1028 = 0,28 e 0,52 p.p.; "vintage fechada" não se aplica, e a diferença entra na faixa do C1 · aplicado no C1
- 08/11/2026 · C1 · 7766a31 · degrau "par de contexto": faixa 8,08–12,48, IC 3,09–17,20; composição 17,8% não dispara · decisão do Felipe
- 08/11/2026 · Q2.1 (H4) · d793559 · `VD4016` ausente = só benefícios em 100% dos 5 trimestres · nada
- 08/11/2026 · Q2.3, Q2.6 · 659a644 + commit de resultados · composição 17,8% (IC −15,8 a 35,9); nivelamento por baixo passa; fluxos contaminados (Desvio 23) · nada
- 08/11/2026 · Q2.7–Q2.10 · 0b60a1d · nenhuma medida mexe em D; R8.2.8 depende dos parâmetros em B; **Indígena não explicada (C5 dispara)**; Preta × Parda: agrupamento esconde · decisão do Felipe
- 08/11/2026 · verificação · commit do fechamento · 39 de 39 a 1e-9 em SQL; suíte 186 passed; o que ficou sem segundo cálculo está em `verificacoes_fase2.md` · nada
- Fase 2 concluída; relatório em `docs/auditoria/relatorio_fase2.md` · APROVADA em 09/11/2026 ("aprovo a Fase 2"). As decisões específicas do relatório (fichas R8.2.0–R8.2.10 e seções 11; ficha R8.2.11 sobre o regime de coleta; pedido ao IBGE; frase pública Preta × Parda; Indígena e a ordem dos passos; desvios 17–23; itens 1–7 da Fase 1) não foram respondidas nessa mensagem. Respondidas em 13/11/2026: R8.2.11 "então, pode abrir" (pré-registro, seções 1–9); pedido ao IBGE "pedido do ibge não precisa" (não será redigido); o restante "restante está aprovado" (seções 11 de R8.2.0–R8.2.10, frase Preta × Parda, ordem pré-fixada no Indígena, desvios 17–23), registrado na seção 14 de cada ficha. Texto público só na Fase 8
- 13/11/2026 · R8.2.11 · commit desta data · pré-registro (seções 1–9) em `docs/studies/R8.2.11/ficha.md`, exploratória, sem rodar · falta: Felipe revisar a ficha e dizer se ela roda antes da Fase 3
- 13/11/2026 · integridade · — · hashes de 00_MESTRE, ANEXO_B, ANEXO_C conferem · nada
- 13/11/2026 · R8.2.11 rodada (pedido do Felipe: "Antes da Fase 3, rode a ficha R8.2.11") · 528be95 (regras §10.0 e código, antes de rodar) + 7a4b266 (E1 e janela, antes de E2–E5) + commit dos resultados · janela = pares 2020T1–2021T3 (trimestres 2020T2–2021T4); **(a), (b), (c) não passam**: D_v1 − D anual −2,25 (IC −7,69 a 3,18; EMD ≈ 8, "não detectado"); C1 segue "par de contexto". H1 refutada pela regra; H3 (seleção da visita 1) não refutada; H4 não testada. Achado fora das regras: a % Branca **sobe** em 2020–21 nas duas visitas e volta a cair depois; o "estável" do Desvio 23 é coincidência das pontas. Verificação 38/38 · falta: Felipe decidir §11 (frases) e §14 da ficha; não bloqueia a Fase 3

Fase 3 (branch `rumo8/fase3`, a partir de `rumo8/fase2` @ d70dcc6; ver Desvio 26):
- 13/11/2026 · integridade · — · hashes de 00_MESTRE, ANEXO_B, ANEXO_C conferem · nada
- 13/11/2026 · pré-registro · 99427e6 · fichas R8.3.1 (D1 em PPML) a R8.3.8 (supressão), seções 1–9, commit só das fichas; nenhuma análise rodada · nada
- 13/11/2026 · decisões pré-execução · commit desta data · Felipe: "aceito as sugestões" → Desvios 24 e 25 aceitos como propostos; CV da razão na supressão (R8.3.8 §3); registrado na seção 14 de R8.3.2, R8.3.6 e R8.3.8 · próxima sessão: rodar 3.1 e 3.2
- 13/11/2026 · integridade · — · hashes de 00_MESTRE, ANEXO_B, ANEXO_C conferem · nada
- 13/11/2026 · 3.1 · f611a1b · **aceite passa**: E0 PPML = ln(M_B/M_N) em 2026T2 (0,504788; H 65,66%) e 2012T1 (0,555292; H 74,25%), diferença ≤ 3e-15; horas faltantes em P1 = 0. % associada: PPML 70,6% × log-OLS 77,9% (janela recente) → **H1 confirmada** (−7,3 p.p.; IC −8,7 a −6,0). Parte não associada em PPML = 16,2% de renda média (log: 9,9%). **H3 refutada**: em PPML, top-3 = instrução, ocupação, vínculo; território cai de 20,4% para 10,1% do bruto. Indígena: IC inclui 0; E8 PPML não publica (CV > 30%) · Felipe: seção 11 da R8.3.1
- 13/11/2026 · 3.2 · f611a1b · PT1 (idade, sexo, coorte)/E0 = 1,017 (2012) e 1,008 (recente) em log-OLS; 0,99 em PPML. δ de Oster **negativo** (−92,6; −188,5): regra literal dá H2 (Desvio 27). RV 24,2% e 22,6%. PT2 (corresidentes): escolaridade dos pais associada a 28,3% (log; IC 26,0–30,6) e 33,2% (PPML) do hiato → **H3 confirmada**. Exploratória + UF de residência: razão 0,73. Tabela D8 em `r8_f3_d8_classificacao.csv` · Felipe: Desvio 27 e seção 11 da R8.3.2
- 13/11/2026 · verificação 3.1–3.2 · f611a1b · 14 de 14 (β PPML por statsmodels GLM; EP por score/hessiano + SQL; ln(M_B/M_N) em SQL; PT1 por WLS; δ à mão; RV por t²) · registrar em `verificacoes_fase3.md` no fechamento
- 13/11/2026 · Desvio 27 · d3920c5 · Felipe: "ler a condição, pode seguir" → R8.3.2 = H1 · nada
- 13/11/2026 · 3.3 · 9ac79d1 · (d) com INSE médio da escola: r_d 0,27–0,49; **H2'** (r_d < 0,5) em 5º LP, 5º MT, 9º MT, EM MT; "não distinguível de metade" em 9º LP (0,488) e EM LP (0,467); H2'' em nenhuma. **H3'** em todas (|(f) − (d)| < 0,02 DP). 9º LP reproduz a Passada B ((d) 0,2067). LOO muda ≤ 0,0004. Verificação: 6/6 pontos; EP bootstrap falha em 3/6 (Desvio 28) · Felipe: Desvio 28, §11
- 13/11/2026 · 3.4 · 9ac79d1 · Pearson 0,586 < 0,6 → **"H1 refutada pelo critério"**; Spearman 0,604; disatenuada 0,783 (λ Censo 0,94, PNADC 0,60), só como ressalva; Brasil +3,3 p.p. (EMD 6,5). Cortes por exclusão (Desvio 29) · Felipe: §11
- 13/11/2026 · integridade · — · hashes de 00_MESTRE, ANEXO_B, ANEXO_C conferem · nada
- 13/11/2026 · 3.5 · 120a7d6 (código, antes de rodar) + commit dos resultados · pares regerados com VD4009 aberto (`data/raw/pnadc_pares_r835/`, todos os elegíveis); D1 reproduz o H4.2 publicado. T2 bruta Negra − Branca −2,80 / −2,63 / −2,80 (D1/D2/D3) → **H2 (definição não importa)**; condicional +0,46 / +0,16 / +0,22 → leitura "quase desaparece" **mantida**; T3 bruta 1,32 / 1,46 / 1,53. Manski pior caso ≈ [−18; 15] e limitada (½–2×) [−6,2; 0,5] / [−5,5; 0,15] / [−5,8; 0,10] → **H3 e H4 refutadas: sinal não identificado sem suposições fortes sobre o atrito**. Sem 2020–21: bruta mais negativa (−3,1), nada muda. IC de Imbens–Manski acrescentado ao lado (fora da regra). Verificação 54/54 (≤ 7,4e-13) · Felipe: §11 da R8.3.5
- Próximo (sessão nova): 3.6 (H3.4/INVENTARIO), 3.7 (D4.4), 3.8 (supressão); depois, reescrever as fichas D1/D8/E3/I1 e fechar o relatório da fase. Pendentes do Felipe: Desvio 29; §11 de R8.3.1–R8.3.5
- 14/11/2026 · Desvio 28 (b) · 84fe34c + commit desta data · EP de r_d reverificado por Rao–Wu: 6/6 a 10% · nada
- 14/11/2026 · integridade · — · hashes de 00_MESTRE, ANEXO_B, ANEXO_C conferem · nada
- 14/11/2026 · 3.6 · cfbc56a (correspondência e código, antes de rodar; Desvio 30) + eff1730 · 32/32 bens com preço; razão do estoque de bens duráveis Branca ÷ Negra **1,627** (IC 1,591–1,662) → **H1 refutada pelo critério, vale H2** (menos desigual que a moradia); depreciação 1,633; sem veículos 1,348. Verificação 54/54 (SQL ≤ 1,1e-15; EP Rao–Wu ≤ 9,5%) · Felipe: §11 da R8.3.6
- 14/11/2026 · 3.7 · 0a6efbc (código, antes de rodar) + commit dos resultados · amostra comum (2.216 municípios): D − aleatório setor 0,179 (~458 pessoas), subdistrito 0,076, distrito 0,065 → distrito/setor 0,36 → **H1 (separação local)**; renda do entorno +28,5% → +6,3% (0,22) → **H3 refutada**; ≥ 1 mi: 0,26/0,19/0,09 (≈ Passada B). Verificação 17/17 (SQL ≤ 1,7e-13; reproduz o D4.4 publicado) · Felipe: §11 da R8.3.7
- Próximo (sessão nova): 3.8 (supressão por n_kish ≥ 30 e CV do estimando; regenerar com árvore limpa); depois reescrever as fichas D1/D8/E3/I1, `verificacoes_fase3.md` (a partir de `r8_f3_verif.csv`) e `relatorio_fase3.md`. Pendentes do Felipe: Desvio 29; §11 de R8.3.1–R8.3.7

## Desvios do plano

<!-- algo não existe, variável ausente, dado indisponível, decisão adiada: data · fase · o que aconteceu · decisão do Felipe -->

1. 01/11/2026 · Fase 0 · `data/raw/` está no `.gitignore`, então `data/raw/MANIFEST.md` (regra 14 e tarefa 0.9) fica fora do git. Proposta: exceção `!data/raw/MANIFEST.md` no `.gitignore` · decisão do Felipe (01/11/2026): "pode versionar" — feito (`data/raw/*` + `!data/raw/MANIFEST.md`)
2. 01/11/2026 · Fase 0 · O Python global não tem as dependências do projeto (sem tqdm). Todas as fases usam `.venv\Scripts\python.exe` · decisão do Felipe: _pendente_ (informativo)
3. 01/11/2026 · Fase 0 · R não instalado. Proposta: validar o EP só em Python (replicados do IBGE contra Taylor + reimplementação independente); justificativa em `baseline_rumo8.md` §0.4 · decisão do Felipe (01/11/2026): "validar em python"
4. 01/11/2026 · Fase 0 · `dados.inep.gov.br` não resolve no DNS; `download.inep.gov.br` responde 403 ao HEAD; DATASUS acessível só por FTP. Afeta as Fases 5 e 6, não a Fase 0 · decisão do Felipe: _pendente_ (informativo)
5. 01/11/2026 · Fase 0 · Para responder 0.5/0.6 baixei 2 zips do IBGE (2012T1, 2026T2; 450 MB), li e apaguei; registrados no MANIFEST com URL e SHA-256. Não estava literalmente na tarefa · decisão do Felipe: _pendente_ (informativo)
6. 01/11/2026 · Fase 0 · Hash de integridade com quebras de linha normalizadas para LF (ver seção Integridade), em vez de hash bruto do arquivo · decisão do Felipe: _pendente_
7. 02/11/2026 · Fase 1.3 · A etapa (E) da ficha R8.1.3 não definia o "trecho da queda" para o joinpoint (forma que acabou escolhida). Regra acrescentada depois de saber a forma e antes de calcular os trechos: queda = segmento entre nós com a inclinação mais negativa (nota na ficha §10). Bai-Perron por busca exaustiva em vez de programação dinâmica (mesmo mínimo global). A margem de ±0,5 p.p./ano não vale para a série em log-pontos · decisão do Felipe (02/11/2026): "desvio 7 e 8 aprovados" — aprovado como registrado
8. 02/11/2026 · Fase 1.2 · k do CR1 conta as dummies de efeito fixo (convenção `areg`/statsmodels; reproduz o 3,25 da Passada B). Com a convenção `xtreg, fe` (EF aninhados no cluster não contam) o EP seria menor (~3,14). Outras regressões com EP linearizado do Hub (`bloco_d.ep_de`: D, H3.4, C4, C6…) também não têm (n−1)/(n−k); com n de centenas de milhares o efeito é < 0,01% — não alterado nesta fase por estar fora do texto da tarefa · decisão do Felipe (02/11/2026): "desvio 7 e 8 aprovados" — aprovado como registrado: k conta as dummies de EF; as demais regressões (`bloco_d.ep_de`) ficam sem o fator
9. 02/11/2026 · Fase 1.5a · A tarefa pede regenerar só `d1_aninhada` e `b1_degraus_hiato`, mas o aceite exige "nenhum _meta.json com -modificado" e havia 74. Regenerei tudo (cópia anterior em `data/processed/_legado/pre_regen_fase1/`, fora do git) · decisão do Felipe (13/11/2026): "restante está aprovado"
10. 02/11/2026 · Fase 1.6 · Polars não está no `.venv` travado; a reimplementação roda num venv separado (polars 2.1.0, numpy, scipy), fora do repositório. O `.venv` do projeto não foi alterado; a separação reforça a independência · decisão do Felipe (13/11/2026): "restante está aprovado"
11. 02/11/2026 · Fase 1.5c · `LICENSE-DATA.md`: o repositório não redistribui microdados, então o recorte real não é versionado. O golden roda só localmente (pulado sem `data/raw`) e compara por valor (rtol 1e-9), não por hash: o hash do parquet muda com metadados de escrita sem mudar números · decisão do Felipe (13/11/2026): "restante está aprovado"
12. 02/11/2026 · Fase 1.6 · O IC publicado do hiato usa (i) universo só Branca/Negra de P1 na variância, (ii) UPA única "adjust" (centrar na média geral) e (iii) crítico t de Welch. Isso contradiz a docstring de `pnadc_core.tabela_hiatos_significancia`; efeito ≤ 0,011% na largura. Proposta: **documentar, não alterar** (correção da docstring vai para a Fase 8 junto com os textos) · decisão do Felipe (13/11/2026): "restante está aprovado"
13. 02/11/2026 · Fase 1.4 · Dois `_meta.json` declaram família de FDR diferente da usada pelo gerador (b4_apc: texto → de fato `modelo`; d4_territorio: `periodo+especificacao` → de fato `periodo+recorte+especificacao`). O registro usa a família efetiva (`FAMILIA_EFETIVA`, regra acrescentada depois da 1ª rodada). Os metas não foram corrigidos (exigiria regenerar) · decisão do Felipe (13/11/2026): "restante está aprovado"
14. 02/11/2026 · Fase 1.4 · 46 tabelas (19.381 testes, as descritivas de antes das fichas: `hiato_*`, `habitacao_*`…) não têm ficha; ficam sem `q_ficha`, mas entram no BH global · decisão do Felipe (13/11/2026): "restante está aprovado" (informativo)
15. 02/11/2026 · Fase 1.5d · Risco latente em H3.4: aluguel ilegível vira 0 na soma do domicílio (groupby.sum) em vez de NaN; 0 casos na POF 2017–18. Documentado em teste, não alterado (mudaria comportamento) · decisão do Felipe (13/11/2026): "restante está aprovado" (informativo)
16. 02/11/2026 · Fase 1.5a · A 1ª tentativa de regeneração parou em `bloco_eh_externos` por um `print` com "≤" no console cp1252 (ambiente, não código); as duas etapas restantes rodaram com `PYTHONUTF8=1`. `linhas_pobreza_ppc` (de `src/ingestion`, não de `src/processing`) foi regenerado dos arquivos já baixados em `data/raw/externos/`; valores idênticos · decisão do Felipe (13/11/2026): "restante está aprovado" (informativo)
17. 08/11/2026 · Fase 2 · A Fase 1 foi aprovada, mas não tem PR nem merge em `main` (LEIA-ME, passo 4 do gate). A Fase 2 precisa dos parquets regenerados e do código da Fase 1, então `rumo8/fase2` parte de `rumo8/fase1`, sem push · decisão do Felipe (13/11/2026): "restante está aprovado"
18. 08/11/2026 · Fase 2 · O C1 não define "faixa identificada". Perguntado antes de qualquer resultado novo; Felipe escolheu: limite inferior com IC de Imbens–Manski, seleção medida de quem troca, não resposta entre P10 e P90 da célula (ficha R8.2.0). A pergunta dizia "meia-largura perto de 5 p.p."; o conferido é 5,85 (LI ≈ 2,7 antes dos limites), o que torna "sem ressalva" inalcançável com D = 8,6. Corrigido e perguntado de novo, ainda sem resultado novo · decisão do Felipe (08/11/2026): "Manter com IC"
19. 08/11/2026 · Fase 2 · `V4033`, `V40331`, `V403311`, `V403312`, `V40332`, `V40333` não estão no extrato; R8.2.1 faz extração complementar do FTP do IBGE em 5 trimestres. O Censo em parquet não tem `P0220`, `P0250`, `D0120`, `D0140`; R8.2.9 faz ingestão nova a partir dos zips locais. O layout público do Censo não tem marca de terra indígena: cobertura de TI só por proxy · decisão do Felipe (13/11/2026): "restante está aprovado" (informativo)
20. 08/11/2026 · Fase 2 · As notas técnicas do IBGE (versão 1.14, Anexo 8 e seção "Adoção de sistema de imputação") dizem que o "sistema regular da PNAD Contínua" imputa rendimento com as "entrevistas imediatamente anteriores" e depois o CANCEIS, e que outliers de rendimento são imputados desde 2012. O dicionário não tem marca de imputação [VERIFICADO: busca por "imput"]. Logo, a R8.2.1 mede só o ausente **depois** da imputação; a não resposta real de rendimento e a parcela imputada não são observáveis no microdado [INFERIDO]. Qual é a parcela imputada, inclusive no período de telefone, é pergunta sem resposta local · decisão do Felipe (08/11/2026): "Medido + grade à parte"
21. 08/11/2026 · Fase 2 · O estimador pré-registrado de t (soma de 57 taxas líquidas) não se sustenta como deslocamento da população: dá B→N 6,9 p.p. em adultos e Preta perdendo 5,2 p.p. (−0,52 para Branca, −4,74 para Parda), enquanto em seção transversal Preta sobe 2,95 p.p. (8,18 → 11,13) e Branca cai 5,77 p.p. Há efeito de visita em 2012 e 2018–19 (Parda sobe e Preta cai da visita 1 à 5), que cada domicílio novo reinicia [INFERIDO como causa; exploratório]. Com a seleção medida (ρ 1,184), H_2026T2 cai com t, então o limite inferior do C1 fica em t = 0 e **não depende de t**. Sem correção por ora; fica relatado. **Correção de 08/11/2026:** a soma acumula quase toda até 2019T4 (6,78 p.p. em adultos, contra 0,13 depois), perto da queda de 5,77 p.p. em % Branca nesse período; para Branca, ela é menos absurda do que escrito acima; o conflito de sinal em Preta permanece, e a queda de % Branca inclui também reposição de coortes · decisão do Felipe (08/11/2026): "Manter e rebaixar"
22. 08/11/2026 · Fase 2 · Primeira versão da tabela de limites da R8.2.4 usou a seleção "aleatória" contra a ficha (média do grupo que cede, não a da origem); corrigido em 659a644. A versão corrigida reproduz a Passada A (2,5 p.p., 2012T1: 68,30). Diagnósticos fora da ficha, marcados exploratórios: ρ líquido (0,746; IC 0,425–1,067) e efeito de visita · decisão do Felipe (13/11/2026): "restante está aprovado" (informativo)
23. 08/11/2026 · Fase 2 · **Quebra de regime no painel (exploratório; fora das fichas; `r8_f2_repeticao_exploratorio.csv`).** Entre entrevistas consecutivas, a renda nominal habitual idêntica vai de ~36% (2018–19) a ~80% (pares 2020T1→T2 a 2021T3→T4) e volta a ~30% (2021T4→2022T1 em diante); a ocupação igual, de ~67% a ~84% e de volta a ~65%; a cor/raça igual, de ~84% a ~98%, **sem voltar**. A % Branca em 18+ cai 5,8 p.p. de 2012T1 a 2019T4 e fica estável depois (42,66 → 42,65) [VERIFICADO] (**corrigido pela R8.2.11, 13/11/2026:** as pontas coincidem, mas a % Branca sobe em 2020–21 e volta a cair depois; não é platô). Que as respostas tenham sido carregadas da entrevista anterior é [HIPÓTESE; o texto oficial cita imputação a partir das "entrevistas imediatamente anteriores", sem tratar do telefone]. Consequências: (i) os fluxos da R8.2.3 (segundo caminho) e da R8.2.6 ficam contaminados na janela; (ii) a J2 pré-registrada (2021T2→T3) não coincide com o fim do regime (2021T4→2022T1); (iii) a soma t da R8.2.4 mistura dois regimes; (iv) as pontas do C1 (2012T1, 2026T2) ficam fora do regime de renda repetida, mas a cor/raça não. Proposta: ficha nova (R8.2.11), com a análise marcada exploratória · decisão do Felipe (13/11/2026): "então, pode abrir" (R8.2.11) e "restante está aprovado" (desvio)
24. 13/11/2026 · Fase 3 (tarefa 3.2) · A tarefa pede Oster/Cinelli-Hazlett com "idade, região de nascimento, coorte". A PNAD Contínua trimestral não tem UF nem região de nascimento [VERIFICADO: dicionário trimestral, só dia/mês/ano de nascimento]. Proposta (R8.3.2): modelo pré-tratamento = idade, sexo, coorte (`V20082`); educação dos pais só na subamostra corresidente (H1); UF de residência só como exploratória ("proxy contaminado") · decisão do Felipe (13/11/2026): "aceito as sugestões" — aceita a proposta
25. 13/11/2026 · Fase 3 (tarefa 3.6) · O `INVENTARIO` da POF não tem valor dos bens (só quantidade, ano, forma e estado da última aquisição) [VERIFICADO: dicionário da POF, aba "Inventário"]; uma "razão de riqueza" exige preço. Proposta (R8.3.6): preço = mediana ponderada de `V8000_DEFLA` das aquisições do mesmo bem como novo em `DESPESA_COLETIVA` (quadros 15–18), correspondência de códigos pelo "Cadastro de Produtos", gravada antes de calcular; depreciação como sensibilidade · decisão do Felipe (13/11/2026): "aceito as sugestões" — aceita a proposta
26. 13/11/2026 · Fase 3 · Fases 1 e 2 aprovadas, sem merge em `main` (como no Desvio 17). `rumo8/fase3` parte de `rumo8/fase2` (d70dcc6), sem push · decisão do Felipe: _pendente_ (informativo)
27. 13/11/2026 · Fase 3 (tarefa 3.2) · A regra da R8.3.2 (§8: H1 se PT1/E0 ≥ 0,90 **e** δ de Oster > 1; senão H2) não previu δ negativo. Idade, sexo e coorte **afastam** o coeficiente de zero (PT1/E0 = 1,017 e 1,008), então δ = −92,6 e −188,5; a regra literal dá **H2** ("parte relevante acompanha pré-tratamento"), o oposto do que os números mostram. Registrado como H2 (literal), sem reinterpretar. Proposta: ler a condição como "δ > 1 ou δ < 0" (nenhuma omitida com seleção proporcional à dos observáveis zera o hiato), o que dá H1; ou manter H2 literal com nota. Decidir antes da §11 · decisão do Felipe (13/11/2026): "ler a condição, pode seguir" — condição lida como δ > 1 ou δ < 0 → **H1** nas duas janelas (registrado na R8.3.2 §10.5 e §14)
28. 13/11/2026 · Fase 3 (tarefa 3.3) · A verificação pré-registrada do EP de r_d (bootstrap de escolas dentro do estrato, 200 réplicas, tolerância 10%) falha em 3 de 6 combinações (9º LP 12,5%, 9º MT 10,4%, EM LP 14,0%; bootstrap **menor**). Diagnóstico: o SAEB tem mediana de 2 escolas por estrato e 23–45% das escolas em estratos com ≤ 3 escolas; o bootstrap dentro do estrato não varia em estrato de escola única e subestima por (n_h−1)/n_h, enquanto a linearização centra esses estratos na média geral. Pela regra 3, parei o item e não troquei o método. Propostas: (a) aceitar o delta como publicado (é o maior) e registrar a falha; (b) refazer a verificação com bootstrap reescalado (Rao-Wu, n_h−1 sorteios) e estratos de escola única colapsados, marcando a troca como pós-resultado · decisão do Felipe (14/11/2026): "refaça a verificação com outro método" → opção (b); Rao–Wu (pseudoestrato único para as escolas únicas) passa em 6 de 6 (≤ 4,5%; 84fe34c); falhas da verificação original ficam registradas
29. 13/11/2026 · Fase 3 (tarefa 3.4) · Os cortes de renda da Passada B só são reproduzidos por **exclusão** (só quem tem renda ≤ c: 39,08/40,18; 53,44/53,79; 60,32/59,35; 64,84/64,04), não por truncamento, que dá 50,7/51,2 em R$ 10 mil. Como a ficha previu (§3), uso a exclusão como principal e mantenho o truncamento ao lado; H5 é avaliada nas duas · decisão do Felipe: _pendente_ (informativo)

30. 14/11/2026 · Fase 3 (tarefa 3.6) · Automóvel, motocicleta e bicicleta (3 dos 32 bens do `INVENTARIO`) não estão nos quadros 15–18 da `DESPESA_COLETIVA` fixados pelo Desvio 25; a compra fica no quadro 51 da `DESPESA_INDIVIDUAL`, que também marca novo/usado (`V9012`) [VERIFICADO: Cadastro de Produtos e dicionário]. Pela regra literal, sairiam sem preço. Perguntado antes de qualquer preço ou razão · decisão do Felipe (14/11/2026): "Incluir quadro 51 (Recomendado)" — quadro 51 na principal; sem veículos como sensibilidade

## Critérios de manchete disparados

<!-- registrado pela Fase 2 e seguintes: critério, resultado, manchete resultante -->

- C5, Indígena (08/11/2026): discrepância não explicada pela regra pré-fixada (resíduo 12,2; IC 1,1 a 23,3; não proxy 47%) → **PNADC fora de toda peça sobre renda indígena**. Na ordem inversa, passaria; vale a pré-fixada, confirmada pelo Felipe em 13/11/2026 ("restante está aprovado").
- C1, queda (08/11/2026; pontuais verificados; LI e EPs por bootstrap sem segundo cálculo): LI = 3,09, faixa [8,08; 12,48], IC [3,09; 17,20] → **degrau "mantida com par de contexto"**. Sensibilidades que trocam o degrau para "não afirmável": Manski; quem troca com a média da origem; parcela imputada oculta de 5% ou mais. Sem IC, seria "sem ressalva".
- C1, composição (08/11/2026): parcela de composição 17,8% (IC percentil −15,8 a 35,9) → **frase obrigatória não dispara**.
