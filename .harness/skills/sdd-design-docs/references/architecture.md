# Referência de HLD — arquitetura de alto nível

Gera o **HLD** de um sistema/modulo: descreve a solucao **como sistema, nao como codigo** - componentes, formas de comunicacao, tecnologias e padroes. A metafora e direta: o HLD e **"o terreno arquitetural onde as features precisam caber"**. A representacao tipica e o **C4 nivel 2 (Container Diagram)**: servicos, APIs, bancos, filas e suas relacoes (verbo + protocolo).

Esta referência apoia as fases 3 e 4 de `sdd-design-docs`. Leia apenas o detalhe necessário à tarefa. O HLD **nao repete a narrativa de negocio do PRD** (foco no "como tecnico") e **nao desce a contrato/codigo** (isso e FDD/LLD) - ele para no limite certo.

Principio central: **transversais entram cedo** (seguranca, escalabilidade, disponibilidade, observabilidade). Elas **moldam** a arquitetura; tratar no fim gera retrabalho estrutural. Isso e **feedforward antes da acao** - pensa-se o terreno inteiro antes de cravar features.

## Regra de token economy (LEIA ISTO)

- NAO leia as 4 references de uma vez. Leia a reference **so ao entrar na tarefa** que a exige (tabela de roteamento abaixo).
- O SKILL.md ja basta para conduzir a entrevista e montar o esqueleto das 10 secoes. As references so aprofundam quando a tarefa pede.
- Estado grande (varredura de codebase no brownfield, pesquisa fundamentada do PRD de referencias externas) vai para um arquivo temporário no diretório externo da execução, fora de qualquer working tree (inclusive caminhos ignorados); nao carregar tudo na janela.
- Codigo real de aplicacao NAO mora no HLD nem nas references: fica nos guidelines de stack (`clean-arch` e afins). O HLD so mostra **interfaces nominais** (nome + assinatura conceitual), nunca contrato completo.

## Fluxo do HLD (entrevista estruturada -> 10 secoes)

Reutilize o PRD, as decisões confirmadas e a autorização da sessão. Conduza **entrevista estruturada somente para lacunas que bloqueiem uma escolha**: uma pergunta por vez e opções plausíveis rotuladas como hipótese quando necessário. Resuma a decisão e sua fonte, sem exigir confirmação por seção ou repetir aprovação já fornecida. Uma escolha ainda em aberto permanece pendente; nunca invente detalhe técnico.

Etapas de coleta (viram as 10 secoes do HLD):

| #   | Etapa de coleta                           | Vira a secao                        |
| --- | ----------------------------------------- | ----------------------------------- |
| 1   | Contexto e objetivo tecnico               | 1. Objetivo                         |
| 2   | Arquitetura geral (topologia/tec/padroes) | 2. Arquitetura Geral (C4 container) |
| 3   | Componentes e responsabilidades           | 3. Componentes e responsabilidades  |
| 4   | Fluxo de requisicoes e de dados           | 4. Fluxo de requisicoes             |
| 5   | Modelo de dados (alto nivel)              | 5. Modelo de dados (alto nivel)     |
| 6   | Interfaces publicas nominais + protocolos | 6. Interfaces publicas              |
| 7   | Escalabilidade e disponibilidade          | 7. Escalabilidade                   |
| 8   | Seguranca                                 | 8. Seguranca                        |
| 9   | Observabilidade                           | 9. Observabilidade                  |
| 10  | Riscos arquiteturais + mitigacao + ADRs   | 10. Riscos                          |

O documento completo preenche as dez seções de `design-doc-template.md`. Uma dimensão não aplicável exige justificativa; em atualização pontual, preserve as demais seções e altere só as afetadas. O plano da fase 1 define o alcance conforme o ganho de alinhamento (ver roteamento).

## Roteamento (tarefa -> reference)

| Tarefa em maos                                                       | Reference a ler                      |
| -------------------------------------------------------------------- | ------------------------------------ |
| Posicionar o HLD entre PRD, FDD/LLD e ADR (o que cabe em cada nivel) | `references/arquitetura-piramide.md` |
| Definir componentes, boundary, comunicacao e as transversais cedo    | `references/camadas-fronteiras.md`   |
| Decidir SE vale gerar o HLD e ate onde parar (limite HLD x FDD/LLD)  | `references/quando-gerar.md`         |
| Encaixar o HLD no pipeline SDD e nas skills/guidelines vizinhas      | `references/integracao-sdd.md`       |

## Gate (parar antes de virar especificacao)

O HLD tem um **limite duro**: descreve o terreno e para. Antes de fechar o documento, rode o gate:

- Nao ha contrato completo de API, schema de banco executavel nem codigo de aplicacao (so interfaces nominais e modelo de dados em alto nivel).
- As 4 transversais (seguranca, escala, disponibilidade, observabilidade) aparecem e **moldam** decisoes - nao sao apendice no fim.
- Todo componente tem responsabilidade unica e clara; cada relacao carrega **verbo + protocolo**; o diagrama reflete o documento, nao a intuicao de quem desenha.
- Riscos arquiteturais estao registrados com mitigacao em alto nivel; decisoes estruturais viram decisões analisadas e vinculadas aos ADRs pertinentes na fase 2; o HLD não incorpora o texto integral dos registros.
- Se algo exige endpoint/assinatura/contrato completo: PARE e encaminhe para FDD/LLD (ver `references/quando-gerar.md`).

Se o gate falhar, ajuste antes de salvar `docs/design/architecture.md`.

## Guidelines que esta skill consome

- **clean-arch** - separacao de camadas e dependencias (regra da dependencia, fronteiras). O HLD desenha componentes/boundary em alto nivel; o **codigo** dessas camadas vive no guideline, nunca no HLD.
- **secops** - base das transversais de seguranca (superficie de ataque, PII, autenticacao/autorizacao, segredos fora do documento). Alimenta a secao 8.

## Guideline de diagramas consultada

- **diagram-generation** - gera os diagramas do HLD, em especial o **C4 nivel 2 (Container)**: container principal dentro do System Boundary, dependencias externas fora dele, relacoes nomeadas com verbo + protocolo, fieis ao documento. O HLD descreve; a diagram-generation renderiza (Mermaid/PlantUML).

## Como construir este artefato dentro do processo

1. Receba o objetivo tecnico do sistema/modulo (e o PRD, se houver, como insumo - mas nao o repita).
2. Decida SE o HLD vale (`references/quando-gerar.md`); se sim, reutilize decisões e respostas disponíveis e entreviste somente para escolhas bloqueantes ainda não resolvidas, sem reaprovar cada etapa.
3. Traga as transversais cedo, ao definir a arquitetura geral (`references/camadas-fronteiras.md`); posicione o nivel do doc na piramide (`references/arquitetura-piramide.md`).
4. Monte as 10 secoes; consulte **diagram-generation** para o C4 container; rode o **gate**; salve em `docs/design/`.
5. Encaixe no pipeline (`references/integracao-sdd.md`): o HLD orienta FDD/LLD e referencia as decisões e ADRs analisados na fase 2.

## Regras (Always / Never)

**Always:**

- Descrever a solucao **como sistema** (componentes, comunicacao, tecnologias, padroes), no nivel do **C4 container**.
- Trazer as transversais (seguranca, escala, disponibilidade, observabilidade) **cedo**, porque moldam a arquitetura (feedforward antes da acao).
- Reutilizar respostas, decisões confirmadas e autorização atual; entrevistar apenas sobre lacunas bloqueantes, com hipótese rotulada e confirmação da escolha ainda aberta, sem confirmação por seção.
- Mostrar **interfaces nominais** (nome + assinatura conceitual) e modelo de dados em **alto nivel**.
- Nomear cada relacao do diagrama com **verbo + protocolo**, fiel ao documento; seguir a guideline **diagram-generation** e verificar a renderização.
- Registrar riscos arquiteturais com mitigacao e marcar decisoes estruturais como **candidatos a ADR**.
- Consumir `clean-arch` (camadas) e `secops` (seguranca) como guidelines; rodar o **gate** antes de salvar.

**Never:**

- Repetir a narrativa de negocio do PRD (o HLD foca no "como tecnico").
- Descer a contrato completo de API, schema executavel ou **codigo de aplicacao** - isso e FDD/LLD/guideline de stack.
- Tratar as transversais como apendice no fim do documento.
- Inventar detalhe tecnico sem rotular como hipotese; desenhar setas por intuicao em vez de refletir o documento.
- Embutir o documento ADR inteiro no HLD; a fase 2 registra em `docs/adr/` e o HLD mantém o resumo e o vínculo.
- Referenciar segredo, dado sigiloso, path privado ou nome de cliente fora do `.vault/` (usar rotulo neutro).
