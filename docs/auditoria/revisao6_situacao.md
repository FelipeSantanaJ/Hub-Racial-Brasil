# Revisão 6: situação de cada achado depois das correções

Branch `revisao6/correcoes`, a partir da `main` `4a5d908`. Achados de [revisao6_diagnostico.md](revisao6_diagnostico.md)
(M1–M9, m1–m12) e itens da seção 3 de [revisao6_relatorio.md](revisao6_relatorio.md). Regra: nada que dependa de outra
pessoa ou de outra máquina está como resolvido. Os números citados estão nos arquivos indicados, gerados por script;
esta página não repete nenhum.

| Achado | Situação | O que mudou | Evidência |
|---|---|---|---|
| M1 tendências sem erro amostral | Resolvido nos quatro casos citados | IC da mudança para E1 e T (UPAs comuns aos dois períodos); "27% → 22%" da D1 saiu do README; topo 10% diz que não tem IC da mudança; ressalva de reclassificação (B2) na E1, na T e no topo 10% | `src/auditoria/revisao6_f2_mudancas.py` → `revisao6_f2_mudancas.csv`; `tests/test_readme_faseR.py`; `tests/test_r6_m7_valores_a_mao.py` (mudança com UPAs comuns). Se a ressalva basta é pergunta para o revisor humano |
| M2 seções antigas sem ficha | Resolvido | Seções movidas para "Explorações de outubro de 2026 (sem ficha)", sem coloquial nem generalização | README; `tests/test_readme_faseR.py` |
| M3 D2 lida como sobra da D1 | Resolvido | D2 rotulada como hiato com controles só de idade, sexo e território | README; `tests/test_readme_faseR.py` |
| M4 proveniência parcial; manchete não reproduzida | Parcial | Registro completado para manchete, E1, T, D1, C1 e C5; o "dobro" da D2 ganhou teste contra a tabela (a linha não tem número); a D3 não traz número de resultado no README; reprodução em clone limpo dos geradores da manchete, T, E1, C, D e D1; a manchete e a D1 passam a "reproduzidas de ponta a ponta" | [PROVENIENCIA_README.md](../PROVENIENCIA_README.md) (contagens), [revisao6_reproducao.md](revisao6_reproducao.md). A maior parte dos números do README continua pendente |
| M5 hash de só parte dos zips da PNADC | Resolvido, com ressalva | Todos os zips baixados de novo: mesmo nome do registro, extrato idêntico ao zip nas colunas lidas, SHA-256 gravado em `pnadc_zips.csv`; seção dos zips no MANIFEST gerada por `manifest.py pnadc` | `revisao6_f3_zips.csv`, `src/auditoria/revisao6_f3_zips.py`, `data/raw/MANIFEST.md`. Ressalva: o hash prova o zip publicado hoje; ser o mesmo da extração se apoia no nome e no extrato idêntico |
| M6 reprodução só nesta máquina; caminhos do Windows | Parcial | Venv do DATASUS e 7-Zip com caminho portável (variável de ambiente, PATH ou padrão por sistema) | `src/reproduzir.py`, `src/auditoria/faseR_f3_rais.py`, `tests/test_reproduzir.py`. Não rodou fora do Windows nem por outra pessoa |
| M7 geradores sem teste de unidade | Parcial | Testes com valores calculados à mão: hiato da manchete, mudança com UPAs comuns, hiato da T, razões de SA1, VI1 e VI2; testes de C1, C5, Onda 1 e D2 contra as tabelas | `tests/test_r6_m7_valores_a_mao.py`, `tests/test_readme_faseR.py`. D1 (Shapley), bootstrap da C1 e a maioria dos geradores seguem sem teste desse tipo |
| M8 numerador e denominador de fontes diferentes | Resolvido no texto | VI1 e VI2 dizem quem informa numerador e denominador, como a SA1 | `src/auditoria/readme_fase6.py`, README. O tamanho do viés é pergunta para o revisor humano |
| M9 difícil para leigo | Parcial | Banner diz o que está em revisão; cenários de troca ligados entre si; glosas de Imbens–Manski, log-pontos, Gelbach/Shapley e Rao–Wu; frase longa do FR3 partida | README. Só um leitor leigo confirma se ficou legível |
| m1 asterisco pelo p nominal | Parcial | Gráficos e decks com asterisco pelo p ajustado (FDR), regerados | `src/processing/graficos_fase1.py`, `graficos_arvore.py`, `revisao6_f2_asteriscos.json`. A coluna `significativo` das tabelas segue como alias do nominal (`src/inference/saida.py`); mudar muda tabelas publicadas, não feito sem pedido |
| m2 `LIMITACOES_E_METODOLOGIA.md` contradiz o README | Resolvido | Múltiplas comparações, moradia e Censo reescritos | `docs/LIMITACOES_E_METODOLOGIA.md` |
| m3 Censo e roadmap desatualizados | Resolvido | Status, roadmap e limitação do Censo | README |
| m4 homicídios sem cor em dois números | Resolvido | Universo de cada um explicado (VI0 × VI1) | `readme_fase6.py`, README |
| m5 queda de 2021 em duas janelas | Resolvido | Janelas ligadas no texto, números lidos da tabela | README; `tests/test_readme_faseR.py` |
| m6 arredondamento do hiato da manchete | Resolvido | Nota do arredondamento | README |
| m7 "média" sem estimando | Resolvido | Diz que é a média dos trimestres | README |
| m8 B4 e efeito de geração | Resolvido | Frase da ficha, com a queda dos mais velhos e efeito de período | README |
| m9 D4.4 sem escala | Resolvido | Escala (setor e distrito), setor ≠ bairro, renda própria | README |
| m10 EP das regressões sem réplicas | Parcial | EP da D1 conferido com os pesos replicados do IBGE em um trimestre; README diz o que foi e o que não foi conferido | `src/auditoria/revisao6_f2_m10_replicados.py`. D2, B5 e H não conferidos |
| m11 graus de liberdade de Welch | Parcial | Efeito medido nas células Brasil/região e documentado | `src/auditoria/revisao6_f2_m11_m12.py`, `LIMITACOES_E_METODOLOGIA.md`. Células finas não medidas |
| m12 universo da variância de domínio | Resolvido | UPAs que saem contadas e efeito no EP medido e documentado | `revisao6_f2_m11_m12.py`, `LIMITACOES_E_METODOLOGIA.md` |
| Seção 3, item 1: versão citável | Parcial | `CITATION.cff`, seção "Como citar" no README, proposta de release | `CITATION.cff`, [PROPOSTA_RELEASE.md](../PROPOSTA_RELEASE.md). Tag, release e DOI não publicados: dependem do autor |
| Seção 3, item 6: reprodução por outra pessoa | Aberto | Roteiro atualizado, com rota curta | [ROTEIRO_OUTRA_MAQUINA.md](../ROTEIRO_OUTRA_MAQUINA.md) |
| Seção 3, item 7: revisão humana | Aberto | Resumo para o revisor | [RESUMO_REVISOR_HUMANO.md](../RESUMO_REVISOR_HUMANO.md) |

## Achados novos durante as correções (só registrados)

- O hash das partições de pesos replicados no MANIFEST foi calculado incluindo o `_fonte.json`, e a fórmula atual o
  exclui; os arquivos são os mesmos ([revisao6_reproducao.md](revisao6_reproducao.md), "Insumos copiados").
- `faseR_d1_shapley_domestico_dividido.csv` difere no último algarismo gravado na reprodução; nenhum número do README
  sai dele.
- O passo de T foi muito mais lento no clone da revisão 6 que na r25, na mesma máquina; motivo não apurado.
