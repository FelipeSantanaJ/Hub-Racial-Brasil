# Ficha de pesquisa — `R8.2.11` · Quebra de regime na coleta (2020–2021): ela mexe na queda do hiato?

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.11` (fora do plano; proposta no Desvio 23 de `docs/rumo8/ESTADO.md`; aberta por decisão do Felipe em 13/11/2026) |
| Onda | Rumo ao 8, depois da Fase 2 (antes da Fase 3) |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe; ver §14); exploratória (Desvio 23) |
| PR | `rumo8/fase2` |

> **Exploratória.** As seções 1–9 foram escritas antes de rodar, mas **depois** de ver a quebra (`r8_f2_repeticao_exploratorio.csv`, 2018T1 em diante): a renda nominal idêntica entre entrevistas foi de ~36% a ~78% e voltou a ~31%; a ocupação igual, de ~67% a ~84% e voltou a ~65%; a cor/raça igual foi de ~84% a ~98% e **não voltou**; a % Branca em 18+ cai 5,8 p.p. até 2019T4 e para (42,66 → 42,65). Também conheço as médias de H por período (74,25; 70,87; 65,83). Por isso, tudo aqui fica fora do FDR confirmatório (00_MESTRE, regra 7) e nenhum resultado muda sozinho uma manchete.

## 1. Pergunta

A quebra de regime na coleta de 2020–2021 (respostas repetidas entre entrevistas) muda a queda do hiato Branca × Negra, de 2012T1 a 2026T2 e na janela de 2021?

## 2. Tipo

`D` (descritivo, com comparação por visita). **Limite declarado:** o microdado público não traz modo de coleta nem informante por pessoa [VERIFICADO na R8.2.2, 08/11/2026], e o IBGE imputa a renda sem marcar quem foi imputado [VERIFICADO na R8.2.1]. A visita 1 serve como **proxy** de "entrevista sem nada a carregar". Não separa telefone, informante, imputação e mudança real.

## 3. Estimando

H = razão de médias − 1, em P1 (ocupados 18+ com `VD4016` > 0), Branca × Negra, como no C1.

- **E1, regime:** por par de trimestres consecutivos da mesma pessoa, de 2012 a 2026, a % com renda habitual nominal idêntica, ocupação idêntica e cor/raça idêntica, por Branca e Negra. **Janela do regime:** os pares com renda idêntica acima da média de 2012–2019 mais 10 p.p. A janela fica fixada por esta regra **antes** de calcular E2 a E5.
- **E2, efeito de visita:** Δvis(t) = H com visitas 2 a 5 − H com visita 1, por trimestre. Médias de Δvis antes da janela (2012T1 até o início), dentro dela e depois.
- **E3, queda só com visita 1:** D_v1 de 2012T1 a 2026T2, nas pontas trimestrais e nas anuais (2012 × 4 trimestres finais até 2026T2). D_v1 − D, com a mesma réplica.
- **E4, composição por visita:** % Branca em 18+ com visita 1 e com visitas 2 a 5, ao longo do tempo. A parada de 2020 em diante aparece na visita 1?
- **E5, queda de 2021 só com visita 1:** D_v1 de 2020T3 a 2021T4, contra o D da Fase 2.

## 4. População

P1, como no C1. Visita = `V1016`. Pesos `V1028` do trimestre; H é invariante à escala do peso, então o subconjunto de visita não é reponderado. Sensibilidade: 18+ ocupados com e sem rendimento (como a R8.2.8), só se E3 passar.

## 5. Método

- **Incerteza:** Rao-Wu 500 réplicas, com estrato e UPA, aplicadas juntas ao total e à visita 1 (D_v1 − D tem a covariância certa). Trimestres independentes nas pontas anuais.
- **Família FDR:** nenhuma. A ficha é exploratória. Especificações: E2 em 3 períodos; E3 em 2 pontas (trimestral, anual); E4 por 2 grupos de visita; E5 em 1 janela; total 8 números com IC.
- **Decisão (descritiva):**
  - **(a) A quebra mexe na queda** se, nas pontas anuais, |D_v1 − D| ≥ 2 p.p. **e** o IC95 de D_v1 − D não contém 0.
  - **(b) O efeito de visita mudou no regime** se o IC95 da diferença entre a média de Δvis dentro e antes da janela não contém 0.
  - **(c) A parada da % Branca vem da coleta** se, de 2020 em diante, a % Branca da visita 1 continua caindo no ritmo de 2012–2019 (inclinação dentro do IC de antes) e a das visitas 2 a 5 para.
  - Sem (a), o C1 segue como está. Com (a), o resultado vai ao Felipe como **sensibilidade**, sem trocar a categoria do C1 sozinho.
- **EMD:** [suposição antes de estimar] a visita 1 tem ~1/5 da amostra. Com EP(H) total ≈ 2,1 p.p. por trimestre, EP(H_v1) ≈ 4,8. Nas pontas anuais, EP(D_v1) ≈ 3,4 e EP(D_v1 − D) ≈ 3,0; **EMD ≈ 8–9 p.p.** Diferenças de 2 a 8 p.p. **não são detectáveis**; sem poder, o resultado diz "não detectado", não "sem efeito".
- **Supressão:** n_kish < 30 por célula de visita × grupo × trimestre.

## 6. Dados

| Fonte | Variáveis | Período | Extrato / arquivo | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | UF, Estrato, UPA, V1008, V1014, V1016, V1028, V2003, V2007, V2008, V20081, V20082, V2009, V2010, VD4002, VD4016, VD4019, deflator; ocupação como na R8.2.4 | 2012T1–2026T2 | `pnadc_extraido_v2`; pares em `data/raw/pnadc_pares_r824` (E1 antes de 2018 pode exigir estender os pares) | público |
| Exploratório da Fase 2 | `r8_f2_repeticao_exploratorio.csv` | 2018T1 em diante | `docs/auditoria` | — |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Respostas carregadas da entrevista anterior** | Δvis muda no regime (b); a parada da % Branca está nas visitas 2 a 5 (c) |
| H2 | **Mudança real na população ou na autodeclaração** | a parada da % Branca também aparece na visita 1; (c) falha |
| H3 | **Seleção de quem respondeu na pandemia** | a visita 1 do regime tem perfil diferente (n e composição); E2 muda sem que E4 mude |
| H4 | **Neutra para a conclusão** | (a) falha com poder: D_v1 ≈ D |

## 8. O que refutaria

H1, se (b) e (c) falharem. H2, se (c) passar. H3, se n e composição da visita 1 no regime ficarem dentro da faixa de 2012–2019. H4, se (a) passar. Sem poder para (a), H4 fica "não testada".

## 9. Armadilhas

- **A visita 1 do regime pode ser selecionada** [INFERIDO]: domicílios novos foram contatados por telefone, e é provável que a resposta tenha caído mais neles. Comparar n e composição da visita 1 antes de ler E2.
- **Pares não são pessoas certas:** a ligação usa domicílio, ordem e sexo/nascimento, como na R8.2.4; erros de ligação parecem troca de cor/raça.
- **Circularidade:** a janela do regime vem dos mesmos dados; por isso ela é fixada em E1 antes de E2–E5.
- **Imputação sem marca:** renda idêntica pode ser imputação do IBGE, não resposta repetida. A ficha não separa as duas.
- **Já vi os números da Fase 2:** os limiares acima foram escritos sabendo que a quebra existe; não sabendo o valor de D_v1, Δvis nem da % Branca por visita.

## 10. Resultados

### 10.0 Regras operacionais fixadas antes de rodar (13/11/2026, antes de E1)

As seções 1–9 deixam estes pontos em aberto; ficam fixados aqui, no commit do código, antes de calcular qualquer número da ficha. Código: `src/auditoria/r8_f211_regime.py`.

1. **E1, denominadores.** Renda: pares ocupados nos dois trimestres com `VD4016` > 0 nos dois; idêntica = `VD4016` nominal igual. Ocupação: ocupados nos dois com `V4010` definido nos dois; idêntica = `V4010` igual. Cor/raça: `V2010` válido (1–5) nos dois. Peso `V1028` do trimestre de origem; grupo pela cor/raça de origem. Pares refeitos com as chaves e o descarte de duplicatas da R8.2.4 (`data/raw/pnadc_pares_r8211`), porque os da R8.2.4 não guardam renda nominal nem ocupação.
2. **Janela.** Média de 2012–2019 = média simples dos pares com origem em 2012–2019 (renda idêntica, total). Um par entra na janela pela regra da §3. Os **trimestres dentro** (E2, E4/H3) vão do trimestre de destino do primeiro par ao trimestre de destino do último par (a resposta carregada aparece na entrevista posterior). Se a janela não for contígua, o intervalo inteiro conta como dentro, e isso é relatado.
3. **H anual.** As 4 pontas trimestrais são agregadas (Σw·y e Σw somados nos 4 trimestres, `V1028`), não a média de 4 H.
4. **Rao-Wu.** Multiplicadores comuns a todos os trimestres, chave Estrato × UPA (54.172 UPAs de 2012T1 a 2026T2), semente 8211, 500 réplicas. Como as UPAs se repetem entre trimestres, isso dá a covariância entre trimestres nas médias de Δvis e nas pontas anuais; a §5 supunha pontas independentes, o que estaria certo só entre 2012 e 2025–26 e subestimaria a variância dentro de cada ponta anual. IC95 = valor ± 1,96 × DP das réplicas (como no C1).
5. **E4 e a regra (c).** % Branca entre 18+ com `V2010` válido. Inclinação = MQO da % trimestral contra o tempo (anos), em 2012T1–2019T4 e em 2020T1–2026T2, por grupo de visita; IC pelas réplicas. "Continua caindo no ritmo" = inclinação da visita 1 em 2020+ dentro do IC95 da inclinação da visita 1 em 2012–2019. "Para" = IC95 da inclinação das visitas 2–5 em 2020+ contém 0.
6. **H3.** "Dentro da faixa" = n de P1 da visita 1 (Branca e Negra) e % Branca da visita 1, nos trimestres dentro, entre o mínimo e o máximo de 2012–2019 (n só pelo mínimo).
7. **Sensibilidade (18+ ocupados com e sem rendimento)** só se (a) passar, como na §4.

### 10.1 Resultados (13/11/2026; exploratórios, fora do FDR)

Commits: regras e código 528be95; E1 e janela 7a4b266 (antes de E2–E5); resultados no commit desta seção. Arquivos: `docs/auditoria/r8_f211_*.csv|json`. Verificação: 38/38 dentro da tolerância (`r8_f211_verif.csv`; `verificacoes_fase2.md`, seção R8.2.11).

**E1, regime [VERIFICADO].** 57 pares de trimestres. Média por período (total):

| Período (origem do par) | Renda nominal idêntica | Ocupação idêntica | Cor/raça idêntica |
|---|---|---|---|
| 2012T1–2019T4 | 35,7% (29,4–41,9) | 63,2% | 83,1% |
| Janela 2020T1–2021T3 | 78,0% (72,9–81,0) | 84,3% | 97,9% |
| 2021T4–2026T1 | 30,7% | 64,3% | 98,5% |

Limiar = 35,70 + 10 = 45,70%. Janela contígua: pares 2020T1–2021T3 → **trimestres dentro 2020T2–2021T4**. Branca e Negra seguem o mesmo padrão (renda idêntica 38,3/79,2/32,4% e 33,2/77,0/29,3%). Cor/raça idêntica sobe de 83% para 98% e não volta, agora com a série desde 2012.

**E2–E5 [VERIFICADO; IC por Rao-Wu comum, 500 réplicas].**

| Estatística | Valor | IC95 |
|---|---|---|
| E2 Δvis médio antes (33 tri) | +1,60 | 0,39 a 2,80 |
| E2 Δvis médio dentro (7 tri) | −1,08 | −7,16 a 5,01 |
| E2 Δvis médio depois (18 tri) | −0,81 | −2,38 a 0,77 |
| **(b)** dentro − antes | −2,67 | −9,00 a 3,66 |
| E3 D, trimestral 2012T1 × 2026T2 | 8,58 | 2,50 a 14,66 |
| E3 D_v1, trimestral | 2,37 | −11,63 a 16,36 |
| E3 D_v1 − D, trimestral | −6,22 | −18,23 a 5,79 |
| E3 D, anual 2012 × 2025T3–2026T2 | 8,15 | 2,76 a 13,55 |
| E3 D_v1, anual | 5,90 | −1,05 a 12,85 |
| **(a)** D_v1 − D, anual | −2,25 | −7,69 a 3,18 |
| E5 D 2020T3 × 2021T4 | 13,86 | 4,96 a 22,75 |
| E5 D_v1 2020T3 × 2021T4 | 12,31 | −9,10 a 33,73 |
| E5 D_v1 − D | −1,54 | −20,07 a 16,98 |
| E4 inclinação % Branca, v1, 2012–2019 (p.p./ano) | −0,74 | −0,85 a −0,63 |
| E4 inclinação % Branca, v1, 2020–2026T2 | −0,48 | −0,62 a −0,33 |
| E4 inclinação % Branca, v2–5, 2012–2019 | −0,66 | −0,77 a −0,56 |
| E4 inclinação % Branca, v2–5, 2020–2026T2 | −0,22 | −0,34 a −0,10 |

H = razão de médias − 1, P1, Branca × Negra (Preta + Parda), `V1028`; D em p.p. de H. EP de D_v1 − D anual = 2,77 (suposição da §5: 3,0); **EMD ≈ 2,8 × 2,77 ≈ 7,8 p.p.** Nenhuma célula visita × grupo × trimestre com n de Kish < 30. O EP de D trimestral total (3,10) difere do C1 (3,03) só pelos multiplicadores (comuns aqui, por trimestre no C1); o ponto é o mesmo (74,245 e 65,663).

**Regras de decisão (§5), como escritas:**

- **(a) não passa.** |D_v1 − D| = 2,25 ≥ 2, mas o IC contém 0. Com EMD ≈ 8 p.p., é **"não detectado", não "sem efeito"** [VERIFICADO o número; INFERIDO a leitura]. A queda só com visita 1 é menor no ponto (5,90 contra 8,15), e o IC dela inclui 0 por falta de amostra. O C1 segue como está (§5). A sensibilidade "com e sem rendimento" não roda (§4, §10.0 item 7).
- **(b) não passa.** O efeito de visita médio no regime não difere do de antes (IC −9,0 a 3,7). Antes da janela já havia efeito de visita: Δvis +1,60 (IC 0,39 a 2,80), isto é, H maior nas visitas 2–5 que na 1.
- **(c) não passa nas duas partes.** A inclinação da visita 1 em 2020+ (−0,48) fica fora do IC de antes (mais lenta), e a das visitas 2–5 (−0,22) **não** para (IC exclui 0).

**H3, seleção da visita 1 no regime: não refutada.** O n de P1 da visita 1 cai fora da faixa de 2012–2019 (Branca: mínimo 6.141 dentro contra 18.436 antes; Negra: 7.938 contra 24.124); a % Branca da visita 1 fica dentro da faixa (43,5–45,7 contra 42,8–48,2) [VERIFICADO].

**Leitura pelas hipóteses (§8):** H1 (respostas carregadas) **refutada pela regra**, porque (b) e (c) falham. H2 (mudança real) **não refutada** ((c) não passa). H3 **não refutada** (n fora da faixa). H4 (neutra) **não testada**: (a) falha sem poder abaixo de ~8 p.p.

**Achado fora das regras [VERIFICADO os números; HIPÓTESE a causa].** A "parada" da % Branca (Desvio 23: 42,66 → 42,65 de 2019T4 a 2026T2) é coincidência das pontas, não platô. Nas duas visitas a % Branca **sobe** dentro da janela (visita 1: 43,07 em 2019T4 → 45,72 em 2020T4; visitas 2–5: 42,56 → 44,35 em 2021T1) e **volta a cair** depois (visitas 2–5: 43,78 em 2022T1 → 42,67 em 2026T2; visita 1: 43,17 → 42,60). Uma subida que aparece também na visita 1, com n caindo até 1/3, é compatível com seleção de quem respondeu por telefone (H3), não com resposta carregada (H1). Isso explica por que as inclinações de 2020+ ficam negativas e mais lentas: a regra (c), linear, não estava desenhada para um calombo. A regra **não** foi reescrita; o achado fica registrado como exploratório.

**Descritivo, fora das regras:** Δvis depois − antes = −2,40 (IC −4,40 a −0,40). O efeito de visita positivo de 2012–2019 some depois do regime [VERIFICADO]; a causa não é identificável aqui.

**Consequência para o C1 [INFERIDO].** Nada muda na categoria ("par de contexto"). Com visita 1 só, a queda anual seria 5,9 p.p. (IC −1,1 a 12,9): fica relatado como sensibilidade sem poder, não como faixa nova.

## 11. Afirmações permitidas

*(depende da decisão do Felipe.)* Proposta:

- "Entre 2020 e 2021, a PNAD Contínua repetiu a renda declarada de uma entrevista para a outra em cerca de 78% dos casos, contra cerca de 36% antes e 31% depois [VERIFICADO]; o microdado não separa resposta repetida de imputação do IBGE."
- "Usando só a primeira entrevista de cada domicílio, a queda do hiato de 2012 a 2025–26 fica em 5,9 p.p. (IC −1,1 a 12,9), contra 8,2 com todas; a diferença não é detectável com a amostra disponível (efeito mínimo detectável ≈ 8 p.p.)." (exploratória)
- "A participação de brancos entre adultos subiu em 2020–21 e voltou a cair depois; não se pode dizer que a composição racial parou em 2020."

## 12. Afirmações proibidas

- "A queda do hiato é artefato da pandemia" ou "não é artefato" a partir desta ficha sozinha.
- "As respostas foram copiadas" sem distinguir de imputação do IBGE.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-11-13 | Claude Code | §10.0 regras operacionais (antes de rodar); §10.1 resultados; §11 proposta |

## 14. Decisões do Felipe

- 13/11/2026: "então, pode abrir" — ficha aberta como exploratória (Desvio 23).
- 25/11/2026: "Aprovo as duas" (25/11/2026, resposta à pergunta sobre a §11 de R8.1.1 e R8.2.11) — §11 aprovada como redigida; a ficha segue exploratória (Desvio 23).
