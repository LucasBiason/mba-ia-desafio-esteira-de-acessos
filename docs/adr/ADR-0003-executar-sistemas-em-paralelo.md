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

# ADR-0003: Executar os quatro sistemas em paralelo e conciliar efeitos incertos

## Context and Problem Statement

As escritas de admissão precisam se sobrepor nos quatro sistemas. Uma indisponibilidade pode ocorrer antes ou depois da gravação. Na nuvem, por exemplo, um 504 pode ocultar uma atribuição concluída. Duplicar e depois remover o excedente já violaria o contrato.

A [seção 3 da especificação de F01](../specs/F01-esteira-de-acessos/spec.md#3-decisões-técnicas) registra a escolha para os [cenários do produto](../prd/functional/F01-esteira-de-acessos.md). A fonte registra uma única solução para esta decisão.

## Considered Options

- Distribuir um lote em quatro ramos paralelos e aplicar a estratégia de repetição compatível com cada serviço.

## Decision Outcome

O workflow separa e-mail, GitHub, chat e nuvem. Dentro de cada ramo as operações têm ordem definida. O e-mail reconhece conflito de criação, o GitHub usa PUT de associação, o chat recebe chave estável por pessoa e canal e a nuvem lê as atribuições antes de cada tentativa. A junção reúne tentativas e efeitos confirmados antes de decidir se cabe pedir aprovação. Na revogação, cada exclusão se restringe à pessoa consultada e a ausência confirma a remoção.

### Consequences

- **Positiva.** As chamadas de sistemas distintos podem avançar ao mesmo tempo. Uma escrita com resposta perdida pode ser conciliada sem repetir o efeito.
- **Negativa.** A leitura da nuvem acrescenta chamadas e pressupõe um único escritor. O limite de tentativas por tempo pode deixar efeitos parciais confirmados em um pedido com falha.
- **Neutra.** O registro de sistemas e a trilha mostram tentativas. A quantidade de chamadas pode exceder a quantidade de recursos efetivamente criados.

### Confirmation

Comparar os intervalos de escrita de Carla. Para Renata, correlacionar os três 503 do chat e o 504 da nuvem com as leituras seguintes e verificar todo o registro em busca de duplicatas. Conferir o isolamento de Priscila ao desligar Marcos.

## More Information

[Workflow](../../esteira/workflows/fluxo.py) · [Adaptadores](../../esteira/integrations/sistemas.py) · [Limites de execução](../prd/non-functional/NFR01-execucao.md) · [Arquitetura](../design/architecture.md) · [Índice de decisões](README.md)
