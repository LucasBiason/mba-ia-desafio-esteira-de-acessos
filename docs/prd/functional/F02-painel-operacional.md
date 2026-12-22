# F02 — Painel operacional

Domínio: Operação local | Onda: 2 | Prioridade: 2

Requisitos não funcionais relacionados: nenhum específico da extensão. A continuidade da sessão pertence à F01. Os requisitos de interação do painel estão nesta funcionalidade.

## Descrição

O operador usa dados fictícios para acompanhar uma admissão ou um desligamento, responder pelo RH ou pelo gestor e conferir o efeito de uma falha. O painel de demonstração é opcional para o exercício da Full Cycle.

## Capacidades

- Depende de: [F01](F01-esteira-de-acessos.md) para abrir, consultar, retomar e auditar pedidos. Os simuladores fornecem o estado e os controles do laboratório.
- Fornece: uma tela de pedidos com exemplos editáveis e uma tela de simulação, com resultados vinculados ao pedido ou à pessoa consultada.

## Comportamento esperado

- **Dado** um texto livre ou exemplo
- **Quando** o operador envia o pedido
- **Então** vê o ID, a situação, os acessos e a próxima ação permitida.
- **Dado** um pedido incompleto
- **Quando** o RH informa um time inexistente
- **Então** surge uma nova pergunta antes de qualquer concessão.
- **Dado** um perfil sensível
- **Quando** o gestor recusa
- **Então** os acessos comuns permanecem. Se aprovar, a trilha registra a decisão antes da concessão.
- **Dado** um simulador local
- **Quando** o operador cancela a restauração
- **Então** os dados permanecem intactos.

## Critérios de aceite

| ID | Condição | Resultado esperado | Como verificar |
| --- | --- | --- | --- |
| F02-AC01 | Escrever livremente ou escolher Carla, Rodrigo, Beatriz, Tiago, Renata, Marcos ou Priscila | Cada exemplo preenche um texto editável. Só o envio abre um pedido | Selecionar os sete exemplos, editar Carla e observar a rede |
| F02-AC02 | Enviar Carla e consultar pelo ID | A situação, o ID e os acessos refletem o pedido real | Comparar a tela com o JSON da criação e da consulta |
| F02-AC03 | Responder Jurídico e depois Dados para Rodrigo | A nova pergunta substitui a anterior sem concessão prematura. Dados conclui o pedido | Conferir os IDs de pendência e o estado por e-mail |
| F02-AC04 | Recusar Beatriz e aprovar Tiago após consultar o ID | A tela mostra Sofia Arantes e os recursos reservados. Só Tiago recebe ambos | Comparar as decisões e os perfis no simulador |
| F02-AC05 | Abrir a trilha de Tiago e consultar o e-mail no simulador | A decisão, as chamadas e o consolidado correspondem ao mesmo pedido e à mesma pessoa | Comparar a ordem dos eventos e o papel liberado |
| F02-AC06 | Aplicar falhas de chat e nuvem para Renata e desativá-las | A admissão conclui com uma entrada por canal e por papel | Conferir as falhas e os efeitos no registro |
| F02-AC07 | Desligar Marcos e depois Priscila com falha de e-mail | As revogações aparecem na tela. Priscila só perde acessos no próprio desligamento | Comparar os dois consolidados antes e depois |
| F02-AC08 | Aguardar resposta, informar ID ausente ou enfrentar erro de rede | A interface sinaliza a espera, bloqueia reenvio concorrente e exibe um alerta de pedido não encontrado para HTTP 404 | Conferir a resposta 404, o alerta e a recuperação após erro de rede |
| F02-AC09 | Operar em tela estreita e larga por teclado | Rótulos, foco e ações ficam visíveis. O pedido em tela móvel cabe na largura da janela sem rolagem horizontal | Percorrer sem mouse e comparar a largura do documento com a janela a 390 × 844 |

## Segurança

| ID | Dimensão | Critério | Como verificar |
| --- | --- | --- | --- |
| F02-SEC01 | Credenciais e origem | O navegador só usa os caminhos locais previstos. A chave do modelo permanece no backend | Conferir requisições, configuração e artefato compilado sem expor valores |
| F02-SEC02 | Restauração | Só uma confirmação explícita restaura os simuladores descartáveis. O histórico de pedidos fica na API | Cancelar e confirmar em ensaio isolado, comparar chamadas e consultar um pedido anterior |

## Fora do escopo

A autenticação e a implantação pública ficam fora da demonstração. A política e a persistência de pedidos permanecem na API. A API continua disponível sem Node, navegador ou Compose.

## Tratamento de erros

| Falha | Resultado observável | Estado e recovery |
| --- | --- | --- |
| ID desconhecido ou entrada inválida | Mensagem de consulta ou validação | Corrigir o campo e tentar de novo |
| Pendência já consumida | Conflito sem nova concessão | Reconsultar pelo ID atual |
| Conexão perdida durante uma escrita | Resultado incerto, sem repetição automática | Conferir o pedido conhecido e o estado antes de repetir |
