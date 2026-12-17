# Revisão independente — 17/12/2026

Revisor: Claude Code (IA), em sessão nova, só leitura. Commit avaliado: `edb349c` (main). Ordem de leitura: README,
`src/reproduzir.py`, testes e CI (Fase 1); fichas e scripts de uma amostra (Fase 2); §11 e README contra os CSVs de
`docs/auditoria` e o deck publicado (Fase 3). Só na Fase 4 li `docs/rumo8/ESTADO.md`, os pareceres A e B e o
`faseR2_r24.md`. Não li parquets, `data/raw` (exceto `pnadc_zips.csv`, versionado) nem a pasta descartada da EF4.

**Amostra revisada a fundo:** R8.2.0, R8.2.4, R8.2.10, B1, B5, D1, G1, I1, EF6, FR3, IR1 e IR5, com os scripts
`r8_f2_c1.py`, `r8_f2_painel.hiato_cf`, `bloco_s.c_imbens_manski`, `bloco_a.multiplicadores_rao_wu`,
`apresentacao_final.py` e `extrator_pnadc.py`. As 102 fichas passaram por uma checagem automática de estrutura. Um
recorte em §11 de outras 12 fichas (D2, B3, B4, E7, T4, D5, H4.2, H3.4, D4.4, E3, C1, R8.2.3).

**Suíte:** `pytest -q` → 417 passed, 10 avisos (divisão por zero em `src/processing/bloco_t.py:216`), 15 min. Aqui o
golden com microdado real rodou, porque `data/raw` existe nesta máquina; no CI ele é pulado.

## 1. Resumo

**Nota: 6,5 / 10.** Critério e pesos: (i) **as frases públicas seguem a evidência** (README, deck e §11; 40%): 6;
(ii) **método e código** fazem o que as fichas dizem (30%): 7,5; (iii) **reprodutibilidade e testes** (20%): 6,5;
(iv) **auditabilidade** das fichas e dos desvios (10%): 5,5.

O núcleo está sólido. A manchete reproduz, tem um segundo cálculo independente que bate a 4e-12, e os critérios
fixados antes são respeitados mesmo quando contrariam a tese (I1 refutado, G1 não identificado, RAIS subindo). O que
puxa a nota para baixo é o texto público. O deck publicado ainda traz frases que as fichas retiraram. O README cita a
soma das trocas do painel como deslocamento de pessoas, o que a R8.2.4 proíbe. Duas sensibilidades aparecem como
número principal (Medicina e topo 10%). E o IC da B5, citado no README, não recebeu a correção do erro amostral entre
trimestres que a Fase R aplicou à B1. Nenhum desses achados muda a manchete medida. Vários mudam o que um leitor
entende dela.

## 2. Achados

Gravidade: **bloqueante** = o texto público afirma algo que a evidência do repositório contradiz; **importante** = a
afirmação é mais forte que a evidência ou o artefato publicado diverge do aprovado; **menor** = clareza, consistência
ou higiene.

| # | Gravidade | Arquivo:linha | Problema | Evidência | Sugestão |
|---|---|---|---|---|---|
| 1 | bloqueante | `docs/Datahub_Racial_Brasil_Fase1.pptx` slides 5, 513 e 526; `src/processing/apresentacao_final.py:41`, `:102` | O deck publicado contradiz as §11 vigentes: "queda gradual de cerca de um ano", "De 2012 a 2020 ficou estável", "~64%" e "D1: 0,094 lp, frágil a omitidas" | A B1 retirou "estável" no adendo F1 (27/11) e "queda gradual" no adendo R2.1 (28/11). A D1 invalida a D1.4 como sensibilidade a omitidas. O pptx é de 06/12, e o ESTADO registra trocas de texto "sem regenerar o deck" | Regenerar o deck com as §11 atuais, ou marcá-lo como desatualizado no README até regenerar. Testar as frases do deck contra o lint e contra `faseR_numeros_readme` |
| 2 | importante | pptx slides 6 e 513; `apresentacao_final.py:103`; `src/processing/graficos_onda2.py:148` | A projeção de paridade "zero por volta de 2110 (2079–2231)" segue publicada | Ela supõe uma tendência linear 2012–26 que a B1 (adendo F1) não detecta. O README:149 diz que "não há data da igualdade". O rótulo "−0,8 p.p./ano" está digitado à mão no gráfico | Tirar o slide e o gráfico ou trocá-los pela frase do README. Se ficar, o rótulo deve vir do parquet |
| 3 | importante | `README.md:48` (quadro da leitura principal); `tests/test_readme_faseR.py:89` | "6,1 p.p. das pessoas ocupadas **mudaram de branca para negra**" | A §11 da R8.2.4 (linha 112) diz que a soma "não pode ser citada como deslocamento da população", e a §12 (linha 116) proíbe "as pessoas mudaram de raça". A própria ficha mostra que, em adultos, 6,78 dos 6,91 p.p. acumulam até 2019 e que o sinal se inverte para Preta. A linha 52 do README desmente a 48, e o teste trava a frase | Trocar por "com uma troca de 6,1 p.p. (soma das trocas no painel, que não mede deslocamento)" e ajustar o teste |
| 4 | importante | `docs/studies/B5/ficha.md` §5 e §11; `README.md:151` | O IC da B5 (+1,6 p.p. por ponto de desocupação, IC 1,1 a 2,1) usa só EWC sobre a série. Não inclui o erro amostral que se repete entre trimestres | A Fase R mediu esse erro na B1: o EP da inclinação é 4,2× (2012–20) e 3,4× (2021–26) o da EWC. A B5 não tem adendo. A desocupação também é estimada pela mesma amostra (erro na variável explicativa) | Refazer a B5 com Σ de desenho (o mesmo caminho da `faseR_f1_tendencia`), ou tirar o IC do README até lá |
| 5 | importante | `docs/studies/B5/ficha.md` §7–§11 | Em P4, o hiato conta os não ocupados com zero, então depende **por construção** da taxa de ocupação de cada grupo. A associação com a desocupação é, em parte, mecânica | Nenhuma menção na ficha (grep "construção", "mecânic", "zero": nada) | Declarar na §9 e na §11. Separar o canal de ocupação (S1.4) do canal de renda dentro de P1, onde o coeficiente é +0,60 e não passa no critério |
| 6 | importante | `README.md:42` e `:135`; `docs/studies/B1/ficha.md:157` | "A queda medida **se concentra** entre 2020T4 e 2021T4" | O IC da data da mudança vai de 2016T1 a 2021T4 (envelope do D80). O dado não detecta tendência menor que 1,18 p.p./ano em 2012–2020, ou seja, até ~10 p.p. acumulados em 9 anos, o mesmo tamanho da queda toda | Dizer que a mudança de patamar existe, que a data mais provável é 2021T2, que o IC volta a 2016 e que uma queda gradual desde ~2016 não é excluída |
| 7 | importante | `README.md:222`; `docs/studies/EF6/ficha.md:126-127`, `:214` | Medicina "cerca da metade" (0,50) vem da definição marcada como **sensibilidade** (CINE 0912). A definição chamada de principal dá 0,68 | O README diz literalmente "pelo nome do curso, **a definição principal**, a razão é 0,68". A escolha da CINE é defensável (o nome pega Biomedicina) e foi recomendada na decisão 71 do ESTADO, mas a ficha não foi atualizada | Formalizar a troca como desvio na EF6 (a CINE passa a principal, com o motivo) e tirar "definição principal" do 0,68 |
| 8 | importante | `README.md:374-376`; `data/raw/pnadc_zips.csv`; `src/ingestion/extrator_pnadc.py:212-218` | "O extrator confere o nome e o SHA-256 de cada zip" | 56 dos 58 trimestres estão sem SHA-256 no registro. Com o campo vazio, o código aceita e grava o hash do primeiro download (`:217`): é confiança no primeiro uso, não conferência | Dizer "confere o SHA-256 quando registrado (2 de 58); nos demais, registra no próximo download" |
| 9 | importante | `docs/studies/IR1/ficha.md` §10 (linha ~160) e §11 | O hiato corrigido (107% a 141%) é publicado com uma divergência de ~20 p.p. não explicada em relação à Fazenda (IR1 128% × SPE ~108% em 2023) | A ficha diz "provavelmente vem de baixo da junção [HIPÓTESE]". A validação (ii) foi trocada antes de rodar (Desvio IR1-4) e passou em médias e composição, não no hiato | Manter a §11, mas pôr a divergência no começo da frase, não só na ressalva. Abrir uma tarefa para localizar a diferença (média dos negros abaixo da junção) |
| 10 | importante | `README.md:91`; `docs/studies/R8.2.0/ficha.md:173` | "O limite inferior da queda fica entre −1,6 e 1,7 p.p., **e a queda deixa de ser afirmável**" | Esses números são limites **pontuais** (`r8_f2_c1.csv`, D_L dos cenários (c) e (e) t=3). Em (e) o pontual é +1,7 e, sem IC, o degrau é "par de contexto". Só com IC (LI −3,6) vira "não afirmável". Em (c) não há IC | "Nesses cenários, o limite inferior com IC fica abaixo de zero (−3,6 em (e); (c) só tem limite pontual, −1,6)" |
| 11 | importante | `README.md:165`, `:175`, `:190`; pptx slide 545 (`apresentacao_final.py:64`) | Linguagem causal sobre achados de associação: título "**Por que** a diferença existe?"; "essas características são, em boa parte, **resultado** de desigualdades anteriores"; "a **barreira** à formalidade persiste" (indígenas); "Negra e Indígena **desistem** de procurar emprego" | A D1, a D5 e o desalento são descritivos ou condicionais. A frase sobre "desigualdades anteriores" não tem estudo no repositório (é premissa) | "O que se associa à diferença? (Onda 3)"; "são, segundo a literatura, em parte resultado de…" (premissa declarada); "a diferença condicional na formalidade persiste"; "estão mais em desalento" |
| 12 | menor | `README.md:275`; `apresentacao_final.py:69` | O topo 10% "saltou de 37% para 61%" abre a frase com o número **não comparável**. O comparável (57%) vem depois | O próprio README diz que 61% reparte o peso empatado no limiar de R$ 5.000 | Abrir com "de 37% para 57% (mesma regra nos dois anos)" e deixar 61% como nota |
| 13 | menor | `README.md:121`; `docs/studies/T4/ficha.md` §11 | "Cerca de um quarto da **chance**" usa uma razão de chances (0,27) como se fosse razão de probabilidades. "Sem mudança desde 2012" (0,26 → 0,27) vem sem IC | No A5, as duas medidas quase coincidem (0,32 × 0,35). No T4 não foi verificado | Dizer "razão de chances" ou usar a razão de probabilidades. Dar o IC da mudança |
| 14 | menor | `docs/studies/B1/ficha.md:150-157`; `README.md:96`, `:131`, `:146` | Três números para a queda de 2021: "~10 p.p." (texto-base da §11 da B1, com "~64%"), "~12 p.p." (README) e 13,9/13,4 (Fase R, janela 2020T3–2021T4). A §11 da B1 tem três redações empilhadas | 75 − 63 = 12. O texto-base da B1 ficou com 10 e 64% | Reescrever a §11 da B1 com uma redação vigente só (adendos como histórico) e dizer a janela de cada número |
| 15 | menor | `README.md:5`; `docs/studies/R8.2.0/ficha.md:44` | A abertura promete comparar negros, brancos e **indígenas** "(Amarela sempre explicitada, nunca descartada)" | A renda indígena saiu da PNADC (só Censo, por UF). Amarela e Ignorado ficam fora da manchete | Ajustar a abertura ao que é publicado |
| 16 | menor | 45 fichas (Ondas 1–4, R8.1.1, R8.1.6, R8.2.11, entre outras); 36 sem §14 | Não há registro de aprovação na §11 nem uma §14 de desvios. Os desvios numerados (1–85, IR*-n) ficam espalhados pelas fichas e pelo ESTADO, sem índice | Checagem automática das 102 fichas | Gerar um índice de desvios (id, ficha, data, decisão, aplicado onde) por script, com teste |
| 17 | menor | 11 fichas: A, D8, F, S0, T, G2, G3, G5, IR2, IR3, IR4 | Não declaram que as seções 1–9 foram escritas antes dos resultados (o "O que é validado" do README não as lista) | Checagem automática (busca por "antes de rodar" e variantes no cabeçalho) | Declarar caso a caso, como já foi feito para F1/F2/FR3/R2.1/R2.2/D80 |
| 18 | menor | 130 marcas "a confirmar" em 56 fichas; `src/processing/bloco_s.py:236` | Referências do método principal não conferidas: Imbens & Manski (2004), Gelbach (2016), FFL (2009), Oster (2019), Cinelli-Hazlett (2020) | grep | Conferir as referências e tirar as marcas. As de acesso a dado restrito podem ficar |
| 19 | menor | `src/processing/apresentacao_final.py` (47 legendas) | Números digitados à mão nas legendas do deck (ex.: "automóvel −8,8 p.p.", "casa quitada −4,7", "73% vs. 43%") | Contraria a regra "número de deck sai de script". É a causa do achado 1 | Ler os números de `faseR_numeros_readme` ou dos parquets |
| 20 | menor | `src/auditoria/r8_f2_c1.py:220` | `avalia(..., teto=y99)` roda 2 × 500 réplicas e o resultado é descartado (`del m_`) | Código | Apagar a linha |
| 21 | menor | `src/processing/bloco_a.py:121` | Estratos com uma única UPA ficam fixos no Rao–Wu (variância zero nesses estratos) | Convenção declarada, mas não quantificada | Medir quantos estratos e quanto da massa entram nisso por trimestre |
| 22 | menor | `src/processing/bloco_t.py:216` | `indice_representacao` divide por uma participação zero (10 avisos na suíte) | Saída do pytest | Tratar a participação zero explicitamente (NaN documentado) |
| 23 | menor | `docs/studies/IR1/ficha.md:169-172` | A tabela de saídas diz "sem commit", mas o IR1 está na main (8f5c6aa, bab1589) | ESTADO | Preencher os commits |

**Cobertura dos testes:** a suíte não tem teste de unidade para `r8_f2_c1`, `r8_f2_painel`, `ir1_f3_bfm`,
`faseR_f3_rais` nem `ir5_regioes`. A manchete tem um segundo cálculo independente, mas a correção BFM não tem. Também
não têm teste estes números do README: R$ 766, P58/P77, 0,4 DP, 65%/49%, "duas vezes", 30%/70% e 2,4 p.p. Não os
conferi, porque a regra desta revisão exclui parquets.

## 3. O que está bom e deve ser mantido

- **Critérios fixados antes e que podem dar os dois resultados**, respeitados quando contrariam a tese: I1 (0,586 < 0,6
  aceito como falha), G1 (+9 p.p. não afirmado), FR3 (a RAIS mostra o hiato subindo), EF6 (evasão "não identificada
  pela declaração").
- **Segundo cálculo independente** da manchete (`faseR_f1_c1`, 12 cenários a ≤ 4e-12; EP por réplicas do IBGE) e
  reimplementação em Polars das 15 estatísticas centrais.
- **EP de desenho validado contra os pesos replicados do IBGE**, e o erro entre trimestres medido e aplicado à
  tendência da B1. O que falta é estender isso às outras regressões em série (achado 4).
- **A diferença entre pretas e pardas é testada como diferença** (R8.2.10: −10,9, IC −17,9 a −4,0), em vez de comparar
  a significância de cada grupo.
- **Escala explícita na decomposição** (PPML 71% × log 78%) e as mediadoras tratadas como mediadoras.
- **Fichas com hipóteses rivais, "o que refutaria" e frases proibidas**, um lint de frases proibidas no CI e
  `src/reproduzir.py` com teste de cobertura dos scripts.
- **Honestidade sobre o que não está verificado** ("NÃO VERIFICADO" no README, pré-registro sem prova no git
  declarado).

## 4. Julgamento humano × erros objetivos

**Erros objetivos** (o texto ou o artefato contradiz o que o repositório mostra):
- o deck desatualizado em relação às §11 (1, 2, 19);
- a frase do 6,1 p.p. contra a R8.2.4 (3);
- o rótulo "definição principal" do 0,68 (7);
- a frase do SHA-256 (8);
- a mistura de limite pontual com veredito por IC (10);
- os números conflitantes da queda de 2021 (14);
- "sem commit" no IR1 (23);
- os itens de código 20 e 22.

**Dependem de julgamento humano:**
- **Peso do cenário "renda igual à média branca" (−5,9).** A R8.2.4 refuta esse cenário para os trocadores observados
  (ρ entre as médias), mas não para os não observados. Mantê-lo no quadro com o mesmo peso é uma escolha editorial.
- **B5:** refazer com Σ de desenho ou só tirar o IC do README (4, 5).
- **Como formular a data da queda (6):** é questão de ênfase, não de número.
- **CINE ou nome como definição de Medicina (7):** a CINE parece melhor, mas a troca precisa ser decidida e registrada.
- **IR1:** publicar uma faixa com 20 p.p. de divergência não explicada frente à referência oficial, ou esperar a
  explicação (9).
- **Linguagem (11, 13, 15):** "por que", "barreira", "desigualdades anteriores" como premissa.
- **Mudança da regra da G1 depois do resultado de outubro** (Fase 4, 14/11). Foi na direção conservadora, mas é uma
  escolha feita com o resultado à vista. Vale declarar como tal na ficha.
- **Limiares binários perto do corte** (I1: 0,586 contra 0,6; D80: p + 1,96·EP = 0,024 contra 0,025). As regras foram
  cumpridas. A decisão é quanto destaque dar a resultados na borda.

## 5. Comparação com o ESTADO.md e os pareceres (Fase 4)

**Achei e eles não registram:**
- o deck publicado com as frases retiradas da B1 e da D1 e com a projeção de 2110 (1, 2). O ESTADO registra a
  atualização de 25/11 e trocas "sem regenerar o deck", mas nada depois da F1 e da R2.1;
- a frase "6,1 p.p. mudaram de branca para negra" contra a R8.2.4 (3). Ela nasceu na sessão de texto da R2.4, e o teste
  da R2.4 a trava;
- a B5 sem o erro entre trimestres e com a relação mecânica em P4 (4, 5);
- "se concentra em 2020T4–2021T4" contra o EMD e o IC da data (6). A R2.4 só nota a data "na borda";
- a frase do SHA-256 mais forte que o código (8). Os 56 zips sem hash estão registrados; o exagero do README, não;
- a mistura de limite pontual com veredito por IC (10);
- a linguagem causal (11) e a razão de chances lida como chance (13);
- a falta de §14 e de registro de aprovação em 45 fichas, as 130 marcas "a confirmar" e a falta de índice de desvios
  (16–18);
- a falta de teste de unidade para a faixa da manchete e para o BFM.

**Eles registram e eu não achei** (ou não verifiquei):
- os 3 arredondamentos duplos da R2.4 (E1 e setor privado). Já estão corrigidos no README atual;
- a divergência de `pnadc_pares_h42/` contra o MANIFEST e o Desvio 85 (não aprovado);
- a rival da mudança do modo de coleta em 2020–21 como a principal lacuna aberta (eu só a vi na §11 da FR3);
- os achados do parecer B sobre E3 (INSE como mediador, com erro de medida) e H4.2 (definições de transição que deixam
  de fora ocupações de peso para negros; atrito), e do parecer A sobre forking paths em C2, C4 e S1.3. Não revisei
  essas fichas a fundo;
- perguntas não feitas da R2.4: a queda de 2021 em renda por hora × horas; a mortalidade da covid na composição; a
  mediana no lugar da média;
- problema estrutural: quem fixa o critério, executa, revisa e dá nota é a mesma dupla (Felipe e IA). Esta revisão
  também é de IA, e o revisor humano (passo 7) segue em aberto.

**Concordância:** a R2.4 deu 7,0. Esta revisão dá 6,5. A diferença vem quase toda do texto público posterior à R2.4
(achados 1–3), que a R2.4 não podia ver ou não olhou (deck), e da B5. Concordo com o veredito dela: diagnóstico
descritivo sério, sinal da queda dependente de suposição, causa não identificada, e o ganho grande que resta exige dado
novo ou revisor humano.
