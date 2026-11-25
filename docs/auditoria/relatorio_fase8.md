# Relatório — Fase 8 (fechamento dos textos públicos)

Gerado por `src/auditoria/r8_f8_relatorio.py`. Branch `rumo8/fase8` (de `main` 325dbea); 41 commits na fase. Verificações em `verificacoes_fase8.md`.

## O que foi feito

- **8.4 lint** (`tests/frases_proibidas.toml`, `src/auditoria/r8_f8_lint.py`, `tests/test_frases_proibidas.py`): 8 regras do anexo C e da Fase 8, isenções declaradas (citação, seções de proibidas, `lint-ok` com motivo).
- **8.1 frases aprovadas** aplicadas em README, `docs/`, `conteudo/` e fichas (§11 das Fases 1–4 aprovadas; Desvios 70–72).
- **8.2 gráficos e decks**: regra n_kish ≥ 30 e CV no ponto plotado (Desvios 73–77); critério C5 nos gráficos; B1 como rampa; G1 com os dois limites; todos os PNG e os 2 decks regenerados de árvore limpa.
- **8.3** estado de publicação das 48 fichas do Rumo ao 8 no `docs/studies/INDICE.md` (Desvio 78).
- **8.5** texto para o estado-atual do Project: `docs/auditoria/r8_f8_texto_estado_atual.md`.
- **8.6** entrada "Rumo ao 8" no `docs/CHANGELOG_METODOLOGICO.md` (10 defeitos; antes/depois copiados dos relatórios aprovados).
- `LIMITACOES_E_METODOLOGIA.md`: regra no ponto plotado, limiar dos extremos tratado como fixo [INFERIDO], C5.

## Números antes e depois

| Número | Antes (início da fase) | Depois |
|---|---|---|
| Ocorrências de frases proibidas | 23 | 0 |
| Imagens em `docs/img` | 707 | 622 |
| Imagens removidas na regeneração | — | 87 |
| Pontos plotados com marca de precisão | nenhum | 24.974 |
| Pontos suprimidos por n_kish/CV | 0 (gráficos não filtravam; Desvio 31) | 950 |

## Testes de aceitação (FASE_8)

| Teste | Resultado | Situação |
|---|---|---|
| grep por frases proibidas em README.md, docs/ e conteudo/ vazio | 0 ocorrências | passou |
| Todos os parquets em escopo com _meta.json limpo | 0 de 185 com "-modificado" | passou |
| Teste de frases proibidas no CI e passando | `tests/test_frases_proibidas.py` coletado pelo `python -m pytest` do `ci.yml`: sim | passou |
| 8.7 suíte completa verde (local, mesmo comando do CI) | 352 passed, 0 failed | passou |
| 8.2 regra de precisão no ponto plotado (T1–T4) | 24.974 pontos; 950 não publicáveis | passou |
| 8.2 C5-T3 (domínios Indígena de renda saem; Branca/Negra idênticos) | fase1 7.312 → 5.905; árvore 30.976 → 21.209 | passou |
| 8.2 C5-T4 (imagens publicadas sem renda indígena da PNADC) | 622 imagens; 15 citam Indígena, todas fora da regra | passou |
| 8.2 A6 do adendo D76 (colunas antigas dos extremos) | tolerância 1e-9 (Desvio 77) | passou |

Aceite: **todos passam**.

## O que ficou sem verificação

- O limiar dos extremos (P90, P10, quartis) entra como fixo no CV; a incerteza do limiar não foi medida [INFERIDO].
- O lint é léxico: frases com o sentido proibido em palavras não previstas passam. A revisão manual da 8.1 cobriu C5 e "associado" nas duas escalas.
- CI no GitHub: só a suíte local foi rodada (mesmo comando do `ci.yml`); nada foi enviado.

## O que exige decisão do Felipe

- **Aprovação final da Fase 8** ("aprovo a Fase 8") antes de qualquer publicação.
- Depois da aprovação: merge em `main`, push e tag `v-rumo8` (8.7) — só com autorização explícita.
- Fase 6: quando (e se) os números de saúde, habitação e violência viram conteúdo.
- Fase R: abrir sessão nova e colar `docs/rumo8/FASE_R_reavaliacao.md`.
