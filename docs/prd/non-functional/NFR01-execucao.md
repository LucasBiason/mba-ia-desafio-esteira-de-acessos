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
