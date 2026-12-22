# Referência dos níveis C1 e C2 do modelo C4

Orquestrador para os dois niveis mais altos do modelo C4:

- **C1 - System Context:** visao externa do sistema (quem usa, com o que integra, qual o papel dele no ambiente).
- **C2 - Container:** zoom no C1, mostrando os blocos executaveis/implantaveis (servicos, apps, bancos, filas) e como eles se comunicam.

Esta referência não cobre C3 (Component) nem C4 (Code): ela para no nivel que sustenta decisoes de alinhamento (C1) e de deploy/infra/escala (C2). Produza a fonte dos diagramas seguindo a guideline `.harness/guidelines/diagram-generation/GUIDELINE.md` e confira o resultado real da renderização.

## Proposito

Transformar um design doc / FDD ja escrito em duas visoes C4 fieis ao documento:

1. Identificar **atores** (`Person`), **sistema central** (`System`) e **sistemas externos** (`System_Ext`).
2. Marcar o **System Boundary** (o que e o sistema x o que apenas interage com ele).
3. Nomear cada relacao com **verbo + proposito** (C1) e **verbo + protocolo** (C2).
4. Respeitar o principio **container C4 != Docker** e **granularidade tem custo**.
5. Nunca inventar fluxo: o **sentido das setas** reflete o documento, nao a intuicao de quem desenha.

Entregas ficam em `docs/**` (ex.: `docs/design/c1-context.md`, `docs/design/c2-container.md`), no formato de fonte textual que `diagram-generation` sabe renderizar.

## Regra de token economy

O SKILL.md e o mapa: leia-o inteiro, mas **carregue apenas a reference da tarefa atual** (lazy-load). Nao abra as tres references de uma vez.

- Precisa entender o QUE e cada nivel e como montar cada um -> `c4-context-container`.
- Precisa decidir SE vale gerar C1/C2 e onde parar -> `quando-gerar`.
- Precisa saber ONDE isso encaixa no fluxo SDD e como delega renderizacao -> `integracao-sdd`.

Exemplos completos, blocos PlantUML/Mermaid de referencia e checklists vivem nas references, nunca aqui.

## Roteamento (tarefa -> reference)

| Tarefa                                                                            | Reference              |
| --------------------------------------------------------------------------------- | ---------------------- |
| Montar o C1 (atores, sistemas externos, boundary, verbo+proposito)                | `c4-context-container` |
| Montar o C2 (blocos executaveis, container principal x externos, verbo+protocolo) | `c4-context-container` |
| Entender container C4 != Docker e as anotacoes tecnicas                           | `c4-context-container` |
| Decidir se o projeto precisa de C1 e/ou C2                                        | `quando-gerar`         |
| Saber onde parar (nao subir para C3/C4 sem necessidade)                           | `quando-gerar`         |
| Detectar que o design doc esta incompleto para gerar o nivel                      | `quando-gerar`         |
| Encaixar a geração no fluxo PRD, design docs e spec                         | `integracao-sdd`       |
| Delegar a renderizacao do diagrama para `diagram-generation`                      | `integracao-sdd`       |
| Referenciar o C1/C2 em ADRs e specs                                               | `integracao-sdd`       |

## Fluxo de fases

1. **Fase 0 - Elegibilidade** (`quando-gerar`): confirma que existe um design doc/FDD legivel e decide C1, C2 ou ambos. Se o documento nao descreve atores nem integracoes, PARE e peca o insumo.
2. **Gate de fidelidade:** so avance se o insumo descreve atores, sistemas externos e ao menos as principais relacoes. Nao gere nivel a partir de suposicao.
3. **Fase 1 - C1** (`c4-context-container`): extrai atores, sistema central, sistemas externos, desenha o System Boundary e nomeia relacoes com verbo + proposito.
4. **Fase 2 - C2** (`c4-context-container`): da zoom no C1, lista blocos executaveis, separa container principal x externos e nomeia relacoes com verbo + protocolo, com anotacoes tecnicas do documento.
5. **Fase 3 - Renderizacao** (`integracao-sdd`): escreve a fonte textual em `docs/**` e delega a `diagram-generation` a producao da imagem/artefato final.

### Gate (entre Fase 0 e Fase 1)

Nao gere C1/C2 se qualquer condicao abaixo for verdadeira:

- O design doc/FDD nao existe ou nao esta acessivel.
- O documento nao nomeia atores nem sistemas externos.
- O sentido das relacoes (quem chama quem) nao pode ser inferido do documento sem adivinhar.

Nesses casos, reporte a lacuna e pare. Fidelidade ao documento vem antes de completude do diagrama.

## Como construir este artefato dentro do processo

- "gera o C1 desse design doc" / "monta o system context"
- "quero o C2 (containers) do FDD" / "diagrama de containers"
- "vale a pena ter C1 e C2 nesse projeto?" -> comeca por `quando-gerar`
- "onde encaixo esse C4 no fluxo de spec?" -> `integracao-sdd`

Entrada esperada: caminho do design doc/FDD ou o texto dele. Saida: fonte textual do C1 e/ou C2 em `docs/**`, pronta para `diagram-generation`.

## Regras

### Always

- Sempre ler o design doc/FDD ANTES de desenhar; o diagrama reflete o documento.
- Sempre desenhar o **System Boundary** separando o sistema do que apenas interage com ele.
- No C1, nomear cada relacao com **verbo + proposito** (ex.: "le/atualiza estado").
- No C2, nomear cada relacao com **verbo + protocolo** (ex.: "coleta metricas / HTTP pull").
- Tratar **container C4 como bloco executavel/implantavel** (servico, app, banco, fila), nunca como container Docker por definicao.
- Preservar o **sentido das setas** do documento (ex.: quem faz pull le de quem).
- Escrever a saida apenas em `docs/**` e validar a renderização conforme `diagram-generation`.
- Parar no nivel que agrega valor; granularidade tem custo.

### Never

- Nunca inventar atores, sistemas externos, fluxos ou protocolos ausentes no documento.
- Nunca inverter o sentido de uma relacao para "fazer sentido" contra o documento.
- Nunca tratar "container C4" como sinonimo de container Docker.
- Nunca descer para C3 (Component) ou C4 (Code) nesta skill.
- Nunca colocar codigo real de aplicacao no diagrama ou na spec; anotacoes tecnicas sao rotulos, nao implementacao.
- Nunca escrever fora de `docs/**`; nunca tocar `.vault/**`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.env*`, `SOUL.md`, `MEMORY.md`.
- Nunca gerar o diagrama quando o gate de fidelidade nao passa.
