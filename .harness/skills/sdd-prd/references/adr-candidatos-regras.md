# Regua de candidatos a ADR (sugestao no PRD)

> Mini-skill (uma responsabilidade): decidir, durante a construcao do PRD, **o que e candidato a ADR** e em que faixa. Leia na Fase 2/3 quando a entrevista/contexto revela uma decisao. Produz **candidatos** (Potential ADRs), NAO ADRs: o registro formal so acontece depois, quando a decisao esta fechada (processo ADR da fase 2 de `sdd-design-docs`, a partir da fonte confirmada ou da seção 3 da spec quando existente). ADR se registra DEPOIS da decisao.

## O filtro dos 3 Es (aplicar primeiro)

Uma decisao so e candidata a ADR se passar nos tres:

1. **Estrutural** — afeta como o sistema e construido ou integrado.
2. **Evidente** — outros desenvolvedores (e a IA) precisarao entender o **porque** no futuro.
3. **Estavel** — tende a durar meses/anos; nao muda toda hora.

Faltou um E -> o valor do ADR cai. Excesso de ADR fraco ("documentite") vira ruido, piora a manutencao e **confunde a IA** (sinais fracos geram respostas erradas).

## Regua-resumo (atalho de decisao)

Se a decisao implica em **performance**, **seguranca**, **custo**, **interoperabilidade** ou **manutencao** -> e forte candidata a ADR.

## As tres faixas (classificacao do candidato)

| Faixa           | Significado                                      | Sinais                                                                                               |
| --------------- | ------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| **Recomendado** | claramente merece ADR (must-document)            | impacto arquitetural + permanencia longa + afeta varios modulos/times + fundacao dificil de mudar    |
| **Opcional**    | zona cinzenta; depende do time + custo-beneficio | boilerplate consolidado -> nao; mudanca de paradigma / contrato publico / restricao sistemica -> sim |
| **Nao-criar**   | nao e ADR                                        | red flags abaixo                                                                                     |

### Categorias que caem em "Recomendado"

Tecnologias-base (BD, linguagem, framework, mensageria) · padroes de comunicacao (REST/gRPC/eventos/GraphQL/MCP) · persistencia (SQL/NoSQL/Redis/vetorial — trade-off consistencia/disponibilidade) · authn/authz (JWT/OAuth2/OIDC) · observabilidade (OTel/Collector/sampling) · deploy/infra (K8s/ECS/Cloud Run/Terraform) · resiliencia (circuit breaker/retry/timeout) · versionamento de API · lock-in (framework/vendor) · substituicao de componente critico (troca de mensageria/SDK — com `supersedes`).

### Red flags — "Nao-criar" (skip)

- Logica de dominio, business workflow, implementacao trivial, detalhe granular.
- Log operacional: ja coberto por commit/PR/issue/code review/changelog. **ADR nao e log operacional.**
- Config trivial (linter/formatter) -> vai para guideline de engenharia.
- Decisao temporaria / PoC ("subir Redis so pra testar") -> issue/spike.
- Bug/hotfix/incidente -> changelog/postmortem. O ADR so entra para a **resposta estrutural** ao incidente, nunca para o incidente em si.

## Marcador Needs Input (decisao que a IA nao infere)

Quando o candidato depende de **motivacao de negocio, compliance ou restricao regulatoria** que nao esta no codigo nem no contexto, marque o candidato com **`Needs Input`** e registre a **pergunta em aberto** — nao invente a justificativa. Essas perguntas viram itens a confirmar com o humano antes de fechar a decisao.

## Saida (Potential ADRs)

- Cada candidato vira um **dossie** (Potential ADR): o que foi detectado, faixa (Recomendado/Opcional/Nao-criar), 3 Es avaliados, regua-resumo, trade-offs conhecidos, impacto, e perguntas em aberto (`Needs Input`).
- **Ainda NAO e um ADR.** O sdd-prd apenas **sugere**; a decisao e fechada mais tarde (na Secao 3 do spec) e so entao o `sdd-design-docs` materializa o ADR formal.
- Os candidatos ficam rastreaveis (ex.: nota no PRD / lista de candidatos) para o `sdd-spec` promover os que forem fechados.

## Fronteira

Aqui e **sugerir e classificar** o candidato (a regua). **Materializar** o ADR (formato MADR, numeracao, status, link bidirecional spec<->ADR) e da skill `sdd-design-docs`, depois da decisao fechada. Nao gerar ADR formal a partir do PRD.
