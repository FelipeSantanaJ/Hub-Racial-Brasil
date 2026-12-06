# R2.3 — Revisor A (IA, Sonnet; NÃO é revisão humana): afirmações × evidência

Texto integral do relatório do revisor, sem edição. Mandato e regras em `faseR2_r23_protocolo.md`. Os achados abaixo
**ainda não foram triados**: a triagem (confirmado / parcial / não procede) está em `faseR2_r23.md`.

---

REVISÃO ADVERSARIAL — MANDATO A (README). Nada foi editado. Li README.md inteiro, fichas e relatórios de auditoria;
rodei só leituras leves de parquets agregados (sem data/raw). Não abri r8_f5_ef4_rodada1_descartada. Linhas = README.md.

## FINDINGS (mais grave primeiro)

**1. ALTA — README.md:33-43, 73-78, 129-131: os cenários que mais enfraquecem a queda ficam fora do texto público.**
O README só mostra reclassificação "0 a 3 p.p." e dá o pior caso como "−1,6 a 1,7". Mas a ficha R8.2.4 §10 tem a taxa
de troca **medida** no painel: t = 6,05 p.p. em P1 (IC 4,81–7,29). Com "quem troca ganha como a média da origem
(Branca)" e t medido, a queda vira **−5,9 p.p.** (o hiato subiria). A mesma tabela dá −27 p.p. (t=1) a −83 p.p. (t
medido) se quem troca for do topo. E r8_f2_c1.csv cenário (g): com só 5% da renda de P1 tratada como imputada, a faixa é
−16,5 a 35,4 p.p.; com 10%, −41,1 a 58,9. O README diz apenas "depende da renda imputada pelo IBGE", sem número. (A
ficha R8.2.4 desrebaixa o t medido, "não mede deslocamento", mas o público precisa saber que o cenário existe.)
Mudar: citar t medido (≈6 p.p.) → −5,9 p.p. e o cenário (g) com números; reescrever "a queda fica entre 8,1 e 12,5"
como "sob a grade P10–P90 e a seleção medida; sob outras suposições plausíveis a faixa inclui zero e valores
negativos". Inconsistência colada: "2,1 a 8,6" (l.131, R8.2.4) e "−1,6 a 1,7" (l.76, C1 (e) com t=3 dá 1,7) — mesmos
cenários com números diferentes, sem explicar.

**2. ALTA — README.md:112-127: evidências contra a tese sobre a queda de 2021 omitidas.**
R8.2.3 §10: "Maior parte da queda não aparece entre as mesmas pessoas" — encadeando as mesmas pessoas, variação 0,021 lp
× 0,082 lp no corte transversal (a ficha diz que esse caminho está contaminado pelo regime de respostas repetidas e "não
confirma nem refuta"). Composição: 17,8% (IC −15,8 a 36,9); outras especificações 27,3% e 32,3% (IC 8,3–61,1). O README
não cita nada disso. R8.2.5: a regra de vintage de pesos FALHOU (saltos do fator de calibração em 2020T2 e 2024T2); o
README não menciona. O README só diz "telefone" na nota do gráfico (l.83) e que "a RAIS não testa a rival da mudança de
coleta, que segue aberta" (l.121-122).
Mudar: acrescentar que a composição observada explica ~18% (IC −16 a 36%), que o encadeamento das mesmas pessoas mostra
bem menos queda que o corte transversal (com a ressalva de contaminação) e que há salto de calibração dos pesos em
2020T2.

**3. ALTA/MÉDIA — README.md:39, 112, 113, 123: a "queda de 2021" com três magnitudes; data afirmada mais forte que o IC.**
l.112: "caiu cerca de 10 p.p. (de ~75% … para ~63%)" — a conta dá 12 p.p. (hiato_racial.parquet: 2020T4 = 75,23;
2021T4 = 62,83 → 12,4). l.123: 14,1 e 13,9 p.p. (2020T3→2021T4); C1 usa 13,86. Ficha R8.1.3: rampa do joinpoint 74,5 →
64,3 = 10,2 p.p. Esse 10 × 12 já foi apontado em relatorio_faseR.md, conflito 5 ("divergência pequena de texto, 1,2
p.p."), e não foi corrigido. l.39-40: "A queda se concentra entre 2020T4 e 2021T4" — mas l.113-114 dá a data (2021T2)
com IC 2016T3–2021T4 e faseR2_r21 conclui "forma não identificada" (p = 0,073; poder 22%).
Mudar: um número por janela, com o intervalo de datas explícito; "se concentra" → "o ajuste concentra".

**4. MÉDIA — README.md:70, 78, 264, 271: números que a Fase R não reproduziu seguem publicados sem ressalva.**
l.70 "z entre 19,5 e 37,2": relatorio_faseR.md #6 recalculou 18,8 a 36,2 (diferença atribuída ao deflator), sem corrigir
o texto. l.271 "privado de 55% a 67%; mediana 60%": recálculo independente (#18) 52,9–64,6, mediana 58,2 (VD4009 01–02);
o parquet hiato_setor_publico_privado dá 54,5–66,7, mediana 60,2 (bate com o README), mas a definição de "privado" do
Hub não está documentada. Público 42–59, mediana 48: bate (41,7–58,5; 48,1). l.264 "~6 p.p. no quartil mais pobre":
recálculo independente (#20) 4,8 (31,1 no topo), sem rateio de empate; sem IC nem menção à sensibilidade.
Mudar: "z de 18,8 a 36,2 (cálculo independente)" ou explicar; documentar "privado"; quartis "~5 a 6 p.p." com a
sensibilidade ao empate.

**5. MÉDIA — README.md:274-277: "só ~7% da desigualdade TOTAL … os outros 93% são desigualdade dentro de cada raça".**
A/ficha.md:107 PROÍBE "Só 7% da desigualdade é racial" sem contexto; PLANO_DE_ANALISE.md:121 (A4): "Theil ≈ 7% ≠ 'só 7%
é racial' … Incluir sempre o par de contexto". O README usa "só" e só o Theil T. Theil L entre raças = 7,9%
(a4_desigualdade_decomposicao.parquet); a ficha T dá ~9–11% para a renda domiciliar per capita.
Mudar: tirar "só"; dar T e L (7,0% e 7,9%) e o par de contexto (parcela entre grupos de partição em 3–4 grupos é baixa
por construção); manter o aviso de que não diminui o hiato.

**6. MÉDIA — README.md:156-164: "sobra" não associada — robustez superestimada.**
"Ela ficou parada desde 2012": D1 E8 −0,007 (IC −0,015 a +0,001) é "não distinguível de zero" (palavras do D8), não
equivalência demonstrada. "Para anulá-lo, uma característica omitida teria de explicar cerca de 23% da variância
residual" (R8.3.2, RV = 22,6%) é do hiato bruto E0/PT1 (idade, sexo, coorte), não da sobra após o E8 — no parágrafo da
sobra de 16% o leitor lê como robustez da sobra. D8 §10 diz o contrário para a sobra: omitida 2× tão forte quanto a
instrução → 0,022; 3× ou 1× território → ≤ 0; Oster δ = 0,85, "não é robusta no sentido de Oster (δ < 1)". O README não
dá nada disso.
Mudar: deixar claro que os 23% são do hiato bruto; acrescentar que a sobra desaparece com omitida 2–3× a instrução (D8);
"ficou parada" → "não mudou de forma detectável".

**7. MÉDIA — README.md:128-129: "A reclassificação racial existiu (mais pessoas se declaram pretas dentro das mesmas
gerações, B2)".** R8.2.4 §12 proíbe "As pessoas mudaram de raça"/"a identidade mudou" (o dado não separa identidade de
registro; "reclassificação" inclui mudança de informante). A própria B2 admite mortalidade e migração diferenciais.
Mudar: "a composição declarada mudou dentro das mesmas gerações (pode refletir mudança de declaração, de quem responde,
ou mortalidade/migração diferenciais)".

**8. MÉDIA — README.md:118-122 (FR3): só a especificação principal da RAIS.** FR3 §10: "na RAIS o hiato dos vínculos
formais SUBIU de 2019 para 2022 em todas as especificações" ("contra a tese"); remuneração média do ano 43,9 → 51,1
(+7,2). O README cita só +2,4 (o IC da PNADC, −2,6 a 8,4, está correto).
Mudar: "em todas as três especificações o hiato nos vínculos RAIS subiu (+2,4 a +7,2 p.p.)".

**9. MÉDIA — README.md:179-181 (E1).** "aos 15, 10% a mais das brancas" é diferença em p.p. (10,0; IC 8,1–11,9), não
10%. A ficha E1 registra que a diferença "nasce aos 15 por construção" (o indicador conta o fundamental como adequado até
os 14); o README apresenta como achado. Omite que a diferença de frequência aos 18–24 CRESCEU (6,9 → 11,8 p.p.).
Mudar: "10 p.p." + limitação do indicador + o aumento aos 18–24.

**10. BAIXA/MÉDIA — README.md:197-199 (E6/EF6).** "Medicina … cerca da metade da dos brancos (0,8% × 1,6%, CINE 0912)"
usa a definição de sensibilidade (razão 0,50); a principal "E6: nome" dá 2,7% × 4,0% (razão 0,68) — a frase é
permitida na §11 do EF6, mas o README não diz que há duas definições. Omite Direito (1,11) e Engenharias (0,97) em
paridade em 2023 e D = 0,05 em redes/modalidades/áreas. "Metade dos ingressantes das federais é negra" omite "entre
declarados, cursos presenciais" (49,9%).
Mudar: as duas definições (0,50 e 0,68), a paridade em Direito/Engenharia e o recorte.

**11. BAIXA/MÉDIA — README.md:21-31, 222, 406, 421: contradições de escopo.** l.31 "Etapas 2 a 6: não iniciadas", mas as
Ondas 4 e 6 usam Censo 2022 (Etapa 2), INEP e RAIS (Etapa 5). l.421 "Sem … território fino (Censo 2022 bloqueado)", mas
l.222-223 e D4.4 usam setores censitários do Censo 2022. l.21-24 "Etapa 1 concluída … primeira identificação causal" × l.406
"Desenhos causais … não validados"; o G1 é inconclusivo.
Mudar: alinhar o status, tirar "primeira identificação causal" do resumo, corrigir "Censo bloqueado".

**12. BAIXA — README.md:248-253 (topo 10%).** 37% (2012) × 61% (2026), mas o rateio de empate só pesa em 2026 (0,0 p.p.
em 2012; 3,4 p.p. em 2026; faseR_passo3). Comparável (sem rateio nos dois): 37 → 57,3, não 37 → 61. O README divulga os
57,3%, mas o título e a frase principal usam 61%. relatorio_faseR ainda lista "O achado mais forte da Etapa 1 segue sem
incerteza".
Mudar: dar o IC e a variação comparável (+20 p.p.).

**13. BAIXA — README.md:127-128 (B5).** "+1,6 p.p. por ponto de desocupação" vem do P4 de homens (+1,62; IC 0,89–2,35);
a §11 dá 1,6 (IC 1,1–2,1) com tendência descontada. O README não traz IC nem diz "descontada a tendência". Não
verificado: se vale para mulheres.

**14. BAIXA — README.md:3, 33 × 45-47.** O cabeçalho diz "Leitura principal … revista em 21/11/2026", mas o texto já
incorpora decisões de 27 e 28/11. Padronizar a data.

(Não montei um 15º achado sem evidência.)

## VERIFICADO E OK

- Série de 58 trimestres; hiato 74,245% (2012T1) e 65,663% (2026T2) (hiato_racial.parquet); mínimo 62,83% (2021T4) —
  65,7% não é o mínimo; há recuperação parcial.
- C1/R8.2.0: faixa 8,08–12,48, IC 3,09–17,20, c = 1,65, cenário (c) −1,6 e (e) 1,7 — bate com r8_f2_c1 e faseR_f1
  (segundo cálculo a 4e-12). Deflator nacional 8,07 × 8,58.
- R8.2.10: 10,7 (IC 5,2–16,2) e −0,2 (IC −8,0–7,5); janela de 2021 em 14,1 / 13,9; % Preta em Negra 16,7 → 20,5. O texto
  já separa as janelas (corrigido após o conflito 2 da Fase R).
- R8.1.3 e faseR_f1: "não detectaria < ~1 p.p./ano antes e ~1,7 depois"; "estável" removido corretamente.
- faseR2_r21: IC 2016T3–2021T4 e "forma não identificada", citados com fidelidade.
- G1 (cotas): −3 a +15 p.p., conjunto −19 a +25 incluindo zero, ressalva de que o registro mudou junto; bate com
  r8_f4_g1_decisao.json (−3,44; 14,63; −19,1; 24,9).
- I1: 3,3 p.p., EMD 6,5, 0,586 < 0,6, 0,78 corrigido; a falha do critério é divulgada.
- D1/R8.3.1: 71% (PPML) × 78% (log), 16% × 10%, instrução 27% → 22%. D2: 0,237 × 0,094 (~2,5×; "o dobro" é razoável).
  D3: segregação inalterada. Batem com as fichas.
- T/T2: 99% → 82%, 29% × 15%, 32% × 16%. S1.3: 24 a 136. S1: +17,5. C1: 47%. C5: 14,3% × 7,9%. D4.4: +30% e +70%. H3.4
  e H4.2 conferem.
- Topo 10% Negra com superior: 60,7% (rateio) e 57,3% (sem rateio); Branca 84,0%. Percentis P57,8 e P76,5; P10 R$ 1.500
  e R$ 766.
- Setor público 41,7–58,5, mediana 48,1, menor que o privado nos 58 trimestres. Theil entre raças ~7% (6,96% em 2026T2).
- Contagens: 622 imagens em docs/img (417 "arv_"), 567 slides, 181 linhas na tabela de crescimento, 85 imagens da
  ANALISE_FASE1.

## NÃO VERIFICADO

- Rao–Wu, Gelbach/Shapley, PPML, SAEB, POF, Censo: não recalculados (a própria Fase R diz que também não).
- Quartis 6/30 (só a Fase R; sem parquet local localizado).
- C3 ("dois terços raça, um terço gênero"), E3, B3/B4 não lidos até o fim.
- Independência da Fase R: o revisor é o mesmo modelo que executou as fases (declarado no próprio relatório). O revisor
  humano (passo 7) segue pendente.
