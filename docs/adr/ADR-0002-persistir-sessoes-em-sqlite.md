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

# ADR-0002: Persistir as sessões do ADK em SQLite para retomar pedidos

## Context and Problem Statement

O mesmo pedido pode parar para o RH completar o perfil ou para o gestor decidir uma autorização. O servidor pode reiniciar durante qualquer uma dessas esperas. O cliente precisa recuperar o identificador da pendência e a sequência de eventos sem repetir as concessões comuns.

A [seção 3 da especificação de F01](../specs/F01-esteira-de-acessos/spec.md#3-decisões-técnicas) registra a escolha para os [cenários do produto](../prd/functional/F01-esteira-de-acessos.md). A fonte registra uma única solução para esta decisão.

## Considered Options

- Manter uma sessão persistente do ADK por pedido em SQLite e derivar a consulta e a trilha dos dados dessa sessão.

## Decision Outcome

O repositório cria uma sessão com identificador próprio para cada abertura. Estado e eventos preservam a interrupção e a execução já realizada. Ao receber uma resposta, o controlador consulta a sessão sob uma trava local, valida a pendência e retoma o Runner. No Compose o volume de pedidos preserva o banco ao reiniciar a API.

### Consequences

- **Positiva.** O ID recupera o mesmo pedido e a mesma pendência nas duas modalidades de espera. Uma resposta a uma pendência consumida resulta em conflito.
- **Negativa.** O formato depende da versão do ADK. A trava cobre apenas o processo local. A garantia de retomada se limita às esperas humanas e pressupõe a preservação do arquivo.
- **Neutra.** O reset refaz as fixtures dos simuladores e mantém as sessões da API. Uma pendência anterior pode continuar tecnicamente válida. Depois do reset, consultar pedidos antigos apenas como histórico e iniciar uma nova solicitação.

### Confirmation

Reiniciar apenas a API durante uma pergunta ao RH e repetir o procedimento durante uma aprovação. Comparar ID, pergunta, trilha e efeitos antes e depois. Responder uma vez e repetir a mesma resposta. O segundo envio deve receber 409 sem produzir nova escrita.

## More Information

[Repositório](../../esteira/repositories/pedidos.py) · [Controlador](../../esteira/controllers/pedidos.py) · [Contrato](../specs/F01-esteira-de-acessos/contract.md) · [Arquitetura](../design/architecture.md) · [Índice de decisões](README.md)
