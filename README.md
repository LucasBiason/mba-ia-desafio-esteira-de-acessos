# Esteira de acessos da Nimbus

![Nimbus — Esteira de acessos](branding/banner.png)

**Python 3.12 · FastAPI · Google ADK 2.2.0 · MCP · SQLite · React · TypeScript · Docker Compose · Playwright**

Uma admissão ou um desligamento começa com uma frase do RH. A API devolve o pedido quando ele termina ou quando precisa de uma resposta humana. A política define o que conceder. O agente Gemini só interpreta o texto.

## Arquitetura

A aplicação usa Python 3.12, FastAPI e Google ADK 2.2.0. Cada pedido é uma sessão SQLite do ADK. O [grafo](esteira/workflows/fluxo.py) combina um agente de leitura com nós de código e uma junção explícita dos quatro sistemas.

```mermaid
flowchart TD
    Inicio[POST /pedidos] --> Leitor[Agente ler_pedido]
    Leitor --> Validar{Validar no diretório MCP}
    Validar -->|Falta um dado| RH[RequestInput para o RH]
    RH -->|Resposta| Complementar[Complementar o pedido]
    Complementar --> Leitor
    Validar -->|Admissão| Admitir[Separar comuns e sensíveis]
    Validar -->|Desligamento| Desligar[Identificar o que revogar]
    Admitir --> Lote[Lote autorizado]
    Desligar --> Lote
    Lote --> Email[E-mail]
    Lote --> GitHub[GitHub]
    Lote --> Chat[Chat]
    Lote --> Nuvem[Nuvem]
    Email --> Juntar[JoinNode]
    GitHub --> Juntar
    Chat --> Juntar
    Nuvem --> Juntar
    Juntar --> Resultado{Consolidar}
    Resultado -->|Falha ou nenhum sensível pendente| Fim[Finalizar]
    Resultado -->|Comuns confirmados e há sensíveis| Gestor[RequestInput para o gestor]
    Gestor --> Decidir{Aprovou?}
    Decidir -->|Sim, só os sensíveis| Lote
    Decidir -->|Não| Fim
```

1. [A API](esteira/api.py) monta as dependências. As [rotas](esteira/routes/pedidos.py) recebem o corpo validado pelos esquemas Pydantic. [Pedidos](esteira/controllers/pedidos.py) usa o [repositório de sessões](esteira/repositories/pedidos.py) para criar uma sessão por ID e executa o `Runner` da `App`. O consumidor percorre a execução até a pausa ou o fim.
2. [O agente](esteira/agents/leitor.py) extrai tipo, pessoa, time, cargo e nível. Usa a [instrução versionada](esteira/config/prompts/ler_pedido.txt), `output_schema=Pedido` e não possui ferramentas de escrita. O ADK pode omitir campos nulos ao validar a saída de um agente. Os campos aceitam ausência no esquema para que o nó seguinte consiga perguntar ao RH.
3. A [validação](esteira/validators/diretorio.py) usa a consulta ao [diretório MCP](esteira/integrations/diretorio_mcp.py), por meio de `consultar_time` e `listar_cargos` na admissão e `consultar_colaborador` no desligamento. Um dado inválido gera `RequestInput`. O nó `complementar` encaminha o campo pedido e a resposta ao leitor. A correção preserva os demais dados confirmados.
4. Os nós `admitir` e `desligar` preparam o trabalho de cada sistema. A junção dos quatro ramos antecede a aprovação. Assim, quando o RH recebe uma pendência de gestor, já pode conferir todos os acessos comuns.
5. A API retoma a execução por uma `FunctionResponse` chamada `adk_request_input`, com o ID da interrupção. A decisão usa um booleano. A aprovação volta ao mesmo conjunto de ramos com um lote menor. A recusa segue diretamente para o fim.
6. [Auditoria](esteira/observability/auditoria.py) lê os eventos persistidos. A saída estruturada do agente nem sempre chega ao plugin em `event.output`. Por isso o nó de validação registra o pedido no estado. O plugin anexa o pedido e as tentativas HTTP aos eventos. A trilha inclui perguntas, respostas e o gestor responsável pela decisão.

O [desenho de arquitetura](docs/design/architecture.md) detalha as fronteiras e os [ADRs](docs/adr/README.md) registram as decisões e seus trade-offs. O [PRD](docs/prd/index.md) e o [contrato de verificação](docs/specs/F01-esteira-de-acessos/contract.md) relacionam cada critério ao resultado esperado.

### Organização do repositório

```text
esteira/              Backend Python que implementa o desafio
  tests/              Testes próprios do backend
frontend/             Painel operacional React e testes próprios
infra/                Composição Docker do conjunto
tests/
  e2e/                Jornadas QA do sistema completo
  evidencias/         Capturas, provas e relatório HTML
branding/             Identidade visual do produto
.harness/             Skills e guidelines versionadas
scripts/              Entradas do harness para setup, saúde e gates
dados/                Política e diretório fornecidos
nimbus/               Simuladores, servidor MCP e verificador fornecidos
testes/               Suíte original dos simuladores
docs/                 Produto, especificação e arquitetura
pyproject.toml        Configuração uv e comandos de distribuição
uv.lock               Versões resolvidas das dependências
```

A aplicação mantém os três processos do contrato oficial. O backend roda na porta 8000, o simulador HTTP na 8100 e o diretório MCP na 8765. O painel React é um quarto serviço de produto opcional, acessível por padrão na porta 18086 com a composição Docker. Nessa composição, um proxy de transporte conecta a rede interna ao diretório original, que conserva seu bind em loopback. Os três diretórios fornecidos pelo exercício, `dados/`, `nimbus/` e `testes/`, conservam a estrutura e o conteúdo originais. Dentro do backend, as pastas identificam responsabilidades da aplicação, com o ponto de entrada de composição em `esteira/api.py`. O contrato de entrega exige a API e a execução com uv na raiz, com o Swagger disponível para exploração local.

```text
esteira/
  api.py            Composição da aplicação
  routes/           Transporte HTTP
  schemas/          Contratos de entrada
  controllers/      Coordenação dos pedidos
  validators/       Regras de validação e pendências
  repositories/     Persistência de sessões
  serializers/      Projeção das respostas
  models/           Pedido e acesso
  policies/         Política de acessos
  agents/           Leitor Gemini
  config/prompts/   Instrução versionada do leitor
  workflows/        Grafo ADK e ramos
  integrations/     Clientes MCP e HTTP
  observability/    Auditoria
  errors/           Exceções do caso de uso
  tests/            Testes próprios do backend
```

## Garantias

| Garantia | Onde conferir | Como funciona |
| --- | --- | --- |
| 1. A política escolhe os recursos | [admissao e email_corporativo](esteira/policies/acesso.py) | O código une `todos`, `por_time` e `por_nivel` de [politica.json](dados/politica.json) por sistema e recurso. A interseção com `sensiveis` fica reservada. O endereço usa primeiro nome e último sobrenome sem acentos. |
| 2. Só o gestor libera sensíveis | [consolidar, solicitar_aprovacao e decidir](esteira/workflows/fluxo.py) e [Pedidos.responder](esteira/controllers/pedidos.py) | A sessão guarda o lote reservado. A pendência identifica o gestor retornado pelo MCP. A API confere o ID na sessão antes de retomar e rejeita o reenvio com 409. O texto do pedido não aprova nada. |
| 3. Uma mudança por recurso | [Ramo._requisicao e Ramo._conceder](esteira/integrations/sistemas.py) | E-mail aceita 409 como conta existente, GitHub usa PUT e o chat reutiliza a mesma Idempotency-Key por pessoa e canal. Na nuvem cada tentativa de POST começa por GET da pessoa. Se o papel já existir, a gravação anterior está confirmada, mesmo após um 504. |
| 4. Quatro sistemas em paralelo | [criar_ramo, ramos e juntar](esteira/workflows/fluxo.py) | O grafo distribui o lote por sistema e o JoinNode aguarda os quatro resultados. Dentro de um ramo, cada recurso é tratado em ordem. A resposta final só ocorre após a junção. |
| 5. Desligamento completo e restrito à pessoa | [abrangencia](esteira/policies/acesso.py) e [Ramo._revogar](esteira/integrations/sistemas.py) | O e-mail vem do cadastro ativo. O código verifica todos os times e canais da política, inclusive os sensíveis, e remove só a participação da pessoa. Na nuvem lista as atribuições daquele e-mail e apaga cada ID. |

Erros de transporte, 408, 429 e erros de servidor geram novas tentativas com espera crescente até dois segundos entre elas. Há limite de 180 segundos por ramo. Falha permanente produz `falhou` com o histórico das tentativas e dos efeitos confirmados. A conciliação na nuvem pressupõe um escritor por vez, como no enunciado. A retomada cobre esperas humanas. Reiniciar em meio às escritas fica fora do contrato.

## Como rodar

Instale [uv](https://docs.astral.sh/uv/) e use Python 3.12 ou superior. A partir da raiz do clone, prepare o ambiente.

```bash
cp .env.example .env
uv sync
```

Preencha `GOOGLE_API_KEY` no arquivo local com uma chave do [Google AI Studio](https://aistudio.google.com/apikey). Verifique a cota do projeto para o modelo escolhido. O arquivo `.env` é ignorado pelo Git. A aplicação também aceita uma chave injetada na variável de ambiente.

| Variável | Uso |
| --- | --- |
| `GOOGLE_API_KEY` | Chave da API do Gemini, obrigatória para o modelo real. |
| `GEMINI_MODEL` | Modelo de extração. O padrão é `gemini-3.1-flash-lite`. |
| `NIMBUS_SISTEMAS_URL` | Base HTTP dos quatro sistemas. Padrão `http://127.0.0.1:8100`. |
| `NIMBUS_DIRETORIO_URL` | Endpoint MCP. Padrão `http://127.0.0.1:8765/mcp`. |

Abra três terminais na raiz do clone. Em cada um execute uma das linhas e mantenha os processos ativos.

```bash
uv run nimbus-sistemas
uv run nimbus-diretorio
uv run uvicorn esteira.api:app --host 127.0.0.1 --port 8000
```

A [API local](http://localhost:8000/docs) não exige autenticação. Use somente dados fictícios. O comando de reset abaixo reinicializa a instância local dos simuladores. Execute-o apenas no começo de um ensaio isolado.

```bash
curl -sS -X POST http://localhost:8100/admin/reset

curl -sS http://localhost:8000/pedidos -H 'Content-Type: application/json' \
  -d '{"texto":"Admissão da Carla Mendes, engenheira de software plena no time de Risco, início em 10/03."}'

uv run nimbus-verificar --pessoa carla.mendes@nimbus.dev \
  --time risco --cargo engenheiro-de-software --nivel pleno
```

Em uma admissão sem time, copie `pedido_id` e `pendencia.id` da resposta para as variáveis abaixo. Se houver uma nova pergunta, use o novo ID de pendência.

```bash
curl -sS http://localhost:8000/pedidos -H 'Content-Type: application/json' \
  -d '{"texto":"Admissão do Rodrigo Salles como analista de produto pleno."}'

PEDIDO='id-do-pedido'
PENDENCIA='id-da-pendencia'
curl -sS "http://localhost:8000/pedidos/$PEDIDO/respostas" \
  -H 'Content-Type: application/json' \
  -d "{\"pendencia_id\":\"$PENDENCIA\",\"resposta\":{\"texto\":\"É do time de Dados\"}}"
curl -sS "http://localhost:8000/pedidos/$PEDIDO"
curl -sS "http://localhost:8000/pedidos/$PEDIDO/trilha"
```

Para a pendência de gestor, envie `{"aprovado":true}` ou `{"aprovado":false}` no campo `resposta`. Para testar a retomada, pare apenas a API com Ctrl+C e suba-a com o mesmo comando. Preserve `var/pedidos.sqlite3` e os dois serviços da Nimbus. O diretório registra consultas em `var/diretorio-consultas.log`.

A suíte padrão roda com `uv run pytest`. O comando `make test-oficial` executa diretamente `testes/`, a suíte intocada do starter. `make test` inclui também os testes próprios do backend e do frontend. Para incluir as integrações locais, use `TESTAR_MCP=1 TESTAR_NIMBUS=1 uv run pytest` com os simuladores dedicados ativos. Esses testes criam acessos fictícios e controlam apenas a saída do modelo nos cenários da API. O teste completo de interpretação usa o Gemini real pelo comando de inicialização acima.

### Painel operacional e execução com Docker

O painel adicional permite abrir pedidos com texto livre, reproduzir os casos de demonstração, comunicar respostas do RH e do gestor e acompanhar a trilha. A página de simuladores mostra o estado dos quatro sistemas e permite configurar falhas de demonstração com dados fictícios. O frontend consome o mesmo contrato da API pelo seu proxy, sem transportar a chave de acesso ao modelo.

Para subir o conjunto com Docker Compose, instale Docker com Compose v2, configure uma chave do Google AI Studio no ambiente do processo e execute na raiz.

```bash
make up
make ps
```

Abra o [painel operacional](http://127.0.0.1:18086) ou o [Swagger](http://127.0.0.1:8000/docs). As portas podem ser configuradas com `FRONTEND_PORT`, `BACKEND_PORT`, `SISTEMAS_PORT` e `DIRETORIO_PORT`. Para interromper os serviços preservando os volumes, execute `make down`. O painel e os simuladores são destinados ao ambiente local de demonstração, com identidades sintéticas.

### QA de ponta a ponta

Os testes próprios da API estão em `esteira/tests/`, e os testes do frontend em `frontend/tests/`. Os testes gerais em `tests/e2e/` executam jornadas reais pelo navegador e conferem os efeitos na API e nos serviços simulados com o verificador original. A [documentação de evidências](tests/evidencias/index.html) apresenta cada caso, seu resultado observado e as capturas da rodada validada. As novas execuções geram resultados brutos em `tests/evidencias/execucoes/`, ignorado pelo Git. O conjunto publicado reúne exclusivamente as provas de demonstração revisadas.

Prepare um projeto Compose descartável, mantendo as portas separadas de qualquer instância em uso. Com a chave já configurada no ambiente e Node.js 22, uv e Docker disponíveis:

```bash
export COMPOSE_PROJECT_NAME=nimbus-qa
export FRONTEND_PORT=18096 BACKEND_PORT=28080 SISTEMAS_PORT=28180 DIRETORIO_PORT=28766
uv sync --locked
make up
npm ci --prefix tests/e2e
(cd tests/e2e && npx playwright install chromium)
export NIMBUS_QA_ISOLADO=1
export NIMBUS_QA_FRONTEND=http://127.0.0.1:18096
export NIMBUS_QA_API=http://127.0.0.1:28080
export NIMBUS_QA_SISTEMAS=http://127.0.0.1:28180
export NIMBUS_QA_EVIDENCIAS="$PWD/tests/evidencias/execucoes/qa-manual"
export NIMBUS_QA_REINICIO='["docker","compose","--env-file","/dev/null","-f","infra/compose.yaml","restart","--no-deps","backend"]'
make test-e2e
make down
```

A suíte reinicializa os simuladores selecionados pelo operador, usa Gemini real e reinicia somente o serviço de backend durante a aprovação. Use um projeto Compose destinado aos testes. As jornadas verificam os efeitos externos independentemente do estado exibido na tela. O [contrato oficial F01](docs/specs/F01-esteira-de-acessos/contract.md) permanece a referência para os 27 critérios do exercício.

### Desenvolvimento e evolução

Depois de instalar as dependências com `./scripts/init.sh setup`, use `make gates` para as verificações locais e `./scripts/init.sh health` para a saúde dos serviços ativos. O setup ativa o pre-commit versionado em `.harness/hooks/`, que verifica a integridade do starter e executa `make test-oficial` antes de cada commit. Se já houver um hook local, ele será preservado. Para o QA completo, configure um ambiente descartável e execute `make test-e2e`. As decisões de evolução estão nos [ADRs](docs/adr/README.md) e o histórico de mudanças está no [CHANGELOG](CHANGELOG.md).
