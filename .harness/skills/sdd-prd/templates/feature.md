# F01 — {{nome}}

Domínio: {{domínio}} | Onda: 1 | Prioridade: 1

Requisitos não funcionais relacionados: {{NFR01 ou none}}

## Descrição

{{necessidade que a funcionalidade resolve, quem se beneficia e qual resultado espera}}

## Capacidades

{{operações e regras de negócio que a funcionalidade oferece}}

- Depende de: {{IDs e contratos de entrada ou nenhuma dependência, com justificativa}}
- Fornece: {{resultado observável e consumidores quando existirem}}

## Comportamento esperado

- **Dado** {{estado inicial e ator}}
- **Quando** {{evento, ação ou condição}}
- **Então** {{efeito observável}}

{{repita por resultado distinto, incluindo recusa e conflito quando aplicáveis}}

## Critérios de aceite

| ID | Condição | Resultado esperado | Como verificar |
| --- | --- | --- | --- |
| F01-AC01 | {{estado e evento}} | {{efeito observável}} | {{procedimento e evidência}} |

## Segurança

| ID | Dimensão | Critério | Como verificar |
| --- | --- | --- | --- |
| F01-SEC01 | {{fronteira relevante}} | {{garantia ou controle}} | {{prova negativa ou evidência}} |

{{quando não houver superfície relevante, substitua a tabela por uma justificativa explícita}}

## Fora do escopo

{{comportamentos deliberadamente excluídos e motivo}}

## Tratamento de erros

| Falha | Resultado observável | Estado e recovery |
| --- | --- | --- |
| {{falha plausível}} | {{resposta e informação divulgada}} | {{estado após a falha e recuperação}} |
