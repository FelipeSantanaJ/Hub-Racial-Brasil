# Revisão independente 3 — 22/12/2026 (tarde)

Revisor: Claude Code (IA), sessão nova, só leitura até o relatório. Commit avaliado: `fa43339` (main, árvore limpa;
fora do git só o `.gz` da pasta descartada da EF4, ignorado). Comparação com a revisão de 17/12 (nota 6,5) e com a de
22/12 de manhã (`revisao_independente_2212.md`, nota 7,2). O sufixo `b` evita sobrescrever o relatório de 22/12.

Entre `3ea62aa` e `fa43339` entraram 5 commits, todos de 22/12: ESTADO (`3ff8855`, `ed0d2f1`), T15 (`aee3abd`, B6 fora
do pipeline), T14 (`a511787`, adendo de método na T4) e T11–T13 (`fa43339`, PAUTAS, `tests/test_numeros_centrais.py` e
T11 "não procede"). As correções dos achados 1–13 de 22/12 estão no próprio `3ea62aa` (26 arquivos).

Fora do escopo: `data/raw`, `.venv`, parquets abertos direto (li só via pandas) e a pasta descartada da EF4.

## 1. Nota

**7,3 / 10** (17/12: 6,5; 22/12: 7,2). Critérios e pesos iguais aos das duas revisões anteriores.

| Critério (peso) | 17/12 | 22/12 | Agora | Por quê |
|---|---|---|---|---|
| Frases públicas seguem a evidência (40%) | 6 | 6,5 | 6,5 | Os documentos citados em 22/12 foram corrigidos. Mas a correção foi feita documento a documento, não por tipo de erro. O `PLANO.md`, que o README apresenta como "plano de projeto e status" e que foi editado no próprio `3ea62aa`, ainda afirma o Chow de 2015/2017/2019 como significativo, "ocupação explica" e a parcela "travada em ~46%" que a T13 riscou na PAUTAS (achado 2). Um slide publicado traz de novo número digitado e errado: 33% do topo 10% contra 30,6% no dado (achado 1). O README diz P77 onde o dado dá 76,5 (achado 4) |
| Método e código fazem o que as fichas dizem (30%) | 7,5 | 7,5 | 7,5 | O adendo da T4 reproduz por outro caminho. A C5 ("a PNADC não é usada para renda indígena em nenhuma peça") segue sem valer em duas fichas, T e T4 (achado 3) |
| Reprodutibilidade e testes (20%) | 6,5 | 8 | 8,5 | 516 testes passam, 24 a mais que em 22/12. Os testes de unidade com resposta conhecida para C1, painel, BFM, IR5 e FR3 são um ganho real. Mas o caminho que produz a faixa da manchete (troca > 0 e IC de Imbens–Manski) continua sem teste (achado 6). 16 dos 18 números conferidos batem |
| Auditabilidade (10%) | 5,5 | 7,5 | 7,5 | `DESVIOS.md` em dia, lint 0, CI verde. Mas o lint não lê títulos e não pega um advérbio entre o sujeito e "explica" (achado 5). O inventário automático de documentos públicos, melhoria 7 de 22/12, não foi feito, e é exatamente o que teria pegado o achado 2 |

Ponderada: 0,4·6,5 + 0,3·7,5 + 0,2·8,5 + 0,1·7,5 = **7,3**.

**O projeto melhorou de verdade?** Só um pouco, e quase todo o ganho está em testes. As 17 recomendações de 22/12 foram
cumpridas ao pé da letra: o que foi apontado foi corrigido. O tipo de erro por trás delas, porém, continua: texto
antigo em documento público que ninguém relê e número digitado em código de gráfico. Os três achados de maior peso
abaixo (1, 2 e 4) são do mesmo tipo do crítico de 22/12. O teto de ~7 na dimensão causal (sem segundo desenho com dado
novo e sem revisor humano) continua valendo e não é cobrado como defeito.

## 2. Achados

Gravidade: **crítico** = número errado publicado, afirmação causal sem sustentação ou resultado não reprodutível;
**maior** = inconsistência entre documentos, desvio não aplicado ou teste que não testa o que diz; **menor** =
redação, referência ou organização. Esforço: P (< 1 h), M (meio dia), G (> 1 dia).

| # | Gravidade | Onde | Evidência | Como verifiquei | Correção sugerida | Esforço |
|---|---|---|---|---|---|---|
| 1 | **crítico** | Deck `Datahub_Racial_Brasil_Fase1.pptx`, slide 482; texto digitado em `src/processing/graficos_extremos.py:157` (desde `63563e3`, 12/10); repetido em `docs/PLANO.md:262` | "Negra é ~56% da população ocupada, mas só **~33%** do topo 10% e ~73% da base 10%." No dado, a Negra é **30,6%** do topo 10% em 2026T2 e não chega a 33% em nenhum ano: o máximo é 31,4% (2023). Os ~73% (73,0) e os ~56% (55,5) batem | Texto do pptx via python-pptx; `extremos_distribuicao_racial.parquet` (escopo `brasil`, `pct_do_extremo`) e a série de 2012 a 2026; `renda.parquet` (`peso_renda`) para a participação | Ler as três parcelas do parquet, como já fazem as legendas de `legendas_outras`; regenerar o deck e corrigir o PLANO | P |
| 2 | maior | `docs/PLANO.md` (linkado em `README.md:11` e `:16` como "plano de projeto e status"; sem aviso de documento histórico) | `:283-285`: tabela de quebra estrutural com "Significativo? **Sim**" para 2017T3, 2019T4 e 2015T1, o que contradiz a B1, a R8.1.3 e o deck ("o Hub não afirma quebra nesses eventos"); é o achado 1 de 22/12 em outro documento. `:197` e `:225`: "ocupação **explica**" e "explica 40,4%" (regra 4). `:299`: "parcela não-explicada **travada em ~46%** há 14 anos", a mesma afirmação que a T13 riscou como superada na P15 da PAUTAS. `:192`: "~76% para ~66%" (vigente: 74,2 → 65,7). `:262`: 33% do topo (achado 1). `:269`, `:276`: público "~45-50%" e desalento "2 a 4 vezes" (README e deck: 42 a 59%, mediana 48; 2 a 3 vezes) | Leitura; `git log` mostra o PLANO editado em `3ea62aa` (só a l. 417) sem mexer nessas seções; comparação com `README.md:153`, `:304` e o slide 543 | Aviso de documento histórico no topo das seções 1.x (como na `ANALISE_FASE1.md`) e correção dos 3 pontos de leitura: Chow, "explica" e "~46%" | P |
| 3 | maior | `docs/studies/T/ficha.md:110-142` e `docs/studies/T4/ficha.md:28`, `:81`, `:88` | As fichas publicam renda **indígena** da PNADC: hiato domiciliar per capita de 105,5% (86,9–124,2), pobreza e razão de chances no topo e na base. A regra C5 (`docs/rumo8/ANEXO_C_criterios_manchete.md:18`) diz "a PNADC não é usada para renda indígena em **nenhuma peça**", e ela disparou (`R8.2.9/ficha.md:80`, `:126`). A T4 foi editada hoje (`a511787`) sem tocar nisso. Em 22/12 a mesma regra tirou o Indígena da tabela de crescimento | `grep` nas fichas; leitura da C5 e da R8.2.9; `t4_decimos_renda_domiciliar.parquet` traz RC Indígena em todos os anos | Decidir com o Felipe: (a) aplicar a C5 também à renda domiciliar (tirar Indígena das §10/§11 da T e da T4), ou (b) registrar num Desvio que a C5 vale só para a renda do trabalho, a única que a R8.2.9 testou, e dizer isso nas duas fichas. Hoje o texto da regra e as fichas se contradizem. Fazer o inventário das outras 62 fichas que citam indígena. **Fato encontrado depois (ver §8):** a regra operacional da C5, fixada em 25/11 (`docs/auditoria/r8_f8_c5_graficos_desenho.md:10-15`, Desvio 72 a), já inclui renda domiciliar, pobreza e décimos, e `src/processing/c5_graficos.py` tira o Indígena dos gráficos de T1, T2, T4 e A5. Quem está fora da regra são só os textos das fichas T e T4 | P (decisão) + M (inventário) |
| 4 | maior | `README.md:317-319`; `docs/ANALISE_FASE1.md:396-397`; deck slide 565 | (a) O README diz "P77 da distribuição de Negra", mas o valor é 76,49: o deck, que lê `legendas_outras`, diz P76 (número digitado e divergente). (b) O P58 e o P76 dependem da convenção de empate: `percentil_ponderado_de_valor` usa "≤" (`src/utils/pnadc_core.py:368`), e em 2026T2, o trimestre-base do deflator, os R$ 3.000 nominais são exatamente R$ 3.000 reais, então toda a massa empatada entra. Em 2026T1 os mesmos R$ 3.000 dão P49,8 e P70,1. R$ 3.000 é a própria **mediana** dos brancos (slide 563), mas o README diz "pouco acima da mediana". É o mesmo problema que o Hub já trata com cuidado no topo 10% (`README.md:283-286`) | `percentil_de_valor_racial.parquet` (2025T4 a 2026T2); leitura da função; `L['fq_p50_branca']` = R$ 3.000 | Ler P e o texto do gerador; dizer que R$ 3.000 é a mediana dos brancos e dar o percentil com a convenção do ponto médio, ou a faixa "<" a "≤" | P |
| 5 | maior | `tests/frases_proibidas.toml:162`; `src/auditoria/r8_f8_lint.py` (`paragrafos_md`, l. 112-131) | A regra `mediadora_explica`, criada em 22/12, não pega "Ocupação sozinha **já** explica 32,5% do hiato" (`docs/ANALISE_RACA_GENERO.md:37-38`, no corpo, abaixo do aviso). O lint também não lê **títulos**: "### 1.4 … ocupação explica, ou é cor da pele?" (`PLANO.md:197`) passa | Arquivo de teste no scratchpad passado a `lint_md`: só as duas frases sem advérbio e fora de título geraram ocorrência | Admitir até 2 palavras entre o sujeito e "explica" (`(\s+\w+){0,2}`); passar títulos pelas regras (sem isenção de seção); casos de teste com as duas frases | P |
| 6 | maior | `tests/test_numeros_centrais.py:71-76`; `src/auditoria/r8_f2_c1.py:121-165` | O docstring diz testar a "faixa da manchete". O teste chama `limites_2026` só com `grade_t = [0]` e uma seleção-stub, o caso em que a troca não faz nada. O que produz o 8,1 a 12,5 e o IC 3,1 a 17,4 não tem teste com resposta conhecida: a grade com t > 0 e ρ, a troca de lado L/U (`_dict_cf`) e a montagem do IC com `c_imbens_manski` (l. 165). `test_tabela_crescimento.py:21-27` confere `resumo()` contra o mesmo CSV que ele lê (tautológico), e os números digitados em `PLANO.md:417` (83 / 64 / 34 / 81) não são testados (conferi à mão: batem) | Leitura dos testes e do código; `grep` de `limites_2026` e `_dict_cf` em `tests/` | Caso sintético com t = 1 e 2 seleções, com o mínimo e o máximo calculados à mão, e um teste do IC final contra uma conta fechada; teste que leia o parágrafo do PLANO e compare com `resumo()` | M |
| 7 | menor | `README.md:92-94` × `README.md:158-160` | O mesmo cenário ("ganha como a média das pessoas brancas", troca de 3 p.p.) dá "pontual 1,7" na l. 93 e "2,1" na l. 159. Os dois estão certos: 1,7 é o limite da C1 com a renda ausente (`origem_t3`) e 2,1 é só a troca (`r8_f2_limites_troca_selecao.csv`, t = 3: 2,115). Mas a l. 93 não diz que inclui a renda ausente | Gerador `faseR_numeros_readme.py:170-171`; CSV | Na l. 93: "com a renda ausente entre P10 e P90, o limite…" | P |
| 8 | menor | Deck slide 520; `src/processing/graficos_aprofundamentos.py:315` | "dentro de ~1-3 p.p." é digitado: a informalidade do pipeline fica 3,3 a 3,7 p.p. abaixo da do IBGE (Branca 29,4 × 32,7; Parda 43,4 × 47,0). A frase "O hiato de renda Branca vs. Preta em 2021 dá ~70% no nosso pipeline (Branca vs. Negra combinada)" se contradiz e não diz de onde vem o "~70%" (média de 2021 de Branca × Negra: 67,9) | Recálculo com as funções do próprio script (`media_ponderada_celulas`, 4 trimestres de 2021) | "até ~4 p.p.; a informalidade do IBGE é mais ampla"; ler o hiato do parquet e comparar Branca × Preta com Branca × Preta | P |
| 9 | menor | `src/processing/apresentacao_final.py:100` | "31,4% × 24,9% (D2)" segue digitado na legenda (resto dos achados 13 de 22/12 e 19 de 17/12) | `grep` | Ler da saída da D2 em `legendas_outras` | P |
| 10 | menor | `README.md:321-323` (antes da correção) | "4 dos 6 percentis P10/P50/P90… caem em valores redondos (R$ 1.500, 2.000, 5.000, 10.000); nesses pontos o erro-padrão… é zero": são **5** valores redondos (a mediana Branca, R$ 3.000, também é redondo), e **4** têm EP zero (todas as 200 réplicas iguais). A mediana Branca tem 191 de 200 réplicas iguais e EP 18,8. A frase juntava as duas coisas | `faseR_replicados.csv` (2026T2, P10/P50/P90) | Separar "valor redondo" de "EP zero", com os dois números lidos do gerador | P |

**Sem achado novo** em: README (afora os achados 4 e 7), §11 da IR3, C4, B5 e T4 (adendo), PAUTAS (T13) e os decks
quanto à C5. Os números indígenas de carteira, alfabetização e desalento nos slides 540-543 não são renda; a C5 não
se aplica.

## 3. O que melhorou desde 22/12 (manhã)

- **Todos os 17 achados foram tratados**: 15 resolvidos, mais 2 parciais (3 e 15, ver Apêndice) e o 14, que não
  procede. A tabela de crescimento sem Indígena reproduz por outro caminho: 83 / 64 / 34 / 81. A ressalva do IR3 está
  na §11, e a galeria `ANALISE_FASE1.md` tem aviso de documento histórico.
- **Testes de unidade com resposta conhecida** (T12): massas de Manski, conservação da renda no contrafactual do painel,
  `DistIR` contra Pareto exata, a `Mistura` do IR5 e a regra da RAIS. É o primeiro teste do BFM. A suíte passou de 492
  para 516.
- **T4 §10**: o adendo de método reproduz (razão 1,078, IC 0,993 a 1,170, z = 1,80, p = 0,073, calculado por mim das
  RC com IC do parquet).
- **B6 fora do pipeline**: a projeção de paridade não tem mais imagem nem código.
- **PAUTAS**: as pautas superadas estão riscadas e apontam para a ficha vigente.

## 4. As 10 melhorias de maior retorno (em ordem)

1. **Ler do parquet as parcelas do slide 482** e corrigir o "33%" no PLANO (achado 1). P.
2. **Inventário automático dos documentos públicos** (melhoria 7 de 22/12, não feita): um teste que liste todo `.md`
   em `docs/` e `conteudo/` fora das fichas e exija, nos que forem históricos, um aviso no topo. Teria pegado o achado 2
   e é o que impede que a mesma correção falte num terceiro documento. M.
3. **Aviso histórico e as 3 correções de leitura no `PLANO.md`** (achado 2). P.
4. **Decidir o escopo da C5** (renda do trabalho ou toda renda) e aplicar em T e T4 (achado 3). P + M.
5. **P77 → leitura do gerador, e a convenção de empate no R$ 3.000** (achado 4). P.
6. **Lint: títulos e advérbio antes de "explica"** (achado 5). P.
7. **Teste da faixa da manchete com troca > 0 e do IC de Imbens–Manski** (achado 6). É o maior risco técnico que
   sobra no número mais citado do projeto. M.
8. **Lint de literais numéricos em strings de `graficos_*.py` e `apresentacao_*.py`**: acusar `\d+(,\d+)?\s?%` em
   string de legenda que não venha de `L[...]`, `N[...]` ou `O[...]`. Os achados 1, 8 e 9 e os de 17/12 e 22/12 são
   todos desse tipo. P–M.
9. **Precisão de escala no README** (achado 7) e textos da validação contra o IBGE (achado 8). P.
10. **Revisor humano (passo 7)**: segue o maior ganho possível e não depende de dado. Os ganhos que dependem de dado
    novo (G3/LAI, Censo controlado, RAIS identificada) estão em `docs/rumo8/FASE_P2_pedidos_restritos.md`: **depende de
    acesso**.

## 5. Números conferidos (F3)

18 números (ou grupos), escolhidos de propósito fora dos 17 de 22/12 e dos 92 que o gerador testa, mais os que
mudaram em 22/12. Recalculei cada um a partir do parquet ou do CSV de saída.

| # | Número publicado | Onde | Saída | Resultado |
|---|---|---|---|---|
| 1 | Troca 0–3 p.p.: 8,6 a 9,9; 2,1 a 8,6 | README:158-160 | `r8_f2_limites_troca_selecao.csv` | 9,900 / 2,115 ✓ |
| 2 | 6,1 p.p.; 10,7; −5,9 | README:50-51 | idem (`t medido`) | 6,053 / 10,665 / −5,919 ✓ |
| 3 | Deflator nacional 8,1 e 13,4 | README:98-99 | `faseR_f1_deflator.csv` | 8,070 / 13,391 ✓ |
| 4 | RAIS 44,8 → 47,2; 29–33% sem raça; "de 2,4 a 7,2" nas 3 especificações | README:146-148 | `faseR_f3_rais.csv` | 44,79 / 47,16; 29,1 / 33,4; −δ = 2,37 / 7,18 / 2,50 ✓ |
| 5 | PNADC 2,9 (IC −2,6 a 8,4) | README:146 | idem | 2,90 ± 1,96·2,789 = −2,56 a 8,37 ✓ |
| 6 | Preta 14,1 e Parda 13,9 (2021) | README:150 | `r8_f2_preta_parda.csv` | 14,14 / 13,88 ✓ |
| 7 | Parda 10,7 (5,2 a 16,2); Preta −0,2 (−8,0 a 7,5) | README:151-152 | idem | 10,70 (5,21–16,18); −0,23 (−7,98–7,51) ✓ |
| 8 | Censo × PNADC 3,3 p.p.; ≤ 1,1 até R$ 50 mil | README:244-245 | `r8_f3_i1_cortes.csv` | 3,32; máx. \|dif\| 1,10 (R$ 10 mil) ✓ |
| 9 | D4.4: +30% no município, +70% e 0,28 nas capitais | README:254-255; deck 27 | `d44_segregacao_residencial.parquet` | 29,8; 69,98; 0,282 ✓ |
| 10 | Setor público 42–59 (mediana 48); privado 54–67 (60) | README:304-305 | `hiato_setor_publico_privado.parquet` | 41,7–58,5 (48,1); 54,48–66,7 (60,2) ✓ |
| 11 | S1.3: 24% a 136% | README:123 | `s13_limites_hiato.parquet` (S-c, 2025T3–2026T2) | 24,3 / 135,9 ✓ |
| 12 | Theil 7,0% | README:307; deck 558 | `theil_racial.parquet` | 6,96 ✓ |
| 13 | T4: razão 1,08 (0,99 a 1,17), z = 1,80, p = 0,07 | T4 §10:103; README:126 | `t4_decimos_renda_domiciliar.parquet` (RC e IC de 2012 e 2025, EP em log por amostras independentes) | 1,078 (0,993–1,170), z 1,80, p 0,073 ✓ |
| 14 | Tabela de crescimento: 83 / 64 / 34 sem dado / 81 | deck 508; PLANO:417 | `tabela_crescimento_renda.csv`, recontado pelas colunas de crescimento e de hiato em R$ | 83/64/34 pelo rótulo; 82/63 pela comparação das colunas arredondadas (2 empates de arredondamento); 81 ✓ |
| 15 | C1: mulheres negras 47% dos homens brancos | README:166 | `renda.parquet` (células 18+, média ponderada por `peso_renda`) | 2.483 / 5.238 = 0,474 ✓ |
| 16 | **R$ 3.000 = P58 (Branca) e P77 (Negra)** | README:318 | `percentil_de_valor_racial.parquet` | 57,8 / **76,5** ✗ (P76; achado 4) |
| 17 | **Negra ~33% do topo 10%**, ~73% da base, ~56% dos ocupados | Deck 482; PLANO:262 | `extremos_distribuicao_racial.parquet`; `renda.parquet` | **30,6** ✗; 73,0 ✓; 55,5 com Indígena no denominador, 55,7 sem ele (C5) ✓ (achado 1) |
| 18 | Validação contra o IBGE "dentro de ~1-3 p.p." | Deck 520 | funções do script, 2021 | desocupação −0,4 a −1,2; informalidade −3,3 a −3,7 (achado 8) |

## 6. Engenharia (F4)

- **Suíte em 4 partes paralelas**: 187 + 175 + 68 + 86 = **516 passed**, 0 falhas, 0 skipped (o golden com microdado
  roda nesta máquina). A suíte não deixou arquivo na árvore.
- **Lint** (`python -m src.auditoria.r8_f8_lint --resumo`): 0 ocorrências, saída 0. Buracos: achado 5.
- **`python -m src.auditoria.indice_desvios --checar`**: "DESVIOS.md em dia".
- **CI da main**: as 3 últimas runs (`fa43339`, `a511787`, `aee3abd`) com sucesso.
- **Os testes novos testam o que dizem?**
  - `test_numeros_centrais.py`: sim para o que cobre, com contas fechadas conferíveis à mão (massas de Manski, Pareto
    exata no GPI, conservação da renda). Não, para a "faixa da manchete": só o caso t = 0 (achado 6). O teste da
    interpolação linear do BFM aceita qualquer média entre o valor exato e 1,2 vez ele: documenta o viés, mas não o
    fixa. `_soma_liquida` testa o ponto, mas do EP só `ep >= 0`.
  - `test_tabela_crescimento.py`: o 1º teste (sem colunas de Indígena) é útil. O 2º confere `resumo()` contra o mesmo
    CSV de onde ele lê (tautológico). O 3º só procura a ausência de 4 strings antigas e não pegaria um número digitado
    novo.
- **O que ainda não tem teste de unidade**: o caminho da faixa C1 com troca > 0 e o IC de Imbens–Manski; a correção BFM
  aplicada ao hiato (o teste cobre a `DistIR`, não `combinado` → hiato corrigido contra um caso fechado); o EP da soma
  líquida do painel; os textos de legenda digitados em `graficos_*.py` (achados 1 e 8), que nenhum teste lê.

## 7. O que ficou sem verificar e por quê

- **Microdado** (`data/raw`): excluído pela regra. Os recálculos partem de tabelas intermediárias, por outro caminho.
- **`python -m src.reproduzir --executar`**: não rodei (~15 GB, horas).
- **Imagens**: não conferi os 621 PNG; só o texto dos dois decks (565 e 448 slides).
- **Os números do IBGE** "Desigualdades Sociais por Cor ou Raça" (slide 520): fonte externa, não consultada.
- **Fichas**: li a T, a T4, a IR3, a C4, a D4.4 e a R8.2.9 no que importava para os achados; nas outras, só `grep`.
  O inventário da C5 nas 64 fichas que citam indígena fica como parte da correção 3.
- **Dado restrito** (G3/LAI, Censo controlado, RAIS identificada): **depende de acesso**, ver
  `docs/rumo8/FASE_P2_pedidos_restritos.md`.

## Apêndice — Situação dos achados de 22/12 e das tarefas T11–T15

| # | Situação | Evidência (em `fa43339`) |
|---|---|---|
| 1 | resolvido | `ANALISE_FASE1.md:3-9` (aviso) e parágrafo do Chow; mas o mesmo erro está no `PLANO.md:283-285` (achado 2) |
| 2 | resolvido | "explica" fora de `ANALISE_FASE1.md` e `LIMITACOES_E_METODOLOGIA.md:412-414` |
| 3 | **parcial** | `theil_so_pct` corrigido; `mediadora_explica` deixa passar advérbio e título (achado 5) |
| 4 | resolvido | Script, CSV e xlsx sem Indígena; slide lê `resumo()`; números reproduzem (F3 #14). Resta o teste tautológico (achado 6) |
| 5 | resolvido (aviso) | Aviso no topo de `ANALISE_RACA_GENERO.md`; o corpo segue com a leitura antiga, coberta pelo aviso |
| 6, 11 | resolvido | `IR3/ficha.md:94`, `:101-102` |
| 7 | resolvido | `apresentacao_arvore.py:136-138`; texto dos dois pptx sem "Indígena via 2 heatmaps" |
| 8 | resolvido | `README.md:156` |
| 9 | resolvido | `README.md:153` |
| 10 | resolvido | `C4/ficha.md:105` |
| 12 | resolvido | `apresentacao_final.py:36` arredonda |
| 13 | resolvido | "≈16%" e "10%" lidos de `r8_f3_d1_escalas.csv`; B6 fora (T15). Resta o "31,4% × 24,9%" (achado 9) |
| 14 | não procede | Rótulo pré-registrado (EF6 §10); mantido |
| 15 | **parcial** | T12 cobre C1 (t = 0), painel, `DistIR`, IR5 e FR3; falta a faixa com troca e o IC (achado 6) |
| 16 | resolvido | `conteudo/PAUTAS.md:31-34`, `:46`, `:75` riscadas; mas a P15 superada reaparece em `PLANO.md:299` (achado 2) |
| 17 | resolvido | `T4/ficha.md:103` (adendo reproduz, F3 #13) |
| T11 | concluída (sem mudança) | — |
| T12 | concluída, com lacuna | achado 6 |
| T13 | concluída | ver 16 |
| T14 | concluída | ver 17 |
| T15 | concluída | `graficos_onda2.py:131`; imagem apagada; README 621 imagens |

## 8. Correções aplicadas em 22/12/2026 (sem commit)

O Felipe pediu para aplicar as correções e decidiu que "a C5 vale só para renda do trabalho". Ao aplicar, encontrei que
a regra operacional da C5, fixada em 25/11 (`r8_f8_c5_graficos_desenho.md:10-15`, Desvio 72 a), **já** define renda
indígena da PNADC como qualquer estimativa de renda, inclusive domiciliar per capita, pobreza e décimos. Por isso os
gráficos de T1, T2, T4 e A5 já saem sem Indígena (`c5_graficos.TABELAS`). A decisão "só renda do trabalho" reverteria
um critério fixado antes, e eu a apresentei sem conhecer esse fato. **O achado 3 não foi aplicado**: espera nova
decisão do Felipe.

| Achado | O que mudou |
|---|---|
| 1 | `graficos_extremos._legenda_dist_brasil`: as parcelas saem de `extremos_distribuicao_racial` e de `renda.parquet` (~56% / ~31% / ~73%; o Indígena sai do denominador pela C5); manifesto e deck regenerados; `PLANO.md:262` corrigido |
| 2 | `PLANO.md`: aviso de registro histórico no topo da Etapa 1, com as leituras vigentes; título da 1.4 sem "explica"; "associada a 40,4%"; o "U" sem piso pegajoso nem teto de vidro; tabela do Chow marcada como superada (R8.1.3, B1); "~46%" e a projeção de ~2104 riscados; validação contra o IBGE com as distâncias reais |
| 4 | README: R$ 3.000 é a mediana dos brancos, e ganham até esse valor 58% deles e 76% dos negros, com a convenção de empate dita (números do gerador: `pv3000_branca`, `pv3000_negra`, com `assert` de que R$ 3.000 é a mediana); `ANALISE_FASE1.md:396-398` e o slide 565 no mesmo sentido |
| 5 | Lint lê títulos (`paragrafos_md`) e `mediadora_explica` aceita até 2 palavras e espaços entre o sujeito e o verbo. Pegou 2 casos reais: `ANALISE_RACA_GENERO.md:37` (trocado para "fica associada a", como também o "explicado por" da l. 33) e o título do Bloco D do `PLANO_DE_ANALISE.md` (plano pré-registrado: `lint-ok` com o motivo). 2 casos novos em `test_frases_proibidas.py` |
| 6 | `test_numeros_centrais.py`: `limites_2026` na grade com t > 0 e duas seleções, contra o contrafactual reescrito no teste; `avalia` com réplicas sem variância (IC = [D_L, D_U]) e com variância (IC contém a faixa, c entre 1,645 e 1,96). `test_tabela_crescimento.py`: recontagem independente pelas colunas numéricas e teste do parágrafo do PLANO contra `resumo()` |
| 7 | README: o cenário adverso diz que inclui a renda ausente entre P10 e P90; teste novo |
| 8 | Legenda da validação contra o IBGE lida do próprio gráfico (desocupação até 1,2 p.p.; informalidade 3,3 a 3,7 p.p. abaixo); a frase do hiato Branca × Preta saiu |
| 9 | `legendas_outras`: `d2_sobreq_negra` / `d2_sobreq_branca` de `d2_sobrequalificacao` (31,4 / 24,9, iguais aos antigos) |
| 10 | README: "5 dos 6… caem em valores redondos (…, 3.000, …), e em 4 dos 6… todas as réplicas do IBGE dão o mesmo valor"; `quantis_redondos` no gerador e teste |

Deck publicado regenerado (`VERSAO` v10, 565 slides). O texto do pptx mudou só nos slides 482, 520 e 565; o 561 ficou
igual. As imagens regeneradas por `graficos_extremos` e `graficos_aprofundamentos` são idênticas byte a byte; no
manifesto mudaram só as 2 legendas.

**Verificação depois das mudanças:** a primeira rodada da suíte teve 1 falha (`test_c5_graficos`: a participação no
slide 482 lia `renda.parquet` sem passar pela C5). Passei a leitura por `c5.ler("renda")`, o que tira o Indígena do
denominador (55,5% → 55,7%, "~56%"), e regenerei o manifesto e o deck. Suíte em 4 partes: **522 passed**, 0 falhas.
Lint saída 0; `indice_desvios --checar` em dia. Nada commitado.

## 9. Achado 3 (C5) aplicado em 22/12/2026 (sem commit)

Felipe: "siga sua recomendação", isto é, a C5 vale para toda renda medida na PNADC, como na regra operacional de 25/11
(Desvio 72 a), e os textos saem sem renda indígena da PNADC. Nenhum Desvio novo: a regra não muda, só os textos que
não a seguiam.

**Inventário** (script no scratchpad: §10–§12 de todas as fichas, linhas com "Indígena", número e termo de renda): 12
fichas. **Fora da C5:** I1 e R8.2.9 (o teste que disparou a C5; o Censo é a referência); H3.4 e R8.3.6 (POF, não
PNADC); R8.1.1 e R8.3.8 (método: razão de EP e contagem de supressão); C5 (% de domésticas, não renda; renda indígena
já não publicada). **Corrigidas (5):**

| Ficha | O que saiu da §10/§11 |
|---|---|
| T | Hiato domiciliar per capita indígena (T1), chefes indígenas, pobreza indígena (¼ e ½ SM, US$ 3,00/4,20/8,30) e a coluna Indígena das fontes de renda (T3) |
| T4 | Razão de chances indígena no topo e na base e o índice de representação indígena |
| A | Hiato Branca × Indígena (A2), RC indígena no topo (A5), dominância contra a Indígena (A6) |
| B1 | Série Branca × Indígena (tabela de inclinações e R6) e a frase indígena da "Redação vigente" da §11 (o texto-base, já marcado como registro, e a proibição da §12 ficam) |
| D1 | Decomposição Branca × Indígena (bruto, E8, blocos, H1, sensibilidade de omitidas) |

Cada uma ganhou um adendo no topo da §10 que aponta a C5, o Desvio 72 a e o commit com os valores antigos (`fa43339`);
o desenho (§1–§9) fica como pré-registrado. O README já dizia "a renda indígena vem só do Censo 2022" e não muda.
`DESVIOS.md` regenerado (linhas das fichas mudaram). Suíte em 4 partes: **522 passed**; lint 0; `--checar` em dia.
