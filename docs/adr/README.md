# Architecture Decision Records

As decisões estruturais da [esteira Nimbus](../design/architecture.md) estão registradas em formato MADR. A data informa a formalização da decisão neste registro. Uma mudança de direção recebe novo número e referência ao registro que ela substitui.

| Numero | Titulo | Status | Feature |
| --- | --- | --- | --- |
| [ADR-0001](ADR-0001-separar-interpretacao-e-politica.md) | Separar a interpretação do pedido da política de acesso | Accepted | F01 |
| [ADR-0002](ADR-0002-persistir-sessoes-em-sqlite.md) | Persistir as sessões do ADK em SQLite para retomar pedidos | Accepted | F01 |
| [ADR-0003](ADR-0003-executar-sistemas-em-paralelo.md) | Executar os quatro sistemas em paralelo e conciliar efeitos incertos | Accepted | F01 |
| [ADR-0004](ADR-0004-isolar-painel-na-mesma-origem.md) | Isolar o painel React e servir as operações na mesma origem | Accepted | F02 |
| [ADR-0005](ADR-0005-adaptar-transporte-mcp-no-compose.md) | Adaptar o transporte MCP no Compose sem modificar o diretório | Accepted | F01 |

Os registros 0001 a 0003 tratam da autoridade de decisão, da continuidade entre chamadas e da concorrência entre sistemas. O 0004 documenta a extensão visual. O 0005 se aplica apenas ao transporte do diretório no Compose. A execução por uv e a extensão visual têm escopos de aceite separados no [PRD](../prd/index.md).
