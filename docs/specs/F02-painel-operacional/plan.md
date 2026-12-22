# Plano de implementação — F02 Painel operacional

## Dependências

F01 fornece as quatro rotas de pedidos e o histórico persistido. Usar instâncias descartáveis dos simuladores e diretório MCP, configuração do Gemini apenas no backend e navegador Chromium para o QA.

## Passos de implementação

### SI02.1 — Isolar o cliente local

- Tipo: infraestrutura
- Depende de: contratos HTTP da F01 e dos simuladores.
- Ações: separar React e Synapse UI em `frontend/`, configurar os prefixos do proxy e manter a inicialização por uv independente.
- Entregável: `frontend/vite.config.ts`, `frontend/nginx.conf.template`, `frontend/src/api.ts` e a base visual em `frontend/src/styles/globals.css`.
- Testes: compilar o cliente e inspecionar as requisições. Liberar SI02.2 quando o proxy alcançar os dois serviços sem expor credenciais.
- Verificação de saída: Conferir no navegador os prefixos locais e inspecionar o build. Os destinos pertencem ao proxy. Nenhuma chave de modelo deve aparecer nos artefatos.
- Critérios: F02-SEC01.

### SI02.2 — Abrir e completar pedidos

- Tipo: comportamento
- Depende de: SI02.1.
- Ações: oferecer exemplos e texto livre, apresentar o resultado e responder à pendência atual. Exibir espera e falha.
- Entregável: `OrderForm`, `OrderDetail`, `PendingAction` e `useOrder` com seleção editável, ação explícita, bloqueio durante envio e alerta recuperável.
- Testes: enviar Carla e Rodrigo, corrigir o time, conferir o alerta de pedido não encontrado no 404 e simular queda de conexão. Conferir que enviar duas vezes durante a espera não repete o POST.
- Verificação de saída: Conferir o texto efetivamente enviado na rede. Comparar o ID após consulta e os identificadores sucessivos das perguntas de Rodrigo. Exigir que a falha de rede não dispare nova escrita.
- Critérios: F02-AC01, F02-AC02, F02-AC03, F02-AC08.

### SI02.3 — Conferir decisões e efeitos

- Tipo: comportamento
- Depende de: SI02.2.
- Ações: consultar pelo ID, retomar a decisão, exibir a trilha e consultar o estado por e-mail.
- Entregável: `AccessList`, `AuditTrail` e `AccountSearch`. Manter separados os recursos do pedido, os eventos e a fotografia atual da conta.
- Testes: recusar Beatriz e aprovar Tiago após reinício. Comparar a tela com o verificador e a trilha.
- Verificação de saída: Executar X01 com a API e o diretório reais. Reconsultar Tiago após reinício, decidir uma vez e conferir a ordem dos eventos e o efeito nos dois sistemas sensíveis.
- Critérios: F02-AC04, F02-AC05.

### SI02.4 — Exercitar o laboratório pelo navegador

- Tipo: comportamento
- Depende de: SI02.3.
- Ações: oferecer falhas e restauração confirmada. Integrar as oito jornadas Playwright na raiz e um cenário complementar de teclado e restauração. Revisar a navegação acessível.
- Entregável: `Simulators`, diálogo de restauração e as suítes `tests/e2e/cases/esteira.spec.mjs` e `tests/e2e/cases/complementos.spec.mjs`.
- Testes: conferir Renata, Marcos e Priscila sob falhas, cancelar e confirmar o reset em instância exclusiva e operar com teclado nos dois tamanhos de tela e medir a largura do documento em 390 × 844.
- Verificação de saída: Conferir as nove jornadas em ordem, os erros injetados, o estado por pessoa e o percurso de foco. Após restaurar, comparar o histórico anterior por leitura e abrir novo pedido para exercitar outra escrita.
- Critérios: F02-AC06, F02-AC07, F02-AC09, F02-SEC02.
