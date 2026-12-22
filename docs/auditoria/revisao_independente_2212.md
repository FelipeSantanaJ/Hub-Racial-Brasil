# Revisão independente — 22/12/2026

Revisor: Claude Code (IA), sessão nova, só leitura até o relatório. Commit avaliado: `83eadd5` (main, árvore limpa;
fora do git só o `.gz` da pasta descartada da EF4, ignorado). Comparação com a revisão de 17/12/2026 (`edb349c`, nota
6,5): 41 commits entre as duas.

Ordem de leitura: README, `00_MESTRE`, régua de aceite, revisão de 17/12, fim do ESTADO, `DESVIOS.md`,
`src/reproduzir.py` (F1); amostra de fichas (F2); números do README e do deck contra as saídas, com recálculo
independente (F3); documentos públicos (F4). Não li `data/raw`, parquets direto (só via DuckDB/pandas), `.venv`, nem a
pasta descartada da EF4.

**Amostra da F2 (1+ por bloco):** G1, R8.2.0, R8.2.3, B1, B5, D5, E3, EF2, H4.2, HB2, IR3, S1.3, SA1, VI2, C4, T4, F,
IR1 (§11), mais checagem automática de seções e rótulos nas 102 fichas.

**Suíte:** 4 partes em paralelo, **492 passed**, 0 falhas, 0 skipped (o golden com microdado real rodou, porque
`data/raw` existe nesta máquina; no CI ele é pulado). `python -m src.auditoria.r8_f8_lint`: saída 0, nenhuma
ocorrência. `python -m src.auditoria.indice_desvios --checar`: "DESVIOS.md em dia".

## 1. Nota

**7,2 / 10** (17/12: 6,5). Mesmos critérios e pesos da revisão anterior:

| Critério (peso) | 17/12 | 22/12 | Por quê |
|---|---|---|---|
| Frases públicas seguem a evidência (40%) | 6 | 6,5 | README e deck Fase1 alinhados às §11 (os 23 achados de 17/12 foram tratados ali). Mas um slide do deck publicado trazia contagens digitadas que não batem com a tabela que ele cita (achado 4, crítico), e documentos públicos secundários, linkados pelo README, ficaram de fora das correções e contradizem as fichas: a galeria `ANALISE_FASE1.md` (13–20/10), a `ANALISE_RACA_GENERO.md` e a tabela de crescimento com renda indígena da PNADC (achados 1–5) |
| Método e código fazem o que as fichas dizem (30%) | 7,5 | 7,5 | Amostra coerente: critérios aplicados como escritos, inclusive contra a tese. Uma ressalva prometida num desvio não chegou à ficha (IR3, achado 6) |
| Reprodutibilidade e testes (20%) | 6,5 | 8 | 492 testes passam; todos os números conferidos batem com as saídas, e os 6 recalculados por outro caminho batem a ≤ 1e-12. Seguem sem teste de unidade a faixa da manchete (C1) e o BFM do IR1 |
| Auditabilidade (10%) | 5,5 | 7,5 | `DESVIOS.md` gerado por script e testado; declaração de pré-registro nas 11 fichas; marcas "a confirmar" de 130 para 91 (as restantes, registradas). O lint tem buracos que deixam passar frases já proibidas (achado 3) |

Ponderada: 0,4·6,5 + 0,3·7,5 + 0,2·8 + 0,1·7,5 = **7,2**. O teto de ~7 na dimensão causal (sem segundo desenho com
dado novo e sem revisor humano) continua valendo e não é cobrado aqui como defeito.

## 2. Achados

Gravidade (critério do pedido): **crítico** = número errado publicado, afirmação causal sem sustentação, resultado
não reprodutível; **maior** = inconsistência entre documentos, desvio não registrado ou não aplicado, teste que não
testa o que diz; **menor** = redação, referência, organização. Esforço: P (< 1 h), M (meio dia), G (> 1 dia).

Um achado **crítico** (4): um slide do deck publicado trazia contagens digitadas que não batem com a tabela que ele
cita. No README não achei número errado, e todos os resultados que conferi reproduzem.

| # | Gravidade | Onde | O que está errado | Como verifiquei | Sugestão | Esforço |
|---|---|---|---|---|---|---|
| 1 | maior | `docs/ANALISE_FASE1.md:180-188` (linkada em `README.md:342` como "a leitura de cada gráfico") | "Reforma trabalhista (2017) e recessão (2015) mostram mudança significativa de patamar e/ou inclinação" | Contradiz a B1 e a R8.1.3 (datas fixadas com crítico nominal rejeitam demais; não há tendência detectada antes de 2021) e o próprio deck (slide "Teste tipo Chow com datas fixadas…": "o Hub não afirma quebra nesses eventos") | Reescrever o parágrafo com a frase do deck e marcar o documento como histórico | P |
| 2 | maior | `docs/ANALISE_FASE1.md:93-103`, `:127-129`; `docs/LIMITACOES_E_METODOLOGIA.md:412-413` | "Escolaridade **explica** mais da metade do hiato"; "ocupação… um dos fatores mais **explicativos**" | Regra 4 do MESTRE (mediadoras: "associado a", nunca "explicado por"). A especificação de 3 controles foi substituída pela D1 | Trocar por "associado a" e apontar a D1 como referência atual | P |
| 3 | maior | `docs/ANALISE_FASE1.md:340`; `tests/frases_proibidas.toml:93-94` | "**Só** ~7% (6,96%…) da desigualdade…": o "só" foi retirado no Desvio 82 e a regra `theil_so_pct` existe, mas **não pega** esta frase (maiúscula e parêntese entre o % e "da desigualdade"). O lint também não pega a voz ativa "X explica" (a regra `explicado_por_escolaridade` só cobre "explicado por") | `grep` no documento; leitura do regex; lint sai 0 | Regex sem diferenciar maiúsculas e tolerante ao parêntese; regra nova para "(escolaridade\|instrução\|ocupação)( sozinha)? explica"; teste com estes dois casos | P |
| 4 | **crítico** | `docs/tabela_crescimento_renda.xlsx`/`.csv` (13/10/2026); `src/processing/tabela_crescimento.py:61-78`; slide em `src/processing/apresentacao_final.py:211-219` | Publica a renda **indígena da PNADC** em 181 células, sem supressão por precisão, contra a decisão C5 / R8.2.9 ("a PNAD Contínua não é usada para renda indígena", `README.md:71`). O slide traz números digitados que **não batem com a própria tabela publicada**: diz "Negra em 71 folhas, Indígena em 56, Branca em 46" e "92 das 181"; a tabela de 13/10 dá Indígena 58, Negra 52, Branca 37 e o hiato em R$ subindo em 81. `docs/PLANO.md:417` e `conteudo/PAUTAS.md:19` repetem "101" e "92", que também não batem | Cabeçalho do xlsx via pandas; contagens das colunas "cresceu mais" e "hiato B-N R$" da versão versionada (`git show HEAD:…csv`); `git log` (último commit em 13/10); leitura do script e do slide | Tirar Indígena do script, regenerar a tabela e ler os números do slide da tabela gerada | M |
| 5 | maior | `docs/ANALISE_RACA_GENERO.md:24-33` | Oaxaca Branca × Indígena com renda da PNADC, "43,3% explicado", "o mecanismo é parecido em magnitude" | Mesma decisão C5 e regra 4; o documento não tem aviso de que esta parte foi superada | Aviso no topo (renda indígena da PNADC retirada; leitura "explicado" superada pela D1/C3) | P |
| 6 | maior | `docs/studies/IR3/ficha.md` §10 (L77) e §11 (L85); Desvio IR3-1 (L112) | O Desvio IR3-1 (a) trocou a validação depois que ela falhou (IR total reconstruído −6,4% a −12,1% do oficial) e prometeu "pôr a falta de imposto em nível na ressalva". Nem a §10 nem a §11 trazem essa ressalva | `grep` por "ressalva", "nível" e "−6,4" na ficha; leitura das seções | Ressalva obrigatória na §11: o imposto reconstruído fica 6% a 12% abaixo do oficial; a validação passou na alíquota agregada (±0,5 p.p.), não no total | P |
| 7 | menor | `docs/Datahub_Racial_Brasil_ARVORE.pptx` (25/11) e Fase1, slides 3 e 850 (texto de `src/processing/apresentacao_arvore.py:136`, `:144`) | O texto dos itens ainda diz "Renda por raça (Branca / Negra / **Indígena**)… vs. Indígena" e "Indígena via 2 heatmaps", depois da C5 | Texto extraído do pptx com python-pptx | Tirar Indígena das descrições e regenerar os dois decks | P |
| 8 | menor | `README.md:155-157` | "+1,6 p.p. por ponto de desocupação…" (hiato % em P4) seguido de "Cerca de 60% **dessa** associação vem da diferença de ocupação", que é a fração da decomposição em **log** (`b5_t3_canais.csv`: LE/L4 = 0,525/0,874) | Leitura dos dois CSVs | Dizer "na decomposição em log, cerca de 60%…" (regra 5: não misturar escalas na mesma frase) | P |
| 9 | menor | `README.md:153` | "Por isso não há 'data da igualdade'" vem depois da frase Preta × Parda, à qual não se liga | Leitura | Ligar à ausência de tendência ("Sem tendência detectada antes ou depois de 2021, não há…") | P |
| 10 | menor | `docs/studies/C4/ficha.md:104-105` (§11) | "Entre homens negros, **não há** essa diferença" sai de um q = 0,37 (não detectado) | Adendo 1.4 da própria ficha | "não foi detectada essa diferença" (regra 9) | P |
| 11 | menor | `docs/studies/IR3/ficha.md:97` (§12) | Proíbe "Brancos pagam menos imposto", o contrário do resultado (alíquota dos brancos é maior). A frase a proibir é "Negros pagam menos imposto" sem dizer que é a alíquota do centil | Leitura de §10–§12 | Trocar o sujeito | P |
| 12 | menor | `src/processing/apresentacao_final.py:80`; `tests/test_readme_faseR.py:67` | `N['topo10_sem_rateio'].split(',')[0]` **trunca** (57,3 → 57 coincide com o arredondamento; 57,6 viraria 57) | Valor da chave = "57,3" | Arredondar | P |
| 13 | menor | `src/processing/apresentacao_final.py:52` ("≈16%"); `src/processing/graficos_onda2.py:148` ("−0,8 p.p./ano") | Números ainda digitados (resto do achado 19 de 17/12). A imagem `onda2_b6_projecao_condicional.png` segue gerada e versionada, sem uso público | `grep` | Ler da D1 / do parquet da B6; decidir se o gráfico B6 sai do pipeline | P |
| 14 | ~~menor~~ não procede | `docs/auditoria/r8_f5_ef6_alto_retorno.csv` (coluna `grupo`) | ~~Os rótulos ainda dizem "Medicina (CINE 0912, **sensibilidade**)"~~ **Corrigido em 22/12 (T11):** o rótulo é o identificador fixado antes de rodar, e a ficha EF6 §10 já explica isso ("O rótulo 'sensibilidade' da CINE no CSV é o fixado antes de rodar"). Renomear quebraria o pré-registro | DuckDB no CSV e leitura da ficha | Nenhuma | — |
| 15 | menor | `tests/` | Ainda sem teste de unidade para `r8_f2_c1` (faixa da manchete), `r8_f2_painel`, BFM do IR1, `faseR_f3_rais`, `ir5_regioes` (herdado de 17/12) | `grep` nos testes | Testes sintéticos com resposta conhecida (ex.: Manski com massa conhecida; BFM com Pareto exato) | G |
| 16 | menor | `conteudo/PAUTAS.md:24-29`, `:70` | Arquivo marcado como "SUPERSEDED", mas a tabela diz que cada pauta "parte de um achado já publicado" e mantém números antigos (P03 67%→24%, P15 "~46% não explicado", P20 p = 0,041 sem o p ajustado de 0,072) | Leitura | Riscar as linhas superadas ou apontar a ficha vigente em cada uma | P |
| 17 | menor | `docs/studies/T4/ficha.md:61`, `:66` | H3 foi pré-registrada como "ICs que não se sobrepõem", teste conservador e não equivalente a testar a diferença. O README usa a razão 2025/2012 com IC (0,99 a 1,17), que é o teste certo, e dá a mesma conclusão | Leitura de §3, §8, §10 e §11 | Nota de método na §10 dizendo que as duas regras concordam aqui | P |

## 3. O que melhorou desde 17/12

- **Os 23 achados de 17/12 foram tratados**: 18 resolvidos por completo, mais 4 parciais (2, 13, 18 e 19, com o resto
  coberto aqui pelos achados 12 e 13) e o 12, resolvido. Evidência no Apêndice A.
- **Deck Fase1 regenerado (v9)** com as frases da §11 vigente, sem a projeção de 2110 e com o Chow e o Theil
  corretos. Legendas lidas de script (`legendas_outras`, `legendas_ondas`), com `test_deck_legendas`.
- **B5 refeita com o erro amostral entre trimestres** (adendo commitado antes de rodar; IC de 1,1–2,1 para 0,8–2,4) e
  com os canais ocupação × renda separados.
- **README**: o 6,1 p.p. deixou de ser deslocamento; a data da queda tem IC; SHA-256 com a frase exata; Medicina pela
  CINE como principal (Desvios 86/87); linguagem causal trocada por "associado"; topo 10% abre com a comparação
  válida.
- **Auditabilidade**: `DESVIOS.md` gerado e testado (87 desvios numerados + locais IR); declaração de pré-registro
  honesta (o README diz onde o git prova e onde não, `README.md:450`); 39 marcas "a confirmar" resolvidas; IR1 com a
  divergência frente à Fazenda no começo da frase e parte dela localizada (T6).
- **Código**: chamada descartada no C1 apagada; estratos de UPA única medidos; NaN explícito no índice de
  representação (a suíte não emite mais os 10 avisos).
- **Números**: os 92 números do README que saem do gerador conferem; os que recalculei por outro caminho batem a
  ≤ 1e-12 (seção 5).

## 4. As 10 melhorias de maior retorno (em ordem)

1. **Tratar a galeria `ANALISE_FASE1.md` como histórica**: aviso no topo, mais a correção dos três parágrafos que
   contradizem as fichas (Chow, "explica", "só ~7%"). O README a apresenta como leitura vigente (achados 1–3). P.
2. **Tirar a renda indígena da PNADC da tabela de crescimento** e do slide, com os números lidos da tabela gerada
   (achado 4). M.
3. **Pôr no IR3 a ressalva prometida no Desvio IR3-1** (achado 6). P.
4. **Fechar os buracos do lint** (maiúsculas, parênteses, voz ativa de "explica") e testar os casos reais que
   passaram (achado 3). Isso evita voltar ao problema de 17/12 em documentos que ninguém relê. P.
5. **Aviso na `ANALISE_RACA_GENERO.md`** e descrições dos decks sem Indígena (achados 5 e 7). P.
6. **Teste de unidade para a faixa da manchete (C1) e o BFM**, com casos sintéticos de resposta conhecida (achado 15).
   É o maior risco técnico que sobra: os dois números mais citados do projeto têm segundo cálculo, mas não teste. G.
7. **Inventário automático dos documentos públicos**: um teste que liste todo `.md`/`.pptx`/`.xlsx` em `docs/` e
   `conteudo/` com data do último commit e marque os anteriores à última mudança de §11 que eles citam. Teria pegado
   os achados 1, 4, 5 e 7. M.
8. **Escala explícita no B5 do README** e "não detectado" em vez de "não há" no C4 (achados 8, 10). P.
9. **Números ainda digitados em código de deck e gráfico** (achados 12, 13), com uma regra de lint que acuse
   literais numéricos em strings de `apresentacao_*.py`. P.
10. **Revisor humano (passo 7)**: segue o maior ganho possível na dimensão de periódico e não depende de dado. Os
    ganhos que dependem de dado novo (G3/LAI, Censo controlado) estão em `docs/rumo8/FASE_P2_pedidos_restritos.md`:
    **depende de acesso**, não é simples.

## 5. Números conferidos (F3)

| # | Número publicado | Onde | Origem (script → saída) | Conferência |
|---|---|---|---|---|
| 1 | 74,2% (2012T1) | README:39 | `agregacoes_pnadc.gerar_hiato_racial` → `hiato_racial.parquet` | **Recalculado** de `renda.parquet` (células sexo × idade 18+, Preta+Parda): 74,245 = 74,245 (dif. 1e-13) |
| 2 | 65,7% (2026T2) | README:40 | idem | **Recalculado**: 65,663 (dif. 4e-13) |
| 3 | 8,6 p.p. | README:40, 49 | `r8_f2_c1_base.json` | 74,245 − 65,663 = 8,58 ✓ |
| 4 | IC 2,7 a 14,5 | README:40 | idem (EP 3,03, o maior dos três) | **Recalculado**: 8,58 ± 1,96·3,03 = 2,66 a 14,52 ✓ |
| 5 | ~12 p.p. (75 → 63) | README:134 | `faseR_numeros_readme.queda_2021_q4q4` | **Recalculado** (renda.parquet): 75,23 − 62,83 = 12,40 ✓ |
| 6 | 13,9 p.p. (2020T3–2021T4) | README:99, 150 | `faseR_f1` | **Recalculado**: 76,68 − 62,83 = 13,86 ✓ |
| 7 | z de 19,5 a 37,2 | README:88 | gerador (`z_min`, `z_max`) | **Recalculado** pela largura do IC em `hiato_racial.parquet`: 19,52 a 37,20 ✓ |
| 8 | 5,1% × 16,3%; "cerca de 31%"; RC 0,27 (2025) e 0,25 (2012); razão 0,99–1,17 | README:124-126 | `t4_decimos_renda_domiciliar.parquet` | **Recalculado** das probabilidades: RR 0,311, RC 0,274 e 0,255; razão 1,078 dentro do IC ✓ |
| 9 | 71% associado (PPML); 16% de renda; 78% em log; 10%; "~7 p.p." | README:175-178 | `r8_f3_d1_escalas.csv` (E8) | **Recalculado** pela soma das contribuições Shapley (`r8_f3_d1_shapley.csv`): 70,61 / 77,91, igual ao E8 do outro arquivo; 77,9 − 70,6 = 7,3 ✓ |
| 10 | Instrução de 27% para 22% | README:179 | `r8_f3_d1_shapley.csv` (PPML) | 27,35 → 21,73 ✓ (em log seria 23,8 → 21,0: a frase diz "escala da manchete", correto) |
| 11 | 29% × 15% (meio SM); 32% × 16% (US$ 8,30) | README:113-115 | `t2_pobreza.parquet` (`raca_pessoa`, 2025) | 29,35 / 14,80; 31,94 / 16,42 ✓ |
| 12 | +1,6 p.p., IC 0,8 a 2,4; ~60% | README:154-156 | `b5_t3_desenho.csv` (P4), `b5_t3_canais.csv` | 1,58; IC conservador 0,78–2,39; fração 0,601 ✓ (escala: achado 8) |
| 13 | RAIS 44,8% → 47,2% (+2,4); 29%–33% sem raça; PNADC 2,9 (IC −2,6 a 8,4) | README:146-147 | `faseR_f3_rais.csv` | 44,79 → 47,16; −δ = 2,37; IC recalculado do EP 2,789: −2,56 a 8,37 ✓ |
| 14 | 0,4 DP; 0,2 DP na mesma escola | README:226; E3 §11 | `e3_saeb_proficiencia.parquet` | 0,424 e 0,205 ✓ |
| 15 | Medicina 0,50 (CINE) e 0,68 (nome) | README:230 | `r8_f5_ef6_alto_retorno.csv` | 0,503 e 0,677 ✓ (rótulos: pré-registrados; achado 14 não procede) |
| 16 | Topo 10%: 37% → 57% (61% com rateio) | README:281-283; deck | gerador (`topo10_*`) | 57,3 / 61 ✓ (truncamento: achado 12) |
| 17 | "Negra ganha ~60% da Branca"; "~66% a mais" | README:99 | `hiato_racial.parquet` | 1/1,6566 = 0,604 ✓ |

**Números digitados à mão:** os 92 do gerador (`faseR_numeros_readme`) são testados contra o README
(`test_readme_faseR`). Ficam fora do gerador 39 números com unidade no README (lista no Apêndice B). Os que conferi
nessa lista (71/78%, 27/22%, RAIS, 0,4 DP, 2,9) batem, mas não têm teste. No código de deck e gráfico: achados 4, 12 e
13.

## 6. O que ficou sem verificar e por quê

- **Recálculo a partir do microdado**: excluído pela regra desta revisão (`data/raw`). Os recálculos usam tabelas
  intermediárias por outro caminho (agregação de células, soma de contribuições, fórmula a partir de probabilidades
  ou EP), não o microdado.
- **`python -m src.reproduzir --executar`**: não rodei (baixa ~15 GB e regenera tudo). Conferi só o roteiro e o teste
  de cobertura dele.
- **IR1–IR5 (BFM)**: não recalculei; li a §10–§12 do IR3 e a §11 do IR1.
- **Imagens**: não conferi visualmente os 622 PNG nem os slides; conferi só o texto dos pptx.
- **Fichas fora da amostra**: só a checagem automática de seções.
- **Referências bibliográficas**: não refiz a busca da T9 (há `test_referencias_conferidas`).
- **Dado restrito** (G3/LAI, Censo controlado, RAIS identificada): **depende de acesso**, ver
  `docs/rumo8/FASE_P2_pedidos_restritos.md`.

## Apêndice A — Situação dos 23 achados de 17/12

| # | Situação | Evidência |
|---|---|---|
| 1 | resolvido | 72ba259; texto do pptx sem as frases retiradas; slide 5 com a §11 vigente |
| 2 | parcial | Fora do deck (`apresentacao_final.py:114`); imagem B6 com rótulo digitado ainda gerada (achado 13) |
| 3 | resolvido | `README.md:50-54`; regra `troca_como_deslocamento` (a8d9a5b, 3f9eb98) |
| 4, 5 | resolvido | 98c23a2 (adendo antes de rodar) → 01f0b34; `README.md:154-157` |
| 6 | resolvido | `README.md:42-43`; B1 §11:154-159 |
| 7 | resolvido | Desvios 86/87 (679427a, 4c275ce, 68a10f2); `README.md:230` |
| 8 | resolvido | `README.md:383` |
| 9, 23 | resolvido | IR1 §11 (2f21e91, 7b6e723); `IR1/ficha.md:175`, `:178` |
| 10 | resolvido | Adendo de 17/12 na R8.2.0; `README.md:91-94` (o −1,6 já é negativo no limite pontual) |
| 11 | resolvido | `README.md:170`, `:181`, `:196`; d6d7d7c |
| 12 | resolvido | `README.md:281-283` (truncamento no código: achado 12) |
| 13 | parcial | `README.md:124-126`; resta "um terço da chance" em `README.md:116` (A5, outra medida, OR ≈ RR) |
| 14 | resolvido | B1 §11 com uma redação vigente e as janelas |
| 15 | resolvido | `README.md:6` |
| 16 | resolvido | `docs/DESVIOS.md` + `test_indice_desvios` (5bbd61d) |
| 17 | resolvido | 5bbd61d; `README.md:450` diz onde o git prova |
| 18 | parcial (esperado) | 91 marcas em 55 fichas + 14 em `src/`; restantes registradas como sem fonte ou de acesso restrito |
| 19 | parcial | 4f3ce9d, a0aed96; restam os literais dos achados 4 e 13 |
| 20–22 | resolvido | b3dfae1; a18ad3d |
| Testes de unidade (sem número) | aberto | achado 15 |

## Apêndice B — Números com unidade do README fora do gerador

Gerado com um script no scratchpad (`cobertura.py`): 39 ocorrências, entre elas 13,4 (deflator nacional, l. 99), 66%
(l. 99), 24%/136% (S1.3, l. 123), 2,9 / 44,8 / 47,2 / 33% (FR3, l. 146-147), 9,9 (l. 159), 47% e 14% (C1/C3, l.
166-168), 71/78/7/27/22% (D1, l. 175-179), 23% (l. 193), 65/49/40% (EF4, l. 214-215), 0,4 DP (l. 226), 3,3 / 6,5 / 1,1
p.p. (I1, l. 244-246), 30/70% (D4.4, l. 254-255), 25/80/9/22 p.p. (G1, l. 270-274), 57/84% (topo 10%, l. 281-282),
~30 p.p. (quartis, l. 297), 0,16 p.p. (l. 437), −9% (l. 446), 4,2 vezes (l. 446, testado por outro teste).

## 7. Correções aplicadas em 22/12/2026 (commit 3ea62aa)

Depois do relatório, o Felipe autorizou aplicar "todas as mudanças necessárias" seguindo as recomendações. Tudo foi
para a main no commit 3ea62aa (CI verde). Os números só mudaram onde estavam errados (achado 4): a tabela de
crescimento regenerada tem os valores de Branca e Negra **idênticos** aos da versão anterior (diferença máxima 0).

| Achado | O que mudou |
|---|---|
| 1, 2, 3 | `docs/ANALISE_FASE1.md`: aviso de documento histórico no topo; parágrafos do Chow (agora "o Hub não afirma quebra nesses eventos"), da decomposição antiga ("associado", não "explica"), do D1 (sem "não é robusta a omitidas") e do Theil (sem "só"). `LIMITACOES_E_METODOLOGIA.md:412-414` ("associados", não "explica"). `README.md:342` diz que a galeria é histórica |
| 3 | `tests/frases_proibidas.toml`: `theil_so_pct` e `fragil_a_omitidas` pegam as formas que escapavam; regra nova `mediadora_explica`; 4 casos reais em `test_frases_proibidas.py`. Uma ocorrência de registro na D1 (leitura original da H6, já riscada) recebeu `lint-ok` com motivo |
| 4 | `src/processing/tabela_crescimento.py` sem Indígena e com `resumo()`; `docs/tabela_crescimento_renda.csv`/`.xlsx` regenerados; slide lê `resumo()` (83 / 64 / 81 de 181); `docs/PLANO.md:417` e `conteudo/PAUTAS.md:19` corrigidos; `tests/test_tabela_crescimento.py` (3 testes) |
| 5 | `docs/ANALISE_RACA_GENERO.md`: aviso no topo |
| 6, 11 | IR3 §11 com a ressalva do Desvio IR3-1 (a) (imposto 6% a 12% abaixo do total; a conferência passou na alíquota agregada); §12 com o sujeito certo |
| 7 | `apresentacao_arvore.py` (notas dos itens 1 e 9) e os **dois decks regenerados** (`ARVORE`, 448 slides; `Fase1`, 565). O diff do texto dos pptx tem só as 5 mudanças previstas |
| 8 | README e B5 §11: "na decomposição em log, cerca de 60%…"; teste do README ajustado |
| 9 | `README.md:153`: "Sem tendência detectada antes ou depois de 2021, não há 'data da igualdade'…" |
| 10 | C4 §11: "essa diferença não foi detectada" |
| 12 | `apresentacao_final.py` e o teste arredondam o topo 10% em vez de truncar |
| 13 | "≈16%" e "10%" do slide lidos de `r8_f3_d1_escalas.csv` (`legendas_outras`); o rótulo do B6 é lido do parquet (mesmo valor, −0,8; imagem não regenerada) |
| — | `docs/DESVIOS.md` regenerado pelo script (as linhas citadas da ficha IR3 mudaram) |

**Não aplicado:** 14 (exige rodar a EF6 com o INEP local e mudar a chave lida pelo gerador do README), 15 (testes de
unidade da faixa C1 e do BFM: esforço G), 16 (PAUTAS fora do P26: arquivo marcado como superado), 17 (nota de método
na T4) e a decisão de tirar o gráfico B6 do pipeline.

**Verificação depois das mudanças:** suíte em 4 partes: 498 passed, 1 falha (`test_indice_desvios`, pelas linhas
deslocadas na IR3), corrigida regenerando o `DESVIOS.md` (`--checar` em dia, teste 4 passed). Lint saída 0.

## 8. Tarefas T11–T15 (22/12/2026)

Os achados não aplicados no §7 viraram tarefas (ESTADO, commit ed0d2f1):

| Tarefa | Achado | Resultado |
|---|---|---|
| T15 | gráfico B6 | Saiu do pipeline: função, imagem e cópia em `r8_f8_c5_t4.py` removidas; contagem de imagens do README 622 → 621 (aee3abd) |
| T14 | 17 | Adendo de método na ficha T4 §10: razão 1,08 (IC 0,99 a 1,17; z = 1,80; p = 0,07), recalculada com DuckDB; as duas regras concordam (a511787) |
| T13 | 16 | `conteudo/PAUTAS.md`: P03, P04, P15, P20 e P25 riscadas com nota "Superada" apontando para D1, `ANALISE_CAUSAL_COTAS` e ficha A; aviso do topo manda conferir a ficha antes de citar número |
| T12 | 15 | `tests/test_numeros_centrais.py`, 17 testes de unidade com resposta conhecida à mão: limites de Manski da C1 (teto fixo, parâmetro s, 2026 em t = 0), reclassificação do painel (conserva renda, soma líquida, média extrema), `DistIR` do IR1 contra uma Pareto exata em colchetes (GPI exato em qualquer ponto; a sensibilidade linear só nos limites, com média alta por desenho), `hiato`/`combinado`/`topo_racial`, conservação da `Mistura` do IR5 e as 4 saídas da regra RAIS |
| T11 | 14 | Não procede (ver a linha do achado 14 no §2); nada mudou no código |
