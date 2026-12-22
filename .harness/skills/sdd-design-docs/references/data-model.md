# Referência do modelo conceitual de dados

Produz o **design-doc de modelo de dados** de um sistema: o modelo **conceitual/logico** que
**transcende UMA feature** - entidades, agregados, relacionamentos e cardinalidade do dominio inteiro.
E o "Modelo de dados (alto nivel)" que o design de arquitetura cita como secao, mas aqui vira **doc
dedicado** quando o dominio e rico o bastante para justificar. Saida: `docs/design/data-model.md` com o
mapa das entidades e, quando o gate de valor justificar relações a explicar, o `erDiagram` conforme a guideline `diagram-generation`.

Esta referência apoia a fase 3 de `sdd-design-docs`; leia apenas o detalhe necessário para modelar o domínio, definir a profundidade e integrar o documento.

**Limite duro:** este doc e **conceitual/logico**, NAO fisico. Nao define tipo exato de coluna, indice,
DDL, migration nem tuning de banco - isso e implementacao/LLD e vive na stack. O data-model descreve
**o que sao as entidades e como se relacionam**, nao como a tabela e criada.

## Regra de token economy (LEIA ISTO)

- NAO leia as tres references de uma vez. Leia so a que casa com a tarefa (tabela de roteamento).
- O `erDiagram` parte da tabela de entidades e relações confirmadas. Consulte a guideline `.harness/guidelines/diagram-generation/GUIDELINE.md` para escrever a fonte e verificar a sintaxe Mermaid.
- Vocabulario de agregado/entidade/value object/raiz de agregado vem do **guideline `ddd-tatico`** -
  leia o guideline so quando precisar decidir fronteira de agregado, nao antes.
- Estado grande (varredura de codebase no brownfield para inferir entidades) vai para um arquivo temporário no diretório externo da execução, fora de qualquer working tree (inclusive caminhos ignorados);
  nao carregue tudo na janela.

## Roteamento (tarefa -> reference)

| Tarefa em jogo                                                          | Leia a reference                     |
| ----------------------------------------------------------------------- | ------------------------------------ |
| Modelar entidades, agregados, relacionamentos, cardinalidade, chaves    | `references/data-model-entidades.md` |
| Decidir SE este doc deve existir (gatilho, escopo, o que NAO entra)     | `references/quando-gerar.md`         |
| Encaixar o doc no fluxo SDD (PRD -> data-model -> spec/contrato -> ADR) | `references/integracao-sdd.md`       |

Sequencia recomendada numa geracao do zero: `quando-gerar` (confirmar que vale o doc) ->
`data-model-entidades` (construir o modelo) -> consultar `diagram-generation` (gate de valor e ER somente quando justificado) ->
`integracao-sdd` (plugar no fluxo e salvar).

Para uma única entidade sem relacionamentos relevantes, prefira uma tabela conceitual no HLD ou na spec. Justifique a omissão do ER e, quando não houver domínio compartilhado que justifique arquivo próprio, a omissão de `data-model.md`. Não invente entidades ou relacionamentos para cumprir um gate. Se um documento dedicado ainda for útil por outro motivo explícito, ele pode conter a tabela e a justificativa sem ER.

## Gate (antes de salvar docs/design/data-model.md)

Antes de salvar um documento dedicado, confira os itens aplicáveis (corrija até 3 iterações; releia antes de gravar). Itens sobre relacionamentos ou ER são não aplicáveis quando a omissão foi justificada pelo escopo e pelo gate de valor:

1. Cada entidade tem **identidade** clara (chave/ID conceitual) e uma responsabilidade em uma frase.
2. Todo relacionamento tem **cardinalidade explicita** (1:1, 1:N, N:N) e nao ha N:N sem entidade
   associativa quando o par carrega atributos proprios.
3. As **fronteiras de agregado** estao marcadas (raiz de agregado por agregado) conforme `ddd-tatico`;
   nada referencia o interior de outro agregado direto (so pela raiz/ID).
4. Nenhuma entidade fantasma: toda entidade se conecta ao grafo (sem entidade orfa) ou tem justificativa.
5. Se houver `erDiagram`, ele **bate** com a tabela de entidades/relacoes - mesmas entidades e cardinalidades; sem elemento inventado. Se o ER não agregar informação, registre a justificativa de omissão e mantenha a tabela como fonte conceitual; ausência justificada de ER não reprova o modelo.
6. Zero conteudo fisico (sem DDL, tipo de coluna de banco, indice, engine, migration) e zero segredo/
   nome de cliente/dado sigiloso fora do `.vault/` (usar rotulo neutro).

## Como construir este artefato dentro do processo

1. Receba o PRD/descricao do dominio (ou o path do codebase, no brownfield). Leia
   `references/quando-gerar.md` e decida se o doc se justifica; se nao, pare e registre a decisao.
2. No brownfield, faca a varredura para inferir entidades a partir de models/migrations existentes e
   grave o rascunho em um arquivo temporário no diretório externo da execução, fora de qualquer working tree (inclusive caminhos ignorados) (nao carregue tudo na janela).
3. Leia `references/data-model-entidades.md` e monte a tabela de entidades + relacoes + agregados
   (vocabulario e fronteiras via guideline `ddd-tatico`).
4. Consulte o gate da guideline `.harness/guidelines/diagram-generation/GUIDELINE.md`. Se o ER agregar valor, produza o bloco a partir das tabelas e relate a validação realmente executada; caso contrário, justifique a omissão sem afirmar renderização.
5. Leia `references/integracao-sdd.md`, monte `docs/design/data-model.md`, rode o **Gate** acima e salve.
   Aponte os specs/contratos que devem referenciar este modelo.

## Regras (Always / Never)

**Always:**

- Manter o doc no nivel **conceitual/logico**: entidades, agregados, relacionamentos, cardinalidade,
  chaves conceituais - o "o que" do dominio, nao o "como" do banco.
- Marcar **cardinalidade em todo relacionamento** e **raiz de cada agregado** (vocabulario `ddd-tatico`).
- Aplicar o gate de valor da guideline `diagram-generation`; produzir ER somente quando justificado, com a mesma verdade da tabela, ou registrar a razão para omiti-lo.
- Rodar os itens aplicáveis do **Gate** antes de salvar; justificar não aplicabilidade, corrigir ate 3 iteracoes e reler.
- No brownfield, inferir entidades de models/migrations existentes com engenharia reversa e registrar a
  origem; gravar estado grande em um arquivo temporário no diretório externo da execução, fora de qualquer working tree (inclusive caminhos ignorados).
- Salvar em `docs/design/data-model.md` (write so em `docs/**`) e apontar quem consome (specs/contratos).

**Never:**

- Descer para o fisico: DDL, `CREATE TABLE`, tipo exato de coluna, indice, engine, migration, tuning -
  isso e LLD/implementacao e vive na stack, nunca neste doc.
- Produzir o `erDiagram` sem consultar a guideline de diagramas e sem conferir sua coerência com a tabela de entidades.
- Inventar entidade, atributo ou relacionamento que o PRD/codebase nao suporta (no fabrication); deixar
  N:N sem associativa quando o par tem atributos; deixar entidade orfa sem justificativa.
- Modelar detalhes de UMA unica feature (isso e escopo do spec/FDD daquela feature) - este doc e o
  modelo que **transcende** features.
- Emoji em doc tecnico; segredo, dado sigiloso ou nome de cliente fora do `.vault/` (rotulo neutro).
- Editar migration ja aplicada ou tocar em arquivo negado (`.vault/**`, `CLAUDE.md`, `.env*`, etc.).
