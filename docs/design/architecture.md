# Arquitetura — Esteira de acessos da Nimbus

Versão candidata para o [PRD](../prd/index.md) e a [especificação F01](../specs/F01-esteira-de-acessos/spec.md). O [enunciado](https://github.com/devfullcycle/mba-ia-desafio-esteira-de-acessos/blob/9acdff9c08c2ad96c88c8c4a427e42e9c7823b4e/README.md) define o ambiente.

## 1. Objetivo e limites

Uma API local coordena o ciclo de acesso a partir de um texto do RH. O único agente interpreta o pedido. O código conserva o controle sobre o cadastro, a política e cada operação com efeito externo. O exercício usa identidades fictícias e exclui produção e autenticação.

## 2. Arquitetura geral

O diagrama de contexto destaca as pessoas que fornecem informações e os sistemas externos que determinam ou recebem os acessos.

```mermaid
flowchart LR
    RH[RH] -->|Abre e completa pedidos| E[Esteira]
    G[Gestor] -->|Decide via RH| E
    E -->|Extrai os campos| IA[Gemini]
    E -->|Confere os dados| D[Diretório]
    E -->|Concede ou revoga| S[Sistemas Nimbus]
```

Na visão de execução, a aplicação roda em um processo Python. O armazenamento local separa os pedidos pela sessão. Os serviços fornecidos pelo starter têm processos próprios.

```mermaid
flowchart TB
    C[Cliente HTTP] -->|JSON na porta 8000| A
    subgraph A[Aplicação local]
      API[FastAPI] -->|Inicia ou retoma| W[Runner e Workflow ADK]
      W -->|Calcula o lote| P[Política em Python]
    end
    W -->|Persiste eventos| DB[(SQLite)]
    W -->|HTTPS| M[Gemini]
    W -->|MCP HTTP na porta 8765| D[Diretório]
    W -->|HTTP na porta 8100| S[Sistemas Nimbus]
    P -->|Lê| F[politica.json]
```

## 3. Componentes e responsabilidades

| Componente | Responsabilidade | Fronteira e dependências | Fonte |
| --- | --- | --- | --- |
| API e pedidos | Validar corpos e controlar a sessão | HTTP, Runner e SQLite | [Contrato](../specs/F01-esteira-de-acessos/spec.md#5-contratos-de-interface) |
| Leitor e diretório | Separar extração de conferência | Gemini e MCP | [F01](../prd/functional/F01-esteira-de-acessos.md) |
| Política | Calcular recursos por perfil | Dados locais da política | [Política fornecida](../../dados/politica.json) |
| Fluxo e sistemas | Coordenar ramos, aprovações e efeitos | ADK e HTTP | [Especificação](../specs/F01-esteira-de-acessos/spec.md#4-visão-de-componentes) |
| Auditoria | Reconstruir o histórico a partir da sessão | Eventos do ADK | [NFR01](../prd/non-functional/NFR01-execucao.md) |

## 4. Fluxos de requisições e dados

```mermaid
sequenceDiagram
    actor RH
    participant API
    participant Fluxo
    participant Diretorio
    participant Sistemas
    RH->>API: Pedido em português
    API->>Fluxo: Iniciar sessão e extrair campos com Gemini
    Fluxo->>Diretorio: Consultar perfil ou pessoa por MCP
    opt Dado inválido ou ausente
      Fluxo-->>RH: Perguntar e aguardar
      RH->>API: Responder com o ID da pendência
      API->>Fluxo: Retomar e conferir o dado
    end
    Fluxo->>Sistemas: Aplicar lote comum ou revogar por pessoa em paralelo
    Sistemas-->>Fluxo: Resultados de cada ramo
    opt Há sensíveis na admissão
      Fluxo-->>RH: Identificar gestor e recursos
      RH->>API: Informar decisão do gestor
      API->>Fluxo: Retomar pelo ID da pendência
      opt Aprovado
        Fluxo->>Sistemas: Conceder somente os sensíveis
      end
    end
    Fluxo-->>API: Resultado persistido
    API-->>RH: Pedido e acessos
```

Um erro após uma escrita pode esconder um sucesso. O cliente de nuvem confirma o par pessoa e papel antes de cada nova tentativa. O chat aceita uma chave estável. O e-mail indica conflito e o GitHub trata a inclusão como PUT idempotente. Na retirada, o cliente consulta a participação da pessoa e exclui por identidade ou ID de atribuição.

## 5. Modelo de dados conceitual

```mermaid
erDiagram
    PEDIDO ||--o{ EVENTO : registra
    PEDIDO ||--o{ PENDENCIA : abre
    PENDENCIA ||--o| RESPOSTA : recebe
    PEDIDO ||--o{ ACESSO : altera
    ACESSO ||--o{ TENTATIVA : exige
```

Uma sessão representa um pedido. Pendências e respostas são eventos correlacionados por ID. A identidade de acesso é o par sistema e recurso dentro de uma pessoa. O desenho descreve o domínio, sem exigir tabelas adicionais às do próprio ADK.

## 6. Interfaces e integrações

O cliente usa as [quatro operações](../specs/F01-esteira-de-acessos/spec.md#5-contratos-de-interface) de pedidos. O diretório responde às ferramentas de consulta. Os simuladores recebem apenas operações de serviço da aplicação. Seus endpoints administrativos ficam reservados à preparação e conferência dos cenários.

## 7. Escala e disponibilidade

O cenário assume um pedido por vez. A concorrência interna atende aos quatro sistemas. As escritas de um mesmo ramo seguem em ordem para evitar disputas na nuvem. A persistência garante a retomada durante a espera humana. O cenário exclui disponibilidade contínua, múltiplos escritores e interrupção durante as escritas.

## 8. Segurança e privacidade

As portas locais ficam restritas à máquina. A chave do AI Studio é configuração do processo. O agente recebe somente os dados de leitura do pedido. A confirmação do gestor é um booleano validado pela API e nunca vem do texto livre. A sessão contém textos e nomes fictícios e permanece fora do Git.

## 9. Observabilidade e operação

O identificador do pedido liga a consulta de situação à trilha cronológica. O operador compara método, destino e status com o registro dos simuladores e confere as consultas no log do MCP. Durante uma pausa humana, a retomada mantém os eventos anteriores e dispensa recriar as concessões comuns.

## 10. Decisões, riscos e validação

| Decisão | Origem | Estado | ADR ou justificativa sem ADR |
| --- | --- | --- | --- |
| ADK, Gemini, MCP e quatro sistemas | Enunciado | Obrigatória | A escolha é parte do contrato do exercício |
| SQLite para a sessão local | Retomada em espera humana | Proposta | Candidata a ADR se o projeto evoluir para outro ambiente |
| Execução sequencial por recurso dentro de cada sistema | Sem chave na nuvem | Proposta | A regra está vinculada ao simulador fornecido |

| Risco ou pendência | Impacto | Mitigação ou próxima decisão | Evidência |
| --- | --- | --- | --- |
| Gemini sem cota | Extração interrompida | Conferir o modelo habilitado no AI Studio | [Contrato de verificação](../specs/F01-esteira-de-acessos/contract.md) |
| Escritas concorrentes externas | Uma leitura pode ficar desatualizada | Manter o cenário de um escritor previsto no exercício | Registro sem duplicação |
| Perda do arquivo de sessão | Histórico irrecuperável | Preservar o diretório de estado entre reinícios | Mesmo pedido e trilha antes e depois |

### Verificações realizadas

O modelo separa os serviços fornecidos dos componentes da aplicação e representa as duas esperas humanas. A homologação do ambiente e a revisão humana seguem o contrato de F01.

### Handoff para especificação

A [especificação de F01](../specs/F01-esteira-de-acessos/spec.md) detalha as decisões, as mensagens e os limites de falha que regem as integrações.
