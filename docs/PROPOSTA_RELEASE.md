# Proposta de release citável (não publicada)

Proposta da revisão 6 (item 1 da seção 3 de [revisao6_relatorio.md](auditoria/revisao6_relatorio.md)). **Nada aqui foi
executado:** tag, release e DOI dependem de decisão do autor, e o DOI depende da conta dele no Zenodo.

## O que a release fixa

- Um commit da `main`, depois do merge da branch `revisao6/correcoes`.
- Os insumos pelo hash: `data/raw/MANIFEST.md` (todos os arquivos de `data/raw`), `data/raw/pnadc_zips.csv` (zip e
  SHA-256 de cada trimestre da PNAD Contínua) e `data/raw/insumos_externos.csv`.
- O ambiente: `requirements.lock` (Python 3.12).
- As tabelas em `data/processed/`, os textos e as fichas, como estão no commit.
- Os microdados do IBGE e das outras fontes **não** entram: não são redistribuídos (README, "Licença"); a release diz
  como baixá-los e confere o hash.

## Nome

Proposta: tag anotada `v1.0.0`, a primeira versão citável. As tags que existem (`baseline-20261020`, `v-rumo8`) não
correspondem ao texto atual e ficam como estão. Alternativa, se o autor preferir não sugerir versão estável enquanto
não houver revisor humano: `v0.9.0`.

## Passos, na ordem

1. Merge de `revisao6/correcoes` na `main` (pedido do autor).
2. Na `main`: suíte completa (`HUB_EXIGE_HISTORICO=1 python -m pytest -q`) e `python -m src.ingestion.manifest
   verificar`; anotar o resultado nas notas da release.
3. No `CITATION.cff`: preencher `version` e `date-released`; commit.
4. Tag anotada no commit do passo 3 e push da tag.
5. Release no GitHub a partir da tag, com as notas abaixo.
6. DOI: ligar o repositório ao Zenodo (integração GitHub–Zenodo, feita pelo autor na conta dele) **antes** do passo 5,
   para o Zenodo arquivar a release e gerar o DOI.
7. Commit seguinte: DOI no `CITATION.cff` (`doi:`) e na seção "Como citar" do README.

## Notas da release (rascunho)

- O que é: tabelas, fichas e código do Hub, com a lista de achados da revisão 6 e o que ficou resolvido
  ([revisao6_situacao.md](auditoria/revisao6_situacao.md)).
- Como reproduzir: README, "Como reproduzir", e [ROTEIRO_OUTRA_MAQUINA.md](ROTEIRO_OUTRA_MAQUINA.md).
- Limites, com as mesmas palavras do README: reprodução só na máquina do autor; sem revisão humana; proveniência por
  número parcial ([PROVENIENCIA_README.md](PROVENIENCIA_README.md)); resultados descritivos e associativos.

## Riscos

- Uma release com DOI é permanente: correções futuras viram versões novas, e a antiga continua citável. Por isso a
  alternativa `v0.9.0`.
- Se o IBGE republicar um zip, a release continua válida para o zip com o hash registrado; o extrator falha com o zip
  novo, de propósito.
