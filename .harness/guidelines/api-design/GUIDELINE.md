# API Design — Contratos de interface

Use esta guideline ao detalhar uma API na seção 5 da especificação. Ela reúne convenções para recursos, métodos, schemas, respostas, erros, paginação, autenticação, autorização e evolução do contrato. Carregue apenas as referências necessárias à interface da feature.

Parta dos requisitos aprovados e dos contratos existentes no projeto. Uma regra já acordada para aquela API orienta o endpoint novo. Quando uma decisão de contrato estiver aberta, apresente as opções e suas consequências antes de consolidar a especificação.

## Contrato por operação

Para cada operação HTTP, registre:

- Método, endereço, propósito e critério do PRD que ela atende.
- Autenticação, papel ou titularidade exigidos e a resposta de acesso negado.
- Entrada por path, query, header e body, incluindo tipo, obrigatoriedade e validação.
- Resposta de sucesso, status, headers e um exemplo com dados sintéticos.
- Erros relevantes, código estável, status e efeito sobre os dados.
- Regras de concorrência, idempotência ou retry quando a operação as introduzir.

O contrato torna observável o comportamento que implementação e avaliação precisam conferir. Os detalhes de framework ficam nas guidelines da stack selecionada.

## Referências sob demanda

| Questão | Referência |
| --- | --- |
| Nomear recurso, endereço, método e status | [Recursos e métodos](references/recursos-e-metodos.md) |
| Padronizar respostas e erros por campo | [Respostas e erros](references/respostas-e-erros.md) |
| Definir paginação, busca, filtros e ordenação | [Paginação e filtros](references/paginacao-filtragem.md) |
| Declarar acesso, limites e evolução compatível | [Autenticação e versão](references/auth-ratelimit-versioning.md) |
| Rastrear contrato até os testes da spec | [Integração com a especificação](references/integracao-spec.md) |

## Consistência e rastreabilidade

Use os mesmos nomes, tipos e códigos na descrição da operação, nos exemplos e na matriz de testes. Cada erro prometido precisa de um resultado observável e uma forma de verificação. Quando o comportamento de acesso depende de titularidade ou papel, cubra também uma identidade sem acesso.

Preserve contratos existentes até uma decisão de mudança. Se a decisão atingir várias features ou for estrutural, registre-a na fase de decisões arquiteturais da `sdd-design-docs` e propague seus efeitos às specs afetadas.

Para consumidores frontend, a mesma guideline ajuda a verificar que tipos, estados de erro e política de retry correspondem ao contrato publicado. A stack de frontend pode instalá-la quando consumir uma API.
