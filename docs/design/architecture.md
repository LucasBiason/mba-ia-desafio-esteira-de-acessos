# Arquitetura — Esteira de acessos da Nimbus

Versão candidata para o [PRD](../prd/index.md) e a [especificação F01](../specs/F01-esteira-de-acessos/spec.md). O [enunciado](https://github.com/devfullcycle/mba-ia-desafio-esteira-de-acessos/blob/9acdff9c08c2ad96c88c8c4a427e42e9c7823b4e/README.md) define o ambiente.

## 1. Objetivo e limites

Uma API local coordena o ciclo de acesso a partir de um texto do RH. O único agente interpreta o pedido. O código conserva o controle sobre o cadastro, a política e cada operação com efeito externo. O exercício usa identidades fictícias e exclui produção e autenticação. O painel React adicional permite explorar e homologar o mesmo fluxo pelo navegador.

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

### 2.1 Fronteiras internas do backend

O pacote `esteira/` é o backend da aplicação. Seus módulos são agrupados pela responsabilidade que exercem dentro desse serviço. As três unidades executáveis continuam sendo a API, o serviço HTTP de sistemas simulados e o diretório MCP.

```mermaid
flowchart TB
    API[Ponto de composição] --> ROUTES[Rotas HTTP]
    ROUTES --> CTRL[Controller de pedidos]
    ROUTES --> SCHEMAS[Esquemas de entrada]
    CTRL --> VP[Validação de pendências]
    CTRL --> REPO[Repositório de sessões ADK]
    CTRL --> SER[Serialização da resposta]
    CTRL --> RUN[Runner ADK]
    RUN --> FLOW[Workflow]
    FLOW --> AG[Agente leitor Gemini]
    FLOW --> VD[Validação de diretório]
    FLOW --> POL[Política de acessos]
    FLOW --> SYSTEMS[Adaptadores HTTP]
    VD --> MCP[Cliente MCP]
    AG --> MODELS[Modelos de pedido e acesso]
    POL --> MODELS
    REPO --> SQLITE[(SQLite)]
    RUN --> AUD[Plugin de auditoria]
```

O ponto de entrada reúne a configuração do serviço e monta as dependências concretas. O transporte HTTP valida o formato da entrada e delega o pedido ao controller. O controller coordena a sessão, a execução e a resposta. O workflow concentra as decisões sobre caminhos e lotes. A política e seus modelos podem ser examinados e testados de forma isolada. O diretório remoto e os sistemas de acesso ficam atrás dos adaptadores. A aplicação usa o repositório de sessões do ADK para persistir os eventos exigidos pela retomada.

### 2.2 Painel operacional e topologia local

O cliente visual é um serviço independente do backend. Ele recebe a entrada humana e representa as informações retornadas pela API. A política, as permissões e as decisões processadas pelo ADK continuam no backend.

```mermaid
flowchart LR
    U[RH ou gestor de demonstração] -->|HTTP local| F[Frontend React]
    subgraph DOCKER[Ambiente local com Compose]
      F -->|/api/pedidos| API[API Python]
      F -->|/simuladores/admin| S[Simuladores HTTP]
      API -->|MCP Streamable HTTP| G[Proxy do diretório]
      G -->|HTTP loopback| M[Diretório MCP]
      API -->|HTTP| S
      API -->|Sessões| DB[(SQLite)]
      M -->|Consultas| LOG[(Log MCP)]
    end
    API -->|HTTPS| GEM[Gemini]
    QA[Playwright QA] -->|Navegador| F
    QA -->|Contrato HTTP| API
    QA -->|Estado e registro| S
```

O proxy local do frontend encaminha os caminhos autorizados aos respectivos serviços. O navegador usa uma origem só, e o processo da API recebe a credencial do Gemini. A composição opcional guarda o SQLite e o log MCP em volumes próprios. O proxy do diretório recebe as chamadas MCP na rede privada e encaminha ao servidor oficial pelo loopback, respeitando a proteção do cabeçalho Host e a transmissão das respostas. A API continua usando um cliente MCP pelo protocolo de rede. Os endereços publicados são restritos ao loopback. A execução original com os três comandos uv também está disponível.

## 3. Componentes e responsabilidades

| Componente | Responsabilidade | Fronteira e dependências | Fonte |
| --- | --- | --- | --- |
| Composição da API | Montar as dependências e a aplicação FastAPI | Configuração do processo, Runner ADK | [api.py](../../esteira/api.py) |
| Rotas | Receber pedidos, consultar resultados e traduzir erros para os códigos HTTP do contrato | FastAPI, esquemas Pydantic de entrada | [routes/pedidos.py](../../esteira/routes/pedidos.py) |
| Controller | Coordenar a criação, retomada, consulta e execução de pedidos | Runner ADK e contrato de repositório | [controllers/pedidos.py](../../esteira/controllers/pedidos.py) |
| Modelos | Representar o pedido estruturado e identificar o sistema e recurso de acesso | Dados tipados | [pedido.py](../../esteira/models/pedido.py), [acesso.py](../../esteira/models/acesso.py) |
| Leitor | Extrair tipo, pessoa, time, cargo e nível do texto do RH | Gemini e esquema estruturado `Pedido` | [agents/leitor.py](../../esteira/agents/leitor.py), [instrução](../../esteira/config/prompts/ler_pedido.txt) |
| Validação de diretório | Conferir os campos extraídos, identificar o gestor e resolver o cadastro de um desligamento | Consultas de leitura | [validators/diretorio.py](../../esteira/validators/diretorio.py) |
| Validação de pendência | Conferir se o ID e a forma da resposta correspondem à espera atual | Estado persistido do pedido | [validators/pendencia.py](../../esteira/validators/pendencia.py) |
| Cliente de diretório | Abrir a sessão MCP e encaminhar consultas ao diretório fornecido | MCP Streamable HTTP | [integrations/diretorio_mcp.py](../../esteira/integrations/diretorio_mcp.py) |
| Política | Calcular concessões comuns e sensíveis por perfil; enumerar recursos para retirada | [politica.json](../../dados/politica.json) | [policies/acesso.py](../../esteira/policies/acesso.py) |
| Workflow | Encaminhar nós, abrir pendências, distribuir os lotes e reunir os resultados | Grafo, `RequestInput` e `JoinNode` do ADK | [workflows/fluxo.py](../../esteira/workflows/fluxo.py) |
| Ramos de execução | Conceder e revogar acessos com retentativas e conciliação | HTTP para os quatro sistemas | [integrations/sistemas.py](../../esteira/integrations/sistemas.py) |
| Repositório de pedidos | Persistir o estado, as pendências e os eventos do pedido ao longo do fluxo | `SqliteSessionService` do ADK e `var/pedidos.sqlite3` | [repositories/pedidos.py](../../esteira/repositories/pedidos.py) |
| Auditoria | Acrescentar detalhes às mudanças e reconstruir a trilha cronológica | Plugin e eventos do ADK | [observability/auditoria.py](../../esteira/observability/auditoria.py) |
| Serialização | Projetar o estado e a pendência nos cinco campos do contrato público | Sessão já carregada e projeção de eventos | [serializers/pedido.py](../../esteira/serializers/pedido.py) |

O leitor é o único agente que chama um modelo de linguagem. Ele interpreta a frase do RH e produz um objeto `Pedido`. Os nós do grafo são funções de código com responsabilidades específicas. Por exemplo, o nó `admitir` calcula um lote de acessos e `decidir` recebe a confirmação humana. A separação limita a influência do modelo sobre as permissões e permite testar as cinco garantias com resultados mensuráveis.

Os serviços fornecidos pelo enunciado vivem no pacote `nimbus/`. [diretorio_mcp.py](../../nimbus/diretorio_mcp.py) expõe consultas ao cadastro, [sistemas.py](../../nimbus/sistemas.py) simula e-mail, GitHub, chat e nuvem, e [verificar.py](../../nimbus/verificar.py) compara os efeitos observados com a política. A API desenvolvida usa esses serviços pelos seus protocolos públicos.

## 4. Fluxos de requisições e dados

### 4.1 Caminhos do workflow

O seguinte desenho acompanha o grafo implementado em [fluxo.py](../../esteira/workflows/fluxo.py). Cada caixa corresponde a uma função, ao agente leitor ou à junção do ADK. O estado e a auditoria acompanham a execução inteira.

```mermaid
flowchart TD
    START([Pedido do RH]) --> L[Leitor Gemini]
    L --> V{validar via MCP}
    V -->|Campo ausente ou inválido| P[perguntar]
    P --> H[Esperar resposta do RH]
    H --> C[complementar]
    C --> L
    V -->|Admissão| A[admitir: separar comuns e sensíveis]
    V -->|Desligamento| D[desligar: enumerar recursos]
    A --> E[atender_email]
    A --> G[atender_github]
    A --> T[atender_chat]
    A --> N[atender_nuvem]
    D --> E & G & T & N
    E & G & T & N --> J[juntar: JoinNode]
    J --> K{consolidar}
    K -->|Falha ou sem sensíveis pendentes| F[finalizar]
    K -->|Comuns confirmados e sensíveis pendentes| S[solicitar_aprovacao]
    S --> W[Esperar resposta do gestor]
    W --> R{decidir}
    R -->|Recusado| F
    R -->|Aprovado: só o lote sensível| E & G & T & N
    F --> END([concluido ou falhou])
```

1. O agente extrai os campos. `validar` consulta o MCP e confirma os dados, inclusive o gestor, quando aplicável. `perguntar` pausa o pedido diante de um problema. `complementar` guarda a resposta e retorna ao leitor para conferir o novo campo, preservando as informações anteriores.
2. `admitir` calcula os recursos comuns e reserva os sensíveis no estado da sessão. `desligar` enumera os recursos da política para a retirada; a remoção efetiva usa a identidade confirmada pelo diretório.
3. O workflow dispara os quatro ramos. Cada um trabalha com seu sistema, em ordem por recurso. A junção aguarda todos os resultados antes de `consolidar` registrar os efeitos confirmados.
4. Após confirmar o lote comum, `solicitar_aprovacao` cria uma pendência quando há recursos sensíveis. O Runner devolve o pedido à API com a pendência persistida. `decidir` libera somente o lote reservado quando recebe aprovação. Uma recusa vai direto à finalização.
5. `finalizar` grava `concluido` se a execução não tiver falhas ou `falhou` quando alguma operação terminar com erro. O resultado e a trilha podem ser consultados pelo mesmo ID de sessão.

### 4.2 Interação entre RH, API e sistemas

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

### 4.3 Reconciliação quando a nuvem grava e falha

```mermaid
sequenceDiagram
    participant R as Ramo de nuvem
    participant N as Nuvem simulada
    R->>N: GET atribuições da pessoa
    N-->>R: Papel ausente
    R->>N: POST papel
    Note over N: Atribuição criada
    N-->>R: HTTP 504
    Note over R: Espera antes da retentativa
    R->>N: GET atribuições da pessoa
    N-->>R: Papel presente
    Note over R: Confirma o efeito sem repetir POST
```

O caso mostra por que uma retentativa cega seria perigosa. Um `504` informa que a resposta falhou, mas a atribuição pode já existir. O cliente verifica o estado externo antes de repetir a operação. Como o cenário prevê um único escritor na nuvem, essa conferência evita duplicação no intervalo entre a consulta e a escrita.

### 4.4 Como reconhecer cada caminho

| Cenário | Caminho e resultado observável |
| --- | --- |
| Carla, admissão completa em Risco | Leitura, diretório, cálculo da política, quatro ramos e conclusão. O verificador confirma que os acessos correspondem ao perfil. |
| Rodrigo, admissão sem time | A API aguarda resposta sem criar acessos. Jurídico gera outra pergunta. Dados permite seguir até a conclusão. |
| Beatriz e Tiago, admissões em Plataforma | Os comuns são concedidos antes da decisão da gestora Sofia Arantes. A recusa encerra o pedido de Beatriz. A aprovação de Tiago retoma a sessão e concede os sensíveis. |
| Renata, admissão com falhas temporárias | Os ramos repetem as operações necessárias e reconciliam efeitos incertos. A API termina quando todos os acessos previstos estão confirmados, sem registros duplicados. |
| Marcos e Priscila, desligamentos | A identidade vem do diretório MCP. Os ramos removem somente os acessos da pessoa identificada, inclusive sensíveis; o verificador confirma a retirada. |

Nos cinco caminhos, `GET /pedidos/{pedido_id}/trilha` permite acompanhar as mudanças associadas ao pedido, enquanto o estado e o registro administrativos dos simuladores comprovam os efeitos externos. Os critérios e os comandos de conferência estão no [contrato de verificação](../specs/F01-esteira-de-acessos/contract.md).

### 4.5 Retomada após reiniciar a API

O caso de Tiago demonstra a diferença entre uma requisição HTTP e o ciclo de vida de um pedido. Uma requisição pode terminar e o processo Python pode ser encerrado enquanto o pedido continua esperando.

```mermaid
sequenceDiagram
    actor RH
    participant API as FastAPI
    participant CTRL as Controller
    participant DB as Sessão ADK em SQLite
    participant W as Workflow
    RH->>API: POST /pedidos
    API->>CTRL: abrir
    CTRL->>DB: Criar sessão por pedido_id
    CTRL->>W: Executar
    W->>DB: Persistir lote comum e RequestInput
    CTRL-->>API: Pedido aguardando aprovação
    API-->>RH: 201 com pedido_id e pendencia.id
    Note over API,DB: Processo da API reiniciado, arquivo SQLite conservado
    RH->>API: GET /pedidos/{pedido_id}
    API->>CTRL: consultar
    CTRL->>DB: Carregar sessão
    API-->>RH: 200 com a mesma pendência
    RH->>API: POST /pedidos/{pedido_id}/respostas
    API->>CTRL: responder com pendencia_id
    CTRL->>DB: Conferir a pendência atual
    CTRL->>W: Retomar com FunctionResponse
    W->>DB: Registrar decisão e lote sensível
    API-->>RH: 200 concluído
    RH->>API: Repetir a resposta
    API->>CTRL: conferir o mesmo ID
    CTRL->>DB: Carregar a pendência atual
    API-->>RH: 409 pendência já respondida
```

A pendência é recuperada dos eventos da sessão. O lock do controller cobre a leitura, a validação do ID e a execução da resposta dentro do processo. O repositório e o Runner compartilham o mesmo serviço de sessões. O reinício funciona porque a aplicação conserva esse arquivo, o nome do workflow e os identificadores das etapas. A mesma retomada se aplica a uma solicitação de informação dirigida ao RH.

### 4.6 Jornada do painel

```mermaid
stateDiagram-v2
    [*] --> Formulario
    Formulario --> Enviando: Enviar texto
    Enviando --> AguardandoRH: dado_faltante
    Enviando --> AguardandoGestor: aprovacao
    Enviando --> Concluido: concluido
    Enviando --> Falhou: falhou ou erro
    AguardandoRH --> Enviando: Responder pendencia
    AguardandoGestor --> Enviando: Aprovar ou recusar
    Concluido --> Formulario: Novo pedido
    Falhou --> Formulario: Novo pedido
    Formulario --> Consultando: Informar pedido_id
    Consultando --> AguardandoRH: dada pendencia
    Consultando --> AguardandoGestor: dada aprovacao
    Consultando --> Concluido: concluido
    Consultando --> Falhou: falhou ou erro
```

O operador vê o identificador e a situação devolvidos pelo serviço. Em uma espera pelo RH, pode informar a correção. Na outra espera, apresenta os comuns já concedidos e os sensíveis pendentes antes da decisão. A consulta usa o ID persistido para recuperar o pedido e sua trilha. A tela de simuladores permite conferir os efeitos efetivos, e as jornadas Playwright verificam o mesmo estado diretamente nos serviços.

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
| Interpretação do pedido e política separadas | Regras de acesso verificáveis | Aceita | [ADR-0001](../adr/ADR-0001-separar-interpretacao-e-politica.md) |
| SQLite para a sessão local | Retomada em espera humana | Aceita | [ADR-0002](../adr/ADR-0002-persistir-sessoes-em-sqlite.md) |
| Paralelismo entre sistemas, sequência dentro de cada ramo | Conciliação das escritas e retentativas | Aceita | [ADR-0003](../adr/ADR-0003-executar-sistemas-em-paralelo.md) |
| Painel na mesma origem por proxy | Limite explícito dos endpoints locais | Aceita | [ADR-0004](../adr/ADR-0004-isolar-painel-na-mesma-origem.md) |
| Gateway do diretório no Compose | Transporte MCP compatível com o starter | Aceita | [ADR-0005](../adr/ADR-0005-adaptar-transporte-mcp-no-compose.md) |

| Risco ou pendência | Impacto | Mitigação ou próxima decisão | Evidência |
| --- | --- | --- | --- |
| Gemini sem cota | Extração interrompida | Conferir o modelo habilitado no AI Studio | [Contrato de verificação](../specs/F01-esteira-de-acessos/contract.md) |
| Escritas concorrentes externas | Uma leitura pode ficar desatualizada | Manter o cenário de um escritor previsto no exercício | Registro sem duplicação |
| Perda do arquivo de sessão | Histórico irrecuperável | Preservar o diretório de estado entre reinícios | Mesmo pedido e trilha antes e depois |
| Restauração dos simuladores durante espera humana | Os acessos comuns já concedidos podem desaparecer, embora o pedido continue persistido | Finalizar ou abandonar pedidos pendentes antes de restaurar. Criar novo pedido após a restauração | [Contrato F02](../specs/F02-painel-operacional/contract.md) |

### Verificações realizadas

O modelo separa os serviços fornecidos dos componentes da aplicação e representa as duas esperas humanas. A homologação do ambiente e a revisão humana seguem o contrato de F01.

### Handoff para especificação

A [especificação de F01](../specs/F01-esteira-de-acessos/spec.md) detalha as decisões, as mensagens e os limites de falha que regem as integrações. A [especificação F02](../specs/F02-painel-operacional/spec.md) descreve o painel, o proxy e as jornadas de operação.
