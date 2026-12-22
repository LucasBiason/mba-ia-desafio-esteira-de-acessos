# A piramide como CRITERIO (nao so proporcao)

> Sub-skill de `test-guide`. Carregar ao escolher a camada. Cada camada tem PROPOSITO distinto; usar a
> piramide como regua de auditoria (onde ha teste demais/de menos), nao so como "muitos unit, poucos e2e".

## Camadas e proposito

| Camada          | Testa                                          | Custo/velocidade               | Nao serve para                                      |
| :-------------- | :--------------------------------------------- | :----------------------------- | :-------------------------------------------------- |
| **unit**        | regra pura, isolada (funcao/servico sem I/O)   | barato, rapido, deterministico | provar integracao real (banco/HTTP)                 |
| **integration** | fronteira real: repo+banco, cliente HTTP, fila | medio                          | substituir unit (nao cobre todos os ramos de regra) |
| **e2e**         | fluxo de usuario ponta a ponta (navegacao/API) | caro, lento, mais flaky        | cobrir combinatoria de regra (explode)              |

## Regra central

> **Integracao NAO substitui unit.** Um e2e verde nao prova que a regra de calculo trata o caso negativo —
> so prova que o caminho feliz atravessa. Cada ramo de dominio vive em unit; a fronteira vive em integration;
> o fluxo vive em e2e.

## Uso em auditoria

- Muitos e2e + poucos unit = piramide invertida: lento, flaky e com ramos de regra sem cobertura -> mover
  logica de regra para unit.
- Unit que sobe banco/HTTP = na verdade e integration mal rotulado -> reclassificar (afeta a contagem).
- CRUD coberto em integration E repetido em e2e = duplicacao -> manter na camada de menor custo que prova o risco.

## Heuristica de alocacao

1. O caso e regra pura? -> unit.
2. Depende de I/O real (banco/HTTP/fila) para ter valor? -> integration.
3. E um fluxo do usuario que so faz sentido ponta a ponta? -> e2e (poucos, criticos).
