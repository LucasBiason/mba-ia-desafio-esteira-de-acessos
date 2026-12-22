# Contrato de fundação FastAPI

Aplicável quando o projeto adota `microservice-toolkit`. Confirme a versão no manifesto e a origem autorizada do pacote antes de gerar código. O contrato abaixo foi verificado na API `0.1.0`; não presume que o pacote esteja publicado nem que outra versão seja compatível. Se o runtime estiver ausente, registre a dependência na spec e resolva sua instalação antes de testar. Não substitua a biblioteca ausente por uma implementação inventada.

## Infraestrutura e produto

O toolkit genérico contém apenas infraestrutura. A árvore de referência é:

```text
microservice_toolkit/
  setup_api.py
  auth/{authenticate,tokens}.py
  configuration/{lifespan,secrets}.py
  database/database.py
  models/base_model.py
  repository/base_repository.py
  middleware/{auth,exceptions,logging}_middleware.py
  routers/health_router.py
  openapi/custom_openapi.py
  exceptions/{handlers,policy,diagnostics}.py
  logging/{config,context}.py
  logging/formatters/{http,error}.py
  schemas/{request_schema,health_schema}.py
  services/base_connection_service.py
```

`repository/` é singular na biblioteca; `repositories/` é plural nos serviços de negócio. Não criar módulos antigos como wrappers de compatibilidade. `services/` na biblioteca contém transporte entre serviços; não é uma camada extra de casos de uso. Não adicionar cache, fila ou jobs sem um requisito.

O toolkit do projeto reúne tipos e permissões próprios, políticas e resolução de identidade. O serviço reúne routers, controllers, validators, repositories, models, schemas e serializers. O serializer explícito separa a saída de domínio do transporte; schemas Pydantic definem o contrato público.

## API pública usada pelos templates

| Export de `microservice_toolkit` | Contrato |
| --- | --- |
| `create_app` | Recebe `title`, `service_name`, `verifier` e `protected_paths`. Registra erros, middleware, health e OpenAPI. Pode receber `required_secrets`, `readiness_check` e configuração de ambiente. |
| `Base` | Base declarativa ORM, sem tabelas de produto. Models do serviço herdam dela. |
| `Database` | Recebe provedor de URL e `connect_args` opcional. Engine e conexão são tardios; construir a aplicação não prepara tabelas. |
| `Repository` | Recebe `database` opcional. O contexto `with` abre e encerra uma transação; operações ORM e `flush` não fazem commit individual. |
| `RequestSchema` | Schema de entrada com regras comuns; campos e limites pertencem ao schema da operação. |
| `error` | Recebe status HTTP, código e mensagem pública. Não incluir valores privados nos erros. |
| `ServiceClient` | Recebe catálogo de endpoints e `secret_provider`; chamadas nomeiam serviço, método e caminho. Não duplicar HTTP de infraestrutura nos controllers. |

O `verifier(token)` síncrono ou assíncrono é fornecido pelo projeto e devolve um dicionário de identidade validada. O middleware publica `request.state.user`; os validators autorizam a ação e o recurso. Não inferir papéis de cabeçalhos ou payloads livres. Um adapter sintético só serve aos testes isolados.

`required_secrets` ou a variável `REQUIRED_SECRETS` declara **nomes** das variáveis a validar no lifespan. Não colocar seus valores em templates, specs, mensagens ou provas. Não ler `.env` para descobrir segredos.

## Persistência e operação

O controller coordena o contexto público do repository. O repository controla sessão, commit e rollback; controller, validator, router e serializer não recebem Session/engine. Regras que precisam de leituras e escritas atômicas usam a mesma transação. Traduza conflitos após rollback para um erro público de domínio; uma consulta prévia não substitui a constraint.

`main.py` compõe `create_app` e routers, sem lifespan repetido. `parameters.py` fornece configuração de aplicação. `bootstrap.py` registra os models e prepara o componente por comando explícito, fora do HTTP; criação de tabelas não substitui migrações para bancos existentes. Importar a aplicação, executar `/health` ou iniciar o servidor não pode criar tabelas, importar massas ou migrar dados.

`/health` é liveness e deve responder mesmo quando o banco falha. `/ready` é opcional e só existe se `readiness_check` for fornecido. Quando usado, seu callback verifica as dependências exigidas; nunca o confundir com inicialização. Jobs de preparação e migrations têm comandos próprios e não se passam por repositories de negócio.

## Verificação proporcional à mudança

Na spec, registre versão/origem da biblioteca, arquivos de cada camada, contrato do verificador, recurso protegido e fronteira transacional. No plano, use [os templates](service-templates.md) como base, preenchendo-os com as decisões aprovadas.

Na implementação e avaliação independente, verifique os riscos afetados:

- Rotas reais com sucesso, anônimo `401`, papel recusado `403` e dados inválidos `422`.
- DTO público sem campos internos; conflito de unicidade, rollback e concorrência quando a operação os introduz.
- Preparação explícita repetível sem sobrescrever dados; restart preserva os dados e sessões previstos pelo contrato.
- Banco indisponível: `/health` permanece disponível, operação dependente falha com erro seguro; readiness, se existir, sinaliza a falha.
- Swagger/OpenAPI e imports funcionam com o artefato instalado. Nenhum endpoint de debug expõe configuração.

O checker estrutural é uma verificação parcial. Aprovação de AST, árvore de pastas ou inspeção de código não comprova esses comportamentos. Execute os cenários em ambiente isolado; mantenha provas e pareceres fora do repositório e o aceite humano pendente até a decisão real.
