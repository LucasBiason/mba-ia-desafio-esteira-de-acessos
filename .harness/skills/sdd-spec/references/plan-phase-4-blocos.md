> Mini-skill (uma responsabilidade): definir o modelo mental do sdd-spec como PLAN-PHASE de 4 BLOCOS sequenciais fixos (Contexto -> Validacao -> Pesquisa localizada -> Geracao). Ler no Step 4 (ou antes, ao decidir a ordem de execucao). NAO reduplica o formato do spec/plan (esses vivem em spec-md-7-secoes.md, plan-md.md, specs-transversais.md) nem os edge cases (edge-cases.md).

# sdd-spec = PLAN-PHASE (4 blocos)

O sdd-spec e o **plan-phase** do MiniBrain: planeja UMA fase por vez (nao "uma feature abstrata"), recebendo o PRD (planejamento geral, todas as fases) + as decisoes tecnicas versionadas da research como ENTRADAS, e emitindo o plano de fase decomposto em **Implementation Steps** (SI) + specs transversais. Os 6 execution steps internos do orquestrador (Resolve/Interview/Summary/Generate/Validate/Output) sao a MECANICA; os 4 BLOCOS abaixo sao a ARQUITETURA do planejamento, e mapeiam para os steps assim:

| Bloco (plan-phase)     | Steps internos que o materializam                      |
| ---------------------- | ------------------------------------------------------ |
| 1. Contexto            | Step 1 (resolve + pattern discovery + carregar guia)   |
| 2. Validacao (gate)    | Step 2 (interview) + Step 3 (gate que PARA em gap)     |
| 3. Pesquisa localizada | Verificar fontes disponíveis para os detalhes necessários |
| 4. Geracao             | Step 4 (SI + specs transversais, escrita incremental)  |

A ordem dos 4 blocos e **fixa e explicita**. Nao pular Validacao para ir direto a Geracao; nao fazer Pesquisa antes de ter Contexto.

## Por que 4 blocos explicitos (anti plan-mode nativo)

O plan mode nativo da ferramenta e somente-leitura, generico ("arquiteto de software", ~74 linhas) e **NAO-deterministico**: a mesma mensagem gera planos diferentes a cada execucao. Essa skill IMPOE o formato do dominio (7 secoes + SI + specs transversais) justamente para matar essa variancia. A skill pode rodar JUNTO com o plan mode (Plan como exploracao livre; a skill como padrao deterministico por cima). NAO depender de pistas semanticas ("step", "fase") para induzir comportamento — formalizar por instrucao explicita reduz a variabilidade entre execucoes.

## Bloco 1 — Contexto (carregar deliberadamente 4 fontes)

Carregar, nesta ordem, ANTES de qualquer geracao:

1. **Planejamento geral (PRD)** — a feature-alvo em `docs/prd/functional/F##-<slug>.md` + o Dependency Graph do `docs/prd/index.md` (Step 1.5).
2. **Decisões técnicas** — consulte `docs/decisions/`, ADRs, código e a entrevista. Quando faltar evidência para uma escolha estrutural, formule a questão e use o modo apropriado de `sdd-design-docs`. Registre a decisão antes de tratá-la como requisito de implementação.
3. **Fases anteriores** — specs/plans ja gerados no mesmo projeto (padroes ja fixados, para nao reinventar) + estado das Foundation (Step 1.2).
4. **Guia de testes** — use a guideline `test-guide` do projeto para selecionar teste unitário, integração ou E2E por risco. O modo interno de testes e navegação de `sdd-evaluate` complementa os casos de interface.

Regra de modelo (Bloco 1-2): planejamento puro pode rodar em modelo com janela grande; a **fase de Validacao de gaps** (Bloco 2) recomenda **modelo mais capaz + effort alto** — e onde se capturam ambiguidades que modelo menor deixa passar. Permitir subagentes de exploracao (projeto + root/CLAUDE.md/rules) para coletar contexto sem gastar tokens do agente root.

## Bloco 2 — Validacao (gate humano que PARA em gap)

Confrontar as 4 fontes do Bloco 1 e procurar, por 5 CATEGORIAS de gap:

1. **Inconsistencia** — duas fontes se contradizem.
2. **Ambiguidade** — requisito aberto a mais de uma leitura (ex.: "handle authentication" sem dizer estrategia).
3. **Decisao faltante** — o caminho tecnico nao foi escolhido (ex.: upload grande: chunk vs stream).
4. **Dependencia/gap** — a fase depende de algo nao especificado/nao implementado.
5. **Consequencias nao mapeadas dos requisitos funcionais** — ver `consequencias-rf.md` (colisao/UNIQUE/overflow, entidades relacionadas + side effects, concorrencia/race, casos de falha + rollback). Esta 5a categoria projeta o COMPORTAMENTO DERIVADO — o que a operacao produz em runtime, nao so se o texto do plano esta completo.

**O gate PARA quando ha gap.** Nao normaliza lacuna como definicao. Comportamento:

- Lista as ambiguidades/decisoes faltantes como **perguntas numeradas** (na aula-referencia foram 12 — o efeito medido: as decisoes de planejamento saltaram de 3-4 para 12 justamente por rodar a 5a categoria).
- Apresenta, quando ha varias, as respostas/opcoes **lado a lado** (duas secoes) para conferencia humana.
- **So gera o plano (Bloco 4) DEPOIS de respondidas.** No single-feature, o gate devolve as perguntas ao usuário; no lote, defaults técnicos de baixo risco permanecem propostas documentadas. Produto, segurança, contrato e alto impacto voltam ao orquestrador e impedem fechar o gate — ver `edge-cases.md` e `batch-mode.md`.

Auditoria de plano (candidata a passar tambem por `lint interno de sdd-spec`): cruzar deliverables x decisoes tecnicas x sumario e sinalizar toda **suposicao sem respaldo** (ex.: assumir Refresh Token opaco quando a decisao dizia JWT). Ver `consequencias-rf.md`, secao de propagacao de correcao.

## Bloco 3 — Pesquisa localizada (leve, distinta da research)

NAO e a `pesquisa fundamentada do PRD` (aquela decide arquitetura e gera `decisions/`). Esta e **instrumental**: confirma detalhes da stack JA identificada (versoes, API de lib, convencao de framework) para nao gerar plano ancorado em versao errada.

- Verifique detalhes de versão e contrato nas fontes primárias disponíveis, começando por documentação local e versionada. Não dependa de um fornecedor de ferramenta nem exceda a permissão de rede da skill.
- Sem fonte acessível para uma decisão necessária, registre a dependência e o que falta comprovar; não invente consulta nem trate informação não verificada como escolha confirmada.
- Registre a fonte efetivamente consultada em `library-refs.md`, conforme `step-4-generate-documents.md`.

## Bloco 4 — Geracao (SI + specs transversais, incremental)

Decompor a fase em **Implementation Steps** e materializar as specs transversais. Detalhe completo em `plan-md.md` (formato dos SI) e `specs-transversais.md` (matriz de autorizacao, catalogo de erros de dominio, events/messages, alem de Data Model e API Contracts). Regras-chave desta etapa:

- Numeracao `SI<fase>.<inc>` (ex.: `SI02.1`, `SI02.2`).
- Teto **~5 acoes tecnicas + ~5 testes por SI** — checagem PROGRAMATICA de janela de contexto, nao so organizacao (SI pequeno = review humano viavel + Simplify barato + PR do tamanho certo). Na duvida, SIs MENORES.
- **Separar INFRAESTRUTURA de COMPORTAMENTO**: SIs de infra (Docker, migration base, filtros globais) nao carregam entidade/endpoint/ACL/erro; SIs de comportamento carregam. Plano proporcional a fase: fase so de infra gera plano enxuto (contraexemplo: 68 linhas correto vs. plano inflado com secoes vazias de entidade/endpoint).
- **Cada SI NASCE com seus testes acoplados** — o guia carregado no Bloco 1 viaja ate aqui. Testes deixam de ser anexo posterior (isso REVISA a regra antiga "sem fases de teste no plan").
- **Escrita INCREMENTAL** — um SI por vez. Quando um checkpoint de contexto for indispensável, guardá-lo no diretório externo da execução, fora de qualquer working tree (inclusive caminhos ignorados); não criar relatórios ou handoffs no projeto.
- **Salvar e PARAR — nunca implementar.** Gate DURO: durante o plan a skill NAO instala dependencia, NAO cria arquivo de codigo, so salva os artefatos de planejamento. E aqui que o plan-mode "vaza" para implementacao; a skill precisa do checkpoint explicito.

## Propagacao de correcao / reabrir a fase

Corrigir uma fase = **REABRIR a fase** (nao patch informal no chat). Ao mudar uma decisao, atualizar decisoes tecnicas + sumario + plano da fase + criterios de aceitacao + testes, e **RASTREAR TODAS as mencoes** do termo afetado (nao so a 1a ocorrencia). Distinguir:

- **Update incremental (cirurgico):** decisao pontual trocada -> apontar SO o que mudou, sem recriar a fase (preserva a decomposicao/dependencias).
- **Replanejar completo:** mudanca ESTRUTURAL (mudou a forma da fase) -> re-disparar todo o plan-phase (mantem o plano conciso, nao quebra dependencias entre steps/testes/criterios).

## Loop de auto-refino da propria skill (processo permanente)

O refino do sdd-spec e parte do workflow (retroalimentacao), nao evento isolado. Quando a skill deixa passar um gap:

```text
1. exportar a sessao que FALHOU  -> transcricao vira evidencia
2. prompt no modelo mais forte (esforco alto) com a transcricao anexa
3. "pedir bem": dar o CENARIO e INVESTIGAR qual categoria melhorar
                 (NAO mandar a categoria pronta -> senao a regra fica ancorada em 1 exemplo)
4. iterar ate a regra ficar GENERICA (abstrai o padrao, ver consequencias-rf.md)
5. TESTE CONTROLADO: criar cópia isolada da fixture e preservar os artefatos anteriores
6. regenerar do ZERO e comparar (mesmo modelo/esforco)
```

Duas licoes de prompt: (a) "pedir bem" = cenario + investigacao; (b) desconfiar de correcao **ancorada em um unico exemplo** (resolve o sintoma, nao generaliza). Assumir o **nao determinismo** da geracao: melhorar a skill para aumentar assertividade, em vez de confiar que uma reexecucao acertaria.
