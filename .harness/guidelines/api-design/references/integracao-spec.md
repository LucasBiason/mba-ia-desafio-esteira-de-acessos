# Integração com a especificação e o contrato de verificação

A `sdd-spec` descreve a interface da feature na seção 5. Quando a feature expõe ou consome API, ela consulta `.harness/guidelines/api-design/GUIDELINE.md` e as referências aplicáveis ao contrato. A ausência dessa guideline é uma lacuna de contexto que a skill deve indicar.

## Do requisito à interface

A operação nasce de uma capacidade do PRD. A spec explicita método, endereço, autenticação e tabelas de entrada, sucesso e erro. As convenções mais detalhadas ficam nas referências da guideline, lidas somente quando a operação exige paginação, filtros, autorização, limites ou estratégia de evolução.

Registre o identificador do critério junto ao comportamento correspondente. Tipos e exemplos precisam concordar com as regras de validação e os resultados esperados.

## Da interface à verificação

A matriz da seção 7 e, em cerimônia `full`, o contrato de verificação derivam os casos observáveis da seção 5:

- Criação válida produz o resultado e o status declarados.
- Entrada inválida produz o erro por campo e preserva os dados conforme o contrato.
- Recurso ausente ou identidade sem acesso produz a resposta acordada.
- Paginação, filtro e ordenação alteram a coleção de forma verificável.
- Concorrência e repetição preservam os invariantes descritos quando forem aplicáveis.

Uma regra de API nova que afete várias features pode exigir atualizar o design técnico e as specs envolvidas. A fase de decisões arquiteturais de `sdd-design-docs` registra as escolhas estruturais e seus vínculos. A geração de handlers, schemas e middleware pertence à implementação.
