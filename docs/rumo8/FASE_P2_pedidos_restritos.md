# Fase P2: pedidos de dado restrito (rascunho; nada enviado)

Rascunho de 22/12/2026, a pedido do Felipe ("pode redigir os pedidos de dado restrito"). A decisão de 21/11/2026 continua
valendo: "não vamos pedir dados por enquanto". Este arquivo deixa os textos prontos para quando o Felipe decidir enviar.

Os pedidos saem em nome próprio, como **pesquisador independente, sem vínculo institucional** (resposta do Felipe em
22/12/2026), sem citar empregador. Campos entre colchetes, como `[NOME]`, são preenchidos na hora de enviar.

## O que as regras de acesso exigem (conferido em 22/12/2026)

| Órgão | Canal | Exige | Pessoa física sem vínculo |
|---|---|---|---|
| INEP | SEDAP (sala segura em Brasília ou num Núcleo Sedap) | titular único (até 2 auxiliares), projeto no modelo do INEP, Lattes, **documento da instituição que indica o titular** | **não passa** sozinha [VERIFICADO: página de solicitação do SEDAP] |
| MTE | RAIS/CAGED identificada, por Acordo de Cooperação | **CNPJ** de órgão público ou de organização da sociedade civil, ofício, plano de trabalho, termo de sigilo por usuário | **não passa** [VERIFICADO: página do serviço no gov.br, atualizada em 25/08/2026] |
| MS/SVS | SIM e SINASC identificados | protocolo, termo de responsabilidade, **vínculo institucional e aprovação em comitê de ética** | **não passa** [VERIFICADO em parte: registro de pedido LAI de 2022 e normas do CNS; sem página atual do MS] |

Por isso, cada órgão tem duas vias:

- **Via A (acesso restrito):** fica pronta para quando houver um parceiro. No INEP, o caminho mais curto é um pesquisador
  de um Núcleo Sedap (UFMG, Insper, FEA-USP, FEA-RP, FGV, Fundaj, UFPB, Unicamp, PUC-RS ou Cesgranrio) ser o titular, com o
  Felipe como auxiliar. Confirme os contatos dos Núcleos na página do SEDAP: a lista lida tem e-mails e telefones
  repetidos que parecem erro de cópia.
- **Via B (LAI, tabela agregada):** o Felipe pode enviar sozinho, pelo Fala.BR. Pede tabelas já agregadas, sem dado
  pessoal, com supressão de células pequenas. Risco conhecido: o órgão pode negar por exigir "trabalhos adicionais de
  análise" (Decreto 7.724/2012, art. 13, III). Por isso cada pedido diz que aceita a tabela no formato mais próximo que o
  órgão já produza.

## Mapa das necessidades (de `src/auditoria/r8_f5_ef8.py`, `DADO_NOVO`, e das fichas D3/D8)

| Ficha | O que falta | Pedido |
|---|---|---|
| EF1 | frequência efetiva por aluno (pré-escola e fundamental) | P5 (INEP), com ressalva: o Censo Escolar registra matrícula, não frequência [HIPÓTESE: frequência por aluno só existe no acompanhamento de condicionalidade do Bolsa Família, no MEC] |
| EF3 | matrícula com cor/raça e identificador do aluno (fluxo individual na mesma escola e série) | P5 |
| EF5 | disciplina escolar por cor/raça | nota no fim (redes estaduais) |
| EF5 | gravidez com data relativa ao abandono | P7, só via A (exige ligação SINASC × matrícula) |
| EF5 | homicídio no entorno da escola | P7 |
| EF6 | painel do Censo Superior com a cor do ingresso fixada | P5 |
| EF7, D3.5, D8.2 | trajetória escolar ligada por pessoa ao vínculo e salário; comparação na mesma firma e função | P6 (MTE), e P5 + P6 para a ligação |
| EF4 | suplemento de mobilidade recente ou painel com origem | não é pedido de dado: nota no fim |

---

### P5. INEP: Censo Escolar e Censo da Educação Superior com cor/raça por aluno (EF1, EF3, EF6, EF7)

**Via B (enviar primeiro). Órgão: INEP, via Fala.BR.**

```text
Com base na Lei nº 12.527/2011, solicito as tabelas agregadas abaixo, sem dados pessoais, em formato aberto (CSV). Se
alguma célula precisar ser suprimida por sigilo estatístico, peço que seja marcada e que as demais sejam mantidas. Se o
INEP já produzir tabela semelhante em outro formato, aceito essa tabela no lugar da pedida.

1. Censo Escolar, 2017 a 2024. Para os alunos matriculados no ensino fundamental e médio regular no ano t, a situação no
   ano t+1 (promovido, retido na mesma série, sem matrícula, migrou para EJA, falecido), por cor/raça declarada (branca,
   preta, parda, amarela, indígena, não declarada), série do ano t, dependência administrativa, localização
   (urbana/rural) e UF. São as taxas de transição que o INEP já publica, abertas por cor/raça.

2. Censo Escolar, 2017 a 2024. Na mesma tabela do item 1, a situação no ano t+1 dos alunos que continuaram na mesma
   escola, por cor/raça e série, para separar a retenção dentro da escola da troca de escola.

3. Censo da Educação Superior. Para as coortes de ingressantes de 2014, 2015 e 2016 em cursos presenciais de graduação,
   a situação do vínculo em cada ano até 2024 (cursando, trancado, desvinculado, transferido, formado), por cor/raça
   declarada no ano de ingresso (fixada naquele ano), área geral CINE do curso, categoria administrativa e se o ingresso
   foi por reserva de vagas.

Finalidade: pesquisa independente sobre desigualdade racial na trajetória escolar.
```

**Via A (SEDAP; só com titular de instituição).** Resumo do projeto para o modelo do INEP:

```text
Título: Desigualdade racial no fluxo escolar e na trajetória do ensino superior: transições individuais por cor/raça.
Pergunta: em que série a retenção e o abandono de alunos negros passam a superar os de brancos na mesma escola e série,
e como a conclusão do ensino superior difere por cor/raça declarada no ingresso?
Bases protegidas: Censo Escolar 2016–2024 (matrícula com identificador do aluno, cor/raça, data de nascimento, escola,
série, situação de rendimento); Censo da Educação Superior 2014–2024 (vínculo do aluno com identificador, cor/raça,
curso, IES, situação, forma de ingresso).
Método: painel de alunos ligado pelo identificador; transições série a série por cor/raça com efeitos fixos de escola ×
série × ano; sobrevivência por coorte de ingresso no superior.
Produtos: só tabelas e coeficientes agregados, com supressão de células com menos de [n mínimo exigido pelo INEP]
alunos; nenhum microdado sai da sala segura.
Pesquisador titular: [NOME, INSTITUIÇÃO DO NÚCLEO SEDAP]. Auxiliar: [NOME DO FELIPE], pesquisador independente.
```

Para a ligação com a RAIS (EF7, D3.5), o SEDAP pede "autorização de uso de base externa restrita": só depois do P6
aprovado.

### P6. MTE: RAIS identificada (EF7, D3.5, D8.2)

**Via B (enviar). Órgão: Ministério do Trabalho e Emprego, via Fala.BR.**

```text
Com base na Lei nº 12.527/2011, solicito tabelas agregadas da RAIS, sem dados pessoais, em formato aberto (CSV), para os
anos de 2015 a 2023, com supressão marcada das células que exigirem sigilo:

1. Para vínculos ativos em 31/12, a média e o desvio-padrão do logaritmo da remuneração média mensal por hora, e o número
   de vínculos, por raça/cor (branca, preta, parda, amarela, indígena, não identificada) e por faixa de tamanho do
   estabelecimento, para três recortes: (a) só ocupação (CBO de 6 dígitos); (b) só estabelecimento; (c) estabelecimento ×
   ocupação (CBO de 6 dígitos).

2. O número de estabelecimentos e de vínculos, por ano, nas células estabelecimento × CBO de 6 dígitos que têm ao menos
   um vínculo branco e um vínculo negro (preto ou pardo).

Se o cálculo pedido no item 1(c) não puder ser feito, peço a tabela no formato mais próximo que o MTE já produza.
Finalidade: pesquisa independente sobre a diferença salarial por raça dentro da mesma ocupação e do mesmo empregador.
```

**Via A (Acordo de Cooperação).** Só com uma organização da sociedade civil ou um órgão público que assine. Nesse caso,
use a minuta de AC do MTE, com o plano de trabalho:

```text
Objeto: acesso à RAIS identificada, 2010–2023, para decompor a diferença salarial por raça em entre e dentro de
estabelecimento × ocupação (modelos de efeitos fixos de trabalhador e de firma) e, se houver autorização do INEP, ligar
a trajetória escolar ao primeiro vínculo formal.
Variáveis: identificadores de trabalhador e estabelecimento (pseudonimizados), raça/cor, sexo, idade, escolaridade, CBO,
CNAE, município, remuneração, horas contratadas, datas de admissão e desligamento.
Sigilo: só resultados agregados; nenhuma tentativa de reidentificação; termo de sigilo assinado por cada usuário.
Responsável: [REPRESENTANTE LEGAL DA ENTIDADE, CNPJ]. Usuário: [NOME DO FELIPE].
```

### P7. MS/SVS: SIM e SINASC (EF5)

**Via B (enviar). Órgão: Ministério da Saúde, via Fala.BR.**

```text
Com base na Lei nº 12.527/2011, solicito tabela agregada, sem dados pessoais, em formato aberto (CSV): número de óbitos
por agressão e intervenção legal (CID-10 X85–Y09 e Y35–Y36) de residentes de 10 a 29 anos, por ano (2015–2024), raça/cor,
sexo, faixa etária (10–14, 15–19, 20–24, 25–29) e área de ponderação do Censo 2022 de residência (ou, se não houver,
distrito ou bairro de residência nos municípios com mais de 500 mil habitantes). Peço que as células com menos de
[5] óbitos sejam suprimidas e marcadas, mantidas as demais. Finalidade: pesquisa independente sobre violência e
território por raça.
```

**Via A (só com instituição e comitê de ética).** A gravidez com data relativa ao abandono exige ligar o SINASC
identificado à matrícula do Censo Escolar (P5, via A). Sem instituição, esse item fica fora de alcance; o texto não foi
redigido.

### Notas (sem pedido)

- **EF4 (mobilidade e origem):** um suplemento novo da PNAD Contínua não se pede como dado. Se o Felipe quiser, uma
  sugestão de tema pode ir ao IBGE pelo Fala.BR, sem expectativa de resposta com dado.
- **EF5 (disciplina por cor/raça):** o registro é das redes estaduais. Seria um pedido LAI para cada secretaria de
  educação; não redigido, porque o formato muda de rede para rede.
- **EF1 (frequência):** antes de pedir, confirmar se o acompanhamento de frequência do Bolsa Família tem cor/raça
  (o Cadastro Único tem); se tiver, o pedido vai ao MDS, não ao INEP [HIPÓTESE].

## Dados recebidos (preenchido pelo Felipe)

| Pedido | Via | Enviado em | Resposta em | Arquivo/local | Observação |
|---|---|---|---|---|---|
| P5 INEP | B | | | | |
| P6 MTE | B | | | | |
| P7 MS | B | | | | |

## Fontes (conferidas em 22/12/2026)

- [SEDAP: solicitação de acesso](https://www.gov.br/inep/pt-br/areas-de-atuacao/gestao-do-conhecimento-e-estudos-educacionais/cgdi/servico-de-acesso-a-dados-protegidos-sedap/solicitacao-de-acesso)
- [RAIS e CAGED identificados: serviço no gov.br](https://www.gov.br/pt-br/servicos/solicitar-acesso-aos-dados-identificados-rais-e-caged)
- [Pedido LAI ao MS (2022), documentos exigidos](https://buscalai.cgu.gov.br/PedidosLai/DetalhePedido?id=4139233)
