# Plano de implementação — F02 Painel operacional

## Dependências

F01 fornece as quatro rotas de pedidos e o histórico persistido. Usar instâncias descartáveis dos simuladores e diretório MCP, configuração do Gemini apenas no backend e navegador Chromium para o QA.

## Passos de implementação

### SI02.1 — Isolar o cliente local

- Tipo: infraestrutura
- Depende de: contratos HTTP da F01 e dos simuladores.
- Ações: separar React e Synapse UI em `frontend/`, configurar os prefixos do proxy e manter a inicialização por uv independente.
- Testes: compilar o cliente e inspecionar as requisições. Liberar SI02.2 quando o proxy alcançar os dois serviços sem expor credenciais.
- Critérios: F02-SEC01.

### SI02.2 — Abrir e completar pedidos

- Tipo: comportamento
- Depende de: SI02.1.
- Ações: oferecer exemplos e texto livre, apresentar o resultado e responder à pendência atual. Exibir espera e falha.
- Testes: enviar Carla e Rodrigo, corrigir o time, conferir o alerta de pedido não encontrado no 404 e simular queda de conexão. Conferir que enviar duas vezes durante a espera não repete o POST.
- Critérios: F02-AC01, F02-AC02, F02-AC03, F02-AC08.

### SI02.3 — Conferir decisões e efeitos

- Tipo: comportamento
- Depende de: SI02.2.
- Ações: consultar pelo ID, retomar a decisão, exibir a trilha e consultar o estado por e-mail.
- Testes: recusar Beatriz e aprovar Tiago após reinício. Comparar a tela com o verificador e a trilha.
- Critérios: F02-AC04, F02-AC05.

### SI02.4 — Exercitar o laboratório pelo navegador

- Tipo: comportamento
- Depende de: SI02.3.
- Ações: oferecer falhas e restauração confirmada. Integrar as oito jornadas Playwright na raiz e um cenário complementar de teclado e restauração. Revisar a navegação acessível.
- Testes: conferir Renata, Marcos e Priscila sob falhas, cancelar e confirmar o reset em instância exclusiva e operar com teclado nos dois tamanhos de tela e medir a largura do documento em 390 × 844.
- Critérios: F02-AC06, F02-AC07, F02-AC09, F02-SEC02.
