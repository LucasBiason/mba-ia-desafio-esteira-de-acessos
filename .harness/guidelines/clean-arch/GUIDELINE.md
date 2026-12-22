---
name: clean-arch
stack: Clean Architecture / camadas
tipo: guideline
based_on: Clean Architecture (dependency rule + ports/adapters) + Context7
---

# Guideline tecnico: Clean Architecture / camadas

## Convenção de implementação FastAPI do Lucas

Em APIs FastAPI, aplique o fluxo da guideline FastAPI: router/view → controller → validators → repository ORM → serializer. Router é o adaptador HTTP; controller coordena o caso de uso; validators concentram permissão e invariantes; repository realiza a persistência. Models ORM representam a infraestrutura persistida e não substituem entidades puras quando estas forem necessárias ao domínio. Não introduza uma camada service adicional só para renomear o controller, nem leve regras ou banco para a router. A separação de serviços segue os domínios aprovados no PRD.


How-to tecnico consumido por implement-feature e evaluate para escrever e validar
codigo em camadas com regra de dependencia. Nao e teoria: sao convencoes acionaveis,
padroes com codigo idiomatico, anti-padroes e checklist de aceite.

---

## 1. Visao geral / Quando aplicar

### O que e

Arquitetura em camadas concentricas onde a regra de dependencia manda: o codigo-fonte
so pode apontar para dentro. As camadas externas (frameworks, banco, HTTP, filas)
dependem das internas (casos de uso, dominio); nunca o contrario. O dominio nao sabe
que existe banco, web ou qualquer detalhe tecnico.

Fluxo de dependencia (estritamente para dentro):

```text
  [ Entry points ]      [ Driven adapters ]
   (web, cli, fila)      (db, http, cache)
         |                      |
         v                      v
     [ Casos de uso / application ]
                 |
                 v
          [ Dominio / model ]  <- nao depende de ninguem
```

Camadas canonicas:

| Camada           | Papel                                                            | Depende de             |
| ---------------- | ---------------------------------------------------------------- | ---------------------- |
| Dominio (model)  | Entidades, value objects, regras de negocio, PORTAS (interfaces) | nada                   |
| Casos de uso     | Orquestra o fluxo de negocio; usa portas; nao conhece detalhe    | Dominio                |
| Adapters         | Implementam as portas: entry-points (drivers) e driven-adapters  | Casos de uso / Dominio |
| Composition root | Monta o grafo de objetos e injeta as implementacoes concretas    | Todas                  |

### Quando aplicar

- Regra de negocio com valor/complexidade que justifica isolar do framework.
- Necessidade de trocar detalhes (banco, provedor HTTP, fila) sem tocar no dominio.
- Testabilidade da regra em isolamento, sem subir infra.
- Vida longa do sistema; multiplos pontos de entrada (web + cli + worker).

### Quando NAO aplicar

- CRUD trivial ou script pontual: as camadas viram cerimonia sem retorno.
- Prototipo descartavel. Comece simples; extraia camadas quando a dor aparecer.

---

## 2. Convencoes

### Estrutura de pastas (agnostico de linguagem)

```text
src/
  domain/                # camada interna: NAO importa nada de fora
    model/               # entidades, value objects, erros de dominio
    ports/               # interfaces (contratos) que o dominio/uso exige
  application/           # casos de uso; orquestra portas
    usecases/
  infrastructure/        # detalhes concretos
    entry_points/        # drivers: http, cli, consumer de fila
    driven_adapters/     # driven: repos de db, clientes http, cache
    config/              # wiring especifico de framework
  main.py | main.ts      # COMPOSITION ROOT (ponto de partida / assembly)
```

### Nomenclatura

- Porta = interface no dominio, nomeada pela CAPACIDADE, nao pela tecnologia:
  `UserRepository`, `PaymentGateway`, `NotificationSender`. Nunca `PostgresUserRepo`
  na porta; o `Postgres...` e o NOME DO ADAPTER.
- Caso de uso = verbo + substantivo: `CreateOrder`, `RegisterUser`. Um caso de uso
  por arquivo, uma responsabilidade.
- Adapter = tecnologia + porta: `SqlAlchemyUserRepository`, `HttpPaymentGateway`.
- Entry point = intencao + transporte: `CreateOrderHttpController`, `OrderKafkaConsumer`.

### Regras de dependencia (as duas leis)

1. Codigo de camada interna NUNCA importa de camada externa. `domain/` e
   `application/` nao importam de `infrastructure/`.
2. Toda dependencia que cruza para fora e invertida via PORTA: o caso de uso depende
   da interface (porta), o adapter concreto implementa a interface. A seta de codigo
   aponta para dentro mesmo quando o dado flui para fora.

### O que vive em cada camada

- Dominio: regra pura, sem I/O, sem `import` de ORM, HTTP client, framework web,
  logger de framework, variavel de ambiente. So tipos da linguagem e outros modulos
  do dominio.
- Casos de uso: sequencia da regra de negocio; recebe portas por construtor; retorna
  tipos de dominio ou DTOs de aplicacao. Sem SQL, sem `Request/Response` de framework.
- Adapters: traduzem entre o mundo externo e as portas. Aqui vive SQL, JSON,
  serializacao, mapeamento de erro tecnico para erro de dominio.
- Composition root: unico lugar que conhece TODAS as camadas e faz `new`/instancia
  concreta.

---

## 3. Padroes (com codigo curto e idiomatico)

> Codigo aqui e permitido e desejado (guideline != spec). Exemplos em Python e
> TypeScript, aplicaveis ao espirito em qualquer linguagem OO/tipada.

### 3.1 Dominio nao importa infra (regra pura)

```python
# domain/model/order.py  -- SEM import de ORM, HTTP, framework
from dataclasses import dataclass, field

class DomainError(Exception):
    ...

@dataclass
class Order:
    id: str
    items: list["OrderItem"] = field(default_factory=list)

    def total(self) -> int:
        return sum(i.subtotal() for i in self.items)

    def add_item(self, item: "OrderItem") -> None:
        if item.quantity <= 0:
            raise DomainError("quantity must be positive")  # regra de negocio pura
        self.items.append(item)
```

O dominio expressa invariantes com seus proprios erros. Nada de `sqlalchemy`,
`fastapi`, `requests` neste arquivo.

### 3.2 Porta no dominio, adapter na infra (dependency inversion)

```python
# domain/ports/user_repository.py  -- a PORTA (contrato) vive na camada interna
from typing import Protocol
from domain.model.user import User

class UserRepository(Protocol):
    def get(self, user_id: str) -> User | None: ...
    def save(self, user: User) -> None: ...
```

```python
# infrastructure/driven_adapters/sqlalchemy_user_repository.py  -- o ADAPTER concreto
from domain.ports.user_repository import UserRepository
from domain.model.user import User

class SqlAlchemyUserRepository(UserRepository):  # implementa a porta
    def __init__(self, session):
        self._session = session

    def get(self, user_id: str) -> User | None:
        row = self._session.query(UserRow).get(user_id)
        return _to_domain(row) if row else None   # traduz row -> dominio

    def save(self, user: User) -> None:
        self._session.merge(_to_row(user))
```

A seta de import vai de `infrastructure` para `domain`. O dominio nunca importa o
adapter.

### 3.3 Caso de uso depende so de portas

```python
# application/usecases/register_user.py
from domain.ports.user_repository import UserRepository
from domain.ports.notification_sender import NotificationSender
from domain.model.user import User

class RegisterUser:
    def __init__(self, users: UserRepository, notifier: NotificationSender):
        self._users = users          # recebe PORTAS por construtor
        self._notifier = notifier

    def execute(self, email: str) -> User:
        if self._users.get(email):
            raise DomainError("user already exists")
        user = User.new(email)
        self._users.save(user)
        self._notifier.send(user, template="welcome")
        return user
```

O caso de uso e testavel sem banco: injeta-se um fake de `UserRepository`.

### 3.4 Entry point (driver) fino: so traduz transporte

```typescript
// infrastructure/entry_points/register_user_controller.ts
import { RegisterUser } from "../../application/usecases/register_user";

export class RegisterUserController {
  constructor(private readonly useCase: RegisterUser) {}

  async handle(req: HttpRequest): Promise<HttpResponse> {
    try {
      const user = await this.useCase.execute(req.body.email); // delega
      return { status: 201, body: { id: user.id } }; // traduz saida
    } catch (e) {
      if (e instanceof DomainError)
        return { status: 422, body: { error: e.message } };
      throw e;
    }
  }
}
```

O controller NAO tem regra de negocio: extrai input, chama caso de uso, mapeia erro
de dominio para status HTTP.

### 3.5 Composition root: unico ponto de wiring

```python
# main.py  -- COMPOSITION ROOT: monta o grafo, injeta concretos
from infrastructure.config.db import make_session
from infrastructure.driven_adapters.sqlalchemy_user_repository import SqlAlchemyUserRepository
from infrastructure.driven_adapters.smtp_notification_sender import SmtpNotificationSender
from application.usecases.register_user import RegisterUser
from infrastructure.entry_points.register_user_controller import RegisterUserController

def build_app():
    session = make_session()
    users = SqlAlchemyUserRepository(session)      # escolhe a implementacao aqui
    notifier = SmtpNotificationSender()
    register_user = RegisterUser(users, notifier)  # injeta portas -> caso de uso
    return RegisterUserController(register_user)   # e no entry point
```

Trocar Postgres por outro banco = trocar UMA linha no composition root. Nenhum caso de
uso ou dominio muda. Este e o unico modulo com `main`/bootstrap.

---

## 4. Anti-padroes (rejeitar em review)

| Anti-padrao                                                 | Por que quebra                                        | Correcao                                             |
| ----------------------------------------------------------- | ----------------------------------------------------- | ---------------------------------------------------- |
| `import sqlalchemy` no dominio                              | Amarra regra ao detalhe; viola a regra de dependencia | Mover I/O para adapter; dominio so tipos puros       |
| Caso de uso instancia adapter (`new Repo()`)                | Inverte a seta; caso de uso vira dependente de infra  | Receber a porta por construtor; wiring so no root    |
| Porta com nome de tecnologia (`PostgresRepo` na interface)  | Vaza detalhe para a camada interna                    | Nomear a porta pela capacidade (`UserRepository`)    |
| Entidade de ORM usada como entidade de dominio              | Framework invade o nucleo; migrations mudam regra     | Modelo de dominio proprio + mapeamento no adapter    |
| Controller com regra de negocio (`if`s de calculo)          | Regra fora do nucleo, nao testavel, duplicada         | Mover para caso de uso/dominio; controller so traduz |
| DTO de framework (`Request`) atravessa ate o dominio        | Acopla dominio ao transporte                          | Converter no entry point para tipo de aplicacao      |
| Wiring espalhado (adapters instanciados em varios arquivos) | Sem composition root; grafo imprevisivel              | Centralizar montagem em um unico root                |
| Dominio depende de `os.environ`/config                      | Regra le ambiente; nao determinista, nao testavel     | Config resolvida no root e passada como valor/porta  |
| Import ciclico entre camadas                                | Sinal de camada mal separada                          | Extrair porta; inverter a dependencia                |

---

## 5. Testes

- Dominio: teste unitario puro, SEM mock, SEM I/O. Exercita invariantes e erros de
  dominio direto na entidade/value object.
- Casos de uso: teste unitario com FAKES/stubs das portas (nao adapters reais).
  Verifica orquestracao (chamou save, chamou notifier, propagou erro).
- Adapters: teste de integracao contra a tecnologia real (db em container, http mock
  server). Valida traducao externo <-> dominio e mapeamento de erro tecnico.
- Entry points: teste que garante traducao transporte <-> caso de uso e mapeamento de
  erro de dominio para o codigo de status/protocolo.
- Composition root: teste de fumaca que sobe o grafo e resolve as dependencias.

Regra de ouro: se para testar uma regra de negocio voce precisa subir banco ou
framework, a regra esta na camada errada.

```python
# application/usecases/test_register_user.py  -- fake de porta, sem infra
class FakeUsers(UserRepository):
    def __init__(self): self._db = {}
    def get(self, k): return self._db.get(k)
    def save(self, u): self._db[u.email] = u

def test_rejects_duplicate():
    users = FakeUsers(); users.save(User.new("a@x.com"))
    uc = RegisterUser(users, FakeNotifier())
    with pytest.raises(DomainError):
        uc.execute("a@x.com")
```

Cobertura: priorizar 100% no dominio e nos casos de uso (barato e alto valor). Meta
global do engine: 90%+.

---

## 6. Seguranca

- Segredos (senha de db, chave de api) NUNCA no dominio nem em casos de uso. Resolver
  no composition root a partir de variavel de ambiente/`.env` (gitignored) e passar ao
  adapter como valor. Ports nao carregam credenciais.
- Validacao de entrada acontece na fronteira (entry point) antes de virar tipo de
  dominio; o dominio assume dados ja validados e reforca invariantes de negocio.
- Traduza erro tecnico do adapter (timeout, constraint de db) em erro de dominio ou de
  aplicacao; nunca vaze stack de infra/SQL para a resposta do entry point.
- Autorizacao pertence a camada de aplicacao (caso de uso decide "pode?"), nao ao
  dominio nem ao controller isolado.
- Nao logar payloads sensiveis nos adapters; mascarar antes de logar.
- Nunca hardcode de host/URL/ID de recurso no codigo de camada; injetar via config no
  root (destinos por PARAMETRO, nao por nome fixo).

---

## 7. Checklist (gate de aceite)

Aprovar o codigo somente se TODOS abaixo forem verdadeiros:

- [ ] `domain/` e `application/` nao tem nenhum import de `infrastructure/`, ORM,
      cliente HTTP, framework web ou `os.environ`.
- [ ] Toda dependencia externa do caso de uso e uma PORTA (interface) recebida por
      construtor; nenhuma instancia concreta e criada dentro do caso de uso.
- [ ] Portas nomeadas pela capacidade, nunca pela tecnologia.
- [ ] Adapters concretos implementam portas e vivem em `infrastructure/`, com a seta
      de import apontando para dentro (para `domain`/`application`).
- [ ] Existe UM composition root; e o unico lugar que instancia concretos e faz o
      wiring. Nenhum wiring espalhado.
- [ ] Entidades de dominio sao proprias, nao classes de ORM/framework.
- [ ] Entry points sao finos: traduzem transporte e mapeiam erro de dominio; sem regra
      de negocio.
- [ ] Sem import ciclico entre camadas.
- [ ] Regra de negocio testada em isolamento, sem subir infra; adapters testados em
      integracao.
- [ ] Segredos resolvidos no root e injetados; nenhum segredo/host/ID hardcoded no
      dominio ou casos de uso.
- [ ] Erros tecnicos traduzidos na fronteira; sem vazamento de SQL/stack de infra.

Se qualquer item falhar, o codigo NAO esta em conformidade com a regra de dependencia;
descrever a correcao (nao aplicar automaticamente em modo analise).
