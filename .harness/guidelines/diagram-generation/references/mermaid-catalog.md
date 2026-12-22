# Catalogo Mermaid — tipo por proposito + regra de aspas / escape

> Referência da guideline: escolher o **tipo Mermaid** certo pelo proposito e escrever a sintaxe sem quebrar o parser. Fonte: Mermaid (mermaid.js.org) como padrao tecnico. Leia isto so ao escolher o tipo e escrever o diagrama — depois de o gate ja ter aprovado (ver `quando-diagramar.md`).

## Tipos x proposito

### `flowchart` (`graph`) — Fluxograma

- **Proposito:** processos, fluxos de decisao, algoritmos, sequencias logicas.
- **Quando usar:** o fluxo tem **ramificacao** (if / else, gateways), **loops** ou **paralelismo / juncoes**; mapear workflow, pipeline, maquina de decisao.
- **Gatilho:** existe pelo menos **um losango de decisao** (2+ saidas, node `{}`) ou caminhos que convergem / divergem.
- **Nao use quando:** e sequencia 100% linear (A->B->C->D) sem ramo — isso e lista numerada.

### `sequenceDiagram` — Diagrama de Sequencia

- **Proposito:** interacoes entre atores / servicos **ao longo do tempo**; comunicacao em sistemas e APIs (mensagens no tempo, gargalos).
- **Quando usar:** integracao entre **>= 2 participantes** com **ordem temporal de mensagens** relevante (request / response, callbacks, async, retries, timeouts, auth multi-etapa, sagas).
- **Gatilho:** precisa mostrar _quem chama quem, em que ordem_, com ida-e-volta entre partes.
- **Nao use quando:** um unico participante, ou a ordem temporal e irrelevante (ai e estrutura — use class / ER).

### `classDiagram` — Diagrama de Classes

- **Proposito:** estrutura OO — classes / structs, atributos, metodos, relacoes (heranca, composicao, associacao). Descreve **forma e responsabilidade**, nao tempo.
- **Quando usar:** documentar o desenho de dominio / OO de um modulo; hierarquias, interfaces, dependencias entre tipos. Candidato natural ao **nivel C4 Code** (class diagram e o Code do C4 em Mermaid).
- **Gatilho:** relacoes estruturais entre tipos que uma lista nao deixa clara (heranca, 1-para-muitos entre classes, interface + implementacoes).
- **Nao use quando:** classe isolada com 2 campos — uma frase basta (o "diagrama de codigo obvio").

### `erDiagram` — Entidade-Relacionamento

- **Proposito:** esquema de banco / modelo de dados — entidades, atributos, chaves e relacoes entre entidades.
- **Quando usar:** ha **entidades com relacionamentos e cardinalidade** (1:1, 1:N, N:M), FKs, integridade referencial.
- **Gatilho:** >= 2 entidades ligadas por relacionamento com cardinalidade que importa.
- **Nao use quando:** uma unica tabela / lista de campos — isso e **tabela Markdown**.

### `stateDiagram-v2` — Diagrama de Estados

- **Proposito:** transicoes de estado e comportamento; maquinas de estado finitas. O comportamento **depende do status atual**, nao so do evento — e isso que o diferencia de um flowchart.
- **Quando usar:** entidade com **estados nomeados** e **transicoes disparadas por eventos** (`criado -> pago -> enviado -> entregue / cancelado`; ciclo de vida de assinatura; workflow de aprovacao). Bom para regras de negocio com status / flags — da rastreabilidade (o estado atual revela as transicoes percorridas).
- **Gatilho:** consegue nomear estados e os eventos que levam de um a outro, incluindo transicoes invalidas / proibidas.
- **Nao use quando:** so "ligado / desligado" trivial, ou os "estados" sao passos de um fluxo linear (use flowchart / lista).

### `C4Context` / `C4Container` / `C4Component` — C4 no Mermaid

- **Proposito:** renderizar os niveis C4 de arquitetura em texto.
- **Quando usar:** exatamente os niveis de `c4-model.md` — `C4Context` para C1, `C4Container` para C2, `C4Component` para C3 (C4 Code cai em `classDiagram` / `erDiagram`).
- **Gatilho:** documentando **arquitetura de sistema** (sistemas, containers, componentes e relacoes), nao logica interna nem dados.
- **Nao use quando:** o alvo e fluxo de execucao, dados ou estado — use flowchart / ER / state.

## Regra de aspas no Mermaid (obrigatoria)

Envolver o label do node em **aspas duplas** sempre que ele contiver qualquer um de: `/ \ ( ) [ ] { } |` ou `"`.

- **Errado** `A[/login page]` — a `/` inicial abre um trapezio (`[/ ... /]`) que nunca fecha e quebra o parse.
- **Certo** `A["/login page"]`.
- **Errado** `B[src/app/page.tsx (RSC)]` — barra + parenteses no label.
- **Certo** `B["src/app/page.tsx (RSC)"]`.
- Identificadores **ASCII simples** podem ficar sem aspas: `[SiteHeader]`, `[Hero]`, `[Database]`.

**Regra de bolso:** se o label tem path, anotacao de tipo, parentese ou pontuacao alem de espacos / hifens, use aspas.

### Escape dentro de label ja entre aspas

- Aspas literais dentro do texto: usar a entidade `#quot;` (ex. `A["diz #quot;ola#quot;"]`), porque `"` interno reabre / fecha o delimitador.
- Quebra de linha dentro do label: `<br/>`.
- Caracteres com significado em Mermaid dentro de aspas (`#`, `%`, `;`): preferir a entidade numerica (`#35;`, `#37;`).
- Emojis e acentos: permitidos entre aspas, mas **evitar** — acessibilidade e diffs de git sofrem; docs tecnicas do engine sao sem emoji.
- Aplicar a mesma regra de aspas tambem no **label de aresta**: `C -->|"POST /token-usage"| D`.

## Convencoes de rendering e acessibilidade

1. **Titulo / legenda** — todo diagrama de artefato SDD ganha titulo semantico via frontmatter Mermaid; serve tambem de texto alternativo no diff sem render:

   ```
   ---
   title: Fluxo de dados - F03 Upload de Arquivo
   ---
   graph TD
   ```

2. **Direcao explicita e consistente** — declarar sempre (`graph TD` vertical / hierarquico, `graph LR` pipeline / horizontal). Nao misturar direcoes entre diagramas do mesmo artefato sem motivo.
3. **Labels legiveis** — id curto e estavel (`API`, `DB`, `Svc`), label descritivo entre aspas. O id e para o grafo; o label e para o humano. Ids semanticos preferiveis a `A, B, C` quando o diagrama passa de ~5 nodes.
4. **Labels em arestas quando o fluxo nao e obvio** — `C -->|"POST /token-usage"| D`.
5. **Evitar spaghetti (limites duros):** maximo ~12 nodes; acima disso quebrar em subgraphs ou diagramas por camada / bounded-context. Usar `subgraph "Backend"` / `subgraph "External"` para agrupar. Um diagrama = uma ideia (fluxo de dados **ou** deployment **ou** sequencia, nao os tres juntos). Reordenar a declaracao dos nodes para minimizar cruzamento de arestas.
6. **Acessibilidade textual** — Mermaid suporta `accTitle` / `accDescr`; para artefatos renderizados em HTML / portal, incluir. No minimo, a lista de componentes com file paths (que o artefato ja exige em texto) serve de descricao acessivel paralela.
7. **Determinismo / diff-friendly** — um node / aresta por linha, indentacao de 4 espacos, ordem estavel de declaracao. Mantem o diff do git legivel entre revisoes.
8. **Cores / estilo** — evitar `classDef` / styling inline nos artefatos SDD; o valor esta na estrutura, nao na estetica. Estilo fica a cargo do renderer / portal.

## Catalogo de patterns (receitas reusaveis)

Exigir sempre **direcao** e **titulo**.

Frontend-only:

```mermaid
---
title: Fluxo - <feature> (frontend)
---
graph TD
    User["User"] --> Component["Component"]
    Component --> State["State Management"]
    State --> UI["UI Update"]
```

Fullstack:

```mermaid
---
title: Fluxo de dados - <feature>
---
graph TD
    User["User"] --> Frontend["Frontend"]
    Frontend --> Client["API Client"]
    Client --> Endpoint["API Endpoint"]
    Endpoint --> Service["Service Layer"]
    Service --> DB["Database"]
```

Com servicos externos:

```mermaid
---
title: Fluxo de dados - <feature> (com servicos externos)
---
graph TD
    User["User"] --> Frontend["Frontend"]
    Frontend --> API["Backend API"]
    API --> Service["Service Layer"]
    Service --> DB["Database"]
    Service --> Ext["External API"]
```

State machine (comportamento depende do estado atual):

```mermaid
---
title: Estados - <entidade>
---
stateDiagram-v2
    [*] --> Pendente
    Pendente --> Pago : pagamento confirmado
    Pago --> Enviado : despacho
    Enviado --> Entregue : recebimento
    Pendente --> Cancelado : cancelamento
```
