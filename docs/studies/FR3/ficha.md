# Ficha de pesquisa — `FR3` · A queda de 2021 aparece na RAIS? (hiato formal Branca × Negra, 2019→2022)

| Campo | Valor |
|---|---|
| ID no plano | `FR3` (roteiro da Fase R, F3; `docs/auditoria/relatorio_faseR.md`, problema 3 e pergunta 1) |
| Onda | Fase R (reavaliação), roteiro de fechamento |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-27 / 2026-11-27 |
| Estado de publicação | **Aprovado com ressalvas** (§11 aprovada pelo Felipe em 28/11/2026) |
| PR | `faseR/f1` (branch de trabalho da Fase R) |

> Seções 1–9 e 12 escritas **antes** de baixar ou abrir qualquer arquivo da RAIS (27/11/2026). Vi só a listagem do
> FTP do PDET (nomes e tamanhos dos `RAIS_VINC_PUB_*.7z` de 2019 a 2022).
>
> **Não é pré-registro cego quanto à PNADC.** Conheço: a queda do hiato P1 (todos os ocupados) de ~10 p.p. ao longo de
> 2021 (R8.1.3: rampa 2020T4→2021T4); 13,9 p.p. de 2020T3 a 2021T4 (faseR_f1). **Não conheço** o hiato só dos
> empregados formais na PNADC, nem nada da RAIS.

## 1. Pergunta

O hiato de rendimento entre vínculos formais de pessoas brancas e negras caiu de 2019 para 2022 num registro
administrativo (RAIS), que não depende de entrevista, de quem responde nem de coleta por telefone? E caiu tanto quanto
o mesmo hiato, no mesmo recorte formal, medido pela PNADC?

## 2. Tipo

`D` (validação cruzada entre fontes). Não identifica mecanismo da queda; só testa uma rival.

## 3. Estimando

- **RAIS:** H_RAIS(a) = 100 × (média Branca / média Negra − 1) da remuneração de dezembro (nominal) dos vínculos ativos
  em 31/12 do ano a; Negra = Preta + Parda. Δ_RAIS = H_RAIS(2019) − H_RAIS(2022), em p.p. (censo de vínculos: sem erro
  amostral).
- **PNADC formal (comparador):** H_PF(a) = mesma razão com `VD4016` (habitual, nominal) dos ocupados 18+ com
  `VD4009` ∈ {01 privado com carteira, 03 doméstico com carteira, 05 público com carteira, 07 militar/estatutário},
  no **4º trimestre** do ano a (para casar com dezembro); Δ_PF = H_PF(2019T4) − H_PF(2022T4), com EP por Taylor
  conjunto (Estrato/UPA; `faseR_f1_tendencia`), IC 95%.
- **Série:** H_RAIS e H_PF em 2019, 2020, 2021 e 2022 (descritivo: onde a queda acontece).

## 4. População

- **RAIS:** vínculos com `Vínculo Ativo 31/12` = 1, idade ≥ 18, remuneração de dezembro > 0, raça/cor Branca, Preta
  ou Parda (Indígena, Amarela, não identificado e ignorado fora). Unidade = vínculo (uma pessoa com dois vínculos conta
  duas vezes). Os códigos de raça/cor e os nomes de coluna serão lidos do **dicionário/layout** do PDET antes de
  agregar; se o dicionário não for achado, os códigos são conferidos pela distribuição de raça/cor no Brasil contra a
  PNADC formal (sem olhar renda).
- **PNADC formal:** acima. Diferenças de universo conhecidas: raça na RAIS é informada pelo empregador (na PNADC,
  pelo morador); a RAIS conta vínculos, não pessoas; remuneração de dezembro × renda habitual do trabalho principal.

## 5. Método

1. Baixar `RAIS_VINC_PUB_*.7z` de 2019–2022 (FTP público do PDET), registrar SHA-256 e tamanho; descompactar com o
   7-Zip uma região por vez; ler só as colunas necessárias com DuckDB; agregar por ano × raça (soma de remuneração e
   contagem); apagar o .txt. Script: `src/auditoria/faseR_f3_rais.py`.
2. PNADC formal pelo extrato em uso (2019T4–2022T4) com o mesmo script.
3. Sensibilidades (publicadas, não decidem): remuneração **média do ano** (`Vl Remun Média Nom`) no lugar de dezembro;
   só setor privado (sem estatutários; PNADC só `VD4009` 01); PNADC com média anual dos 4 trimestres.

## 6. Dados

| Fonte | Variáveis | Período | Acesso |
|---|---|---|---|
| RAIS Vínculos (PDET/MTE), `RAIS_VINC_PUB_*` | raça/cor, idade, vínculo ativo 31/12, remuneração dez. e média, natureza jurídica/tipo de vínculo | 2019–2022 | público (ftp.mtps.gov.br/pdet/microdados/RAIS) |
| PNADC trimestral (extrato v2 em uso) | V2010, VD4009, VD4016, V1028, Estrato, UPA | 2019T4–2022T4 | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que prevê |
|---|---|---|
| H1 | A queda é real no mercado formal | Δ_RAIS positivo e perto de Δ_PF |
| H2 | A queda nos formais da PNADC vem da coleta/resposta (telefone, quem responde) | Δ_RAIS ≈ 0 ou muito menor que Δ_PF |
| H3 | A queda está nos informais (PNADC) | Δ_PF ≈ 0: o teste RAIS não tem o que confirmar |
| H4 | Diferença de definição de raça (empregador × autodeclaração) | níveis de H diferentes nas duas fontes, variações parecidas |

## 8. Critério de decisão (fixado antes; pode dar os dois lados)

Primeiro o comparador:

- **(0) Sem poder:** se o IC 95% de Δ_PF contiver 0, a queda **não está nos formais da PNADC** (H3), e a RAIS não
  testa a rival para a queda publicada. Reporta-se Δ_RAIS, mas a leitura é "a RAIS não pode confirmar nem refutar".

Com Δ_PF > 0 (IC acima de 0):

- **(A) A queda aparece na RAIS:** Δ_RAIS ≥ 1 p.p. **e** Δ_RAIS dentro do IC 95% de Δ_PF (ou acima dele).
- **(B) A queda não aparece na RAIS:** Δ_RAIS < 1 p.p. **ou** Δ_RAIS ≤ ⅓ de Δ_PF, **e** abaixo do IC 95% de Δ_PF.
- **(C) Parcial:** qualquer outro caso (Δ_RAIS positivo, abaixo do IC de Δ_PF e acima de ⅓ de Δ_PF).

As sensibilidades da §5.3 são publicadas ao lado; se alguma trocar a categoria, o relatório destaca, mas a regra
acima decide.

**Como cada resultado muda o texto sobre a rival "não resposta/coleta por telefone"** (README, R8.2.0 e R8.1.3):

| Resultado | Texto |
|---|---|
| (A) | "Nos empregos formais, a queda aparece também na RAIS, registro administrativo que não depende de entrevista: para esses trabalhadores, a mudança de coleta não explica a queda. Para os informais, a rival continua aberta." |
| (B) | "Nos empregos formais, a RAIS não mostra a queda que a PNADC mostra. Isso é compatível com a rival de coleta/resposta (ou com diferenças de definição entre as fontes) e enfraquece a leitura de que a queda é real." O texto público da queda passa a ter essa ressalva ao lado da faixa. |
| (C) | "Na RAIS, a queda dos formais é menor que na PNADC (X × Y p.p.): parte da queda medida pode vir da coleta ou da definição; a rival não é descartada." |
| (0) | "A queda não aparece entre os formais da PNADC; a RAIS, que só cobre formais, não testa a rival para a queda publicada." |

## 9. Armadilhas

- Raça na RAIS informada pelo empregador e com "não identificado"; a fração não identificada pode mudar entre anos. Ela
  é reportada por ano; se variar mais de 5 p.p. entre 2019 e 2022, o resultado vem com essa ressalva.
- RAIS 2020–2022 passou a vir do eSocial para parte das empresas (mudança de captação); reportada, não corrigida.
- Vínculo ≠ pessoa; dezembro ≠ habitual; RAIS inclui menores aprendizes e intermitentes (remuneração > 0 tira os sem
  pagamento em dezembro).
- Remuneração com valores extremos/erros de digitação: sem aparo na regra; aparo em 1%/99% só como sensibilidade se
  houver valor acima de R$ 1 milhão.
- A RAIS é censo: diferença RAIS × PNADC não tem IC próprio; a comparação usa o IC da PNADC.

> **Nota de execução (27/11/2026, depois do pré-registro, antes de agregar):** para conferir a leitura do arquivo, vi
> as 6 primeiras linhas e a média da remuneração de dezembro por código de raça numa amostra de 200 mil linhas do
> Centro-Oeste 2019, **incluindo vínculos inativos em 31/12** (não é o estimando). Achei o código **99**, que o
> dicionário não lista; pela observação do layout ("dados fora da lista: considerar como ignorado"), conta como sem
> raça, junto com 9 e −1. Nenhuma regra da §8 foi mudada.

> **Mudança de escopo (27/11/2026, decisão do Felipe: "pode seguir", resposta à proposta de cortar 2020/2021):** a
> RAIS fica só em 2019 e 2022 (o estimando da §3); 2020 e 2021 saem da RAIS (eram só a série descritiva) porque o FTP
> do PDET entrega ~400 KB/s. A PNADC formal segue com os 4 anos. Feito depois de ver o comparador (Δ_PF), que já põe o
> resultado na categoria (0) pela §8; a regra não mudou.

## 10. Resultados

Rodado em 27/11/2026 (`python -m src.auditoria.faseR_f3_rais resultado`; relatório `docs/auditoria/faseR_f3.md`,
tabelas `faseR_f3_rais.csv` e `faseR_f3_pnadc_formal.csv`). RAIS 2019 e 2022 (SHA-256 de cada 7z em
`data/raw/externos/rais/<ano>/_fonte.json`).

| | 2019 | 2022 | Δ 2019→2022 |
|---|---|---|---|
| PNADC formal, 4º tri (comparador) | 48,2 | 45,3 | 2,9 (EP 2,8; IC −2,6 a 8,4) |
| RAIS, remuneração de dezembro (principal) | 44,8 | 47,2 | −2,4 |
| RAIS, remuneração média do ano | 43,9 | 51,1 | −7,2 |
| RAIS, só setor privado (× PNADC `VD4009` 01: Δ 5,5, EP 3,5) | 44,7 | 47,2 | −2,5 |

**Categoria pela §8: (0) sem poder**, nas três especificações [VERIFICADO]: o IC de Δ_PF contém 0. A queda não aparece
com precisão entre os formais da PNADC, e a RAIS não pode confirmar nem refutar a rival de coleta/resposta para a
queda publicada. Descritivamente, e contra a tese: na RAIS o hiato dos vínculos formais **subiu** de 2019 para 2022
em todas as especificações.

Armadilhas medidas: vínculos sem raça (9, −1 e 99) 29,1% (2019) e 33,4% (2022) — abaixo do limite de 5 p.p. de
variação, mas o nível é alto: um terço dos vínculos fica fora, e a raça é informada pelo empregador. Maior
remuneração de dezembro R$ 181.810 (sem aparo: abaixo de R$ 1 milhão). 43,0 milhões de vínculos em 2019 e 48,0 em
2022. Na PNADC formal, a queda se concentra de 2020T4 para 2021T4 (47,7 → 43,6).

## 11. Afirmações permitidas

(Aprovada pelo Felipe em 28/11/2026: "aprovado e autorizado".) "Entre os empregados formais, a PNADC mostra só 2,9 p.p. de queda de 2019 para
2022 (IC −2,6 a 8,4), e a RAIS, registro administrativo que não depende de entrevista, mostra o hiato dos vínculos
subindo 2,4 p.p. (de 44,8% para 47,2%; 29% a 33% dos vínculos sem raça): a queda não aparece com precisão entre os
formais, e a RAIS não testa a rival da mudança de coleta e de quem responde, que segue aberta."

## 12. Afirmações proibidas

- "A RAIS prova que a queda é real/artefato" (testa só formais e só a rival de coleta).
- Ler a RAIS como hiato de pessoas (é de vínculos).
- Qualquer leitura causal da queda.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-27 | Claude Code | criação (seções 1–9 e 12 antes de abrir a RAIS) |

## 14. Decisões do Felipe

- 27/11/2026: "pode seguir" — RAIS só em 2019 e 2022.
- 28/11/2026: "aprovado e autorizado" — §10, §11 e a frase do README aprovadas; commit autorizado.
