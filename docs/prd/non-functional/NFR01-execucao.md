# NFR01 — Continuidade e rastreabilidade

Applies to: F01

## Descrição

O mesmo pedido pode parar no RH e depois no gestor. A API local mantém a identidade da pendência e o histórico das decisões entre reinícios. A trilha deve permitir conferir até as chamadas que responderam com erro.

## Critérios de aceite

| ID | Condição | Resultado esperado | Como verificar |
| --- | --- | --- | --- |
| NFR01-AC01 | Reiniciar a API enquanto aguarda uma pessoa | Mesmo pedido, pendência e eventos anteriores | Comparar as consultas de pedido e trilha antes e depois da reinicialização |
| NFR01-AC02 | Provocar indisponibilidade e erro após gravação | Cada tentativa tem horário, recurso e resultado | Comparar as chamadas da trilha com o registro dos simuladores antes de executar o verificador |

## Método de medição

Em um clone local com dados sintéticos, isolar o intervalo de cada pedido no registro, comparar os pares de operação e resultado e conferir a ordem cronológica da trilha. Repetir nas duas modalidades de espera. Qualquer perda de histórico ou segunda aplicação do mesmo efeito reprova o cenário.

### Continuidade durante uma espera

1. Guardar o envelope do pedido e a lista de eventos assim que aparecer a pergunta ao RH ou a aprovação do gestor.
2. Reiniciar apenas a API, mantendo a base de sessões e os dois serviços. Consultar novamente o mesmo ID antes de responder.
3. Comparar o pedido, o ID da pendência e os eventos originais. Após a resposta, exigir que o histórico anterior seja o prefixo da nova trilha. Uma nova pergunta por dado inválido recebe seu próprio ID.

### Conciliação das tentativas

Agrupar as chamadas do pedido por sistema, operação, alvo e resultado, preservando a quantidade de ocorrências. Cruzar os grupos com o registro do simulador em vez de comparar posições entre ramos paralelos. Um erro de transporte sem resposta pode não produzir registro no servidor. Nesse caso, identificar a tentativa pela classe do erro e verificar o efeito por leitura posterior.

O relógio da trilha identifica o instante do evento. Para provar sobreposição entre sistemas, usar os intervalos de início e fim do registro de escritas. Uma restauração apaga esse registro e invalida a comparação entre períodos. Conservar o recorte antes de restaurar os simuladores.
