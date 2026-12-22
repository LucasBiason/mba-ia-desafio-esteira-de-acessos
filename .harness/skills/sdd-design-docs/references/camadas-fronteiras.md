# camadas-fronteiras

> Referência interna: desenhar o terreno do sistema no HLD - componentes e responsabilidades, System Boundary, padroes de comunicacao (verbo + protocolo) e as transversais que entram cedo porque moldam a arquitetura.

## Componentes e responsabilidades

Liste os **blocos executaveis/implantaveis** do sistema: servicos, aplicacoes, bancos, filas, APIs, SDKs. Cada bloco tem **uma responsabilidade clara**. No HLD:

- Nomeie o **container principal** (o que a solucao entrega) e suas anotacoes tecnicas relevantes (linguagem, runtime, estilo, storage, estrategias).
- Marque as **dependencias externas** (fora do boundary): bancos, brokers, coletores de observabilidade, servicos de terceiros.

## System Boundary

Trace o boundary: dentro dele mora o que voce constroi/opera; fora dele, o que voce apenas consome. O boundary informa decisoes de **deploy, infraestrutura e escala** - e o insumo tipico do C4 container. Exemplo textual (neutro):

```text
System Boundary (Plataforma)
  Servico A (API REST)  <- container principal
Externos (fora do boundary)
  Banco de dados        <- estado
  Coletor de observabilidade
  Broker de mensageria
```

## Padroes de comunicacao (verbo + protocolo)

Toda relacao entre blocos carrega **verbo + protocolo**, deixando explicito o tipo de comunicacao. Padroes comuns: REST, gRPC, mensageria, MCP, pull/scrape de metricas. Exemplos neutros:

```text
Cliente        -> Servico A     : invoca / HTTP REST
Servico A      -> Banco         : le e atualiza / TCP-TLS
Coletor        -> Servico A     : coleta metricas / HTTP pull
Servico A      -> Coletor traces: exporta / OTLP
```

**Fidelidade ao documento:** o sentido da seta reflete o documento, nao a intuicao de quem desenha. Se a especificacao diz que o coletor faz **pull** do servico, a seta vai do coletor para o servico - mesmo que "pareca" o contrario. O diagrama e renderizado pela guideline `diagram-generation`; aqui voce so descreve as relacoes corretas.

## Transversais entram CEDO (feedforward antes da acao)

As preocupacoes **transversais** nao sao apendice do fim do documento; elas **moldam** a arquitetura e por isso entram na definicao da arquitetura geral. Tratar no fim gera retrabalho estrutural. Traga as quatro cedo:

| Transversal     | Perguntas que moldam a arquitetura                                                        | Guideline  |
| --------------- | ----------------------------------------------------------------------------------------- | ---------- |
| Seguranca       | superficie de ataque, autenticacao/autorizacao, PII nas chaves, segredos fora do doc      | secops     |
| Escalabilidade  | onde fica o estado, gargalos, particionamento, caminho critico e metas nao funcionais     | clean-arch |
| Disponibilidade | pontos unicos de falha, degradacao aceitavel, trade-offs de continuidade (ex.: fail-open) | -          |
| Observabilidade | metricas, logs, traces; quem coleta e por qual protocolo (pull/push)                      | -          |

Regras praticas das transversais:

- **Seguranca:** nao expor PII em chaves/logs/metricas (usar hash quando preciso); segredos e dados sensiveis **fora** do documento. Alinha com o guideline `secops`.
- **Estado e escala:** decidir cedo se o componente e **stateless** (estado externo, ex.: banco/cache compartilhado) ou stateful; declarar metas nao funcionais (ex.: latencia no caminho critico) porque elas dirigem a arquitetura.
- **Disponibilidade:** registrar trade-offs explicitos (ex.: liberar acesso se a dependencia de estado cair, trocando protecao por continuidade) como decisao arquitetural, nao como detalhe de implementacao.
- **Observabilidade:** declarar o que se mede e por qual protocolo o dado sai; a instrumentacao concreta e detalhe de FDD/LLD.

## Modelo de dados em alto nivel

Descreva **entidades e relacoes**, nao schema executavel. Composicoes conceituais de identidade/chave sao aceitas (ex.: "identidade = tenant : plano : sujeito : rota"), desde que **conceituais** e sem virar DDL. O schema real e do LLD.

## Interfaces nominais (sem contrato completo)

Liste as interfaces publicas pelo **nome e assinatura conceitual**, com protocolo. Exemplo neutro: `Verificar(contexto, identidade, escopo) -> Decisao{permitido, restante, resetAt}`. Isso e o limite do HLD; o contrato completo (corpo, erros, headers exatos) fica para FDD/LLD. Codigo real de aplicacao **nao** entra aqui - vive nos guidelines de stack.

## Always / Never

**Always:** dar responsabilidade unica a cada componente; tracar o System Boundary; nomear relacoes com verbo + protocolo fieis ao documento; trazer as 4 transversais cedo; manter modelo de dados e interfaces em nivel nominal.

**Never:** tratar transversais como apendice; desenhar setas por intuicao; expor PII/segredos no documento; escrever schema executavel, contrato completo ou codigo de aplicacao no HLD.
