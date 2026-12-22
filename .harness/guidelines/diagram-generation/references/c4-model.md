# C4 model — os 4 niveis (C1-C4) e quando usar cada

> Referência da guideline: decidir **qual nivel C4** diagramar quando o alvo e **arquitetura de sistema**. Fonte: C4 model (c4model.com) como padrao tecnico. Regra geral: C4 define _o que_ mostrar por nivel de abstracao; o Mermaid e apenas _como_ renderizar. Nunca confundir "nivel C4" com "tipo Mermaid".

## Metafora do mapa

Voce faz zoom-in progressivo: mundo -> pais -> regiao -> rua. Cada nivel responde a uma pergunta diferente e tem um publico diferente. Desca de nivel so quando o nivel acima ja nao responde a duvida. C4 tem **numero fixo de niveis** (C1 a C4) — a densidade nao e livre como no Mermaid.

## C1 — System Context (Contexto de Sistema)

- **Pergunta:** "O que e este sistema e com quem / o que ele conversa?" (visao externa: quem usa e quem integra).
- **Escopo:** um unico software system, desenhado como **uma caixa no centro**, cercado pelos seus usuarios e pelos outros sistemas com que interage. Um **System Boundary** separa o sistema do que apenas interage com ele.
- **Entra:** o sistema (caixa central); pessoas (usuarios, atores, papeis, personas); sistemas externos diretamente conectados (tipicamente fora do seu controle).
- **NAO entra:** tecnologias, protocolos, detalhes de implementacao. E uma visao zoom-out, big picture.
- **Publico:** todos — tecnicos e **nao-tecnicos** (stakeholders, negocio, time, terceiros).
- **Quando usar:** **sempre.** Primeiro passo da documentacao, antes de qualquer detalhe interno.
- **Mermaid sugerido:** `C4Context` ou um `flowchart` / `graph` simples de alto nivel.

## C2 — Container (Conteiner)

- **Armadilha de nome:** "container" **NAO e Docker.** Em C4, container = **uma aplicação ou um armazenamento de dados**: aplicação web, SPA, app mobile, banco, arquivo ou fila. Não exige implantação separada. A fronteira vem da responsabilidade pelo sistema, incluindo sua persistência local ou hospedada.
- **Pergunta:** "Quais sao os blocos executaveis e como as responsabilidades estao distribuidas?"
- **Escopo:** zoom-in em **um unico sistema**.
- **Entra:** os containers do sistema; pessoas e sistemas externos conectados; **as escolhas de tecnologia** de cada container e como se comunicam (relacoes com **verbo + protocolo**, fieis ao documento — nao inventar fluxo).
- **NAO entra:** detalhes de deploy — clustering, load balancing, failover, replicas. Isso varia por ambiente e vai para um **deployment diagram** separado.
- **Publico:** stakeholders **tecnicos** — arquitetos, desenvolvedores, operacoes / infra.
- **Quando usar:** **sempre.** Diagrama de maior retorno sobre esforco.
- **Mermaid sugerido:** `C4Container`, ou `flowchart` com subgraphs por container.

## C3 — Component (Componente)

- **Pergunta:** "Do que este container e feito por dentro?"
- **Escopo:** zoom-in em **um unico container**, mostrando seus blocos internos (componentes), responsabilidades e detalhes de implementacao.
- **Entra:** os componentes do container; outros containers do mesmo sistema; pessoas / sistemas externos que interagem diretamente com esses componentes.
- **Publico:** arquitetos e desenvolvedores.
- **Quando usar (parcimonia da fonte):** **so se agregar valor.** Nao e recomendado por padrao. Para documentacao de vida longa, **considere automatizar a geracao** a partir do codigo — component diagram feito a mao vira fardo de manutencao e desatualiza.
- **Mermaid sugerido:** `C4Component`, ou `classDiagram` / `flowchart`.

## C4 — Code (Codigo)

- **Pergunta:** "Como este componente especifico e implementado em codigo?"
- **Escopo:** um unico componente, detalhado tipicamente como `classDiagram` ou `erDiagram`.
- **Quando usar:** **raramente.** A fonte e explicita: nao recomendado para nada alem dos componentes mais importantes ou complexos. E um nivel **opcional**, e a maioria das IDEs o gera sob demanda — portanto **prefira geracao automatica** a desenho manual. Se o diagrama apenas duplica o codigo, **pare no C3**.
- **Publico:** arquitetos e desenvolvedores.
- **Regra da guideline:** por padrao, **nao gerar Code diagram** salvo pedido explicito ou componente reconhecidamente critico / complexo.

## Regra de ouro (parcimonia C4)

Produza **Context + Container (C1 + C2)** por padrao. Desca para **Component (C3)** so com justificativa de valor. Desca para **Code (C4)** so em caso excepcional / critico. Deploy nunca vai no Container — vai num deployment diagram a parte.

## Mapeamento C4 -> Mermaid

| Nivel C4          | Mermaid preferido               |
| ----------------- | ------------------------------- |
| C1 System Context | `C4Context` ou `graph`          |
| C2 Container      | `C4Container` ou `flowchart`    |
| C3 Component      | `C4Component` ou `classDiagram` |
| C4 Code           | `classDiagram` / `erDiagram`    |

> Fluxos, sequencias e estados **nao sao niveis C4** — sao diagramas complementares (o C4 os chama de _dynamic diagrams_). Para eles, veja `mermaid-catalog.md`, nao esta reference.
