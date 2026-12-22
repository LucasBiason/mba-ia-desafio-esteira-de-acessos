# Templates de serviço FastAPI

Use estes arquivos quando a stack confirmada for Python/FastAPI com SQLAlchemy 2. Eles implementam um cadastro administrativo mínimo com código único e nome, para adaptar ao modelo e às permissões definidos na spec. Não geram um serviço de autenticação nem uma biblioteca compartilhada.

## Dependência confirmada

O contrato foi validado com `microservice-toolkit` 0.1.0, Python 3.12 ou superior e sua API pública `create_app`, `Database`, `Base`, `Repository`, `RequestSchema` e `error`. A spec deve indicar de onde obter o pacote: wheel, fonte local ou registro privado confirmado. Não presuma que o nome existe em um registro público. Inclua a dependência e o driver SQLAlchemy acordado no manifesto/lock do projeto consumidor; não copie os módulos internos do toolkit para cada serviço.

O toolkit fornece fábrica em `setup_api.py`, ciclo de vida em `configuration/`, ORM em `database/`, `models/` e `repository/`, middlewares em `middleware/` e health em `routers/health_router.py`. Os imports do template usam sua API pública raiz, preservando essa separação.

A spec também define o servidor ASGI, sua dependência e o comando de execução; eles pertencem à aplicação consumidora. O toolkit não instala `uvicorn`. Quando esse servidor estiver declarado e instalado no ambiente do projeto, um comando de desenvolvimento é `python -m uvicorn <pacote-do-serviço>.main:app --host 127.0.0.1 --port <porta-local>`. Confirme o módulo, a porta e o modo no contrato operacional; não anuncie um comando cujo executável ou pacote esteja ausente.

## Materialização

A origem é `../templates/service/`, relativa a este documento. Para cada arquivo, remova apenas a extensão final `.tpl`, substitua os tokens no caminho e no conteúdo e escreva dentro do pacote Python escolhido para o serviço. Crie `__init__.py` nas pastas Python, se o projeto usar pacotes regulares. Nunca sobrescreva uma implementação existente sem comparar seu contrato e preservar alterações locais.

| Token | Exemplo | Uso |
| --- | --- | --- |
| `__RESOURCE__` | `item` | Nome em snake_case usado nos módulos |
| `__RESOURCE_CLASS__` | `Item` | Nome da entidade em PascalCase |
| `__RESOURCE_PLURAL__` | `items` | Tabela, tag e prefixo HTTP |
| `__RESOURCE_UPPER__` | `ITEM` | Prefixo estável dos códigos de erro |
| `__SERVICE_NAME__` | `catalog` | Identificador do serviço para logs e health |
| `__SERVICE_TITLE__` | `Catálogo` | Título público do OpenAPI |
| `__IDENTITY_IMPORT__` | `from project_toolkit.auth import verify_identity` | Import real do verificador fornecido pelo projeto |

Os nomes devem ser identificadores válidos; o título não deve conter aspas ou quebras de linha sem escape. Recuse a geração final se qualquer token permanecer. O verificador recebe o bearer token e devolve um `dict` de identidade autenticada, síncrona ou assincronamente. Recusa de credencial deve usar erro 401; falha da dependência de identidade deve usar 503. O middleware disponibiliza o resultado em `request.state.user`.

O exemplo de autorização espera `user['role'] == 'admin'`. Substitua essa regra pelo contrato de identidade e permissões do produto. Nunca gere um verificador que aceite qualquer token; um adaptador sintético é permitido apenas nos testes isolados. Claims, tipos e clientes específicos pertencem à biblioteca do projeto, não ao toolkit genérico.

## Arquivos e fluxo

```text
<pacote-do-serviço>/
  main.py                     # composição: toolkit, verificador e router
  parameters.py               # nomes de configuração e provedor lazy da URL
  bootstrap.py                # preparação explícita para serviço novo
  routers/<recurso>_router.py
  controllers/<recurso>_controller.py
  validators/<recurso>_validator.py
  repositories/<recurso>_repository.py
  models/<recurso>.py
  schemas/<recurso>_create.py
  schemas/<recurso>_update.py
  schemas/<recurso>_read.py
  serializers/<recurso>_serializer.py
```

O controller autoriza antes de abrir a transação e serializa dentro dela. O repository herda o contexto transacional do toolkit: `add` e `flush` não fazem commit; a saída do `with` confirma ou desfaz a unidade. A constraint de código único protege a corrida entre validação e gravação. O mapeamento de conflito reconhece a constraint nomeada no PostgreSQL e a unicidade SQLite deste modelo; outros drivers e novas constraints exigem tradução específica, sem converter toda falha de integridade em duplicidade.

O CRUD de exemplo expõe POST/listagem/consulta/PUT/DELETE em `/<plural>`, com DTOs explícitos e retorno 204 na exclusão. PUT exige os dois campos. Listagem limitada, paginação, exclusão lógica e controle de versão devem ser especificados quando exigidos pelo produto; não são funcionalidades implícitas deste template.

## Configuração e preparação

`DATABASE_URL` é consumida apenas ao usar a engine; importar `main` e consultar `/health` não abre o banco. `REQUIRED_SECRETS` contém nomes separados por vírgula, nunca seus valores. O toolkit valida essas variáveis no seu lifespan. Para um projeto com nomes fixos de secrets obrigatórios, declare a lista explicitamente em `parameters.py`; não deixe uma lista vazia dispensar requisitos da spec.

Execute `python -m <pacote-do-serviço>.bootstrap` como job separado antes do servidor. `create_all` é apenas a preparação idempotente de tabelas deste serviço novo: não implementa atualização de schema nem substitui o plano de migração de um projeto existente. Cargas de dados e comandos operacionais pertencem às áreas acordadas do consumidor. Não crie SQL de alteração legado, carga, preparação ou lifespan duplicado em `main.py`.

`/health` é registrado exclusivamente pelo toolkit como liveness. Uma readiness opcional usa `readiness_check` com contrato próprio; não conecte o banco à liveness. Documentação de API é exposta pelo toolkit em `/docs` e `/openapi.json`.

## Verificação aplicável

Materialize um serviço em diretório temporário externo ao repositório e use a versão real do toolkit. Teste 401 sem token, 403 para identidade sem permissão, CRUD autorizado, entradas inválidas/campos extras, 404, duplicidade 409 e rollback após conflito. Reexecute a preparação e confirme preservação dos registros. Verifique os DTOs e o OpenAPI, startup com secret obrigatório ausente, `/health` com banco indisponível e 503 na operação que depende do banco. O teste com SQLite não comprova concorrência/locks PostgreSQL; valide esses casos no driver e banco de destino quando forem critérios da spec.
