# Revisão independente 4 — 22/12/2026 (noite)

Revisor: Claude Code (IA). Fiz só leitura até este relatório. O commit avaliado é o `e3dadf9`, na main, com a árvore limpa;
fora do git há só o `.gz` da pasta descartada da EF4, que ignorei. Comparo com as revisões de 17/12 (nota 6,5), de 22/12
de manhã (`revisao_independente_2212.md`, 7,2) e de 22/12 à tarde (`revisao_independente_2212b.md`, 7,3).

**Limite desta revisão.** Ela não é plenamente independente: as correções da revisão 3 (`7dc9f68`) foram aplicadas
nesta mesma sessão, pelo mesmo revisor. Para compensar, a F2 olhou sobretudo documentos que as revisões anteriores não
leram. A F3 recalculou os números com código próprio, direto nos microdados brutos, sem usar as funções do projeto. A
próxima revisão deve começar numa sessão nova.

Entre `fa43339` e `e3dadf9` entraram 2 commits: as correções da revisão 3 (`7dc9f68`) e o registro no ESTADO (`e3dadf9`).

Fora do escopo: `data/raw` (só lido pelo duckdb na F3), `.venv`, parquets abertos direto (li só via pandas e duckdb) e a
pasta descartada da EF4. O passo 7 (revisor humano) é do Felipe e não conta como achado.

## 1. Nota

**7,6 / 10** (17/12: 6,5; 22/12 manhã: 7,2; 22/12 tarde: 7,3). Usei os mesmos critérios e pesos das três revisões anteriores.

| Critério (peso) | 17/12 | 22/12 | 22/12b | Agora | Por quê |
|---|---|---|---|---|---|
| Frases públicas seguem a evidência (40%) | 6 | 6,5 | 6,5 | 6,5 | README e deck estão limpos: 18 números recalculados dos microdados bateram (seção 5). Mas o `LIMITACOES_E_METODOLOGIA.md`, para o qual o README:72 manda o leitor, ainda apresenta um p nominal como "o efeito mais forte e mais bem-identificado de toda a análise", e com números que não existem mais nas tabelas (achado 1). Os documentos secundários parados desde outubro foram o ponto cego das três revisões. |
| Método e código fazem o que as fichas dizem (30%) | 7,5 | 7,5 | 7,5 | 8 | A C5 agora vale em todas as fichas (T, T4, A, B1, D1), e a heterogeneidade das cotas não traz renda indígena. O recálculo independente reproduz hiato, percentis, composição do topo e da base e Theil com a população de referência descrita em `src/utils/populacao.py`. |
| Reprodutibilidade e testes (20%) | 6,5 | 8 | 8,5 | 9 | 522 testes passam localmente; no CI, 518 passam e 4 ficam de fora (golden com microdado bruto, que não é versionado). O caminho da faixa da manchete (troca > 0 e IC de Imbens–Manski) agora tem teste com resposta conhecida. |
| Auditabilidade (10%) | 5,5 | 7,5 | 7,5 | 7,5 | Lint 0, `DESVIOS.md` em dia, CI verde. Mas o lint é uma lista de frases já conhecidas, quase todas escritas para o README, e nenhum teste liga os números dos documentos secundários às tabelas. Isso explica os achados 1 a 3 (seção 6). |

Ponderada: 0,4·6,5 + 0,3·8 + 0,2·9 + 0,1·7,5 = **7,55 → 7,6**.

## 2. Achados

Gravidade: **crítico** = frase pública errada, ou sem base, num documento que o leitor alcança a partir do README;
**maior** = contradição entre documentos, ou regra do projeto violada; **menor** = forma, ou documento já marcado como
superado. Esforço: P = até 1 h, M = meio dia, G = mais de um dia.

| # | Gravidade | Arquivo:linha | Evidência | Como verifiquei | Cenário de erro | Correção | Esforço |
|---|---|---|---|---|---|---|---|
| 1 | Crítico | `docs/LIMITACOES_E_METODOLOGIA.md:660-667`, `:631`, `:581` | O texto diz que o Centro-Oeste "mostrou o efeito mais forte e mais bem-identificado de toda a análise (+5,6%, p=0,030, tendências paralelas sustentadas com folga)" e que o DF teve "p=0,89". A linha 631 diz "Sem correção de múltiplas comparações". O título da 581 é "Primeira identificação causal". | Li o trecho. Na tabela atual (`did_cotas_servico_publico_heterogeneidade.parquet`), o Centro-Oeste tem `hiato_renda_pct` = +6,0% com p nominal 0,018 e `did_p_valor_bh` 0,191, e o DF tem p = 0,757. Nenhuma linha das 4 tabelas `did_cotas*` tem p entre 0,0295 e 0,0305. O `ANALISE_CAUSAL_COTAS.md:11-12` diz que nenhum dos 40 DiD sobrevive ao BH. A pauta P20 (`conteudo/PAUTAS.md:75`) já riscou esse mesmo "+5,6% (p = 0,030)" em 22/12. A seção não muda desde `63563e3` (12/10). | Quem sai do README:72 para o LIMITACOES lê um efeito regional "bem identificado" que o projeto já não sustenta. O número está errado (5,6 em vez de 6,0), o p é nominal e não há BH. | Reescrever a seção, ou abri-la com um aviso de registro histórico que remeta ao `ANALISE_CAUSAL_COTAS.md`. Trocar o título 581 por "Desenho exploratório: Leis de Cotas", tirar "mais bem-identificado" e citar o p ajustado na mesma frase. | P |
| 2 | Maior | `docs/ANALISE_CAUSAL_COTAS.md:9`, `:54`, `:62-65`, `:74` | (a) Status "Bloqueado até o B4b", mas o B4b não existe; quem continua o Desenho B é o G3, que depende de acesso a dado restrito. (b) Título 54: "tendências paralelas sustentadas". Linhas 62-65: pré-teste "não significativo, p=0,42 e p=0,86 — pré-requisito do desenho não é violado". (c) Linha 74: "a ausência de efeito". | `grep -rn "B4b"` no repositório: só aparece nessa linha. O pré-teste com p alto e sem poder não mostra que as tendências são paralelas. O próprio documento, na linha 85, diz que "'não detectamos efeito' não é o mesmo que 'não há'". O `conteudo/PAUTAS.md:75,92` aponta para este documento como referência vigente. | Uma pauta escrita a partir da referência que o PAUTAS indica afirma que não há efeito das cotas e que o pré-requisito do desenho foi validado. | Status: "exploratório; o sucessor é o G3, que depende de acesso (`docs/rumo8/FASE_P2_pedidos_restritos.md`)". Título 54: "nenhum efeito de nível detectado; pré-tendências não rejeitadas (teste de poder baixo)". Linha 74: "a falta de efeito detectado". | P |
| 3 | Maior | `docs/studies/B6/ficha.md:87` (§11) contra `:93` (§12) | A §11 permite "…chegaria a zero por volta de 2110 — mas desde 2022 ele não cai…" sem o intervalo. A tabela da própria ficha (`:75`) traz 2110 (2079 a 2231). A §12 proíbe "Usar o ano central sem o intervalo". | Li a §10, a §11 e a §12. A ficha não muda desde 13/10. O README:153 diz que "não há 'data da igualdade'". A B6 saiu do pipeline na T15 (`aee3abd`), mas a ficha segue publicada. O lint não pega o trecho: as aspas valem nas seções "permitid", mas nenhuma regra cobre "chegaria a zero". | Quem copiar a frase "permitida" publica uma data de igualdade sem o intervalo, o que a §12 da mesma ficha proíbe. | Pôr o intervalo na frase ("por volta de 2110, entre 2079 e 2231 —"), ou retirar a frase da §11 com um adendo que cite a T15. | P |
| 4 | Menor | `src/processing/graficos_arvore.py:357`, `:370`, `:387` | `dnome = dim.replace("_", " ")` gera títulos sem acento ("nivel instrucao", "faixa etaria", "geracao"). | Extraí o texto dos dois decks com python-pptx: 60 ocorrências em `Datahub_Racial_Brasil_Fase1.pptx` e 60 em `Datahub_Racial_Brasil_ARVORE.pptx`. | Slide público com erro de grafia em toda a árvore. | Um dicionário `ROTULO_DIM = {"nivel_instrucao": "nível de instrução", ...}` e regenerar os decks. | P |
| 5 | Menor | `conteudo/CALENDARIO_2027.md:72`, `:80` | Ainda lista P04 "Piso pegajoso e teto de vidro" e P15 "a parte que não se explica continua lá", pautas já riscadas no PAUTAS. | O cabeçalho marca o arquivo como SUPERSEDED, mas ele está no escopo do lint (`tests/frases_proibidas.toml:13`, `pastas = ["conteudo","docs"]`) e passa sem alerta. | Quem planejar 2027 pelo calendário publica duas pautas que o projeto já retirou. | Riscar P04 e P15 como no PAUTAS (com a referência ao lado), ou pôr o arquivo em `ignorar_arquivos` com o motivo. | P |

## 3. O que melhorou desde 22/12 (tarde)

- Os 10 achados da revisão 3 foram resolvidos no `7dc9f68`, sem regressão (apêndice).
- **C5 em todas as fichas.** Fiz o inventário das fichas de renda: T, T4, A, B1 e D1 receberam adendos que citam o Desvio 72 a. As
  heterogeneidades das cotas trazem renda só para Negra, e Indígena aparece só em participação.
- **Legendas do deck geradas por script.** A do slide 482 (~56% / ~31% / ~73%), a da validação IBGE e a da D2 (31,4 / 24,9)
  saem de script. O recálculo independente das três primeiras bateu (55,66 / 30,52 / 73,41).
- **README dos R$ 3.000.** O texto ("58% … 76%", "5 dos 6 … valores redondos") bate com o recálculo dos microdados (57,80 / 76,49;
  P10 da renda negra = 766 é o único percentil que não é redondo).
- **Testes do C1** com troca maior que zero na grade e montagem do IC: o caminho da faixa da manchete deixou de ficar sem teste.
- **Lint** agora lê títulos e pega advérbio com quebra de linha entre o sujeito e "explica".

## 4. As 10 melhorias de maior retorno (em ordem)

1. **Corrigir a seção de cotas do LIMITACOES** (achado 1). É o único erro crítico, e o README manda o leitor para lá. P.
2. **Status e redação do ANALISE_CAUSAL_COTAS** (achado 2). O PAUTAS o indica como referência. P.
3. **Intervalo na §11 da B6**, ou retirar a frase (achado 3). P.
4. **Regras de lint por tipo de erro, e não por frase conhecida:**
   - `identificação causal` fora das seções de método;
   - `efeito mais (forte|claro|robusto)`;
   - `tendências paralelas (sustentadas|confirmadas)` e `não é violado`;
   - `(chegaria|chega) a zero .{0,40}\d{4}` sem um intervalo na mesma frase;
   - `p\s*=\s*0,0\d\d` sem "ajustado" ou "BH" no mesmo parágrafo.

   Cada regra deve vir com um caso de teste tirado dos achados 1 a 3. P/M.
5. **Inventário dos documentos que o README e o PAUTAS citam** (LIMITACOES, ANALISE_CAUSAL_COTAS, PLANO, fichas). Teste que
   compara a data do último commit do documento com a das tabelas que ele cita. Também é a melhoria 7 de 22/12, que não foi feita. M.
6. **Números do LIMITACOES e do ANALISE_CAUSAL_COTAS gerados por script**, como no README: um gerador pequeno, mais um teste
   que confere se o texto bate com a saída. Resolve de vez os números desatualizados. M.
7. **Rótulos com acento na árvore do deck** (achado 4). P.
8. **CALENDARIO_2027**: riscar P04 e P15, ou isentar o arquivo com o motivo (achado 5). P.
9. **Amostra pequena de microdado no CI** (ex.: uma UF de 2026 T2, dado público do IBGE). Assim os 4 testes golden também
   rodam no CI, e não só localmente. M.
10. **Próxima revisão numa sessão nova**, sem as correções desta, e começando pelos documentos que nenhuma das 4 revisões leu
    inteiros: `ANALISE_FASE1.md` fora dos trechos já corrigidos e as §11 dos blocos E, EF, G, H, I e IR. P.

## 5. Números conferidos (F3)

Recalculei com o script próprio `f3c.py` (duckdb direto em `data/raw/pnadc_extraido_v2`, com o deflator de
`data/processed/deflator_ibge.parquet`). A população é a de referência: `VD4002='1'`, `V2009>=18`, `VD4016>0`. Negra = códigos
2 e 4 de `V2010`, e o hiato = 100·(média Branca / média Negra − 1), com o peso `V1028`. O deflator de 2026 T2 vale 1,0 em todas
as UFs.

| # | Número | Publicado (onde) | Recálculo | Situação |
|---|---|---|---|---|
| 1 | Hiato 2012 T1 | 74,2 (README, `h_2012t1`) | 74,25 | Bate |
| 2 | Hiato 2026 T2 | 65,7 (README, `h_2026t2`) | 65,66 | Bate |
| 3 | Queda de ponta a ponta | 8,6 (`d_simples`) | 8,58 | Bate |
| 4 | Queda de ponta a ponta, Preta | −0,2 (`d_preta_pontas`) | −0,23 | Bate |
| 5 | Queda de ponta a ponta, Parda | 10,7 (`d_parda_pontas`) | 10,70 | Bate |
| 6 | Hiato no fim de 2020 | 75 (`h_fim_2020`) | 75,23 (2020 T4) | Bate |
| 7 | Queda de 2021 (4º tri sobre 4º tri) | 12 (`queda_2021_q4q4`) | 75,23 − 62,83 = 12,4 | Bate |
| 8 | Brancos que ganham até R$ 3.000 | 58% (README) | 57,80 | Bate |
| 9 | Negros que ganham até R$ 3.000 | 76% (README) | 76,49 | Bate |
| 10 | P50 da renda branca, 2026 T2 | R$ 3.000 (README, slide 565) | 3.000 | Bate |
| 11 | Percentis P10/P50/P90 em valor redondo | 5 dos 6 (`quantis_redondos`) | P10: 1.500 (Branca) e 766 (Negra); P90: 10.000 (Branca) e 5.000 (Negra) | Bate |
| 12 | Negros entre os ocupados | ~56% (slide 482) | 55,66 | Bate |
| 13 | Negros no topo 10% | ~31% (slide 482) | 30,52 | Bate |
| 14 | Negros na base 10% | ~73% (slide 482) | 73,41 | Bate |
| 15 | Theil T, parcela entre grupos | 7,0 (`theil_t`) | 6,96 | Bate |
| 16 | Theil L, parcela entre grupos | 7,9 (`theil_l`) | 7,92 | Bate |
| 17 | Hiato no setor público, 2026 T2 | 48 (tabela `hiato_setor_publico_privado`) | 48,43 | Bate |
| 18 | Desocupação 14+, 2026 T2 | 5,38 (tabela `b5_taxa_desocupacao`) | 5,38 | Bate |
| 19 | Testes de DiD no Desenho B | 40 = 5 + 35 (`ANALISE_CAUSAL_COTAS.md:11`) | 5 nacionais + 35 de heterogeneidade | Bate |
| 20 | Menor p ajustado, nacional | 0,072 | 0,0721 | Bate |
| 21 | Menor p ajustado, heterogeneidade | 0,191 | 0,1905 | Bate |
| 22 | Efeito no Centro-Oeste | +5,6% (`LIMITACOES:664`) | +6,0% | **Não bate** (achado 1) |
| 23 | p do Centro-Oeste | 0,030 (`LIMITACOES:664`) | 0,018 nominal, 0,191 BH | **Não bate** (achado 1) |
| 24 | p do DF | 0,89 (`LIMITACOES:662`) | 0,757 | **Não bate** (achado 1) |

## 6. Engenharia (F4)

- **Suíte em 4 partes paralelas: 522 passed**, 0 falhas (189 + 177 + 70 + 86). Os 4 grupos cobrem os 43 arquivos
  `tests/test_*.py`.
- **CI da main:** verde nos 3 últimos commits (`e3dadf9` run 51109771013, `7dc9f68` run 51108506110, `fa43339`). O último deu
  518 passed e 4 skipped: os 4 são os testes de `test_golden_microdado_real.py`, que pulam porque `data/raw` não é versionado.
- **Lint `r8_f8_lint`:** saída 0, sem alertas. **`indice_desvios --checar`:** "DESVIOS.md em dia".
- **Testes novos da revisão 3:**
  - `test_numeros_centrais` (16 testes): C1 com troca na grade, IC de Imbens–Manski com variância zero e com ruído, painel,
    IR1/IR5 e FR3, todos com resposta conhecida. Estão bons.
  - `test_tabela_crescimento`: recontagem independente da tabela e checagem das contagens do PLANO. Estão bons.
  - `test_readme_faseR` (36 testes): cobrem as frases novas do README. Estão bons.
  - `test_frases_proibidas`: títulos e advérbio funcionam.
- **Causa estrutural dos achados 1 a 3.** O lint cobre `docs/` e `conteudo/`, mas as 22 regras são frases específicas. Só
  o README e o deck saem de gerador com teste de igualdade. Nos outros documentos, um número pode ficar desatualizado em
  relação à tabela (achado 1) e uma frase pode ser causal sem ser "conhecida" (achados 1 e 2) sem que nada falhe. Não conto
  isso como achado separado: as correções estão nas melhorias 4 a 6.

## 7. O que ficou sem verificar e por quê

- **Desocupação contra o número oficial do IBGE de 2026 T2:** não tenho a série oficial aqui. Bati só contra a tabela do projeto.
- **Hiato no setor privado** (57,2 na tabela): meu recorte (`VD4009` 01–02) deu 55,7. A diferença vem de quais posições na
  ocupação entram no "privado" (definição, não erro), e não reconstruí a definição exata.
- **Quedas Preta e Parda de 2021** (14,1 e 13,9): pedem o trimestre 2020 T3, que não entrou no recálculo.
- **`p4_mulheres` (17,5) e as faixas C1** (8,1–12,5; 3,1–17,4): não refiz os recortes P4 e o bootstrap. A montagem do C1 tem
  teste de unidade desde a revisão 3.
- **§11 dos blocos E, EF, G, H, I e IR:** só conferi os números que não aparecem na §10 e os verbos causais, não a ficha inteira.
- **Imagens do deck:** conferi o texto via python-pptx, não a parte visual.
- **Tudo o que depende de dado restrito** (G3 e os pedidos de `docs/rumo8/FASE_P2_pedidos_restritos.md`): depende de acesso.

## Apêndice — Situação dos achados da revisão 3 (`revisao_independente_2212b.md`)

Todos corrigidos no `7dc9f68`. Conferi na F1 desta revisão; os números marcados com F3 também foram recalculados dos microdados.

| # | Achado da revisão 3 | Situação | Como conferi |
|---|---|---|---|
| 1 | Slide 482 dizia "~33%" do topo 10% | Resolvido | A legenda sai de `_legenda_dist_brasil` (C5) e diz ~56 / ~31 / ~73; o recálculo dá 55,66 / 30,52 / 73,41 (F3) |
| 2 | `PLANO.md` contradizia as fichas | Resolvido | Aviso de registro histórico na Etapa 1; a tabela de Chow está marcada como superada; o "~46%" e a projeção para ~2104 estão riscados |
| 3 | C5 não seguida nas fichas T e T4 | Resolvido | Adendos C5 em T, T4, A, B1 e D1; inventário em `revisao_independente_2212b.md` §9 |
| 4 | "P77" e a convenção de empate no README | Resolvido | O README diz 58% / 76%, gerados por `pv3000_*`; o recálculo dá 57,80 / 76,49 (F3); o teste proíbe "P77" |
| 5 | Lacunas do lint (títulos, advérbio) | Resolvido | `paragrafos_md` passa os títulos ao lint; nova regex `mediadora_explica`; 2 casos de teste |
| 6 | Teste do C1 só cobria t=0 | Resolvido | `test_c1_limites_2026_com_troca_na_grade` e `test_c1_avalia_monta_d_e_ic` passam |
| 7 | Cenário adverso sem a renda ausente | Resolvido | README: "(troca de 3 p.p., com a renda ausente entre P10 e P90, como na faixa principal)"; há teste |
| 8 | Legenda da validação IBGE digitada | Resolvido | `_legenda_validacao(indic)` calcula as distâncias |
| 9 | D2 literal no deck | Resolvido | `L['d2_sobreq_negra']` = 31,4 e `L['d2_sobreq_branca']` = 24,9 |
| 10 | "4 dos 6" misturava valor redondo e EP zero | Resolvido | `quantis_redondos` = 5; o recálculo confirma (F3) |

## 8. Correções aplicadas em 22/12/2026 (sem commit)

Pedido do Felipe: "pode aplicar as correções" (achados 1–5).

| # | Arquivo | O que mudou |
|---|---|---|
| 1 | `docs/LIMITACOES_E_METODOLOGIA.md` | O título "Primeira identificação causal" virou "Leis de Cotas como variação exógena (desenho exploratório)", com um aviso de atualização que remete ao `ANALISE_CAUSAL_COTAS.md` e diz "não afirmar efeito". O item de múltiplas comparações passou a dizer que o BH é aplicado e que nada sobrevive. As falhas de pré-tendência e o Centro-Oeste/DF ficaram sem números digitados (os valores vigentes estão no `ANALISE_CAUSAL_COTAS.md`, seções 2 e 3). |
| 2 | `docs/ANALISE_CAUSAL_COTAS.md` | Novo status: "exploratório; o B4b não existiu; o sucessor é a G3, bloqueada por dado (depende de acesso)". "Tendências paralelas sustentadas" virou "tendências pré-lei não rejeitadas" no título do Desenho A, no parágrafo de validade (com a ressalva de poder), na tabela da participação (coluna "rejeitadas?") e na §3. "A ausência de efeito" virou "a falta de efeito detectado". Números conferidos nas tabelas: 0,42 e 0,86 (Desenho A); 0,37 (Centro-Oeste). |
| 3 | `docs/studies/B6/ficha.md` | A §11 ganhou o intervalo "(entre 2079 e 2231)", tirado da tabela da §10, com um adendo que cita a §12 e a T15. |
| 4 | `src/processing/graficos_arvore.py` | `ROTULO_DIM` e `_rotulo_dim` ("nível de instrução", "faixa etária", "geração") em todos os títulos e legendas. Regenerados `docs/arvore_manifest.json` (72 linhas, só rótulos), `docs/Datahub_Racial_Brasil_Fase1.pptx` (`--publicar`, 565 slides) e `docs/Datahub_Racial_Brasil_ARVORE.pptx` (448 slides). As imagens saíram idênticas, e nenhum título ficou sem acento nos decks. |
| 5 | `conteudo/CALENDARIO_2027.md` | O cabeçalho lista as pautas superadas (P03, P04, P15, P20, P25), e os títulos de P04 e P15 estão riscados, com remissão ao PAUTAS. |

Verificação: suíte 522 passed (4 partes: 189 + 177 + 70 + 86), lint 0, `indice_desvios --checar` "DESVIOS.md em dia".
As melhorias 4–6 da seção 4 (regras de lint por tipo de erro, inventário e gerador dos documentos secundários) não foram
pedidas: ficam só registradas.

## 9. Melhorias 4–6 aplicadas em 22/12/2026 (sem commit)

Pedido do Felipe: "pode aplicar as melhorias 4 a 6".

| Melhoria | O que foi feito | Arquivos |
|---|---|---|
| 4. Lint por tipo de erro | 5 regras novas: `identificacao_causal`, `efeito_superlativo`, `paralelas_sustentadas`, `data_zero_sem_intervalo` (data só com o intervalo entre parênteses) e `p_nominal_sem_ajuste` (p de DiD, cotas ou efeito sem p ajustado, BH ou "nominal" no parágrafo). Cada uma tem um caso de teste com a frase real dos achados 1–3 e um caso com a forma corrigida, que passa. | `tests/frases_proibidas.toml`, `tests/test_frases_proibidas.py` (12 casos novos) |
| 5. Inventário dos documentos citados | `src/auditoria/inventario_docs.py` lista os 55 documentos citados pelo README e pelo PAUTAS (links e caminhos entre crases) que citam alguma tabela. Para cada um, registra a tabela gerada por último (`gerado_em` do `_meta.json`), a data da última mudança do texto (git) e a situação. `docs/INVENTARIO_DOCS.md` é gerado; o teste confere sem o git, o que cobre o CI com checkout raso, e confere as datas quando há histórico. | `src/auditoria/inventario_docs.py`, `docs/INVENTARIO_DOCS.md`, `tests/test_inventario_docs.py`, `src/reproduzir.py` |
| 6. Números das cotas gerados das tabelas | `src/auditoria/numeros_cotas.py` monta das 4 tabelas `did_cotas_*` os 22 trechos que o `ANALISE_CAUSAL_COTAS.md` cita: Estado, tabelas dos Desenhos A e B, hiato nacional, falhas de pré-tendência, Centro-Oeste, DF e os 6 de 35 com p nominal abaixo de 0,05. O teste exige cada trecho literal no documento; os 22 estão presentes. Um segundo teste mostra que trocar o coeficiente do Centro-Oeste pelo valor de 12/10 faz o teste falhar. Um terceiro proíbe p digitado nas seções de cotas do LIMITACOES e na 1.9 do PLANO. | `src/auditoria/numeros_cotas.py`, `tests/test_numeros_cotas.py`, `src/reproduzir.py` |

**O que as regras novas acharam.** O `docs/PLANO.md` §1.9 ainda repetia as frases de 12/10: "o resultado mais bem
identificado", "tendências paralelas sustentadas" e "Centro-Oeste… efeito mais forte e bem identificado (+5,6%…,
p=0,030)". Corrigido do mesmo jeito que o LIMITACOES: aviso de atualização, números tirados e remissão ao
ANALISE_CAUSAL_COTAS. Também foram trocados o título "Heterogeneidade geográfica na identificação causal" do LIMITACOES e
as 3 menções restantes ao "B4b" no ANALISE_CAUSAL_COTAS (linhas 172, 188 e 231), que agora remetem à G3.

**Limite do inventário.** Ele não teria pegado o achado 1: o LIMITACOES foi editado em outros trechos depois de 13/10,
e por isso aparece "em dia". "Texto revisto" quer dizer "o arquivo mudou", não "os números foram conferidos". O que fecha
o achado 1 é a melhoria 6.

**11 documentos pendentes** (alguma tabela citada foi regenerada depois da última mudança do texto; lista em
`docs/INVENTARIO_DOCS.md`): `auditoria/antes_depois.md`, `auditoria/rodada1.md` e as fichas B3, C1, C5, D3, E7, H1,
H2, S1.4 e S1.5. Ainda não foram conferidas. As fichas C1, C5 e D3 citam tabelas regeneradas em 15/12 (correção do
bootstrap, r25), então são as primeiras a olhar.

Verificação: suíte 541 passed (4 partes: 196 + 189 + 70 + 86), lint 0, `DESVIOS.md` em dia, `INVENTARIO_DOCS.md` em dia.

## 10. Conferência dos 11 documentos pendentes do inventário (22/12/2026, sem commit)

Pedido do Felipe: "pode conferir os 11 documentos pendentes". Método: para cada documento, cada tabela citada foi lida
na versão do último commit do texto (`git show <commit>:data/processed/<tabela>.parquet`) e comparada com a atual,
coluna numérica a coluna numérica. Onde algo mudou, os números citados no texto foram recalculados. Script:
`pend.py` no scratchpad da sessão (não versionado).

| Documento | Resultado |
|---|---|
| Fichas B3, C1, C5, E7, H1, H2, S1.4, S1.5 | **Em dia.** As tabelas citadas estão idênticas. As regenerações de 02/11 a 15/12 só acrescentaram colunas (`cv_razao`, `n_kish`) ou mexeram no 8º decimal (EP da C5, população da B3 e da S1.5). O "pendente" vinha da data de geração, não de valor. |
| `docs/auditoria/antes_depois.md`, `docs/auditoria/rodada1.md` | **Registros datados**, não textos vigentes: "Gerado em 13/10/2026" e "Commit auditado 63563e3". As tabelas mudaram muito desde então (troca de população da Onda 1), mas esses documentos descrevem de propósito o estado daquela data. |
| Ficha **D3** | **Desatualizada, com mudança de leitura (achado 6, maior).** Detalhe abaixo. |

**Achado 6 (maior) — `docs/studies/D3/ficha.md:85`, `:88`, `:90-91`, `:108-109`.** A tabela `d3_segregacao` foi
regenerada em 14/12 (r25, sorteio determinístico, `b5cf5e6`). Isso mudou o valor "aleatório" (média de 20 permutações)
e, com ele, o excesso de segregação:

| Número na ficha | Ficha (tabela de 20/10) | Tabela atual |
|---|---|---|
| D aleatório, grupamento, recente | 0,003 | 0,0038 → 0,004 |
| Excesso de D (CBO-4), recente | 0,177 | 0,1765 → 0,176 |
| Mudança do excesso de D (CBO-4) | −0,007 | −0,0077 → −0,008 |
| IC da mudança (EP somando as variâncias, como na ficha) | −0,015 a +0,001 | −0,0153 a −0,00003 |

A §10 diz "H1 refutada — IC inclui zero". Com a tabela atual, a regra da §8 ("refutada se o IC da mudança do excesso de D
incluir zero ou for positivo") **não dispara**: o IC exclui o zero por 0,00003. A §7 exige D **e** H com IC excluindo
zero para confirmar a H1, e o IC de H (−0,0051 a +0,0014) inclui zero, então a H1 **também não é confirmada**. Pela regra
pré-registrada, a H1 fica **inconclusiva**. A margem é menor que o ruído do próprio sorteio: o D aleatório da CBO-4
recente mudou 0,0006 entre as duas rodadas, e o EP usado na ficha não inclui esse ruído. O resto da ficha (D3.3 e D3.4,
`d3_hiato_dentro_ocupacao`) está idêntico, e o README:191 só cita a D3.3. **Como corrigir é decisão do Felipe**, porque
muda uma leitura de hipótese pré-registrada:

- (a) atualizar os números e trocar a leitura para "inconclusiva pela regra; a margem está dentro do ruído do sorteio";
- (b) além de (a), registrar um Desvio que aumente o número de permutações (ex.: 200) como sensibilidade, para tirar o
  ruído do valor aleatório.

**Melhoria do inventário (proposta, não aplicada):** hoje o inventário não tem como registrar que um documento foi
conferido sem mudar o texto, nem como separar registros datados. As 8 fichas em dia e as 2 notas de auditoria vão
continuar "pendentes". Opções: uma marca `<!-- conferido-contra-tabelas: AAAA-MM-DD -->` no documento, que o inventário
usaria como data de revisão; e uma situação "registro datado" para `docs/auditoria/`.

## 11. Achado 6 (D3) e melhoria do inventário aplicados (22/12/2026, sem commit)

Pedido do Felipe: "siga sua recomendação na D3 e aplique a melhoria do inventário".

**D3, opção (a) + (b).** O Desvio 88 foi escrito no `docs/rumo8/ESTADO.md` antes de rodar a sensibilidade, com a regra de
leitura. `src/auditoria/d3_permutacoes.py` (no roteiro, depois do `bloco_d_estrutura`) refaz o valor aleatório com 200
permutações. Antes, confere que com 20 permutações reproduz exatamente o da tabela principal; a conferência passou.
Resultado: com 200 permutações, a mudança do excesso de D (CBO-4) é −0,007, com IC de −0,015 a +0,001, que **inclui** o
zero. A principal (20 permutações) dá −0,008, com IC de −0,015 a −0,00003, que exclui o zero. As duas versões discordam,
então vale a regra (2): na ficha D3, a H1 passou a "não confirmada; se é refutada depende do sorteio do valor aleatório".
O erro de Monte Carlo do valor aleatório com 200 permutações é de cerca de 0,00007 e não muda o IC na 3ª casa.

Mudanças:
- ficha D3: adendo no topo da §10; tabela e parágrafo da D3.2 com os números atuais e a sensibilidade; leitura da H1;
  §11 "seguem quase tão separadas…; se a separação caiu, foi pouco, no limite do que a amostra distingue"; §12;
- README:195: a mesma frase. A conferência da §10 dizia que o README só citava a D3.3; estava errado, porque o README:195
  também usava a leitura da H1;
- `tests/test_d3_permutacoes.py` (2 testes): a leitura segue a regra do Desvio 88, e os números da D3.2 saem das tabelas;
- `src/utils/catalogo_tabelas.py`: entrada da `d3_segregacao_200perm`.

**Inventário.** A marca `<!-- conferido-contra-tabelas: AAAA-MM-DD (motivo) -->` vale como data de revisão quando é mais
recente que o último commit. O motivo é obrigatório: marca sem motivo não conta, e um teste acusa marca fora do formato.
Documentos de `docs/auditoria/` ficam como "registro datado". As 8 fichas conferidas na §10 receberam a marca. Resultado:
55 documentos, 0 pendentes, 5 registros datados.

**Verificação.** Suíte: 0 falhas, exceto `test_proveniencia::test_nenhum_parquet_gerado_de_arvore_suja`, que é
esperada antes do commit: a `d3_segregacao_200perm` foi gerada com o `src/` ainda sem commit. No commit, como no
Desvio 87: primeiro o código, depois o parquet regerado a partir da árvore limpa, em commit próprio. Lint 0;
`DESVIOS.md` (88 incluído) e `INVENTARIO_DOCS.md` em dia.
