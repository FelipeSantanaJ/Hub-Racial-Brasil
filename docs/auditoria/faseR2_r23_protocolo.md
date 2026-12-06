# Roteiro 2, R2.3 — revisão adversarial por IA: protocolo fixado ANTES

Escrito em 28/11/2026, antes de lançar os revisores. **Não é revisão humana**: o passo 7 do Rumo ao 8 (revisor humano
externo) continua pendente e fica com o Felipe. Este documento e os relatórios dos revisores dizem isso em destaque.

## Revisores

Três agentes de IA, lançados sem o histórico desta sessão (só recebem o caminho do repositório e o mandato abaixo),
somente leitura, cada um com um mandato e, quando possível, um modelo diferente do que escreveu o projeto:

| # | Mandato | Modelo |
|---|---|---|
| A | **Afirmações × evidência**: cada número e frase causal do README tem fonte em script/CSV/ficha? há afirmação mais forte que a evidência, ou resultado contra a tese escondido? | Sonnet |
| B | **Métodos e código de inferência**: erros em `src/inference/`, `src/auditoria/faseR*`, `faseR2*` (fórmulas, variância, graus de liberdade, sementes, testes que não testam o que dizem) | Fable |
| C | **Reprodutibilidade e testes**: um terceiro consegue regenerar os números? há número digitado à mão, teste frágil ou circular, dado não versionado sem fonte? | Opus |

Regras para os revisores: não editar nada; não rodar o pipeline pesado (microdados); podem ler qualquer arquivo e rodar
scripts leves/testes pontuais; não abrir `docs/auditoria/r8_f5_ef4_rodada1_descartada/`. Cada achado com: gravidade
(alta/média/baixa), arquivo:linha, evidência citada, o que mudaria no texto público. Até 15 achados cada.

## Triagem (depois, por esta sessão)

Cada achado é conferido no código/dado e classificado como **confirmado**, **parcial** ou **não procede** (com a prova).
Confirmados e parciais viram **propostas de Desvio** numeradas, que o Felipe decide; nada é corrigido antes da decisão.
Saídas: `faseR2_r23_revisor_{A,B,C}.md` (texto integral dos revisores) e `faseR2_r23.md` (triagem).

## O que conta para a régua

Revisão por IA não substitui o passo 7. Na régua, conta só como verificação interna adicional; o critério "revisão
externa" continua não atendido.
