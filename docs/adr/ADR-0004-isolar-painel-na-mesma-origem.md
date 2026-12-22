---
status: accepted
date: 2026-12-22
decision-makers: ["Responsável pelo produto"]
source: ../specs/F02-painel-operacional/spec.md
source_section: "3. Decisões técnicas"
feature: F02
spec: ../specs/F02-painel-operacional/spec.md
spec_section: "3. Decisões técnicas"
---

# ADR-0004: Isolar o painel React e servir as operações na mesma origem

## Context and Problem Statement

A demonstração permite operar a API e provocar falhas nos simuladores pelo navegador. O exercício mantém seus comandos Python e precisa funcionar sem o cliente web. A credencial usada para interpretar os pedidos pertence ao processo do backend.

A [seção 3 da especificação de F02](../specs/F02-painel-operacional/spec.md#3-decisões-técnicas) registra a escolha para os [cenários do produto](../prd/functional/F02-painel-operacional.md). A fonte registra uma única solução para esta decisão.

## Considered Options

- Distribuir o React separadamente e usar prefixos de mesma origem com destinos definidos pelos proxies locais.

## Decision Outcome

O painel usa caminhos relativos sob `/api/pedidos` e `/simuladores/admin`. Vite no desenvolvimento e Nginx na distribuição removem o prefixo correspondente e os cabeçalhos de autenticação e cookie. O backend mantém as regras e a sessão. A área de simulação consulta os efeitos por e-mail e exige confirmação explícita para restaurar as fixtures.

### Consequences

- **Positiva.** A distribuição web pode ser retirada sem mudar as quatro rotas originais ou a inicialização por uv. O navegador opera sem receber a chave do provedor.
- **Negativa.** Vite e Nginx precisam manter a mesma lista de destinos. As rotas administrativas alcançam dados compartilhados da instância, por isso o laboratório deve permanecer local e descartável.
- **Neutra.** A tela representa RH e gestor sem autenticar os papéis. Restaurar os simuladores não apaga a sessão nem impede por si só uma resposta à pendência antiga. Abrir outro pedido após o reset.

### Confirmation

Inspecionar os destinos da rede e o cliente compilado. Comparar o pedido de Tiago ao estado real após a retomada. Cancelar o diálogo deve gerar zero chamadas de reset. Confirmá-lo deve gerar uma, restaurar as contas iniciais e preservar a leitura da sessão.

## More Information

[Proxy do Vite](../../frontend/vite.config.ts) · [Proxy do Nginx](../../frontend/nginx.conf.template) · [Cliente HTTP](../../frontend/src/api.ts) · [Contrato](../specs/F02-painel-operacional/contract.md) · [Arquitetura](../design/architecture.md) · [Índice de decisões](README.md)
