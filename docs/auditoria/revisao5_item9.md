# Revisão 5, item 9: comparação entre versões publicadas

Gerado por `src/auditoria/revisao5_versoes.py`; desenho em `revisao5_item9_desenho.md`. Lista completa em `revisao5_item9.csv`. Nenhum resultado do Hub foi alterado.

| Rótulo | Versão | Commit |
|---|---|---|
| V0 | baseline-20261020 | 862de5f |
| V1 | v-rumo8 | 8aff781 |
| V2 | main em 22/12/2026 | dfe2f60 |
| V3 | PR #27 (auditoria/revisao5) | HEAD do branch |

Arquivos `.parquet`, `.csv` e `.json` de `data/processed/` e `docs/auditoria/`, lidos do git. Igual = |Δ| ≤ 1e-09·max(1, |valor|). Arquivos com o mesmo blob nas duas versões não entram na tabela.

## Resumo por par

| Par | registrada | registrada no commit | sem registro | metadados do parquet | só bytes ou metadados | tabela nova | removida |
|---|---|---|---|---|---|---|---|
| V0→V1 | 71 | 0 | 0 | 68 | 168 | 280 | 0 |
| V1→V2 | 7 | 20 | 0 | 1 | 51 | 58 | 0 |
| V2→V3 | 0 | 0 | 0 | 0 | 0 | 3 | 0 |

Categorias:

- **registrada**: o arquivo é citado pelo nome numa linha de documentação acrescentada no par (README e `docs/**/*.md`);
- **registrada no commit**: não é citado pelo nome, mas o commit que o mudou também mudou documentação; olhei os casos e a nota diz o que o registro cobre;
- **sem registro**: mudou e nada o registra (defeito até explicado);
- **metadados do parquet**: o `_meta.json` ao lado do parquet; segue a categoria do parquet;
- **só bytes ou metadados**: blob diferente, valores iguais na tolerância.

## Mudanças sem registro

Nenhuma: toda mudança numérica tem registro pelo nome ou no commit que a fez.

## Registradas só no commit

20 arquivos (V1→V2), commits b5cf5e6:

`r8_f2_universo_hotdeck.csv`, `r8_f5_ef2_condicional.csv`, `r8_f5_ef2_decisao.json`, `r8_f5_ef2_ep_rao_wu.csv`, `r8_f5_ef2_fdr.csv`, `r8_f5_ef4_41_corresidencia.csv`, `r8_f5_ef4_41_resultados.csv`, `r8_f5_ef4_42_pnadc.csv`, `r8_f5_ef4_decisao.json`, `r8_f5_ef7_caminhos.csv`, `r8_f5_ef7_decisao.json`, `r8_f5_ef7_fdr.csv`, `r8_f5_ef7_niveis.csv`, `r8_f5_ef7_niveis_reponderado.csv`, `r8_f5_ef7_verif.csv`, `r8_f5_ef8_cadeia.csv`, `r8_f5_ef8_candidatas.csv`, `r8_f5_ef8_conflitos.csv`, `r8_f5_ef8_mapa.csv`, `r8_f5_ef8_verif.csv`

Nota da revisão: r25 A1: sorteio determinístico (ordem das UPAs fixada antes do Rao–Wu, hot-deck e segregação); registrado em docs/auditoria/r25_reproducao.md §A1 e PR #20. Estimativas pontuais iguais; mudam EP, IC e p. Revisão: nenhuma flag de significância mudou (colunas booleanas iguais); a única classe de decisão que mudou é a de EF7 2025T3–2026T2 Parda PPML, de 'comparáveis' para 'A maior parte fica dentro do nível', já registrada no r25. As maiores diferenças relativas são de valores perto de zero (p-valores de 1e-69, diferenças de 1e-17).

## Maiores mudanças registradas

Dez maiores pela diferença relativa máxima (valores perto de zero inflam a relativa; o exemplo é a célula de maior diferença absoluta).

| Par | Arquivo | Células diferentes | Máx. relativa | Exemplo |
|---|---|---|---|---|
| V0→V1 | `habitacao_hiato_regional.parquet` | 212 de 900 | 23,27 | n_amostra: 851330 → 733019 |
| V0→V1 | `b1_degraus_hiato.parquet` | 108 de 504 | 20,97 | p_valor_bh: 0.202833 → 0.690655 |
| V1→V2 | `r8_f5_ef2_condicional.csv` | 64 de 400 | 19,76 | emd: 3.57737 → 4.21816 |
| V1→V2 | `r8_f5_ef7_verif.csv` | 1 de 244 | 5,155 | diferenca: 2.83974e-10 → 1.74777e-09 |
| V0→V1 | `g1_sensibilidade_rr.parquet` | 134 de 384 | 2,325 | ic_inferior: -20.6572 → -21.3465 |
| V0→V1 | `c4_penalidade_maternidade.parquet` | 257 de 2280 | 1,438 | ic_superior: 1115.5 → 692.997 |
| V1→V2 | `r8_f5_ef4_41_resultados.csv` | 478 de 3852 | 0,9815 | emd: 4.455 → 3.97112 |
| V1→V2 | `r8_f5_ef7_decisao.json` | 67 de 246 | 0,8322 | /2016/decisao/Preta/PPML/ep_superior_menos_basica: 0.8577211196527553 → 0.9500272423465894 |
| V1→V2 | `r8_f5_ef7_fdr.csv` | 4 de 36 | 0,8322 | p: 0.0221371 → 0.0129622 |
| V1→V2 | `c4_penalidade_maternidade.parquet` | 257 de 2280 | 0,7702 | ic_superior: 692.997 → 796.479 |

## Amostra conferida à mão (dez "registrada")

Sorteio de dez linhas "registrada" do CSV (`sample(10, random_state=20261223)`), todas do par V0→V1. Em sete (`hiato_geracao_todas`, `hiato_genero_geracao_pretaparda`, `hiato_capital_interior`, `hiato_faixa_etaria_todas`, `hiato_genero_faixa_etaria_escolaridade_todas`, `hiato_genero_todas`, `sobrequalificacao`) o arquivo está na tabela de `antes_depois_fase1.tabela.md`, que diz o que mudou. Nas outras três a citação pelo nome está num inventário ou num desenho, e o que mudou foi conferido no dado: `extremos_renda_racial` só ganhou as colunas `n_kish`, `cv` e `publicavel` (R8.3.8, CHANGELOG de 14/11); `renda_completa` ganhou `n_kish_renda` e mudou `publicavel_renda` (mesma regra); `desocupacao_por_escolaridade` tem 26 células `NaN → 0` (Desvio 75, extensão do 74). Nenhum falso "registrada" na amostra; o casamento por nome, sozinho, não garante que o registro explique a mudança, e por isso a conferência foi feita no dado.

## Mudanças feitas depois de ver a comparação

Todas no script deste item, nenhuma em resultado do Hub:

1. `_meta.json` ao lado do parquet virou categoria própria ("metadados do parquet"): na primeira rodada os 68 de V0→V1 caíam em "sem registro" porque o radical `x.parquet._meta` não casava com o nome citado.
2. Categoria "registrada no commit" (fora do desenho): os 20 arquivos de V1→V2 regerados pelo r25 A1 não são citados pelo nome; o registro é o `r25_reproducao.md`, mudado no mesmo commit. Olhei os casos e escrevi a nota.
3. Colunas booleanas (`publicavel`, `significativo_*`), também com nulo, deixaram de ser chave e passaram a valor; nulo de um lado e nulo do outro conta como igual. Antes, linhas com flag mudada sumiam da comparação, e `None` × `NaN` contava como mudança (falso positivo meu, achado em d4, d5 e EF2).
4. Conferência do CHANGELOG: meu mapeamento não filtrava a métrica `hiato_pct` e usava a série por "contém"; corrigido, as 17 linhas conferem.
5. O teste confere o relatório contra o CSV, não contra uma nova rodada do script: o script precisa das tags e do histórico completo, que o CI (clone raso) não tem.

## Conferência do CHANGELOG de 25/11 (Fase 1)

Linhas da tabela Antes/Depois da Fase 1 conferidas contra as tags (mapeamento de cada linha para a célula feito por mim, à mão; as linhas de G1 e c4 não foram conferidas).

| Linha | Versão | Publicado | Lido na tag | Confere |
|---|---|---|---|---|
| P1 B×N degrau 2022T1, estimativa | V0 | -5 | -4,991 | sim |
| P1 B×N degrau 2022T1, IC inferior antes | V0 | -6,8 | -6,849 | sim |
| P1 B×N degrau 2022T1, IC superior antes | V0 | -3,1 | -3,132 | sim |
| P1 B×N degrau 2022T1, q antes | V0 | 0,003 | 0,002935 | sim |
| P1 B×N degrau 2022T1, IC inferior depois | V1 | -9 | -9,035 | sim |
| P1 B×N degrau 2022T1, IC superior depois | V1 | -0,9 | -0,9468 | sim |
| P1 B×N degrau 2022T1, q depois | V1 | 0,064 | 0,06447 | sim |
| P4 B×N degrau 2022T1, estimativa | V0 | -10,3 | -10,26 | sim |
| P4 B×N degrau 2022T1, IC inferior antes | V0 | -16,9 | -16,94 | sim |
| P4 B×N degrau 2022T1, IC superior antes | V0 | -3,6 | -3,568 | sim |
| P4 B×N degrau 2022T1, IC inferior depois | V1 | -24,8 | -24,81 | sim |
| P4 B×N degrau 2022T1, IC superior depois | V1 | 4,3 | 4,295 | sim |
| degraus significativos, nominal, antes | V0 | 18 | 18 | sim |
| degraus significativos, FDR, antes | V0 | 14 | 14 | sim |
| degraus significativos, nominal, depois | V1 | 2 | 2 | sim |
| degraus significativos, FDR, depois | V1 | 0 | 0 | sim |
| número de degraus | V0 | 54 | 54 | sim |

A frase "todas as demais iguais (≤ 1e-9)" fala da regeneração da Fase 1. No par V0→V1 inteiro, 0 arquivos com mudança numérica ficam sem registro.

## Muda conclusão?

Não é decidido pelo script. Nas mudanças registradas pelo nome, a conclusão é a que o registro citado diz. Nas registradas só no commit, a nota acima é minha. V2→V3 (o PR #27) só acrescenta arquivos do item 8 e do rastro da etapa 5; nenhum resultado existente mudou.
