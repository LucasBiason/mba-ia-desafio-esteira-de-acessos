---
status: accepted
date: 2026-12-22
decision-makers: ["Responsável pelo produto"]
source: ../specs/F01-esteira-de-acessos/spec.md
source_section: "3. Decisões técnicas"
feature: F01
spec: ../specs/F01-esteira-de-acessos/spec.md
spec_section: "3. Decisões técnicas"
---

# ADR-0005: Adaptar o transporte MCP no Compose sem modificar o diretório

## Context and Problem Statement

O servidor oficial atende no loopback e deve permanecer intacto. No Compose a API executa em outro espaço de rede. O endereço de loopback da API aponta para o próprio contêiner, o que exige uma fronteira de transporte para alcançar o diretório.

A [seção 3 da especificação de F01](../specs/F01-esteira-de-acessos/spec.md#3-decisões-técnicas) registra a escolha para os [cenários do produto](../prd/functional/F01-esteira-de-acessos.md). A fonte registra uma única solução para esta decisão.

## Considered Options

- Compartilhar o espaço de rede do diretório com um gateway Nginx restrito à rota MCP e à verificação de disponibilidade.

## Decision Outcome

Na composição opcional o backend usa `http://diretorio:8766/mcp`. O gateway valida o Host recebido e encaminha `/mcp` a `127.0.0.1:8765` com o Host de loopback. Preserva o Origin para validação pelo servidor e desliga o buffer de requisições e respostas para o transporte Streamable HTTP. O servidor fornecido continua responsável pelas ferramentas, sessões e dados. A execução nativa por uv usa o diretório diretamente.

### Consequences

- **Positiva.** O ambiente composto acessa as ferramentas reais sem alterar os arquivos protegidos ou replicar a lógica de cadastro.
- **Negativa.** A topologia depende do espaço de rede compartilhado, da porta interna e dos nomes autorizados. A saúde do Nginx isoladamente não demonstra que uma consulta MCP funciona.
- **Neutra.** Com Host aceito, `/livez` responde 204 e outros caminhos fora de `/mcp` retornam 404. Um Host não permitido recebe 421. A porta publicada pertence ao loopback da máquina.

### Confirmation

Conferir a configuração e a consulta real ao diretório durante uma admissão. Relacionar o time da resposta ao registro do MCP. Verificar que o modo nativo continua independente do gateway e que a árvore oficial permanece intacta.

## More Information

[Composição](../../esteira/compose.yaml) · [Gateway de transporte](../../infra/simuladores/diretorio.conf) · [Cliente MCP](../../esteira/integrations/diretorio_mcp.py) · [Arquitetura](../design/architecture.md) · [Índice de decisões](README.md)
