# Roteiro 2, R2.3 — triagem da revisão adversarial por IA

**Não é revisão humana.** Três revisores de IA sem o histórico do projeto (protocolo:
[faseR2_r23_protocolo.md](faseR2_r23_protocolo.md)); o passo 7 (revisor humano externo) segue pendente. Textos integrais:
[A](faseR2_r23_revisor_A.md) (afirmações × evidência), [B](faseR2_r23_revisor_B.md) (métodos e código de inferência),
[C](faseR2_r23_revisor_C.md) (reprodutibilidade e testes).

Cada achado foi conferido no código, nas fichas ou nos parquets versionados (05/12/2026). Classes: **confirmado**,
**parcial** (procede em parte ou só no texto) e **não procede** (com a prova). Nada foi corrigido: confirmados e
parciais viram propostas de Desvio (seção final), que o Felipe decide.

## Revisor A — afirmações × evidência (14 achados)

| # | Achado (resumo) | Classe | Prova da triagem |
|---|---|---|---|
| A1 | Cenários adversos fora da manchete: t medido + média da origem = −5,9 p.p.; renda imputada (g) sem número | **parcial** | R8.2.4 §10 tem −5,9 com t medido; a decisão de 08/11 rebaixa o t medido ("não mede deslocamento"), mas a REGRA da manchete usa "t medido" no limite superior (`r8_f2_c1.csv`, linha REGRA) — uso assimétrico. Cenário (g) 5% imputado: −16,5 a 35,4 (`r8_f2_c1.csv`); o README só diz "depende da renda imputada". "2,1 a 8,6" (R8.2.4, ponto) × "−1,6 a 1,7" (C1, limite inferior) são estatísticas diferentes, sem explicação no texto |
| A2 | Evidência contra a tese sobre 2021 omitida (composição, mesmas pessoas, vintage) | **parcial** | R8.2.3: composição 17,8% (IC −15,8 a 35,9) e encadeamento 0,021 × 0,082 lp ("não fecha"), ausentes do README. R8.2.5: regra (a) falha (salto de calibração 2020T2), mas (b) passa (Δ queda 0,28 p.p.): efeito na manchete desprezível |
| A3 | "cerca de 10 p.p. (de ~75% para ~63%)" | **confirmado** | `hiato_racial.parquet`: 2020T4 75,23 → 2021T4 62,83 = 12,4 p.p. (já era o conflito 5 da Fase R, não corrigido). "se concentra entre 2020T4 e 2021T4" com IC da data 2016T3–2021T4: parcial (a frase seguinte já dá o IC) |
| A4 | z 19,5–37,2; setor privado; quartis | **não procede** (z) / **parcial** (privado) / não verificado (quartis) | z recalculado do parquet: 19,52 a 37,20 = README; o 18,8–36,2 da Fase R era sem deflator. Privado 55–67 bate com o parquet, mas a definição não está documentada. Quartis: sem parquet local |
| A5 | "só ~7% da desigualdade TOTAL" | **confirmado** | Ficha A §12 proíbe "Só 7% … sem o contexto de Theil"; o lint só pega a grafia exata. A4: Theil T 7,0%, L 7,9% |
| A6 | Robustez da "sobra" superestimada | **parcial** | Oster δ = 0,85 e "omitida k× instrução" foram **retirados** no D8.1 (condicionam em mediadoras) → essa parte não procede. Procede: "ficou parada" (é "não distinguível de zero") e o "23%" é do PT1 (idade, sexo, coorte), não da sobra, no mesmo parágrafo da sobra |
| A7 | "A reclassificação racial existiu" | **não procede** (baixa) | A frase segue a afirmação permitida da B2 §11 ("mais pessoas passaram a se declarar pretas … dentro das mesmas gerações"); não usa as proibidas da R8.2.4 §12 |
| A8 | RAIS: só a especificação principal | **confirmado** | FR3 §10: "subiu … em todas as especificações" (média do ano 43,9 → 51,1); o README cita só +2,4 |
| A9 | E1: "10% a mais" | **confirmado** | É diferença em p.p. (E1 l. 117: 10 p.p.); a frase está na lista permitida do E1 com o mesmo erro de unidade. A ressalva "nasce aos 15 por construção" (E1 l. 111) e a frequência aos 18–24 (6,9 → 11,8) não estão no README |
| A10 | Medicina: definição de sensibilidade | **parcial** | EF6: 0,50 (CINE) × 0,68 (nome, principal); frase permitida, mas o README não diz que há duas definições |
| A11 | Status contraditório | **confirmado** | l. 31 "Etapas 2 a 6: não iniciadas" × Ondas 4 e 6 com Censo 2022, INEP e RAIS; l. 421 "Censo 2022 bloqueado" × D4.4 (setores do Censo 2022); l. 23 "primeira identificação causal" × G1 inconclusivo |
| A12 | Topo 10%: 37% → 61% | **confirmado** | `faseR_replicados.csv`: 2012T1 com/sem rateio 37,15/37,13; 2026T2 60,7/57,3. Variação comparável +20 p.p., não +24 |
| A13 | B5 sem IC | **parcial** (baixa) | B5 §11: "1,6 (IC 1,1 a 2,1), descontada a tendência"; o README omite IC e "descontada a tendência" |
| A14 | Cabeçalho "revista em 21/11" | **confirmado** (baixa) | O texto já traz decisões de 27–28/11 |

## Revisor C — reprodutibilidade e testes (15 achados)

| # | Achado (resumo) | Classe | Prova da triagem |
|---|---|---|---|
| C1 | "Como reproduzir" incompleto (blocos, auditoria, ingestões, `--pesos-replicados`) | **confirmado** | Lista do README × `src/`; sem script mestre |
| C2 | Extrator não fixa a versão do microdado | **confirmado** | `extrator_pnadc.py:175` `candidatos[-1]` sem SHA-256; MANIFEST: versão "INFERIDA pela data" em 56 de 58 trimestres |
| C3 | Reimplementação Polars não reproduzível | **confirmado** | `polars` fora de `requirements.txt`/`.lock`; `r8_ic_convencoes.py:7,43` com `sys.argv` forçado e caminho absoluto em `_legado/` |
| C4 | Caminhos e ferramentas só da máquina do autor | **confirmado** | `faseR_f3_rais.py:36` 7-Zip fixo; venv `r8_datasus` fora dos requisitos |
| C5 | RAIS fora do MANIFEST | **confirmado** | `data/raw/MANIFEST.md` sem RAIS; hashes só em `data/raw/` (ignorado pelo git) |
| C6 | MANIFEST "gerado por script", script ausente | **confirmado** | Nenhum gerador em `src/` |
| C7 | Testes "regenera igual" circulares quanto ao conteúdo | **confirmado** | Protegem o texto a partir do CSV; o CSV não é recalculado no CI. No D1 (passo 3b) a 2ª conta é de outro script, mas as duas colunas ficam no mesmo CSV |
| C8 | Golden real cobre pouco | **confirmado** | 4 tabelas, 1 trimestre, só local |
| C9 | Parquets de commits diferentes | **parcial** | Fato verificado nos `_meta.json`; não se sabe se algum número muda (a F2 bateu 72 tabelas em 2026T1–T2) |
| C10 | Números do README sem teste | **confirmado** | O revisor conferiu e todos batem hoje; falta teste |
| C11 | Erros de rede viram "indisponível" e saída 0 | **confirmado** | `extrator_pnadc.py:169-172` e `335-338` |
| C12 | Passo manual (renomear o pptx) | **confirmado** (baixa) | |
| C13 | Tolerâncias frouxas | **confirmado** (baixa) | `test_bloco_g.py:54` rel=0,4; `test_honestdid.py:58` tamanho ≤ 0,15 |
| C14 | Adendo R2.2 sem teste de frase | **confirmado** (baixa) | Números batem com `faseR2_r22.csv`; falta o teste |
| C15 | `skip` silencioso com parquet versionado | **confirmado** (baixa) | |

## Revisor B — métodos e código de inferência (12 achados)

Relançado em 05/12/2026 (o B de 28/11 não entregou). O revisor conferiu como corretos: FLCI Δ^SD, ARP, Rao–Wu,
Taylor, EWC, DFL, CR1 (fator), c de Imbens–Manski e o T1 da R2.1.

| # | Achado (resumo) | Classe | Prova da triagem |
|---|---|---|---|
| B1 | "2022T1 fora do IC da data" (R2.1, T2) depende da semente e do método do IC | **parcial** | Refeito por esta sessão (script próprio, Σ de `faseR2_r21_sigma.csv`, B = 2000, 8 sementes): o limite superior fica em 2021T4 nas 8, mas P(τ̂* ≥ 2022T1) vai de 0,017 a 0,024, colado no corte 0,025; o limite inferior varia de 2016T1 a 2017T2 (o "2016T3" do README é uma realização). O revisor achou 1 semente em 6 com 2022T3 e o IC "básico" contendo 2022T1. A conclusão "H6 refutada" é frágil |
| B2 | Σ_desenho infla o EP de cada trimestre em 3–7% | **confirmado** | `faseR2_r21_quebra.py:39-47`: pivot sobre a união das UPAs com `fill_value=0` e n_h da união. Direção conservadora (empurra T3 para "forma não identificada") |
| B3 | Ruído só amostral no limite; explicação da persistência no README | **parcial** | Explicação: confirmada (README l. 116 atribui à rotação de 5 trimestres; a correlação em defasagens de 8 e 20 trimestres vem das UPAs fixas). Percentil 5,1 do ρ: número do revisor, não refeito |
| B4 | Testes de benchmark e de regra leem CSVs gravados | **confirmado** | Mesmo achado que C7 |
| B5 | Teste de tamanho do ARP fora do caminho de produção e frouxo | **confirmado** | `test_honestdid.py:48-58` chama `rejeita` sem `cv_lf`; produção usa `cv_lf` (`faseR_f4_honestdid.py:86-88`); n = 60, limite 0,15. Sem sobre-rejeição (revisor: 0/400 no híbrido) |
| B6 | Δ^RM mais largo que o pacote: linhas só-pré nos poliedros | **não verificado** | Hipótese do revisor sobre o padrão `postPeriodMomentsOnly` do pacote R; não conferida |
| B7 | Valor crítico LF com 1000 sorteios e semente reaproveitada | **parcial** (baixa) | Fato no código; efeito nas bordas não medido |
| B8 | CR1 com convenção areg no G1 e fixest no benchmark | **parcial** (baixa) | Diferença só em K; conservadora no G1; o 2º cálculo (`faseR_g1_boot.py`) repete a convenção do Hub de propósito (passo 3b) |
| B9 | Checagens independentes e produção divergem nos estratos de UPA única | **parcial** (baixa) | Convenção compartilhada pelas duas checagens; declarar |
| B10 | Docstring de réplicas (`variancia.py:241-248`) | **confirmado** (baixa) | A docstring diz "sem uso em produção" e 1/R; as auditorias usam 1/(R−1) |
| B11 | IM sobre min/max de grade ignora a seleção | **parcial** (baixa) | Ressalva teórica (limites de interseção); viés do ponto para fora |
| B12 | Bisseção do M de ruptura supõe monotonia | **parcial** (baixa) | Margem grande (0,32 × 1,33); só ressalva na ficha |

## Balanço

- **Números publicados:** nenhum revisor achou número do README que não bata com a fonte; o único erro aritmético é o
  "cerca de 10 p.p." (A3, são 12,4). Os erros estão em **escolha e omissão de texto** (A1, A2, A5, A6, A8, A9, A11,
  A12), em **fragilidade de uma conclusão da R2.1** (B1, com B2 e B3 na mesma direção conservadora) e em
  **reprodutibilidade por terceiros** (C1–C6, C11).
- **Métodos de inferência:** o núcleo (Taylor, Rao–Wu, EWC, FLCI, ARP, CR1, DFL) foi conferido como correto pelo B.
- **Testes:** os testes de texto não recalculam nada (B4 = C7); dois testes de método são frouxos (B5, C13).

## Propostas de Desvio (decisão do Felipe; nada aplicado)

| Desvio | Proposta | Achados | Custo |
|---|---|---|---|
| 80 | **R2.1, T2:** B = 10.000, IC da data como envelope de várias sementes e com erro de Monte Carlo; README e `faseR2_r21.md` passam a "data mais provável 2021T2; o IC termina em 2021T4 na borda (2022T1 entra com probabilidade ~2%, perto do corte de 2,5%)" e H6 vira "não refutada com folga". Σ com n_h por trimestre (B2) como sensibilidade; corrigir a explicação da persistência (B3) | B1, B2, B3 | 1 sessão |
| 81 | **Manchete e queda de 2021:** citar o t medido (−5,9 p.p. com quem troca ganhando como a média da origem) ou dizer explicitamente por que ele fica fora, já que a REGRA usa o t medido no limite superior; dar o cenário (g) com número; "cerca de 10 p.p." → "cerca de 12 p.p."; composição 17,8% (IC inclui 0) | A1, A2, A3 | ½ sessão |
| 82 | **Frases fora das fichas:** tirar "só" do Theil e dar T e L; RAIS "subiu em todas as especificações (+2,4 a +7,2)"; E1 "10 p.p." + ressalva de construção; topo 10% com a variação comparável (+20 p.p.); sobra "não mudou de forma detectável" e o 23% atribuído ao hiato com idade/sexo/coorte; Medicina com as duas definições; B5 com IC; status (Etapas, Censo, "primeira identificação causal"); data do cabeçalho. Regra de lint para "só ~N%" | A5, A6, A8–A14 | ½ sessão |
| 83 | **Reprodução por terceiros:** script mestre com ordem e flags (inclui `--pesos-replicados`); extrator com SHA-256 e saída ≠ 0 em falha; gerador do MANIFEST versionado + RAIS; Polars no lock ou retirar a frase da reimplementação; 7-Zip por `shutil.which` | C1–C6, C11, C12 | 1–2 sessões |
| 84 | **Testes:** declarar que os testes de texto protegem só o texto; benchmark do Medicaid recalculado no teste; teste de tamanho no caminho híbrido com n maior; `assert` em vez de `skip` para parquet versionado; números do README restantes em `faseR_numeros_readme` | B4, B5, C7, C10, C13–C15 | 1 sessão |
| 85 | **Ressalvas de método nas fichas** (sem mudança de número): areg × fixest, estratos de UPA única, docstring, IM em grade, monotonia do M, semente do LF; conferir B6 contra o código do pacote | B6–B12 | ½ sessão |

Fora das propostas: A4 (z) e A7 (não procedem); C8 e C9 (golden mais amplo e regeneração completa) dependem de rodar o
pipeline com microdado e ficam registrados.

**Régua:** a revisão por IA conta só como verificação interna; o critério "revisão externa" continua não atendido.
Estimativa se 80–84 forem aplicados: Comunicação +0,5, Reprodutibilidade +0,5 a +1, Inferência ±0 (B1 tira folga, mas
o núcleo foi confirmado) → ponderada ~+0,1, de ~6,9 para ~7,0 [HIPÓTESE].
