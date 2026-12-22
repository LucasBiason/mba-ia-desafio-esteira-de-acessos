# Worth vs not-worth — o que merece teste

> Sub-skill de `test-guide`. Carregar no WRITING passo 1 e no AUDIT fase 2. Criterio de VALOR, stack-agnostico
> (Modulo 06 Secao 05). Regra-mae: quantidade != cobertura; teste que nao pode falhar por um bug real e ruido.

## WORTH (testar — tem risco de dominio)

| Categoria                            | Exemplos                                                                                           |
| :----------------------------------- | :------------------------------------------------------------------------------------------------- |
| Branching / regra de dominio         | calculo de preco/desconto, maquina de estados, validacao de negocio, derivacoes (handle do e-mail) |
| Fronteiras de seguranca              | authn/authz, rate-limit, sanitizacao de input, escopo/ownership, geracao/validacao de token        |
| Integridade / transformacao de dados | mapeamento DTO<->entidade, serializacao, migracao de dados, arredondamento monetario               |
| Tratamento de erro + fluxos criticos | sad paths, rollback, timeout/retry, idempotencia, erro parcial de operacao composta                |
| Concorrencia                         | 2 requisicoes simultaneas, race na chave unica, lock, fila                                         |

## NOT-WORTH (nao testar — sem risco proprio)

| Categoria                              | Por que                                                           |
| :------------------------------------- | :---------------------------------------------------------------- |
| Comportamento de framework/lib         | ja testado pelo mantenedor (ex.: o ORM persiste; o router roteia) |
| Getters/setters, DTO passthrough       | sem logica; assertion redundante                                  |
| Render smoke ("componente monta")      | nao verifica comportamento; falso positivo de cobertura           |
| CRUD trivial ja coberto por integracao | duplicar o mesmo caminho em outra camada infla sem proteger       |
| Assertions redundantes                 | reafirmar o que outro teste ja garante                            |

## Zona cinzenta (decidir por risco)

- Validacao de schema (class-validator/pydantic): worth se ha regra propria; not-worth se e so "campo obrigatorio" do framework.
- Mapper simples: not-worth; mapper com transformacao/condicional: worth.

## Regra de decisao (1 linha)

> "Se um bug real neste ponto passaria sem quebrar nenhum teste, ele e worth. Se nenhum bug plausivel o faria
> falhar (ou so o framework falharia), e not-worth."
