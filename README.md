# Esteira de acessos da Nimbus

Uma admissão ou um desligamento começa com uma frase do RH. A API devolve o pedido quando ele termina ou quando precisa de uma resposta humana. A política define o que conceder. O agente Gemini só interpreta o texto.

## Arquitetura

A aplicação usa Python 3.12, FastAPI e Google ADK 2.2.0. Cada pedido é uma sessão SQLite do ADK. O [grafo](esteira/fluxo.py) combina um agente de leitura com nós de código e uma junção explícita dos quatro sistemas.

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

1. [A API](esteira/api.py) valida o corpo. [Pedidos](esteira/pedidos.py) cria uma sessão por ID e executa o `Runner` da `App`. O consumidor percorre a execução até a pausa ou o fim.
2. [O agente](esteira/agente.py) extrai tipo, pessoa, time, cargo e nível. Usa `output_schema=Pedido` e não possui ferramentas de escrita. O ADK pode omitir campos nulos ao validar a saída de um agente. Os campos aceitam ausência no esquema para que o nó seguinte consiga perguntar ao RH.
3. [O diretório](esteira/diretorio.py) consulta `consultar_time` e `listar_cargos` na admissão e `consultar_colaborador` no desligamento, via MCP. Um dado inválido gera `RequestInput`. O nó `complementar` encaminha o campo pedido e a resposta ao leitor. A correção preserva os demais dados confirmados.
4. Os nós `admitir` e `desligar` preparam o trabalho de cada sistema. A junção dos quatro ramos antecede a aprovação. Assim, quando o RH recebe uma pendência de gestor, já pode conferir todos os acessos comuns.
5. A API retoma a execução por uma `FunctionResponse` chamada `adk_request_input`, com o ID da interrupção. A decisão usa um booleano. A aprovação volta ao mesmo conjunto de ramos com um lote menor. A recusa segue diretamente para o fim.
6. [Auditoria](esteira/auditoria.py) lê os eventos persistidos. A saída estruturada do agente nem sempre chega ao plugin em `event.output`. Por isso o nó de validação registra o pedido no estado. O plugin anexa o pedido e as tentativas HTTP aos eventos. A trilha inclui perguntas, respostas e o gestor responsável pela decisão.

O [desenho de arquitetura](docs/design/architecture.md) detalha as fronteiras. O [PRD](docs/prd/index.md) e o [contrato de verificação](docs/specs/F01-esteira-de-acessos/contract.md) relacionam cada critério ao resultado esperado.

## Garantias

| Garantia | Onde conferir | Como funciona |
| --- | --- | --- |
| 1. A política escolhe os recursos | [admissao e email_corporativo](esteira/politica.py) | O código une `todos`, `por_time` e `por_nivel` de [politica.json](dados/politica.json) por sistema e recurso. A interseção com `sensiveis` fica reservada. O endereço usa primeiro nome e último sobrenome sem acentos. |
| 2. Só o gestor libera sensíveis | [consolidar, solicitar_aprovacao e decidir](esteira/fluxo.py) e [Pedidos.responder](esteira/pedidos.py) | A sessão guarda o lote reservado. A pendência identifica o gestor retornado pelo MCP. A API confere o ID na sessão antes de retomar e rejeita o reenvio com 409. O texto do pedido não aprova nada. |
| 3. Uma mudança por recurso | [Ramo._requisicao e Ramo._conceder](esteira/sistemas.py) | E-mail aceita 409 como conta existente, GitHub usa PUT e o chat reutiliza a mesma Idempotency-Key por pessoa e canal. Na nuvem cada tentativa de POST começa por GET da pessoa. Se o papel já existir, a gravação anterior está confirmada, mesmo após um 504. |
| 4. Quatro sistemas em paralelo | [criar_ramo, ramos e juntar](esteira/fluxo.py) | O grafo distribui o lote por sistema e o JoinNode aguarda os quatro resultados. Dentro de um ramo, cada recurso é tratado em ordem. A resposta final só ocorre após a junção. |
| 5. Desligamento completo e restrito à pessoa | [abrangencia](esteira/politica.py) e [Ramo._revogar](esteira/sistemas.py) | O e-mail vem do cadastro ativo. O código verifica todos os times e canais da política, inclusive os sensíveis, e remove só a participação da pessoa. Na nuvem lista as atribuições daquele e-mail e apaga cada ID. |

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

A suíte padrão roda com `uv run pytest`. Para incluir as integrações locais, use `TESTAR_MCP=1 TESTAR_NIMBUS=1 uv run pytest` com os simuladores dedicados ativos. Esses testes criam acessos fictícios e controlam apenas a saída do modelo nos cenários da API. O teste completo de interpretação usa o Gemini real pelo comando de inicialização acima.
