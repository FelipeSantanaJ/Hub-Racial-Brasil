# Ficha de pesquisa — `R8.2.11` · Quebra de regime na coleta (2020–2021): ela mexe na queda do hiato?

| Campo | Valor |
|---|---|
| ID no plano | `R8.2.11` (fora do plano; proposta no Desvio 23 de `docs/rumo8/ESTADO.md`; aberta por decisão do Felipe em 13/11/2026) |
| Onda | Rumo ao 8, depois da Fase 2 (antes da Fase 3) |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Bloqueado** (pré-registro) |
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

*(resultados a preencher depois de rodar)*

## 11. Afirmações permitidas

*(a preencher; depende da decisão do Felipe)*

## 12. Afirmações proibidas

- "A queda do hiato é artefato da pandemia" ou "não é artefato" a partir desta ficha sozinha.
- "As respostas foram copiadas" sem distinguir de imputação do IBGE.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

- 13/11/2026: "então, pode abrir" — ficha aberta como exploratória (Desvio 23).
