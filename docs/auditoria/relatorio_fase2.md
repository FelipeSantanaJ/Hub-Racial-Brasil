# Relatório — Fase 2 do Rumo ao 8 (Estimando, população e rivais da queda de 2021)

Data: 08/11/2026. Branch `rumo8/fase2`, a partir de `rumo8/fase1` (Desvio 17), sem push. Fichas: R8.2.0 a R8.2.10. Verificações: [verificacoes_fase2.md](verificacoes_fase2.md). Todos os números saem de `src/auditoria/r8_f2_relatorio.py`.

## ⚠️ Critérios do anexo C que dispararam

| Critério | Resultado |
|---|---|
| **C1, queda** | **Manchete mantida com par de contexto.** Faixa 8,08 a 12,48 p.p.; IC 3,09 a 17,39 |
| **C1, composição** | **Não dispara.** Parcela 17,8% (IC −15,8 a 35,9) |
| **C5, Indígena** | **Dispara. PNADC fora de toda peça sobre renda indígena.** Resíduo 12,2 (IC 1,1 a 23,3) |

Frase proposta para o C1: "Entre quem trabalha e tem renda, o quanto a renda média de pessoas brancas supera a de pessoas negras caiu de 74,2% (2012T1) para 65,7% (2026T2). Considerando renda ausente e mudança de classificação, a queda fica entre 8,1 e 12,5 p.p. (IC95% 3,1 a 17,4); o resultado depende de suposições sobre quem muda de classificação e sobre a renda imputada pelo IBGE. A queda aparece entre pessoas pardas (10,7 p.p.; IC 5,2 a 16,2). Entre pessoas pretas não foi detectada (−0,2 p.p.; IC −8,0 a 7,5)."

**Sensibilidades que trocam o degrau** (não decidem): Manski (−1,6 sem IC); quem troca com a média branca (LI −3,6); parcela imputada oculta de 5% ou mais (LI −21,3). Sem IC, a regra daria "sem ressalva".

## Os quatro achados que mudam a leitura

1. **A queda aparece entre pardos e não foi detectada entre pretos.** Parda 10,7 p.p. (IC 5,2 a 16,2); Preta −0,2 (IC −8,0 a 7,5); o IC de Preta ainda admite queda. R8.2.10. Nenhum critério do anexo C cobria isso; a frase pública muda se você aprovar.
2. **A não resposta real de rendimento não é observável.** O IBGE imputa e não marca. O que se mede é quem recebe só em benefícios (100% em 5 trimestres). Desvio 20.
3. **Quebra de regime na coleta [exploratório].** Renda nominal idêntica entre entrevistas: 36% → 78% → 31%. Mesma cor/raça: 84% → 98% → 99%, sem voltar. % Branca: 48,42 → 42,66 → 42,65. A causa é [HIPÓTESE]. Desvio 23.
4. **A queda de 2021 é sobretudo nivelamento por baixo:** Branca −16,3%, Negra −9,2%. E a maior parte não aparece entre as mesmas pessoas (0,021 lp, contra ~0,08), com a ressalva do item 3.

## O que foi feito

| Q | Ficha | Resultado |
|---|---|---|
| Q2.1 | R8.2.1 | Tabela raça × trimestre; nenhum contraste "mudou"; o medido não é não resposta |
| Q2.2 | R8.2.2 | Composição muda nas duas janelas com sinais opostos; H sem descontinuidade (EMD alto) |
| Q2.3 | R8.2.3 | Composição 17,8%; P4 19,5 p.p.; mesmo sinal em 5 de 5 coortes |
| Q2.4 | R8.2.4 | t = 6,05 (P1), rebaixado; ρ = 1,184; tabela de limites |
| Q2.5 | R8.2.5 | Regra (a) falha (2020T2, 2024T2); efeito na queda 0,28 e 0,52 p.p. |
| Q2.6 | R8.2.6 | Nivelamento por baixo passa |
| Q2.7 | R8.2.7 | Nenhuma medida mexe em D pela regra; o nível depende do topo |
| Q2.8 | R8.2.8 | Robusta entre ocupados; em todos os 18+, depende dos parâmetros |
| Q2.9 | R8.2.9 | Não explicada; decisão depende da ordem |
| Q2.10 | R8.2.10 | O agrupamento esconde: Preta × Parda |

## Números antes e depois

| Número | Antes | Depois |
|---|---|---|
| Queda 2012T1→2026T2 | 8,6 p.p., sem faixa | faixa 8,1 a 12,5; IC 3,1 a 17,4 |
| Cenário de troca (Passada A) | 2,5 p.p. = −5,9 p.p. | taxa medida com ressalvas; efeito de 9,9 a 2,1 p.p. de queda com t = 3, conforme a seleção |
| Hiato Branca × Indígena na PNADC | 40% | fora de peças (12 trimestres: 67,4) |
| "Negra" como grupo único | queda de 8,6 | Preta −0,2, Parda 10,7 |

## Testes de aceitação

| Critério | Situação |
|---|---|
| C1 avaliado por escrito | **passou** |
| Tabela de limites com taxa MEDIDA | **passou, com ressalva:** a taxa medida não mede deslocamento (decisão "Manter e rebaixar") |
| Não resposta por raça × trimestre publicada | **passou na letra; falhou no objetivo:** a real não é observável |
| Decomposição composição × renda, com IC | **passou**; segundo caminho não fecha |
| Indígena decomposto ou retirado | **passou:** decomposto e retirado |
| Pendências textuais; nada publicado alterado | **passou** |

Suíte: 186 passed. Verificação independente: 39 de 39.

## O que ficou sem verificação

Ver [verificacoes_fase2.md](verificacoes_fase2.md): EPs por bootstrap, grade e hot-deck, fluxos, boa parte da tabela de limites, diagnósticos exploratórios. Citações de método ficaram *(a confirmar)* nesta fase e foram conferidas depois na revisão de 17/12/2026 (T9, `tests/test_referencias_conferidas.py`). O regime de coleta não tem documento do IBGE que o explique.

## O que exige decisão do Felipe

1. **Fichas R8.2.0 a R8.2.10**: aprovar as seções 11 (propostas) e o estado de publicação.
2. **Regime de coleta (Desvio 23)**: abrir a ficha R8.2.11, marcada exploratória, antes da Fase 3? **Recomendo sim:** é a rival mais forte ainda aberta.
3. **Pedido ao IBGE (Fase P)**: taxa de imputação por trimestre e tratamento de respostas no telefone e de V2010 desde 2020. Só redijo se você pedir; o envio é seu.
4. **Preta × Parda**: a frase pública muda para separar os grupos?
5. **Indígena**: a decisão depende da ordem (direta: não explicada; inversa: passaria). Fica a pré-fixada, salvo decisão contrária sua.
6. **Desvios 17 a 23**, no `ESTADO.md`, inclusive o merge da Fase 1 (Desvio 17).
7. **Pendentes da Fase 1**: itens 1–7 do `relatorio_fase1.md` seguem sem resposta.
