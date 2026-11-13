# Ficha de pesquisa — `R8.3.8` · Supressão por n efetivo de Kish e CV do estimando publicado

| Campo | Valor |
|---|---|
| ID no plano | `R8.3.8` (`docs/rumo8/FASE_3_decomposicao.md`, tarefa 3.8; Anexo A, problema 9; Passada A, problema 6; muda `src/inference/precisao.py`) |
| Onda | Rumo ao 8, Fase 3 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-13 / 2026-11-13 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase3` |

> Seções 1–9 escritas **antes** de rodar (13/11/2026). Conheço o diagnóstico da Passada A: em 2026T2, Indígena e
> Amarela × UF, 24 de 54 células aprovadas, 9 delas com n_kish < 30 (ex.: n = 36, n_kish = 32; n = 31, n_kish = 21)
> [VERIFICADO pela Passada A]. Não é análise com hipótese: é regra de publicação, e o aceite é mecânico.

## 1. Pergunta

Quais células publicadas deixam de ser publicáveis quando a regra passa a exigir n efetivo de Kish ≥ 30 e CV do
estimando que o texto publica (média, proporção, hiato ou razão) ≤ 30%?

## 2. Tipo

Regra de qualidade (pré-requisito de publicação). Não produz número substantivo novo.

## 3. Estimando

- **n_kish** de uma célula = (Σ w)² / Σ w² sobre o **denominador do indicador** (quem entra no cálculo; mesma
  convenção do `n` atual), w = `V1028` (ou o peso da fonte).
- **CV do estimando publicado:**
  - nível (média, proporção, total): CV atual (EP linearizado ÷ estimativa);
  - **hiato publicado como razão − 1 (%)**: CV da **razão** R = M_B / M_g, isto é, EP(R)/R = EP(H)/(1 + H), com EP por
    linearização conjunta das duas médias (mesmo domínio, mesmo desenho);
  - hiato em log-pontos ou p.p.: idem pela razão correspondente (exp(lp) ou p_B/p_g).
- **Escolha a confirmar pelo Felipe (antes de rodar):** usar o CV da razão, e **não** EP(H)/|H|. Motivo: com H perto
  de zero, EP(H)/|H| explode e a regra suprimiria justamente as células sem hiato — uma censura que puxa o que se
  publica para hiatos grandes. A alternativa (EP(H)/|H|) é registrada como sensibilidade (quantas células mudam).
- **Regra nova:** publicável ⇔ n_kish ≥ 30 **e** CV do estimando publicado ≤ 30% (CV indefinido ⇒ não publicável);
  para um hiato, as duas células (Branca e o grupo) precisam de n_kish ≥ 30.

## 4. População

Todas as tabelas com coluna `publicavel*` ou com hiato por célula geográfica/demográfica. **Passo 0 (mecânico, antes
de mudar código):** inventário em `docs/auditoria/r8_f3_supressao_inventario.csv` com tabela, gerador, indicadores e
se publica nível, hiato ou os dois (19 `_meta.json` com `publicavel` hoje, mais `bloco_c`, `bloco_s`, `bloco_t`,
`bloco_eh`).

## 5. Método

- `precisao.cv_de_totais_upa` passa a somar também Σ w² por célula (n_kish); nova função para o CV da razão a partir
  dos totais por (célula, estrato, UPA) das duas médias (influência z_hj = (z^B_hj/M_B − z^g_hj/M_g)·R).
- Regeneração das tabelas afetadas com árvore limpa (regra 13); antes/depois em
  `docs/auditoria/antes_depois_fase3_supressao.json` (contagem de células publicáveis por tabela, raça e nível
  geográfico; nenhum valor muda, só a marca).
- **Verificação independente:** n_kish e CV da razão recalculados em DuckDB direto do microdado para 2026T2 × UF ×
  {Indígena, Amarela} (1e-9 em n_kish; 1e-6 no CV); CV da razão contra `variancia_linearizada` aplicada à razão
  (1e-6).

## 6. Dados

PNAD Contínua trimestral v2 e as fontes das demais tabelas afetadas.

## 7. Hipóteses concorrentes

Não se aplica (regra). O que se reporta: quantas células saem por n_kish, quantas por CV da razão, e quantas entram
(células que o CV da média do grupo reprovava e o CV da razão aprova).

## 8. O que refutaria

**Aceite da fase:** nenhuma célula com `publicavel = True` e n_kish < 30 em nenhuma tabela regenerada; um teste
(`tests/`) falha se houver. Os 9 casos da Passada A têm de sair.

## 9. Armadilhas

- Células que mudam de status mudam gráficos e textos publicados: só se registram em `pendencias_textuais.md`
  (regra 12); textos só na Fase 8.
- Peso calibrado varia pouco dentro de UF; o n_kish cai sobretudo onde há pesos extremos (rural, indígena).
- Tabelas de trimestres agrupados: n_kish no agregado do período.
- Regenerar tudo leva tempo e pode tocar tabelas da Fase 1 (o antes/depois tem de mostrar só mudança de marca).

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- Publicar, em qualquer peça, célula com `publicavel = False`.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-13 | Claude Code | criação (seções 1–9 antes de rodar) |

## 14. Decisões do Felipe

- 13/11/2026, antes de rodar: "aceito as sugestões" — CV do hiato pela razão (EP(R)/R); EP(H)/|H| só como
  sensibilidade.
