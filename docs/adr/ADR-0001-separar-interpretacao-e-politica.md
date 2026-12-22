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

# ADR-0001: Separar a interpretação do pedido da política de acesso

## Context and Problem Statement

O RH informa uma movimentação em português. O enunciado exige ADK 2, interpretação pelo Gemini e consulta ao diretório por MCP. Um texto pode pedir privilégios indevidos ou omitir dados. A autoridade de conceder precisa permanecer verificável mesmo quando a redação varia.

A [seção 3 da especificação de F01](../specs/F01-esteira-de-acessos/spec.md#3-decisões-técnicas) registra a escolha para os [cenários do produto](../prd/functional/F01-esteira-de-acessos.md). A fonte registra uma única solução para esta decisão.

## Considered Options

- Usar um agente de turno único com saída estruturada, validar o cadastro pelo MCP e calcular os acessos pela política fornecida.

## Decision Outcome

O workflow do ADK entrega ao Gemini somente a extração de tipo, pessoa, time, cargo e nível. A instrução versionada em `esteira/config/prompts/ler_pedido.txt` configura o leitor. O schema limita sua saída. Os validadores conferem a pessoa e o perfil, e o adaptador MCP consulta o diretório oficial. O código calcula os recursos comuns e os sensíveis. Só uma resposta válida à pendência do gestor pode liberar os últimos.

### Consequences

- **Positiva.** A lista de permissões tem origem rastreável na política. Uma mudança na redação do prompt não adiciona um recurso ao perfil.
- **Negativa.** A abertura depende da disponibilidade do modelo e do diretório. Uma falha técnica precisa ser distinguida de um dado que o RH pode corrigir.
- **Neutra.** A instrução acompanha a distribuição Python. Alterações de redação exigem rever os casos de extração. O algoritmo de política tem testes próprios.

### Confirmation

Conferir o perfil de Carla, um time ausente ou inválido para Rodrigo e a recusa de Beatriz. Verificar as consultas no diretório, o conjunto efetivo e a ausência de concessão sensível antes da decisão. Um pedido que instrua o modelo a liberar privilégios não deve alterar a política.

## More Information

[Leitor](../../esteira/agents/leitor.py) · [Validação](../../esteira/validators/diretorio.py) · [Política](../../esteira/policies/acesso.py) · [Arquitetura](../design/architecture.md) · [Índice de decisões](README.md)
