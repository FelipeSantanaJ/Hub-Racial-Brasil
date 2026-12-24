# Fase A — Diagnóstico (22/12/2026), Hub-Racial-Brasil, main dfe2f60

Sem alteração de arquivos no repositório. Ambiente: Windows 11, `.venv` do repo (Python 3.12), microdados presentes em `data/raw` (pnadc_extraido_v2 1,9 GB; externos 13 GB).

## Linha de base
- `python -m pytest -q -rs` (PYTHONUTF8=1): 545 passed, 0 skipped, 473,6 s. No CI os 4 golden + 1 de datas pulam (sem microdado / sem histórico).
- Mutação do README (script `mut_readme.py`, só em memória): 355 ocorrências numéricas fora anos; 118 (33%) quebram algum teste de `tests/test_readme_faseR.py` quando alteradas. Por seção: Leitura principal 18/26; Hiato/IC 13/35; Onda 1 15/29; Onda 2 17/42; Onda 3 0/16; Onda 4 11/27; Onda 6 + cotas 0/19; topo10/quartis/setor/percentil 22/50; deck 4/12. Ressalva: números repetidos contam por ocorrência (a 2ª menção de um número testado aparece como descoberta).

## Problemas
| # | Grav. | Onde | Evidência | Correção proposta |
|---|---|---|---|---|
| A1 | Alta | README.md:335-336; apresentacao_final.py:8-10, 182-193, 244-258 | 61 de 515 slides com imagem não têm caixa de título (25 da seção Ondas + 36 de Outras); título, subtítulo e fonte estão rasterizados na PNG (fonte aparece duas vezes). README diz "título, subtítulo, legenda e fonte são caixas de texto editáveis — só o gráfico é imagem"; docstring fala em "~35" | Regerar as 61 figuras sem título (padrão "imagem crua" da árvore) e levar título/subtítulo para caixas; se inviável em parte, README declara a exceção com o número exato. Teste: todo slide com imagem tem caixa de título; PNG das seções não tem suptitle |
| A2 | Alta (científica) | graficos_onda2.py:76-78; graficos_onda3.py:78; graficos_onda4.py:144; oaxaca_blinder_decomposicao.png | Títulos fixados no código e rasterizados com leituras já revogadas, exibidos no README: B1 "caiu cerca de 10 p.p. … queda gradual" e "P1: estável em 2012–2020" (revogado pelo adendo F1 de 27/11; README diz 12 p.p. e "não detectada"); D1 "O hiato bruto caiu em 2022" (R8.1.3: ao longo de 2021; o lint tem regra caiu_em_2022 mas não lê imagens); H2 "a origem social responde por ~40%" (causal; README: "reduz em cerca de 40%", só quem mora com os pais); OB antigo "Explicada/Não-explicada", "explica 40%" | Títulos das figuras saem de texto revisado (ou viram caixa no deck, A1) e passam pelo lint; títulos com número lidos da tabela |
| A3 | Média | apresentacao_final.py:185-186 | `if not exists: continue` — imagem ausente some do deck sem aviso | Falhar (ou listar ausências e sair ≠ 0) |
| A4 | Média | faseR_numeros_readme.py:52-57; test_readme_faseR.py:134 | `except Exception: pass` junta "python-pptx ausente", "arquivo ausente" e "arquivo ilegível" em None; o comentário diz "o teste trata como pulado", mas o teste FALHA com mensagem única. Não há aprovação silenciosa, há diagnóstico confuso | Status explícito (ok / dependência ausente / inexistente / ilegível), com motivo; o teste reprova nos três últimos e diz qual |
| A5 | Alta | tests/test_readme_faseR.py | 2/3 das ocorrências numéricas do README não têm teste; manchetes de D1 (71%, 78%, 16%), I1 (3,3 p.p., 0,586, 0,78), cotas (−3/+15, −19/+25), FR3 (2,4 p.p., 44,8%→47,2%), EF6 (0,50) sem guarda no README | Registro de proveniência por número (Correção 8) + teste que exige registro ou marca "pendente" |
| A6 | Média | inventario_docs.py:76-79; INVENTARIO_DOCS.md | "em dia" = data do texto ≥ data da tabela, por DIA (empate no mesmo dia = em dia, mesmo se a tabela veio depois); manchete "0 pendentes" sem dizer que não é validação (o limite só está na docstring) | Indicadores A–F separados, comparação por commit (ordem topológica), manchete com os 6 contadores |
| A7 | Alta | src/reproduzir.py; tests/test_reproduzir.py | 183 passos em 9 etapas; o teste garante que todo script está LISTADO, não que rodou. Execução limpa só de 2026T1–T2 + agregacoes_pnadc (faseR_f2). 8 passos com requisito externo (7z, venv DATASUS, curl), 15 ferramentas manuais. README já diz NÃO VERIFICADO (honesto) | Grafo de dependências (entradas/saídas por passo), registro de execução por passo (data, commit, hash das saídas), rodar a reprodução limpa possível com os dados locais e publicar a cobertura real |
| A8 | Baixa | variancia.py:241-255 | Docstring de `erro_padrao_media_replicados` diz "fator NÃO VERIFICADO; sem uso em produção", mas a Fase R usa réplicas do IBGE com 1/(R−1) em código próprio (faseR_replicados, r8_replicados): duas implementações e a convenção sem fonte citada | Unificar ou apontar; documentar a fonte da convenção (ou declarar não verificada) |
| A9 | Baixa (escolha, não bug) | pnadc_core.py:255-279 | Teste t/IC do hiato usam Welch com n efetivo, não os gl do desenho (UPAs − estratos, já calculados em DiagnosticoDesenho). Nacional: irrelevante (z 19,5–37,2). Em células finas Welch tende a ser mais conservador; em UF pode ser levemente otimista | Documentar a escolha; teste sintético comparando os dois; sem mudar resultados sem decisão |
| A10 | Baixa | multiplicidade.py | BH correto; NaN fora da família. Não declara a suposição (independência ou PRDS) nem confere famílias declaradas nas fichas × aplicadas no código | Docstring + teste de coerência família da ficha × código onde houver |
| A11 | Média | tests/frases_proibidas.toml | 27 regras, quase todas presas a frases de erros passados; não lê texto rasterizado (A2); faltam regras genéricas (explica/explicado, efeito/causa sem desenho, "validou", Censo × PNAD como validação, condicional como total, "estável" por não detecção) | Regras genéricas com casos positivos e negativos; OCR não, mas títulos das figuras como texto lintável |
| A12 | Média | docs/studies/B1/ficha.md:165,170; R8.1.3:207,214 | Adendos dizem "Redação proposta (já no README): … cerca de 10 p.p. …"; o README hoje diz 12 p.p. (fim 2020 → fim 2021). Duas estimandas (ajuste por segmentos ≈10; pontas 2020T4→2021T4 ≈12; 2020T3→2021T4 = 13,9) sem rótulo | Fixar qual estimanda cada número usa, rotular no README/ficha/figura |
| A13 | Baixa | README | Banner "em revisão", Status com "Etapa 1 concluída" e roadmap 2027 misturados à leitura; falta sumário metodológico curto (estimando, população, IC, não causalidade, Censo × PNAD, o que foi reproduzido) | Correção 10 |

Itens dependentes de acesso restrito (FASE_P2): DEPENDE DE ACESSO RESTRITO, fora do escopo de correção.
Validação independente existente: R8.1.6 (Polars, 15 estatísticas, 58 trimestres). Não cobre D1, E3, I1, IC/cenários.

## Situação após a Fase C, itens 1–6 (22/12/2026, branch auditoria/revisao5)

- A1–A3 feitos (327acf5, 401ee0b): 61 figuras com versão crua em docs/img/deck e textos em textos.json; deck com
  título editável em todos os 515 slides com gráfico; 6 títulos com leitura revogada corrigidos (B1, D1, H2, I1 —
  achado pelo lint —, Oaxaca-Blinder e decomposição ocupacional); figura ausente = erro. 7 figuras com texto que
  transborda na versão com título ficam listadas (preexistentes; no deck o texto está em caixa).
- A4 feito (5c10fac): estado explícito ao abrir PPTX; lint e dois testes deixam de pular arquivo versionado ausente.
- A5 feito em parte (5876749): registro de proveniência por linha do README; identificada 20/326 (6%), pegos por
  teste 121/326 (37%), reproduzidos de ponta a ponta 0. O restante fica "pendente".
- A6 feito (7b41067): inventário com indicadores A–F.
- A11 feito (0fbde20, c101b86): 12 regras genéricas; corrigidos C5 ("razão estável") e F ("é estável" com 56→48%).
- A12: B1 já tinha redação vigente (17/12); diagnóstico exagerado aqui. Feito: janela no README e apontador na R8.1.3.
- Não feitos (itens 7–10 do plano): A7 reprodução ponta a ponta, validação independente de D1/I1/IC, A8–A10
  (docstring das réplicas, gl de Welch × desenho, suposição do BH), comparação entre versões, sumário metodológico.
