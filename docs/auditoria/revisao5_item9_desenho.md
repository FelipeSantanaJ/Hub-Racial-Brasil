# Revisão 5, item 9: comparação entre versões publicadas (desenho)

Escrito antes do código. Nada aqui altera resultado do Hub: o item compara o que já foi
publicado e confere se cada mudança tem registro.

## Versões comparadas

| Rótulo | Ref | Commit | O que é |
|---|---|---|---|
| V0 | tag `baseline-20261020` | 862de5f | estado antes do Rumo ao 8 |
| V1 | tag `v-rumo8` | 8aff781 | fim do Rumo ao 8 (25/11) |
| V2 | `origin/main` | dfe2f60 | main publicada hoje |
| V3 | branch `auditoria/revisao5` | HEAD | PR #27, ainda não mergeado |

Pares: V0→V1, V1→V2, V2→V3.

## Universo

Arquivos `.parquet`, `.csv` e `.json` versionados em `data/processed/` e `docs/auditoria/`,
lidos com `git show <ref>:<caminho>` (sem checkout e sem ler `data/raw`). Contagem
de partida (`git diff --name-status`):

| Par | Novos | Modificados (blob diferente) |
|---|---|---|
| V0→V1 | 280 | 307 |
| V1→V2 | 58 | 79 |
| V2→V3 | 3 | 0 |

Blob diferente não quer dizer número diferente: os parquets regerados com árvore limpa mudam
de bytes (metadados de proveniência) sem mudar valor. Por isso a comparação é por célula.

## Comparação

- **Tabelas (parquet, csv).** Colunas de chave = colunas não numéricas e inteiras de baixa
  cardinalidade comuns às duas versões; colunas de valor = numéricas. Junção pela chave; se a
  chave não for única, comparação por posição, marcada como tal. Por arquivo: linhas e colunas
  que entraram ou saíram, células de valor diferentes, maior diferença absoluta e relativa.
- **JSON.** Achatado em caminho → valor; números comparados como acima, texto por igualdade.
- **Igual** = |Δ| ≤ 1e-9·max(1, |valor|) (a mesma tolerância da reprodução r25 e da etapa 5).
  Texto e metadados de proveniência (`commit`, `gerado_em`, `_meta`) não contam como mudança
  numérica; aparecem numa coluna à parte.

## Motivo e registro

Para cada arquivo com mudança numérica, o script procura o nome do arquivo (ou o radical da
tabela) em `docs/CHANGELOG_METODOLOGICO.md`, `docs/DESVIOS.md` e nos relatórios de fase
(`docs/auditoria/relatorio_fase*.md`, `revisao_independente_*.md`) da janela de datas do par.
Categorias:

1. **registrada**: citada numa entrada do CHANGELOG ou num Desvio da janela (a entrada vai
   na coluna `registro`);
2. **tabela nova** ou **removida**;
3. **sem mudança numérica** (só bytes ou metadados);
4. **sem registro**: mudou e nada a cita. É defeito até explicado; o item lista e investigo
   caso a caso, sem alterar o arquivo.

Conferência extra: as linhas "Antes/Depois" do CHANGELOG de 25/11 (V0→V1) e de 19/12 (V1→V2)
são comparadas com os valores lidos nas tags. A frase "todas as demais iguais (≤ 1e-9)" do
CHANGELOG de 25/11 é testada contra a lista de tabelas modificadas.

## Conclusão e arquivos derivados

- **Arquivos derivados**: quem lê o arquivo, pelo `docs/proveniencia/grafo_dependencias.csv`
  (versão atual; o grafo das versões antigas não existe e não será reconstruído).
- **Muda conclusão?** Não é decidido por script. Para mudança registrada, copio o que a
  entrada do CHANGELOG ou o Desvio diz. Para mudança sem registro, fica "a avaliar" até eu
  olhar o caso; o que eu concluir vai escrito com o porquê, e a coluna diz que foi eu.

## Saídas

- `src/auditoria/revisao5_versoes.py`;
- `docs/auditoria/revisao5_item9.csv` (uma linha por par × arquivo) e
  `docs/auditoria/revisao5_item9.md` (resumo por par, mudanças sem registro, conferência do
  CHANGELOG);
- `tests/test_revisao5_item9.py`: relatório = saída do script; V2→V3 sem mudança numérica
  (o PR #27 não alterou resultado); nenhum arquivo "sem registro" sem nota.

## Limites declarados

- Só versões com tag ou na main; commits intermediários não são versão publicada.
- Figuras (PNG) e decks ficam fora: a etapa 5 já mostrou que são reproduzíveis, e a mudança
  delas segue a das tabelas.
- O casamento por nome de arquivo no CHANGELOG pode dar falso "registrada" (tabela citada
  por outro motivo). Amostro dez casos "registrada" e confiro à mão; o resultado vai no
  relatório.
