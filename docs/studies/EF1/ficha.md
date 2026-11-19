# Ficha de pesquisa — `EF1` · Trilha educacional: em que elo a diferença Branca × Negra se forma (níveis × transições)

| Campo | Valor |
|---|---|
| ID no plano | `EF1` (`docs/rumo8/FASE_5_trilha_educacional.md`) |
| Onda | Rumo ao 8, Fase 5 |
| Responsável | Felipe Santana (execução: Claude Code) |
| Criada em / atualizada em | 2026-11-15 / 2026-11-15 |
| Estado de publicação | **Bloqueado** (pré-registro) |
| PR | `rumo8/fase5` |

> Seções 1–9 e 12 escritas **antes** de rodar (15/11/2026). Conheço os níveis já publicados no E1 (médio completo aos
> 19, superior completo aos 25–29, por janela); nenhuma transição condicional nem coorte foi calculada.

## 1. Pergunta

Em que elo da trajetória escolar a diferença Branca × Negra se forma — acesso (frequentar), permanência, conclusão do
fundamental, passagem ao médio e conclusão, ingresso no superior e conclusão — e ela é diferença de **nível**
(completou k) que já vem de elos anteriores ou de **transição** (dado que chegou a k, passou)?

## 2. Tipo

`D`/`C`. Proporções e decomposição contábil multiplicativa em corte repetido. A PNADC não acompanha a mesma pessoa da
escola ao superior: "coorte" é grupo de nascimento aproximado (ano da entrevista − idade), e transições são razões
entre níveis da mesma coorte aparente, não trajetórias individuais. Não diz **por que** um elo difere (EF2–EF5).

## 3. Estimando

Por raça r ∈ {Branca, Negra} (secundários: Preta, Parda, Indígena), proporções ponderadas na idade indicada:

| Elo | Nível N_k (base: todos da idade) | Transição τ_k (base: quem chegou ao elo anterior) |
|---|---|---|
| T0 acesso | frequenta escola aos 6–14 (`V3002` = 1) | — |
| T1 conclusão do fundamental | EF completo aos 16 (`VD3004` ≥ 3) | τ1 = N1 (base = todos) |
| T2 conclusão do médio | EM completo aos 19 (`VD3004` ≥ 5) | τ2 = Pr(EM completo \| EF completo), 19 anos |
| T3 ingresso no superior | superior incompleto ou completo, ou frequenta graduação, aos 18–24 | τ3 = Pr(ingressou \| EM completo), 18–24 |
| T4 conclusão do superior | superior completo aos 25–29 (`VD3004` = 7) | τ4 = Pr(superior completo \| ingressou), 25–29 |
| P permanência (auxiliar) | — | Pr(frequenta \| EF completo e EM incompleto), 15–17 |

- **Decomposição multiplicativa (principal):** com bases na mesma idade (25–29, para que todos os elos se refiram à
  mesma coorte aparente), N4 = τ1·τ2·τ3·τ4 e ln(N4_B/N4_N) = Σ_k ln(τk_B/τk_N). Parcela do elo k = ln(τk_B/τk_N) ÷
  ln(N4_B/N4_N). É exata (identidade), não modelo. A versão 25–29 de τ1–τ3 é retrospectiva (quem tem EF completo aos
  25–29) e é a usada na partição; as versões nas idades da tabela acima (16, 19, 18–24) são a leitura "no tempo".
- **Kitagawa por elo (aditiva, auxiliar):** a diferença N4_B − N4_N partida em contribuição de cada τ_k pela média
  simétrica das duas ordens (Shapley nos 4 fatores, 24 ordens).
- **Coorte aparente (B4):** τ1–τ4 por grupo de nascimento de 5 anos (1960–64 … 1995–99), medidos aos 25–29 sempre que
  a coorte tiver 25–29 em algum trimestre de 2012T1–2026T2; idades mais velhas (30–34, 35–39) para as coortes antigas
  só como sensibilidade (o nível sobe com conclusões tardias e mortalidade diferencial).
- **Janelas:** 2016 (4 trimestres; `V3003A`) e 2025T3–2026T2 para T0 e P; os níveis por `VD3004` (harmonizado pelo
  IBGE) também em 2012.
- Escala: proporções em %, diferenças Branca − Negra em p.p., razões τ_B/τ_N e log-razões.

## 4. População

- **Universo:** pessoas nas idades indicadas, PNAD Contínua trimestral (todas, não P1); pesos `V1028`.
- **Raça:** Branca e Negra (preta + parda); Preta, Parda e Indígena em separado como secundárias; Amarela e Ignorado fora.
- **Exclusões:** nenhuma além de raça; EJA conta como frequência e a conclusão por EJA conta como conclusão
  (o `VD3004` não distingue).
- **Sensibilidade obrigatória:** T4 medido aos 30–34 (conclusão tardia); T3 com "frequenta graduação" excluindo
  pós-graduação.

## 5. Método

- **Estimador:** proporções ponderadas por domínio; τ_k como razão de duas proporções no mesmo domínio de idade.
- **Incerteza:** linearização Estrato/UPA (`variancia.influencia_media`); log-razões e parcelas pelo método delta sobre
  as influências (mesma amostra, covariância das UPAs comuns). Parcelas: IC delta e, como checagem, bootstrap de
  Rao–Wu (200 réplicas).
- **Regra de decisão por elo (pré-fixada):** elo k **difere** se o IC 95% de ln(τk_B/τk_N) excluir 0 **e** |ponto| ≥
  0,05 (≈ 5%); **igual** se o IC inteiro estiver em [−0,05; 0,05]; **indeterminado** nos demais. **Elo dominante** =
  o de maior parcela, se o IC da diferença entre a maior e a segunda maior parcela excluir 0; senão "empate entre k e j".
- **Família de testes (FDR):** {τ1…τ4, P} × {2016, 2025–26} × {Branca − Negra} = 10 testes de ln-razão, BH. Preta,
  Parda, Indígena e coortes: famílias próprias, descritivas.
- **EMD:** 2,80 × EP realizado da ln-razão de cada elo, publicado ao lado; "igual" só com o IC dentro da margem.
- **Supressão:** n_kish ≥ 30 e CV ≤ 30% (regra da R8.3.8); Indígena por coorte provavelmente suprimido.
- **Verificação independente (regra 3):** N_k e τ_k de 2025–26 recalculados em DuckDB SQL direto do parquet (1e-9);
  EP por pesos replicados (200, `V1028001`…) contra Taylor em 2025T2 (razão em [0,9; 1,1], como na R8.1.1); a soma das
  parcelas = 1 por construção (checagem, não verificação).
- **Aceite de reprodução:** N2 aos 19 e N4 aos 25–29 da janela 2025–26 reproduzem o E1 publicado (1e-9).

## 6. Dados

| Fonte | Variáveis | Período | Extrato | Acesso |
|---|---|---|---|---|
| PNAD Contínua trimestral | `V2009`, `V2010`, `V3002`, `V3003A`, `V3006`, `VD3004`, `V1028`, `V1028001`–`200`, `Estrato`, `UPA` | 2012T1–2026T2 | `data/raw/pnadc_extraido_v2` | público |

## 7. Hipóteses concorrentes

| # | Hipótese | O que ela prevê nos dados |
|---|---|---|
| H1 | **Acesso inicial / herança de nível:** as transições condicionais são iguais; a diferença só aparece no nível porque se acumula de um elo anterior ao observado | todos os τ_k "igual"; N4 difere |
| H2 | **Elos da educação básica:** a diferença se forma em T1–T2 (conclusão do fundamental e do médio) | parcela de τ1 + τ2 ≥ 50% de ln(N4_B/N4_N); τ1 ou τ2 dominante |
| H3 | **Elos do superior:** a diferença se forma no ingresso e/ou na conclusão do superior, dado o médio completo | parcela de τ3 + τ4 ≥ 50%; τ3 ou τ4 dominante |
| H4 | **Convergência na básica, não no superior (E1, H3), agora em transições:** entre coortes, ln(τ1) e ln(τ2) convergem e ln(τ3), ln(τ4) não | inclinação por coorte de ln(τ_B/τ_N) negativa com IC excluindo 0 em τ1/τ2 e IC incluindo 0 (ou positiva) em τ3/τ4 |

## 8. O que refutaria

- **H1** refutada se algum τ_k "difere" (regra §5). Se todos forem "igual" e N4 diferir, H1 vale e a pergunta passa a
  ser anterior ao elo T1 (acesso inicial, pré-escola), o que a PNADC só vê por T0.
- **H2 × H3**: decididas pela soma das parcelas (≥ 50%); se nenhuma soma ≥ 50% com IC excluindo 50%, "não decidido".
- **H4** refutada se ln(τ3) ou ln(τ4) também convergirem (IC da inclinação excluindo 0, sinal negativo), ou se ln(τ1)
  e ln(τ2) não convergirem.

## 9. Armadilhas

- **Corte repetido:** τ_k é razão entre estoques, não taxa de passagem individual; migração e mortalidade
  diferenciais por raça entram no estoque. "Coorte" é aproximada (data de nascimento vs. entrevista).
- **Conclusão tardia e EJA:** quem conclui o médio aos 22 entra em τ2 aos 25–29, não aos 19; por isso a partição é
  feita aos 25–29 e a leitura "no tempo" à parte.
- **Reclassificação racial (Fase 2, R8.2.4/R8.2.11):** a composição de quem se declara negro muda entre coortes e
  janelas; a convergência de H4 pode ser composição.
- **Quebra 4T2015** (`V3003` → `V3003A`) só afeta T0/P; níveis usam `VD3004`.
- **2020–21** (telefone, regime de respostas repetidas, Desvio 23): trimestres de 2020T2–2021T4 entram só na
  sensibilidade por coorte, com marca.
- **Parcelas com denominador pequeno:** se ln(N4_B/N4_N) tiver IC perto de 0, as parcelas explodem; nesse caso só se
  publicam as ln-razões.
- **Multiplicidade:** 10 testes confirmatórios; o resto é descritivo.

## 10. Resultados

(Preenchido depois de rodar.)

## 11. Afirmações permitidas

(Depois dos resultados.)

## 12. Afirmações proibidas

- "A diferença de escolaridade é explicada por [elo]" ou "devido a" (C6): a decomposição é contábil.
- "Jovens negros abandonam mais o superior" como trajetória individual: τ4 é razão de estoques.
- "A diferença nasce no elo k" sem a ressalva de que elos anteriores à PNADC (pré-escola, aprendizado) não são vistos.
- "O hiato racial na educação acabou" em qualquer elo "igual": "igual" é dentro de ±5% com o IC; não é ausência.
- Qualquer leitura de discriminação ou de ausência dela.

## 13. Revisão

| Data | Quem | O que mudou |
|---|---|---|
| 2026-11-15 | Claude Code | criação (seções 1–9 e 12 antes de rodar) |

## 14. Decisões do Felipe

(Só com o que o Felipe disser.)
