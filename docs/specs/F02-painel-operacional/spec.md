---
spec_template: 1
feature: F02
ceremony: full
prd_source: docs/prd/functional/F02-painel-operacional.md
---

# F02 — Painel operacional

## 1. Visão técnica

O [painel local](../../prd/functional/F02-painel-operacional.md) usa React e Synapse UI em `frontend/`. Consome a [API de F01](../F01-esteira-de-acessos/spec.md#5-contratos-de-interface) e os simuladores fornecidos. Por decisão de produto, a demonstração é independente da avaliação oficial. X01 vincula a consulta e a decisão no navegador à sessão real.

## 2. Impacto arquitetural

```mermaid
flowchart LR
    Operador --> Painel[React e Synapse UI]
    Painel -->|/api| Proxy[Proxy local]
    Painel -->|/simuladores| Proxy
    Proxy -->|/pedidos| API[F01]
    Proxy -->|/admin| Sistemas[Simuladores]
    API --> MCP[Diretório MCP]
    API --> Sistemas
```

A API mantém a decisão de acesso. O proxy restringe os caminhos e remove os prefixos. A credencial do provedor fica no processo da API para evitar exposição ao navegador (F02-SEC01). O reset exige confirmação para evitar perda acidental das fixtures (F02-SEC02). Como o exercício não oferece autenticação, manter os serviços locais e usar apenas pessoas fictícias.

## 3. Decisões técnicas

A separação do frontend e do QA na raiz atende ao escopo autorizado e preserva os comandos uv. O proxy de mesma origem é candidato a ADR por separar a distribuição web do contrato Python. Compose é opcional. Retirar o painel não exige migração nem alteração de F01. Após perda de conexão, consultar o estado antes de repetir uma escrita.

## 4. Visão de componentes

| Componente | Entrada e responsabilidade | Saída ou falha |
| --- | --- | --- |
| Pedidos em `/#pedidos` | Texto, exemplos, ID e respostas de RH ou gestor | Envelope, pendência ativa e trilha ou mensagem de erro |
| Simuladores em `/#simuladores` | E-mail, cenários de falha e confirmação de reset | Estado por pessoa e retorno da operação |
| Componentes Synapse UI | Campos, ações, foco e mensagens | Interação acessível em telas largas e estreitas |
| Proxy local | Encaminhar somente rotas previstas para destinos configurados | JSON do serviço ou falha de transporte |

## 5. Contratos de interface

| Interação de mesma origem | Entrada | Resposta esperada |
| --- | --- | --- |
| POST /api/pedidos | texto não vazio | 201 com o pedido, 422 para corpo inválido |
| GET /api/pedidos/{id} e GET /api/pedidos/{id}/trilha | ID do pedido | 200 com pedido ou lista de eventos, 404 se ausente |
| POST /api/pedidos/{id}/respostas | pendencia_id atual e resposta com texto ou aprovado booleano | 200 com pedido, 404 para pedido ausente, 409 para pendência vencida, 422 para resposta incompatível |
| GET /simuladores/admin/estado | email na consulta | 200 com conta, times, canais e papéis |
| POST /simuladores/admin/falhas e POST /simuladores/admin/reset | Modos e quantidades por sistema ou restauração confirmada | 200 com configuração ou confirmação do simulador |

## 6. Modelo de dados

A tela começa sem pedido selecionado. A resposta vincula `pedido_id`, `situacao`, `pedido`, `pendencia` e `acessos`. Os recursos aparecem em criados ou revogados. A situação pode ser aguardando_resposta, concluido ou falhou. Apenas a pendência atual aceita resposta. A trilha mostra horário, etapa e detalhe. Consultar outro ID troca o contexto exibido. O simulador informa o estado atual por e-mail, que pode mudar depois do pedido. O reset não apaga sessões SQLite da API.

## 7. Estratégia de testes

Usar `npm --prefix frontend run checks` para verificações locais. As oito jornadas em `tests/e2e/cases/esteira.spec.mjs` exercitam a integração real. O cenário `tests/e2e/cases/complementos.spec.mjs` cobre teclado, seleção de exemplos e restauração com sessão preservada. Complementar com as inspeções de rede do [contrato](contract.md). Guardar capturas e resultados fora do checkout.

| Critério | Teste | Evidência esperada |
| --- | --- | --- |
| F02-AC01 | Alternar exemplos e editar texto livre | Sete textos editáveis, um POST após enviar |
| F02-AC02 | Criar e consultar Carla | Mesmo ID, situação e recursos da API |
| F02-AC03 | Corrigir Rodrigo em duas respostas | Novo ID de pendência e estado vazio até Dados |
| F02-AC04 | Recusar Beatriz e retomar Tiago em X01 | Só Tiago recebe os dois sensíveis |
| F02-AC05 | Conferir trilha e estado de Tiago | Decisão anterior à concessão e papel presente |
| F02-AC06 | Admitir Renata com falhas e desativá-las | Três 503, um 504 e nenhum efeito duplicado |
| F02-AC07 | Desligar Marcos e Priscila em sequência | Revogações corretas mesmo com dois 503 do e-mail |
| F02-AC08 | Aguardar, consultar ID ausente e perder conexão | Espera perceptível, alerta de pedido não encontrado no 404 e nenhuma escrita repetida |
| F02-AC09 | Navegar por teclado em dois tamanhos | Foco e controles visíveis, sem rolagem horizontal a 390 × 844 |
| F02-SEC01 | Inspecionar artefato e destinos de rede | Sem credenciais no cliente nem chamadas diretas ao provedor |
| F02-SEC02 | Cancelar e confirmar restauração | Zero chamadas ao cancelar, uma ao confirmar e sessão preservada |
