# Roteiro 2, R2.4 — reavaliação final

Data: 06/12/2026. Estado avaliado: `main` = 4577e8a. Protocolo: `docs/rumo8/FASE_R_reavaliacao.md`. Comparação: linha de
base (5,6) e Fase R de 25/11/2026 (6,6).

**Limites de independência.**
- O revisor é uma IA (Claude, como nas fases anteriores), em sessão nova. Não é revisão humana.
- O `ESTADO.md` foi lido antes do recálculo e traz a estimativa interna de ~6,9. A nota abaixo pode estar ancorada nela.
- O `relatorio_faseR.md` e a triagem da R2.3 só foram lidos depois do recálculo.
- As notas são julgamento, com margem de cerca de ±0,5 por dimensão. [INFERIDO]

## 0. Recálculo independente

44 números do README refeitos com pandas/numpy, sem importar nada de `src/`: 41 batem no arredondamento publicado e 3
não. 24 deles não tinham sido refeitos na Fase R. Os 42 primeiros foram fixados antes do primeiro cálculo; os 2 últimos
entraram depois. A primeira rodada trouxe um erro do próprio script (raça lida como número nos pares), corrigido.

Partida: extratos parquet de `data/raw` e deflator versionado, não os zips do IBGE. Os pares de trimestres (troca de
classificação) e os parquets da RAIS já vêm processados pelo projeto: ali só a conta final é independente.

Script: `src/auditoria/faseR2_r24_recalculo.py`. Saída: `faseR2_r24_recalculo.csv`. [VERIFICADO]

| # | Afirmação do README | Publicado | Recalculado | Bate | Já refeito na Fase R |
|---|---|---|---|---|---|
| 1 | hiato % 2012T1 | 74,2 | 74,25 | sim | sim |
| 2 | hiato % 2026T2 | 65,7 | 65,66 | sim | sim |
| 3 | menor z dos 58 trimestres | 19,5 | 19,50 | sim | sim |
| 4 | maior z dos 58 trimestres | 37,2 | 37,20 | sim | sim |
| 5 | hiato no fim de 2020 (~75) | 75 | 75,23 | sim | sim |
| 6 | hiato no fim de 2021 (~63) | 63 | 62,83 | sim | sim |
| 7 | queda 2020T3-2021T4, pretas | 14,1 | 14,14 | sim | sim |
| 8 | queda 2020T3-2021T4, pardas | 13,9 | 13,88 | sim | sim |
| 9 | queda 2012T1-2026T2, pardas | 10,7 | 10,70 | sim | sim |
| 10 | queda 2012T1-2026T2, pretas | −0,2 | −0,23 | sim | sim |
| 11 | queda com deflator nacional (= nominal) | 8,1 | 8,07 | sim | não |
| 12 | queda 2020T3-2021T4 com deflator nacional | 13,4 | 13,39 | sim | não |
| 13 | mulher negra / homem branco, % (2026T2) | 47 | 47,41 | sim | sim |
| 14 | % domésticas entre mulheres negras (2026T2) | 14 | 14,32 | sim | sim |
| 15 | % domésticas entre mulheres brancas (2026T2) | 8 | 7,89 | sim | sim |
| 16 | hiato setor público, mínimo | 42 | 41,73 | sim | sim |
| 17 | hiato setor público, máximo | 59 | 58,52 | sim | sim |
| 18 | hiato setor público, mediana | 48 | 48,12 | sim | sim |
| 19 | hiato setor privado, mínimo | 55 | 54,48 | **não** | sim |
| 20 | hiato setor privado, máximo | 67 | 66,70 | sim | sim |
| 21 | hiato setor privado, mediana | 60 | 60,23 | sim | sim |
| 22 | trimestres com público < privado (todos) | 58 | 58,00 | sim | não |
| 23 | Theil T, % entre raças (2026T2) | 7,0 | 6,96 | sim | sim |
| 24 | Theil L, % entre raças (2026T2) | 7,9 | 7,92 | sim | não |
| 25 | hiato médio completo aos 19, 2012 | 21 | 20,49 | **não** | não |
| 26 | hiato médio completo aos 19, recente | 13 | 12,78 | sim | não |
| 27 | hiato superior 25-29, 2012 | 15 | 15,44 | sim | não |
| 28 | hiato superior 25-29, recente | 19 | 18,50 | **não** | não |
| 29 | hiato de frequência 18-24, 2012 | 6,9 | 6,86 | sim | não |
| 30 | hiato de frequência 18-24, recente | 11,8 | 11,80 | sim | não |
| 31 | sobra em médias geométricas, % | 10 | 9,94 | sim | não |
| 32 | parte associada em log, % | 78 | 77,83 | sim | não |
| 33 | sobra na razão de médias, % | 16 | 16,22 | sim | não |
| 34 | parte associada na razão de médias, % | 71 | 70,61 | sim | não |
| 35 | hiato renda domiciliar per capita 2012 | 99 | 98,68 | sim | não |
| 36 | hiato renda domiciliar per capita 2025 | 82 | 81,70 | sim | não |
| 37 | % negras abaixo de 1/2 SM (2025) | 29 | 29,35 | sim | não |
| 38 | % brancas abaixo de 1/2 SM (2025) | 15 | 14,80 | sim | não |
| 39 | hiato RAIS dezembro 2019 | 44,8 | 44,79 | sim | não |
| 40 | hiato RAIS dezembro 2022 | 47,2 | 47,16 | sim | não |
| 41 | queda PNADC formal 2019T4-2022T4 | 2,9 | 2,90 | sim | não |
| 42 | troca líquida B->N em P1, soma dos 57 pares, p.p. | 6,1 | 6,05 | sim | não |
| 43 | queda com 3 p.p. de troca, média branca | 2,1 | 2,12 | sim | não |
| 44 | queda com a troca medida, média branca | −5,9 | −5,91 | sim | não |

**Os 3 que não batem são arredondamento duplo** (54,48 → 54,5 → 55), não erro de cálculo. O que mais pesa é o diploma
superior: o README diz "de 15 para 19 pontos" (+4), e a ficha E1 mede +3,1 (15,4 → 18,5). A definição de "privado" que a
Fase R não reproduziu é `VD4009` 01 a 04 (inclui domésticos).

## 1. Conflitos e lacunas

**Conflitos**

1. **O sinal da queda depende de uma suposição que a regra da manchete não testa.** O critério C1 (Anexo C) diz "não
   afirmável" se a faixa incluir 0. A regra da R8.2.0 usa a troca medida (6,05 p.p.) só com a renda observada de quem
   troca, e dá 8,1 a 12,5. Com a mesma troca e renda igual à média branca, a queda é −5,9 (refeito aqui). A própria ficha
   diz que a regra "não testa" essa rival. O README mostra o número, mas a frase principal continua "caiu", com a faixa
   favorável primeiro. [VERIFICADO: texto e conta]
2. **O IC publicado é menos conservador que o IC sem os limites.** O limite inferior publicado é 3,1; o da diferença
   simples (8,58, EP 3,03) é 2,7. A ficha explica que é propriedade do método (Imbens–Manski com faixa larga). O README
   não diz. [VERIFICADO: aritmética sobre o EP da ficha] *Nota da sessão de texto:* o limite simples é 2,65 (2,7); a primeira versão deste relatório dizia 2,6, por conta feita com o EP já arredondado. Ele depende do EP. A R8.2.10 usa
   2,72 (outro sorteio do mesmo bootstrap; limite 3,3) e as réplicas do IBGE dão 2,89 (limite 2,9). Com o mesmo EP, o
   limite simples fica sempre abaixo do da faixa.
3. **Pré-registro sem prova no git nas fases R e R2.** As fichas R8 e EF foram commitadas com a seção de resultados
   vazia, e a ordem aparece no git. Na Fase R e no Roteiro 2 isso se perdeu: os 5 desenhos conferidos (F1, F2, R2.1,
   R2.2, D80) entraram no mesmo commit do resultado, e a ficha FR3 entrou já preenchida. O SHA-256 anotado no
   `ESTADO.md` não prova a ordem a terceiros. [VERIFICADO: git]
4. **A triagem da R2.3 errou no setor privado:** diz que "55–67 bate com o parquet", mas o mínimo é 54,48. [VERIFICADO]

**Sem verificação nesta sessão**

- EP por réplicas e Rao–Wu, Shapley, HonestDiD e FLCI, G1, Censo 2022, POF, SAEB, SIM/SINASC e os IC em geral. Dos erros
  amostrais, só o z dos 58 trimestres foi refeito.
- `src/reproduzir.py` de ponta a ponta e a instalação do `requirements-reimpl.txt`.
- Zips da PNADC: 56 dos 58 sem SHA-256 registrado (informação do `ESTADO.md`, não refeita).

## 2. Régua e notas

| Dimensão (peso) | Base | Fase R | **R2.4** | Meta | Por quê |
|---|---|---|---|---|---|
| Estimando e população (15%) | 5,0 | 7,0 | **7,0** | 8 | Números reproduzidos. O que falta é o conflito 1, que o texto expõe mas não resolve |
| Inferência (20%) | 5,5 | 7,0 | **7,5** | 8 | Tendência e data da queda com erro de desenho; z refeito aqui. A data segue na borda (2022T1 com p 0,022 contra 0,025) |
| Decomposição (15%) | 5,5 | 6,5 | **7,0** | 8 | PPML e log refeitos aqui por código próprio (70,6% e 77,8%); Shapley com segundo cálculo. "Associado" é o teto |
| Causal e políticas (15%) | 5,5 | 5,5 | **6,0** | 8 | HonestDiD e FLCI feitos e comparados a referência externa. Nenhum efeito identificado; sem segundo desenho |
| Robustez e validação cruzada (10%) | 7,0 | 7,0 | **7,5** | 8,5 | Deflator, empate e RAIS no texto público. I1 segue refutado pelo critério |
| Hipóteses rivais e viés (10%) | 4,5 | 6,0 | **6,5** | 8 | RAIS consultada: o hiato dos formais sobe, não cai. A rival da coleta segue aberta |
| Cobertura (5%) | 6,5 | 7,5 | **7,5** | 8 | Sem mudança |
| Reprodutibilidade (5%) | 5,5 | 6,5 | **7,5** | 8,5 | Extrato e tabelas de 2026T1–T2 reproduzidos em ambiente limpo; roteiro mestre existe, mas nunca rodou inteiro |
| Comunicação de incerteza (5%) | 6,5 | 6,0 | **7,0** | 8,5 | Cenários adversos na manchete. Pesam os 3 arredondamentos, o conflito 2 e um parágrafo principal difícil de ler |

**Ponderada: 7,0** (base 5,6; Fase R 6,6). **Meta de 8: não atingida.**

- **(a) Periódico de economia do trabalho: 5,5** (base 4,5; Fase R 5,5). Não mudou: um parecerista olha identificação e
  novidade, e nenhuma das duas avançou. O HonestDiD não tirou o desenho das cotas do "não identificado".
- **(b) Divulgação pública: 7,5** (base 6,5; Fase R 7,0). Os números conferem e o texto já não esconde os cenários ruins.
  Falta o leitor comum entender a manchete.
- **Diferença:** (b) premia número certo e incerteza dita; (a) premia efeito identificado e contribuição nova.

## 3. Por que não chegamos a 10

| Dimensão | Lacuna principal | Classe |
|---|---|---|
| Estimando | Renda de quem muda de classificação e renda imputada não são observadas | estrutural |
| Inferência | Erro não amostral (mudança de coleta) fora do IC | estrutural |
| Decomposição | Mediadoras endógenas | estrutural |
| Causal | Falta segundo desenho (G3) | exige dado novo |
| Robustez | Censo × PNADC falha nas UFs pelo critério | estrutural |
| Rivais | Mudança de coleta e de quem responde em 2020–21 | exige dado novo |
| Cobertura | Renda indígena só por UF; topo sem IRPF | exige dado novo |
| Reprodutibilidade | Roteiro nunca rodado inteiro; 56 zips sem SHA-256 | corrigível com os dados atuais |
| Comunicação | Manchete densa; 3 arredondamentos | corrigível com os dados atuais |

## 4. Situação dos 10 problemas da Fase R

| # | Problema | Situação |
|---|---|---|
| 1, 2 | Faixa da manchete; janela Preta × Parda | resolvidos no texto [VERIFICADO] |
| 3 | Queda de 2021 sem mecanismo | RAIS feita e inconclusiva; rival aberta |
| 4 | HonestDiD | feito; conclusão do G1 igual |
| 5, 6, 7 | Segundo cálculo, réplicas, empate | feitos segundo os registros da Fase R [INFERIDO: não refeitos aqui, exceto PPML e log] |
| 8 | Deriva do README | corrigida, com testes [INFERIDO: pelos registros e pela suíte] |
| 9 | Reprodução limpa | feita para 2026T1–T2; o resto, não |
| 10 | Revisor humano | **aberto** |

## 5. Os 10 problemas mais graves restantes

| # | Problema | Correção mínima | Teste de aceitação |
|---|---|---|---|
| 1 | Sinal da queda depende de suposição não testada (conflito 1) | Abrir a manchete com o medido ("a razão medida caiu de 74,2% para 65,7%") e dizer em seguida que, descontada a troca de classificação, o sinal da queda não é identificado sem suposição | A frase do README traz os dois cenários de renda com a mesma troca medida, lidos das tabelas da R8.2.4 |
| 2 | Nenhum humano de fora revisou | Economista do trabalho lê o README e 5 fichas | Parecer arquivado; cada item com resposta |
| 3 | Rival da coleta por telefone aberta, e a RAIS não mostra queda | Manter "aberta" no texto; buscar dado que separe modo de coleta | Ficha com critério que possa dar os dois resultados |
| 4 | Sem segundo desenho causal | G3, quando o dado chegar | Ficha commitada antes do dado |
| 5 | Roteiro mestre nunca rodou inteiro | Rodar num clone limpo | Parquets iguais aos versionados (1e-9) |
| 6 | Pré-registro sem prova no git (conflito 3) | Commitar o desenho antes de calcular; declarar que F1, F2, F3 (FR3), R2.1, R2.2 e D80 não têm essa prova | O commit do desenho é anterior ao do resultado |
| 7 | IC 3,1 a 17,2 com limite inferior acima do simples (conflito 2) | Citar também o IC da diferença simples (2,7 a 14,5) | Número lido do CSV por teste |
| 8 | 3 arredondamentos duplos (E1 duas vezes, setor privado) | 21 → 20; 19 → 18 (ou 15,4 → 18,5); 55% → 54% | Teste lê os parquets e arredonda uma vez só |
| 9 | 56 zips sem SHA-256 e `pnadc_pares_h42/` divergente do MANIFEST | Registrar os SHA-256 no próximo download; refazer a linha do MANIFEST depois de confirmar que H4.2 sai igual | `manifest verificar` sem divergência |
| 10 | Manchete difícil para o público de (b) | Três frases no topo; cenários num quadro logo abaixo | Um leitor leigo diz o que caiu, quanto e com que dúvida |

O Desvio 85 (ressalvas de método nas fichas, não aprovado) fica abaixo destes em gravidade.

## 6. Viés de confirmação

- **A favor do projeto:** publica o que vai contra a tese (RAIS subindo, I1 refutado, G1 inconclusivo, forma da queda não
  identificada). [VERIFICADO no texto]
- **Contra:** a ordem do texto ainda favorece a queda: a faixa de 8,1 a 12,5 vem primeiro e o −5,9 vem depois. Os dois
  arredondamentos do E1 deixam as mudanças maiores que as medidas (8 × 7,7 e 4 × 3,1). [VERIFICADO]
- **Estrutural:** quem fixa critério, executa, revisa e dá nota é a mesma dupla (Felipe e IA), inclusive aqui.

## 7. Perguntas não feitas (valor × viabilidade)

Duas das 8 da Fase R foram respondidas (RAIS, sem poder para concluir, e deflator nacional). A do salário mínimo está
bloqueada por falta de poder (G4, R8.4.9). Para as demais não procurei resposta nas fichas uma a uma. [INFERIDO]

| # | Pergunta | Valor | Viabilidade |
|---|---|---|---|
| 1 | A queda de 2021 está na renda por hora ou nas horas? | alto | alta |
| 2 | Por que o hiato não voltou com o retorno dos informais em 2022–23? | alto | alta |
| 3 | Quanto da diferença entre RAIS e PNADC formal vem da raça informada pelo empregador e dos ~30% sem raça? | alto | média |
| 4 | A queda de 2021 aparece entre quem foi entrevistado do mesmo modo antes e depois? | alto | baixa sem o modo de coleta no microdado |
| 5 | A Lei 12.990/2014 mudou o hiato no setor público por coorte de ingresso? | alto | baixa a média |
| 6 | A mortalidade da covid mudou a composição dos ocupados? | médio | média |
| 7 | A manchete muda com a mediana no lugar da média? | médio | alta, com o problema dos valores redondos |
| 8 | A sub-declaração no topo muda o nível do hiato? | médio | baixa (IRPF sem raça) |

## 8. Veredito

Os números refeitos são confiáveis: 41 de 44 batem a partir do extrato, e os outros 3 são arredondamento. O projeto subiu
de 5,6 para 7,0 e é um diagnóstico descritivo sério, com limites expostos. Não chega a 8. A queda do hiato é um fato da
razão medida, mas, descontada a troca de classificação, o sinal depende de suposição; a RAIS não a confirma; a causa não
está identificada; e nenhum humano de fora revisou. Mais rodadas de IA sobre os mesmos dados devem render pouco: o ganho
grande que resta exige dado novo ou revisor humano.

## 9. Roteiro de fechamento

1. **Texto (1 sessão):** problemas 1, 7, 8 e 10, mais a declaração do 6. Comunicação ~8; ponderada +0,05. [HIPÓTESE]
2. **Reprodução inteira em clone limpo (horas de máquina):** problemas 5 e 9. Reprodutibilidade ~8,5; ponderada +0,05.
   [HIPÓTESE]
3. **Revisor humano (Felipe):** problema 2. É o que mais pode mudar (a).
4. **Parar aí** até chegar dado novo (G3). Mesmo com Causal em 8, a nota de hoje iria só a 7,3.

## Suíte

`python -m pytest -q` na `.venv`: **412 passed**, 10 warnings, 525 s (06/12/2026). Uma rodada anterior teve 1 falha
(`test_roteiro_cobre_todos_os_scripts`): o script desta fase ainda não estava em `src/reproduzir.py`. [VERIFICADO]
