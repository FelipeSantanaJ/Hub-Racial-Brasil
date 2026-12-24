# Ficha de pesquisa — `I1` · Censo 2022 × PNAD Contínua: o hiato de renda e a composição racial batem?

| Campo | Valor |
|---|---|
| ID no plano | `I1` (novo, Onda 6 "Integração"; responde também F1 e a parte "indígenas em amostra grande" do mapa de fontes) |
| Onda | 6 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-10-20 / 2026-10-20 |
| Estado de publicação | **Aprovado com ressalvas** (aprovado pelo Felipe em 20/10/2026) |
| PR | `onda6/integracao` |

> Seções 1–9 escritas **antes** de rodar (20/10/2026). Os microdados de acesso público do Censo 2022 (amostra) só
> identificam a UF; município e área de ponderação ficam no acesso controlado.

## 1. Pergunta

Medidos da mesma forma, o hiato de renda do trabalho Branca × Negra (e × Indígena) e a composição racial dos adultos
no Censo 2022 coincidem com os da PNAD Contínua do 3º trimestre de 2022 — no Brasil e por UF?

## 2. Tipo

`D` (validação externa da fonte principal do Hub). **Não permite concluir** qual das duas fontes está "certa": são
instrumentos diferentes (questionário, informante, período de referência, peso).

## 3. Estimando

- **Composição:** % de pessoas de 18+ que se declaram Branca, Preta, Parda, Indígena — Censo × PNADC 2022T3.
- **Hiato de renda:** entre ocupados de 18+ com rendimento habitual de **todos os trabalhos** > 0 (Censo: P1080;
  PNADC: VD4019, o mesmo conceito — o Censo não separa o trabalho principal): (a) razão das médias Branca ÷ Negra − 1
  (%); (b) diferença das médias de ln renda (lp); também Branca × Indígena, Preta e Parda. Brasil e 27 UFs.
- **Concordância:** diferença Censo − PNADC em cada medida, Brasil e UF; correlação entre UFs dos hiatos das duas
  fontes.

## 4. População

Pessoas de 18+ em domicílios particulares (Censo: espécie 01/05; PNADC: domicílios particulares); ocupados com renda
> 0 para o hiato. Ignorado sempre fora. **Sensibilidade:** renda até o P99,9 de cada fonte (valores extremos do Censo
sem a crítica da PNADC); Censo só com rendimento não imputado (se houver marca de imputação na P1080).

> **Nota da revisão 5 (23/12/2026):** o registro prévio acima (§3 e §4) diz 18+; a execução usa **20+** nas duas fontes, porque o Censo público só traz a idade em faixas de 5 anos (P0180). O desvio está declarado no §10 desde 20/10/2026; o texto do registro fica como foi escrito. Na revisão 5, item 8 (`docs/auditoria/revisao5_item8.md`), 20+ é P0180 de 05 a 17 (a categoria 99 não é idade e fica fora).

## 5. Método

- **Censo:** médias ponderadas por P0110 (peso público). EP **aproximado** por linearização com o domicílio (P0100)
  como conglomerado e a UF como estrato — o desenho real (áreas de ponderação, setores) não está no arquivo público;
  com milhões de pessoas o erro amostral é pequeno perto das diferenças de medição.
- **PNADC 2022T3:** linearização Estrato/UPA do Hub (`variancia`).
- **Regra de concordância (pré-registrada):** diferença Brasil no hiato (razão) ≤ 5 p.p. = "concordam"; 5–10 =
  "concordam com ressalva"; > 10 = "discordam" e a ficha investiga a fonte da diferença (renda extrema, composição).
- **Família FDR:** diferenças Censo − PNADC por UF × medida (BH).

## 6. Dados

| Fonte | Variáveis | Período | Arquivo | Acesso |
|---|---|---|---|---|
| IBGE, Censo 2022, microdados da amostra (acesso público) | P0020 (UF), P0100, P0110, P0130, P0180 (idade), P0210 (cor), P0950 (ocupada), P1080 (renda de todos os trabalhos) | jul/2022 | `data/raw/externos/censo_2022/microdados/*.zip` | público (FTP IBGE), baixado em 20/10/2026 |
| PNAD Contínua trimestral | V2010, V2009, VD4002, VD4019, V1028, Estrato, UPA | 2022T3 | `data/raw/pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **As fontes concordam** | diferença no hiato (razão) ≤ 5 p.p. no Brasil; correlação entre UFs ≥ 0,8 |
| H2 | **O Censo capta mais renda no topo** (sem teto de crítica) | hiato maior no Censo, e a diferença some ao cortar no P99,9 |
| H3 | **A PNADC 2022 tem a composição antiga** (pesos calibrados em projeções anteriores ao Censo 2022) | % parda maior e % branca menor no Censo que na PNADC 2022T3 em ≥ 2 p.p. |
| H4 | **Indígenas diferentes** (o Censo 2022 ampliou a captação de indígenas) | % indígena maior no Censo; hiato Branca × Indígena difere > 10 p.p. |

## 8. O que refutaria

H1 é refutada se a diferença Brasil no hiato (razão) for > 10 p.p. ou a correlação entre UFs < 0,6. As demais, pelo
critério de cada uma.

## 9. Armadilhas

- Período: Censo = mês de referência julho/2022; PNADC 2022T3 = jul–set; inflação pequena entre os dois.
- Renda: no Censo é de todos os trabalhos (P1080) e pode ter valores declarados sem crítica; a PNADC também tem
  imputação. O Hub usa VD4016 (trabalho principal) como referência: aqui se usa VD4019 só para comparar com o Censo.
- Quem responde: no Censo, um morador responde por todos com mais frequência (informante proxy).
- Peso do arquivo público do Censo é próprio da versão pública (P0110).
- Composição racial: diferença pode refletir pesos da PNADC (reponderação, F6) e não a autodeclaração.

## 10. Resultados

Tabela: `i1_censo_pnadc` (`src/processing/bloco_integracao.py`, `--so i1`). Censo: 21,5 milhões de pessoas na amostra
pública; pesos somam 203,08 milhões (oficial: 203,1 mi).

**Desvio do registro prévio (declarado):** o arquivo público do Censo traz a idade só em faixas de 5 anos (P0180 é
categoria: 15–19, 20–24…); "18+" não é recortável. As duas fontes passaram para **20+**. Uma primeira rodada tratou
P0180 como idade em anos (erro de leitura do layout, meu) e gerou uma composição impossível (18% brancos, 18%
indígenas); foi descartada antes de qualquer interpretação.

| Brasil, 20+ | Censo 2022 | PNADC 2022T3 | Censo − PNADC (IC 95%) |
|---|---|---|---|
| % Branca | 44,1 | 43,9 | +0,2 (−0,2 a 0,6) |
| % Negra (preta + parda) | 54,9 | 54,8 | +0,1 (−0,3 a 0,5) |
| % Indígena | 0,48 | 0,43 | +0,05 (0,01 a 0,09) |
| Renda média de todos os trabalhos — Branca | R$ 3.751 | R$ 3.559 | +R$ 192 |
| — Negra | R$ 2.211 | R$ 2.139 | +R$ 71 |
| — Indígena | R$ 1.730 | R$ 2.543 (n = 958) | −R$ 813 |
| **Hiato Branca × Negra (razão − 1)** | **69,7%** | **66,4%** | **+3,3 p.p. (−1,2 a 7,9)** |
| Hiato Branca × Negra (ln) | 0,424 | 0,432 | −0,008 (−0,025 a 0,008) |
| Hiato Branca × Preta / × Parda | 78,5% / 67,5% | 69,2% / 65,6% | +9,3 / +1,8 |
| **Hiato Branca × Indígena (razão − 1)** | **116,8%** | **40,0%** | **+76,9 p.p. (43 a 111)** |

Renda até o P99,9: hiato Branca × Negra 64,8% (Censo) × 64,0% (PNADC), diferença +0,8. Só renda não imputada no
Censo: 70,2%. **Correlação entre as 27 UFs** do hiato Branca × Negra: **0,59** (Branca × Indígena: 0,49); nas UFs a
PNADC tem IC largos (amostra estadual pequena).

**Leitura das hipóteses**

- **H1 (as fontes concordam): refutada pelo critério** (correlação entre UFs < 0,6; ver adendo 10B). Redação original, que partia o critério em dois: "confirmada no Brasil, refutada nas UFs" — diferença nacional de 3,3 p.p. (≤ 5:
  "concordam"), mas a correlação entre UFs (0,59) fica abaixo do limiar pré-registrado de 0,6. Leitura: o hiato
  nacional da PNADC é validado pelo Censo; hiatos por UF da PNADC num único trimestre não devem ser lidos isoladamente.
- **H2 (Censo capta mais o topo): compatível** — a diferença cai de 3,3 para 0,8 p.p. ao cortar no P99,9.
- **H3 (composição antiga na PNADC): refutada** — composição igual em ±0,2 p.p. (os pesos do extrato v2 já estão
  calibrados após o Censo).
- **H4 (indígenas diferentes): confirmada** — o Censo mostra um hiato Branca × Indígena de 117%, quase o triplo do da
  PNADC (40%, com 958 indígenas na amostra). Os números indígenas de renda da PNADC são frágeis.

<!-- r8f3:inicio -->
### 10B. Adendo Rumo ao 8, Fase 3 (14/11/2026): critério e cortes de renda

Origem: R8.3.4 (`r8_f3_i1_decisao.json`, `r8_f3_i1_cortes.csv`). **Correção da leitura de H1 (acima):** a seção 8
diz que H1 é refutada se a diferença Brasil for > 10 p.p. **ou** a correlação entre UFs < 0,6. A correlação foi
0,586. Logo, **H1 é refutada pelo critério** (anexo C, C4). A redação anterior ("confirmada no Brasil,
refutada nas UFs") partia o critério em dois e não vale.

| Medida | Valor | Limiar | Resultado |
|---|---|---|---|
| Diferença Brasil (Censo − PNADC) | 3,3 p.p. (EMD 6,5) | ≤ 10 p.p. | passa |
| Pearson entre 27 UFs | **0,586** | ≥ 0,6 | **falha** |

Ressalvas à parte, sem limiar e sem mudar o resultado: Spearman 0,604; correlação disatenuada
0,783 (confiabilidade λ Censo 0,94, PNADC 0,60).

**Âncora da validação: cortes de renda (Brasil, hiato Branca × Negra, razão − 1, %).** Por exclusão (como a Passada
B; Desvio 29) e por truncamento:

| Corte | Censo / PNADC (exclusão) | Dif. (IC 95%) | Censo / PNADC (truncamento) |
|---|---|---|---|
| R$ 10 mil | 39,1 / 40,2 | −1,1 (−3,1 a 0,9) | 50,7 / 51,2 |
| R$ 20 mil | 53,4 / 53,8 | −0,3 (−3,2 a 2,5) | 61,1 / 60,7 |
| R$ 30 mil | 60,3 / 59,4 | 1,0 (−2,5 a 4,4) | 64,4 / 63,9 |
| R$ 50 mil | 64,8 / 64,0 | 0,8 (−3,0 a 4,6) | 66,6 / 66,0 |

Com qualquer corte entre R$ 10 e 50 mil, as fontes ficam a no máximo 1,1 p.p.; nenhuma diferença
é significativa (BH). A diferença sem corte vem da cauda de renda alta [VERIFICADO no ponto; INFERIDO na origem].

**Proposta de nova redação da seção 11** (aguarda decisão do Felipe; a seção 11 abaixo segue valendo até lá; texto público só na Fase 8)

- Sai: "O Censo 2022 confirma o hiato de renda medido pela PNAD Contínua" (vira afirmação proibida).
- Entra: "Pelo critério fixado antes da comparação, a validação Censo × PNADC falhou nas UFs: a correlação entre os
  estados foi 0,586, abaixo do limiar de 0,6. Corrigida pelo ruído amostral da PNADC por UF, seria
  0,78, o que não muda o resultado do critério."
- Entra: "No Brasil, as duas fontes ficam a 3,3 p.p. uma da outra (sem diferença detectada; menor
  diferença detectável ≈ 6,5 p.p.); entre quem ganha até R$ 50 mil, a distância cai para no máximo
  1,1 p.p."
- A frase sobre indígenas: ver R8.2.9 e C5 (PNADC fora de peças de renda indígena).
<!-- r8f3:fim -->

## 11. Afirmações permitidas

Redação do adendo 10B, aprovada em 21/11/2026 (§14):

- "Pelo critério fixado antes da comparação, a validação Censo × PNADC falhou nas UFs: a correlação entre os
  estados foi 0,586, abaixo do limiar de 0,6. Corrigida pelo ruído amostral da PNADC por UF, seria
  0,78, o que não muda o resultado do critério."
- "No Brasil, as duas fontes ficam a 3,3 p.p. uma da outra (sem diferença detectada; menor
  diferença detectável ≈ 6,5 p.p.); entre quem ganha até R$ 50 mil, a distância cai para no máximo
  1,1 p.p."
- Indígenas (R8.2.9, C5): "A PNADC não é usada para renda indígena; o Censo 2022 é a referência, com detalhamento só
  por UF."

## 12. Afirmações proibidas

- "O Censo prova que a PNADC está errada" (ou o contrário).
- Citar o hiato Branca × Indígena da PNADC sem a comparação com o Censo 2022.
- Comparar hiatos por UF da PNADC de um único trimestre como se fossem precisos.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-10-20 | Claude Code | criação (seções 1–9 antes de rodar) |
| 2026-10-20 | Claude Code | resultados; desvio: 18+ → 20+ (idade em faixas no Censo público) |
| 2026-12-23 | Claude Code | §4: nota apontando o desvio 18+ → 20+ do §10 junto ao registro prévio; achado da revisão 5, item 8. Sem mudança de número |
| 2026-12-24 | Claude Code | a nota de 23/12 vira o Desvio 90 (`docs/DESVIOS.md`), posterior ao resultado; sem mudança de número nem do registro prévio |
| 2026-11-14 | Claude Code | Rumo ao 8, Fase 3: H1 "refutada pelo critério" (§10); adendo 10B (cortes de renda); proposta de §11 |

## 14. Decisões do Felipe
- 21/11/2026: "Desvio 70: a; 71: b; 72: a" — Desvio 70 (a): proposta do adendo 10B aprovada como redigida (Fase 8 aplica nos textos públicos).
