# R2.3 — Revisor C (IA, Opus; NÃO é revisão humana): reprodutibilidade e testes

Texto integral do relatório do revisor, sem edição de conteúdo. Mandato e regras em `faseR2_r23_protocolo.md`. Os
achados abaixo **ainda não foram triados**: a triagem (confirmado / parcial / não procede) está em `faseR2_r23.md`.
Nota da sessão: a modificação em `docs/rumo8/ESTADO.md` que o revisor viu é o registro do início da R2.3, feito por esta
sessão antes de lançar os revisores. O revisor relata ter rodado por engano `tests/test_golden_microdado_real.py` (lê o
microdado de 2026T2; interrompido em ~3 min, sem alterar arquivo versionado) — fora do mandato, declarado.

---

## Mandato C: reprodutibilidade e testes (revisor adversarial)

O ponto central: um leitor de fora consegue refazer as tabelas de `agregacoes_pnadc` e pouco mais que isso. A maior parte
dos números publicados depende de passos, flags, ambientes e arquivos que não estão no README ou que só existem na
máquina do autor. O CI confere coerência interna (o markdown sai igual a partir do CSV versionado), mas nunca recalcula
nada a partir do dado.

### Achados (do mais grave ao menos grave)

**1. Alta — README.md:340-379, "Como reproduzir", incompleto.** Scripts fora da lista: `bloco_d`, `bloco_d_estrutura`,
`bloco_eh`, `bloco_eh_externos`, `bloco_g`, `bloco_integracao`; `graficos_onda3` a `graficos_onda6`,
`precisao_graficos`, `c5_graficos`, `tabela_crescimento`; os ~120 scripts de `src/auditoria/` que geram os CSV e MD de
`docs/auditoria` citados no README (faseR_*, r8_*). Faltam as ingestões de Censo 2022, INEP, DATASUS, POF, `pnad_anual`,
`linhas_pobreza_ppc`, `pnadc_visita1_replicados`, `extrator_pnadc_f5`, `pnad2014_mobilidade`, RAIS (`faseR_f3_rais
baixar`). As análises da Fase R usam `pnadc_extraido_v2/pesos_replicados`, gerado só com `extrator_pnadc
--pesos-replicados` (`extrator_pnadc.py:46,365`), flag que o README não menciona (daí saem o IC 3,1 a 17,2, o EP por
réplicas etc.). A única ordem documentada fora do README está espalhada em `verificacoes_fase8.md` e nas fichas.
Correção: um script mestre (Makefile, `run_all.py`) com ordem, dependências e flags; o README aponta para ele.

**2. Alta — o extrator não fixa a versão do microdado.** `src/ingestion/extrator_pnadc.py:173-175` pega `candidatos[-1]`
(o zip mais recente no FTP) sem conferir SHA-256. O MANIFEST.md (l. 1-8) admite que os zips foram apagados e que a
versão é "INFERIDA pela data" para 56 dos 58 trimestres; só 2012T1 e 2026T2 verificados por download. A reprodução limpa
(faseR_f2) cobriu só 2026T1-T2 (README l. 396: "NÃO VERIFICADO: os 58 trimestres"). Correção: gravar nome e SHA-256 de
cada zip; o extrator falha se o zip do FTP não for o registrado (ou `--aceitar-nova-versao`); comando que confere as
partições locais contra o MANIFEST.

**3. Alta — a validação "segunda implementação independente (Polars)" (README.md:402) não pode ser refeita com o
ambiente do repositório.** `polars` não está em `requirements.txt` nem em `requirements.lock`, nem instalado no `.venv`
(`PackageNotFoundError`). A ficha R8.1.6 (l. 121) cita "Polars 2.1.0 num venv separado", não registrado.
`src/auditoria/r8_ic_convencoes.py:43` tem caminho absoluto da máquina do autor
(`C:\Users\…\data\processed\_legado\pre_regen_fase1\hiato_racial.parquet`; `_legado/` no .gitignore), usa `sys.argv` à
força (l. 7) e grava em `r8_out` relativo. A comparação foi rodada em 02/11, antes das mudanças de
`agregacoes_pnadc.py` da Fase 8 (9a20f2b, 6ca1b43, 3be346e, 0e5f5a0); não verificado se ainda vale. Correção:
`requirements-reimpl.lock` com polars; caminho por argumento; teste local (pulado no CI) contra os parquets atuais.

**4. Média — dependências e caminhos só do ambiente do autor.** `src/auditoria/faseR_f3_rais.py:36` `SETE_ZIP =
r"C:\Program Files\7-Zip\7z.exe"` (a RAIS só se extrai no Windows com 7-Zip nesse caminho). `src/ingestion/datasus_f5.py:4-6`
e `datasus_f6.py:8` exigem `~/.venvs/r8_datasus` com `pyreaddbc`, fora dos requisitos. `inep_f5.py:34` depende do
`curl` do sistema. Correção: `shutil.which("7z")` ou `py7zr`; lock por ambiente auxiliar; ferramentas de sistema no
README.

**5. Média — RAIS e outros externos da Fase R fora do MANIFEST.** O MANIFEST não cita a RAIS (último commit nele: Fase 6,
978fff0). Os hashes ficam em `data/raw/externos/rais/<ano>/_fonte.json`, excluído pelo `.gitignore` (`data/raw/*`).
`faseR_f3.md` não registra hash. Quatro seções seguem com "[URL exata a confirmar]" (Censo 2022, INEP, POF, entre
outras). Correção: RAIS 2019/2022 (URL, bytes, SHA-256, MDTM) no MANIFEST; fechar as URLs pendentes.

**6. Média — o MANIFEST diz "Gerado por script; não editar à mão", mas o script não está no repositório.** Nenhum
arquivo em `src/` gera o MANIFEST; `git log --diff-filter=D` não acha script apagado; o commit ac75989 que criou o
MANIFEST só tem o `.md`; docstrings de ingestões dizem "copiado para o MANIFEST" (cópia manual). Correção: versionar o
gerador e um modo `--verificar`.

**7. Média — testes "regenera igual" circulares quanto ao conteúdo.** `tests/test_readme_faseR.py:84-88,133-135,192-194,
217-219,277-279` e `test_honestdid.py:88,150` só conferem que o MD sai igual a partir do CSV versionado; os CSV
(faseR_f1_*, faseR_d1_shapley, faseR_g1_boot, faseR2_r21/r22, faseR_f3_rais) vêm do microdado e nunca são recalculados
no CI. As "segundas contas" são duas colunas do mesmo CSV gravadas pelo mesmo script (ex.:
`test_d1_shapley_segundo_calculo_bate`, l. 101, `valor_lp` × `contribuicao_lp`). Correção: documentar que esses testes
protegem só o texto; teste local (pulado sem `data/raw`) que regenere ao menos um CSV por roteiro.

**8. Média — golden com microdado real cobre pouco e só roda localmente.** `tests/test_golden_microdado_real.py:19-26`:
4 tabelas (hiato, theil, gini, renda), 1 trimestre, pulado no CI. O golden sintético (`test_golden_pipeline.py`) é de
regressão (esperado gerado pelo próprio código), só `renda` e `hiato_racial`. ~170 parquets versionados; blocos B, C, D,
G, S, T sem golden. Correção: ampliar o golden real (b1, s13, t1, t2, a5) e listar no README o que o CI não cobre.

**9. Média — parquets publicados gerados em commits diferentes, alguns anteriores a mudanças no código gerador.** Os
`_meta.json` trazem 11 commits (84 tabelas em 57b94d0, 02/11; 57 em 9a20f2b; …). Depois de 57b94d0 houve 5 commits em
`agregacoes_pnadc.py`, `pnadc_core.py` e `variancia.py`. `deflator_ibge.parquet._meta.json` sem commit ("anterior a").
A F2 bateu 72 tabelas, só em 2026T1-T2. Não verificado se algum número muda. Correção: teste que exija que o código
gerador não mudou desde o commit gravado, ou regenerar tudo com o HEAD.

**10. Média — muitos números do README sem teste.** 74,2% e 65,7% (l. 34, 72, 89), "z entre 19,5 e 37,2" (l. 71),
"+17,5 p.p." (l. 91), "99% em 2012 e 82% em 2025", "29%/15%", "32%/16%" (l. 92-94), "um terço", "9 de cada 10", "24% e
136%", "~75% no fim de 2020", "cerca de 10 p.p." (l. 112). Conferidos contra os parquets, todos batem (`hiato_racial`
74,25 / 65,66 / 75,23; z 19,52 a 37,20; `sensibilidade_hiato_populacao` 17,55; t1 98,7 / 81,7; t2 2025 29,3 / 14,8 e
31,9 / 16,4), mas vão divergir sem aviso na próxima regeneração. Correção: levar a `faseR_numeros_readme.numeros()` e
testar.

**11. Média — erros de rede somem sem aviso no extrator.** `extrator_pnadc.py:169-172` `except Exception: return None`
vira "indisponível no servidor"; l. 335-338: qualquer exceção vira `status="ERRO: ..."`, o laço segue e o processo sai
com código 0; `agregacoes_pnadc` não confere 58 partições. Correção: código de saída ≠ 0 se algum trimestre do
intervalo não estiver "ok"; `assert` de 58 trimestres em `CRIAR_BASE`.

**12. Baixa — passos manuais no README.** l. 368 manda renomear `Fase1_v7.pptx` → `Fase1.pptx`; `test_slides_do_deck`
(l. 38-41) pula se faltar o deck ou o python-pptx. Correção: gravar direto no nome publicado ou `--saida`.

**13. Baixa — tolerâncias frouxas.** `tests/test_bloco_g.py:54` `rel=0.4` (bootstrap × CR1); `tests/test_honestdid.py:58`
tamanho ≤ 0,15 com n = 60 (nominal 5%); `test_honestdid.py:70` até 10% da largura contra o pacote R;
`test_variancia.py:77-79` `rel=0.12`. Correção: mais simulações; no teste de tamanho, n = 1000 e ≤ 0,08.

**14. Baixa — números do adendo R2.2 sem teste ligando ficha e CSV.** G1 e R8.4.5 (a2de805) citam −3,9 a 43,3; M ≈ 0,32;
1,33; 0,55; 3,53 — conferidos contra `faseR2_r22.csv`, batem. `test_r22_benchmark_e_regra` só testa M = 0 e o MD.
Correção: teste de frase como `test_f3_rais_categoria_e_textos`.

**15. Baixa — testes pulam em silêncio quando falta parquet versionado.** `tests/test_c5_graficos.py:56-57`,
`test_precisao_graficos.py:224-225`, `test_supressao_kish.py:13` fazem `skip` se o parquet não existe; como
`data/processed` é versionado, apagar por engano vira "skipped". Correção: `assert arq.exists()`.

### Verificado e ok

- `requirements.lock` fixa versões exatas (Python 3.12.10); o CI instala o lock e roda o pytest em todo push.
- `deflator_ibge.parquet` versionado; `test_desvio79_teto_e_deflator_fixos` garante base 2026T2 = `TETO_PADRAO` =
  último trimestre do `hiato_racial`.
- O teste de proveniência barra parquets gerados com `src/` modificado e não commitado.
- `test_readme_faseR.py`: 29 testes passam, nenhum pulado (63 s); faixa 8,1–12,5, IC 3,1–17,2, cenário adverso, Preta e
  Parda, F2, F3/RAIS e R2.1 protegidos por teste.
- As imagens citadas no README existem (622 PNG em `docs/img`, versionados); fichas e README não citam arquivo
  inexistente (exceção: `pendencias_textuais.md` cita ~11 PNG ausentes; parece registro histórico, não verificado).
- Nenhum teste depende de rede ou da data de hoje.
- O golden real de 2026T2 tem o pulo documentado (o microdado não é redistribuído).
- O benchmark do HonestDiD é contra valores externos (README do pacote R), diferenças < 3e-4.
