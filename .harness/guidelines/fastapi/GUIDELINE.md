---
name: guideline-fastapi
stack: fastapi
tipo: guideline
version: 2.1.0
risk_tier: high
---

# Guideline FastAPI — serviços por domínio e camadas

Aplicar aos serviços FastAPI dos projetos do Lucas. Este é o padrão de implementação acordado para novas funcionalidades e refatorações. Preserve contratos existentes e migre os dados com transações antes de substituir componentes.

## Fluxo obrigatório

Request → middleware de autenticação → router/view → controller → validators → repository ORM → serializer → router/response.

| Camada | Responsabilidade | Limites |
| --- | --- | --- |
| Middleware | Resolver e verificar a identidade; disponibilizar o contexto autenticado | Não concede autorização de negócio por inferência do payload |
| Router/view | Receber parâmetros de caminho, query, corpo e contexto autenticado; chamar o controller; formar a resposta HTTP | Não consulta banco, não instancia ORM, não contém regra de negócio |
| Controller | Coordenar o caso de uso, chamar seus validators, montar o objeto e chamar o repository; serializar a saída | Não contém SQL nem acessa Session/engine |
| Validators | Validar campos, permissão por ação, vínculo, existência, invariantes e possibilidade da alteração | Não escreve no banco; consultas necessárias usam repositories ou clientes de serviço |
| Repository | Consultar e persistir modelos com ORM, controlar sessão/transação e constraints | Escritas somente pelo ORM; SQL textual só para SELECT que tenha necessidade demonstrada |
| Model | Definir estrutura persistida, relações e constraints | Não representa payload HTTP nem concede permissão |
| Serializer | Transformar explicitamente o objeto retornado em DTO de saída | Não consulta banco nem aplica decisão de negócio |
| Schema de entrada | Validar formato, tipo e limites básicos com Pydantic | Complementa os validators do caso de uso; não substitui autorização |

Pydantic rejeita entradas malformadas antes do controller. Validators preservam as regras específicas do processo. Uma constraint de banco é a última proteção de integridade e continua necessária após a validação, especialmente sob concorrência.

## Estrutura de um serviço

~~~text
services/apartments/
  main.py
  routers/apartment_router.py
  controllers/apartment_controller.py
  validators/apartment_validator.py
  repositories/apartment_repository.py
  models/apartment.py
  schemas/apartment_create.py
  schemas/apartment_update.py
  schemas/apartment_read.py
  serializers/apartment_serializer.py
  tests/
~~~

Uma classe por arquivo. main.py apenas compõe a aplicação com create_app e monta routers. O toolkit fornece o lifespan e valida os nomes declarados em REQUIRED_SECRETS; não repetir esse código em cada serviço. Arquivos de composição não acumulam endpoints, preparação de banco, SQL, validação ou serialização. Reutilize uma estrutura já existente somente se as responsabilidades permanecerem claras.

Separe serviços pelas capacidades e domínios acordados no PRD. Usuários, autenticação, apartamentos, agenda, visitas, configurações e áreas comuns são serviços distintos quando esse recorte é solicitado. Uma pasta genérica domain não substitui os serviços identificados.

## Exemplo de responsabilidade

No cadastro de apartamento, a router encaminha o schema e a identidade. ApartmentController.create chama ApartmentValidator.validate_create, que verifica o papel administrativo e os dados. A conta do responsável é conferida por contrato do serviço de usuários. O controller monta o objeto Apartment e entrega ao ApartmentRepository.create. Após flush, ApartmentSerializer produz o DTO público. O controller devolve esse DTO à router.

Conflito de unicidade concorrente é resolvido pela constraint e traduzido para o erro de domínio. O fluxo não passa a permitir gravação inválida porque uma validação prévia teve sucesso.

## Persistência e transações

- Adote SQLAlchemy 2 ou outro ORM explicitamente acordado. INSERT, UPDATE e DELETE textuais de aplicação são proibidos. Escritas em lote também usam os recursos ORM.
- Queries ORM são o padrão. SELECT textual é permitido somente quando houver necessidade concreta de consulta complexa, com parâmetros e motivo documentado na spec.
- DDL de migração é um caso distinto de CRUD. Mantenha migrações existentes e compatibilidade com dados anteriores. Transformações de dados novas devem usar ORM.
- A transação abrange validação de estado concorrente, gravação e flush. Toda falha deve fazer rollback. O repository ou unidade transacional de infraestrutura fornece o ciclo de vida.
- Não exponha Session, connection ou engine à router, ao serializer ou ao validator. Validators consultam métodos de repository.
- Faça lock e constraints na fronteira que protege a regra. Verificar antes de gravar não garante exclusividade.

## Toolkit e composição

A biblioteca compartilhada oferece criação de FastAPI, middleware de identidade, logs estruturados, erros seguros e /health. /health verifica somente atividade, sem banco, autenticação remota ou preparação de dados. Quando o contrato exigir prontidão, forneça readiness_check para /ready separado. Routers de negócio não reimplementam essas rotas.

Antes de especificar ou implementar a fundação, consulte [o contrato do toolkit](references/toolkit-contract.md) e [os templates de serviço](references/service-templates.md). Confirme o pacote, a versão e a origem disponíveis no projeto; os templates não incluem o runtime compartilhado nem presumem publicação em um registry. Para um serviço existente, adapte somente o necessário, preservando contratos e dados.

A infraestrutura genérica pertence ao microservice-toolkit. Tipos, permissões, resolução de identidade e clientes específicos pertencem ao toolkit do projeto ou ao serviço responsável. A aplicação consome os exports públicos; não cria wrappers dos módulos removidos nem duplica Base, Database, Repository ou middleware. Configuração do serviço fica em parameters.py. Preparação inicial é um bootstrap.py explícito por componente, executado fora do servidor HTTP.

Swagger em /docs e OpenAPI em /openapi.json devem estar disponíveis em cada serviço. Documente título, versão, tags, operação, request, response_model, autenticação bearer e respostas de erro. Rotas internas documentam o header de serviço. A documentação não pode incluir segredos nem payloads privados reais.

O gateway pode preservar rotas existentes ao encaminhar para os novos serviços. Portas e redes devem permitir verificar saúde e documentação de cada serviço sem contornar as permissões de negócio.

## Erros, logs e identidade

- Use o contrato padronizado do toolkit. Diferencie 401, 403, 404, 409, 422 e indisponibilidade.
- A saída contém apenas campos do serializer/response_model. Hashes, credenciais e estado interno não são serializados.
- Não registre headers, tokens, senhas, query strings ou corpos de requisições. Registre serviço, rota parametrizada, status, duração e correlação.
- O cliente não define sua identidade ou papel no corpo. Middleware autentica; validator autoriza ação e recurso.
- APIs síncronas bloqueantes usam def ou threadpool. async def exige I/O assíncrono real.

## Exigências na sdd-spec

A spec FastAPI identifica o serviço e, por caso de uso, router, controller, validator, repository, model, serializer e schema de saída. Inclua transação, locks, constraints, erros e contrato entre serviços. A matriz de teste cobre as recusas e os efeitos no banco.

A revisão deve rejeitar specs que apenas listem pastas sem atribuir responsabilidades. Não aceite endpoints completos ou SQL em main.py/app.py como implementação da arquitetura.

## Verificação de implementação

- Rotas finas chamam controllers e expõem contratos tipados.
- Controllers coordenam validators, repository e serializer.
- Validators concentram permissão e regras da operação e não gravam.
- Repository é o único acesso ao banco e todas as escritas são ORM.
- Um arquivo define uma classe principal.
- Cada serviço tem /health do toolkit e Swagger utilizável.
- Testes dentro do serviço cobrem sucesso, entradas inválidas, acesso indevido, conflitos, rollback e reinício relevantes.
- A migração preserva identidades e históricos existentes.

## Gate estrutural executável

Execute python3 .harness/guidelines/fastapi/scripts/check_layers.py CAMINHO_DOS_SERVICOS. O verificador rejeita múltiplas classes por arquivo, persistência nas camadas indevidas, DML textual, health reimplementado e documentação desabilitada. Sua saída é de terminal. O gate não comprova sozinho o fluxo semântico, a autorização ou a correção transacional.

## Operação e containers dos projetos do Lucas

- Makefile é a interface de operação, com help e comandos explícitos para setup, config, build, up, stop, down, ps, logs e testes. Seleção de ambiente deve ser validada e os erros devem propagar status não zero.
- Reserve scripts/ na raiz aos portões operacionais gerenciados do MiniBrain. Não adicione scripts de aplicação nessa pasta: preparação de ambiente pertence a configs; importadores e massas sintéticas pertencem a dados; testes ficam na aplicação. Não substituir scripts por lógica de negócio dentro do Makefile.
- Dockerfile separa desenvolvimento e produção por arquivos ou estágios nomeados. Instale dependências antes de copiar código para aproveitar cache; use lockfile, usuário sem privilégios e biblioteca compartilhada explícita.
- Entrypoint implementa uma CLI curta (dev/runserver, prod e test quando suportado), falha em comandos desconhecidos e usa exec para entregar sinais ao processo. Aplicação ASGI, porta e workers são configuráveis. Migração exige um comando próprio somente quando o projeto implementa esse contrato; não anunciar comandos inexistentes.
- Compose base e override de desenvolvimento devem explicitar contexto de build, comando, env, volumes, dependências saudáveis e healthchecks. Desenvolvimento pode montar código e habilitar reload; produção usa código da imagem e não usa reload.
- Preserve nomes de projeto, volumes e credenciais existentes nas refatorações. down não remove volumes; config valida sem imprimir valores sensíveis. Credenciais locais são geradas sem sobrescrita e nunca embutidas em imagens ou manifests.
- Ao usar um sistema de referência, extraia convenções de organização e operação. Não transplante código corporativo, credenciais, hosts ou peculiaridades de implantação. Não replique comandos frágeis com eval, permissões amplas ou dependências desnecessárias.
- A spec documenta os comandos realmente disponíveis e verifica build dos dois modos, CLI do entrypoint, prontidão, documentação e comportamento das APIs após recriação.
