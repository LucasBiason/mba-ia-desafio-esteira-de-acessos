---
name: ddd-tatico
stack: DDD tatico
tipo: guideline
based_on: Domain-Driven Design (blocos taticos) + Context7 (/sairyss/domain-driven-hexagon, /4lessandrodev/rich-domain)
version: 1.0.0
---

# Guideline tecnico: DDD tatico

## Convenção de implementação FastAPI do Lucas

Em APIs FastAPI, aplique o fluxo da guideline FastAPI: router/view → controller → validators → repository ORM → serializer. Router é o adaptador HTTP; controller coordena o caso de uso; validators concentram permissão e invariantes; repository realiza a persistência. Models ORM representam a infraestrutura persistida e não substituem entidades puras quando estas forem necessárias ao domínio. Não introduza uma camada service adicional só para renomear o controller, nem leve regras ou banco para a router. A separação de serviços segue os domínios aprovados no PRD.


> How-to tecnico consumido por implement-feature / evaluate para escrever e validar
> codigo do modelo de dominio (blocos taticos) do jeito certo nesta stack.
> Foco: entidades ricas, value objects, agregados, repositorios e invariantes.

Codigo aqui e permitido e desejavel (diferente de specs/contratos, que nunca carregam
codigo real de aplicacao). Os trechos abaixo sao idiomaticos e servem de molde.

---

## 1. Visao geral / Quando aplicar

DDD tatico e o conjunto de blocos de construcao que traduzem o modelo de dominio em
codigo: **Value Object**, **Entity**, **Aggregate** (com Aggregate Root), **Domain
Event**, **Domain Service** e **Repository**. O objetivo e concentrar as regras de
negocio (invariantes) dentro do dominio, em vez de espalha-las por controllers, DTOs
ou servicos de aplicacao (modelo anemico).

Aplique DDD tatico quando:

- O nucleo do problema e **regra de negocio**, nao CRUD puro. Se ha invariantes,
  transicoes de estado validas/invalidas e linguagem ubiqua, vale a pena.
- Existe complexidade suficiente para justificar um modelo rico (senao, um CRUD
  simples com validacao na borda basta).
- O time compartilha uma **linguagem ubiqua** com o dominio; nomes de classes e
  metodos refletem termos do negocio, nao termos tecnicos.

Nao aplique (ou aplique parcialmente) quando:

- O modulo e integracao/adaptador sem regra propria (gateway, proxy, ETL simples).
- O ganho de modelagem nao paga o custo de indirecao (prototipos descartaveis).

Camada onde este guideline vive: **camada de dominio**. Ela nao importa framework web,
ORM, HTTP nem SDK de infra. Dependencias apontam para dentro: aplicacao -> dominio;
infra -> dominio (via interfaces/ports). O dominio nao conhece infra.

---

## 2. Convencoes

### 2.1 Organizacao de pastas (camada de dominio)

```
src/
  <bounded-context>/
    domain/
      value-objects/      # money.ts, email.ts, cpf.ts ...
      entities/           # order-item.ts ...
      aggregates/         # order.ts (aggregate root) ...
      events/             # order-placed.event.ts ...
      services/           # domain services (regra entre agregados)
      errors/             # excecoes de dominio (nomeadas por invariante)
      repositories/       # PORTS (interfaces), nao implementacao
    application/          # use cases, orquestra dominio
    infrastructure/       # adapters: repos concretos, ORM, HTTP
```

Regra dura: **uma classe por arquivo**. `order.ts` contem apenas `Order`.

### 2.2 Nomenclatura

- Classes e metodos usam a **linguagem ubiqua** do dominio: `placeOrder()`,
  `applyDiscount()`, `confirmPayment()` — nao `setStatus()`, `update()`.
- Value Objects nomeiam o conceito, nao o tipo primitivo: `Email`, `Money`, `Cpf`,
  `Quantity` — nunca `string`/`number` cru cruzando a fronteira do dominio.
- Erros de dominio sao nomeados pela invariante violada:
  `InvalidWalletBalanceError`, `OrderAlreadyPaidError` — nao `Error` generico.
- Eventos no passado: `OrderPlaced`, `PaymentConfirmed`.

### 2.3 Construcao valida (factory + private constructor)

Toda instancia de dominio nasce valida. Convencao:

- `private constructor(props)` — bloqueia `new` publico.
- `static create(props): Result<T>` — valida e retorna sucesso/falha sem lancar
  (fluxo esperado de negocio).
- `static init(props): T` (opcional) — atalho que **lanca** em prop invalida, para
  uso interno/testes quando a validade ja e garantida.

### 2.4 Tratamento de erro: Result vs excecao

- **Result** (`Ok`/`Fail`) para regras de negocio esperadas (validacao de entrada,
  transicao nao permitida) — o chamador decide o que fazer.
- **Excecao de dominio** para invariante que nunca deveria falhar em runtime
  (corrupcao de estado) — falha ruidosa. Erros na **fronteira** (application/infra),
  nunca vazando primitivos internos.

### 2.5 Igualdade

- **Value Object**: igualdade por **valor** (todos os atributos iguais => iguais).
- **Entity / Aggregate**: igualdade por **identidade** (mesmo `id`), independente
  dos demais atributos.

---

## 3. Padroes (com exemplos)

Os exemplos usam TypeScript idiomatico de dominio (base classes `ValueObject`,
`Entity`, `Aggregate`, `Result`/`Ok`/`Fail`). O padrao vale igualmente em outras
linguagens tipadas; troque a sintaxe, mantenha as regras.

### 3.1 Value Object (imutavel, auto-validante)

Representa um conceito **sem identidade propria**, definido apenas por seu valor.
Imutavel: operacoes retornam nova instancia. Valida na criacao.

```typescript
import { ValueObject, Result, Ok, Fail } from "domain-core";

interface MoneyProps {
  amount: number; // menor unidade (centavos), evita float
  currency: string;
}

export class Money extends ValueObject<MoneyProps> {
  private constructor(props: MoneyProps) {
    super(props);
  }

  get amount(): number {
    return this.props.amount;
  }
  get currency(): string {
    return this.props.currency;
  }

  // regra de negocio, retorna NOVA instancia (imutabilidade)
  public sum(other: Money): Money {
    this.assertSameCurrency(other);
    return new Money({
      amount: this.props.amount + other.amount,
      currency: this.currency,
    });
  }

  public subtract(other: Money): Money {
    this.assertSameCurrency(other);
    return new Money({
      amount: this.props.amount - other.amount,
      currency: this.currency,
    });
  }

  public isLessThan(other: Money): boolean {
    this.assertSameCurrency(other);
    return this.props.amount < other.amount;
  }

  private assertSameCurrency(other: Money): void {
    if (other.currency !== this.currency) {
      throw new Error("Cannot operate on different currencies");
    }
  }

  private static isValidProps({ amount, currency }: MoneyProps): boolean {
    return Number.isInteger(amount) && amount >= 0 && currency.length === 3;
  }

  // factory: valida e nao lanca no fluxo de negocio esperado
  public static create(props: MoneyProps): Result<Money> {
    if (!Money.isValidProps(props)) return Fail("Invalid money props");
    return Ok(new Money(props));
  }

  public static zero(currency: string): Money {
    return new Money({ amount: 0, currency });
  }
}
```

Pontos-chave:

- `private constructor` + `static create` => nunca existe `Money` invalido.
- Operacoes (`sum`, `subtract`) retornam nova instancia; nunca mutam `this.props`.
- Igualdade por valor e responsabilidade da base `ValueObject`.

### 3.2 Entity (identidade + comportamento)

Objeto com **identidade** estavel ao longo do tempo. Seus atributos mudam; sua
identidade (`id`) nao. Concentra comportamento, nao apenas dados.

```typescript
import { Entity, Result, Ok, Fail, UID } from "domain-core";
import { Money } from "../value-objects/money";
import { Quantity } from "../value-objects/quantity";

interface OrderItemProps {
  id?: UID;
  productId: UID; // referencia a outro agregado POR ID, nao objeto
  unitPrice: Money;
  quantity: Quantity;
}

export class OrderItem extends Entity<OrderItemProps> {
  private constructor(props: OrderItemProps) {
    super(props);
  }

  get productId(): UID {
    return this.props.productId;
  }
  get quantity(): Quantity {
    return this.props.quantity;
  }

  public subtotal(): Money {
    return this.props.unitPrice.multiply(this.props.quantity.value);
  }

  public changeQuantity(newQty: Quantity): Result<OrderItem> {
    if (newQty.value <= 0) return Fail("Quantity must be positive");
    this.props.quantity = newQty; // muta estado interno, identidade preservada
    return Ok(this);
  }

  private static isValidProps(props: OrderItemProps): boolean {
    return props.quantity.value > 0;
  }

  public static create(props: OrderItemProps): Result<OrderItem> {
    if (!OrderItem.isValidProps(props)) return Fail("Invalid order item");
    return Ok(new OrderItem(props));
  }
}
```

Pontos-chave:

- Referencia a outro agregado (`productId`) por **id**, nunca por objeto direto.
- Metodos exprimem intencao de negocio (`changeQuantity`), nao setters cruos.
- Igualdade por identidade (`id`), responsabilidade da base `Entity`.

### 3.3 Aggregate + Aggregate Root (fronteira de consistencia)

Um agregado agrupa entidades e value objects sob uma **unica raiz** (Aggregate
Root). A raiz e o **unico ponto de entrada**: qualquer alteracao interna passa por
metodos da raiz, que garante as invariantes de todo o conjunto. O agregado e a
**fronteira transacional** — salvo por inteiro, consistente por inteiro.

```typescript
import { Aggregate, Result, Ok, Fail, UID } from "domain-core";
import { OrderItem } from "../entities/order-item";
import { Money } from "../value-objects/money";
import { OrderPlaced } from "../events/order-placed.event";

type OrderStatus = "DRAFT" | "PLACED" | "PAID" | "CANCELLED";

interface OrderProps {
  id?: UID;
  customerId: UID; // outro agregado, por id
  items: OrderItem[];
  status: OrderStatus;
  currency: string;
}

export class Order extends Aggregate<OrderProps> {
  private constructor(props: OrderProps) {
    super(props);
  }

  get status(): OrderStatus {
    return this.props.status;
  }

  // leitura de colecao interna: copia defensiva (nao expor mutavel)
  get items(): ReadonlyArray<OrderItem> {
    return [...this.props.items];
  }

  public total(): Money {
    return this.props.items.reduce(
      (acc, item) => acc.sum(item.subtotal()),
      Money.zero(this.props.currency),
    );
  }

  // TODA mutacao interna passa pela raiz -> invariantes garantidas
  public addItem(item: OrderItem): Result<Order> {
    if (this.props.status !== "DRAFT")
      return Fail("Cannot modify a non-draft order");
    if (this.props.items.some((i) => i.productId.equals(item.productId))) {
      return Fail("Product already in order");
    }
    this.props.items.push(item);
    return Ok(this);
  }

  // transicao de estado valida + invariante + evento de dominio
  public place(): Result<Order> {
    if (this.props.status !== "DRAFT") return Fail("Order already placed");
    if (this.props.items.length === 0)
      return Fail("Cannot place an empty order");

    this.props.status = "PLACED";
    this.addEvent(new OrderPlaced(this.id, this.total())); // registra, nao publica
    return Ok(this);
  }

  private static isValidProps(props: OrderProps): boolean {
    return props.currency.length === 3;
  }

  public static create(props: OrderProps): Result<Order> {
    if (!Order.isValidProps(props)) return Fail("Invalid order");
    return Ok(new Order(props));
  }
}
```

Regras do agregado:

- Referencias externas **so** para a raiz; nada de fora aponta para `OrderItem`.
- Outros agregados sao referenciados por **id** (`customerId`, `productId`), nunca
  por objeto — evita agregados gigantes e acoplamento transacional.
- Mantenha o agregado **pequeno**: agregado grande = lock/performance/consistencia
  dificil. Se duas partes nao precisam ser consistentes na mesma transacao, sao
  agregados separados (consistencia eventual entre eles, via eventos).
- A raiz **registra** eventos (`addEvent`); quem publica e a camada de aplicacao,
  apos persistir (evita eventos de estado nao salvo).

### 3.4 Domain Event

Fato de negocio que ja aconteceu (nome no passado). Imutavel, carrega so o minimo
para reagir. Registrado pela raiz, publicado apos commit.

```typescript
import { UID } from "domain-core";
import { Money } from "../value-objects/money";

export class OrderPlaced {
  public readonly occurredAt: Date;
  constructor(
    public readonly orderId: UID,
    public readonly total: Money,
  ) {
    this.occurredAt = new Date();
  }
}
```

### 3.5 Domain Service

Usado quando uma regra envolve **mais de um agregado** e nao pertence naturalmente a
nenhum deles. Sem estado; opera sobre objetos de dominio. Nao confundir com
Application Service (use case), que orquestra transacao/IO.

```typescript
import { Result, Ok, Fail } from "domain-core";
import { Account } from "../aggregates/account";
import { Money } from "../value-objects/money";

export class TransferService {
  public transfer(from: Account, to: Account, amount: Money): Result<void> {
    const debit = from.withdraw(amount); // invariante (saldo) fica DENTRO de Account
    if (debit.isFail()) return Fail(debit.error());
    to.deposit(amount);
    return Ok(undefined);
  }
}
```

### 3.6 Repository (port no dominio, adapter na infra)

O dominio declara a **interface** (port). A implementacao concreta (ORM, SQL, memoria)
vive na infra e depende do dominio, nunca o contrario. Repositorio opera sobre
**Aggregate Roots inteiras** — nunca sobre entidades internas soltas.

```typescript
// domain/repositories/order.repository.ts  (PORT — so interface)
import { Order } from "../aggregates/order";
import { UID } from "domain-core";

export interface OrderRepository {
  findById(id: UID): Promise<Order | null>;
  save(order: Order): Promise<void>; // persiste o agregado por inteiro
  delete(order: Order): Promise<void>;
}
```

```typescript
// infrastructure/persistence/order.repository.impl.ts  (ADAPTER)
import { OrderRepository } from "../../domain/repositories/order.repository";
import { Order } from "../../domain/aggregates/order";
import { OrderMapper } from "./order.mapper"; // dominio <-> modelo de persistencia
import { UID } from "domain-core";

export class OrderRepositoryImpl implements OrderRepository {
  constructor(private readonly db: DbClient) {}

  async findById(id: UID): Promise<Order | null> {
    const row = await this.db.orders.findUnique({ where: { id: id.value } });
    return row ? OrderMapper.toDomain(row) : null; // reconstrucao valida
  }

  async save(order: Order): Promise<void> {
    const data = OrderMapper.toPersistence(order);
    await this.db.orders.upsert({ where: { id: data.id }, ...data });
  }

  async delete(order: Order): Promise<void> {
    await this.db.orders.delete({ where: { id: order.id.value } });
  }
}
```

Pontos-chave:

- **Mapper** isola o modelo de dominio do modelo de persistencia. Associacoes do
  dominio nao sao relacoes de banco; o mapper traduz.
- Um repositorio **por Aggregate Root**. Consulta traz a raiz; o resto se alcanca
  por travessia dentro do agregado.
- A interface mora no dominio; o container de DI injeta o adapter na aplicacao.

### 3.7 Invariantes — onde vivem

Invariante = condicao que deve ser **sempre verdadeira**. Regras:

- Invariante de um unico VO/Entity => dentro dele, validada na criacao e em cada
  mutacao.
- Invariante que abrange varias entidades do agregado => na **Aggregate Root**.
- Invariante entre agregados => nao existe consistencia forte; use Domain Service +
  consistencia eventual (eventos). Nao tente forcar transacao entre agregados.

---

## 4. Anti-padroes

- **Modelo anemico**: entidades so com getters/setters e toda regra em services de
  aplicacao. Sinal: classes de dominio sem metodo de comportamento.
- **Objeto invalido possivel**: constructor publico sem validacao; setters que aceitam
  qualquer valor. Estado invalido deve ser inatingivel.
- **Primitivos cruos na fronteira** (primitive obsession): passar `string`/`number`
  para representar `Email`, `Money`, `Cpf`. Encapsule em Value Objects.
- **Vazar entidade interna do agregado**: retornar a lista mutavel interna ou permitir
  que codigo externo chame metodos de `OrderItem` sem passar pela `Order`.
- **Referencia direta a outro agregado** por objeto (em vez de por id) — cria agregados
  gigantes e acopla transacoes.
- **Agregado gigante**: englobar tudo numa raiz so por comodidade. Divida por
  fronteira de consistencia real.
- **Repository de entidade interna**: repositorio para `OrderItem` em vez de `Order`.
  Repositorio e por raiz.
- **Dominio conhecendo infra**: `import` de ORM/HTTP/framework dentro de `domain/`.
  Dependencia sempre aponta pra dentro.
- **Logica de negocio no mapper/DTO/controller**: validacao de invariante fora do
  dominio. Mapper so traduz forma, nao decide regra.
- **Publicar evento antes de persistir**: dispara efeito de um estado que pode nao ter
  sido salvo. Registre na raiz, publique apos commit.

---

## 5. Testes

O dominio e a camada **mais barata e mais valiosa** de testar: puro, sem IO, sem
mocks de framework. Cobertura minima do projeto: 90%.

O que testar:

- **Value Object**: criacao valida/invalida; imutabilidade (operacao retorna nova
  instancia, original intacta); igualdade por valor; regras (`sum`, `isLessThan`).
- **Entity**: transicoes validas e rejeicao das invalidas; comportamento; identidade
  preservada apos mutacao.
- **Aggregate Root**: invariantes do conjunto; que mutacao so acontece pela raiz; que
  estado invalido e rejeitado; que eventos corretos foram registrados.
- **Domain Service**: regra entre agregados, com agregados reais (nao mocks).
- **Repository**: teste de contrato com um **fake in-memory** que implementa o port;
  o adapter concreto (ORM) testa em integracao separada.

Exemplo (dominio puro, sem mock):

```typescript
describe("Order aggregate", () => {
  it("rejects placing an empty order", () => {
    const order = Order.create({
      customerId,
      items: [],
      status: "DRAFT",
      currency: "BRL",
    }).value();
    const result = order.place();
    expect(result.isFail()).toBe(true);
    expect(result.error()).toBe("Cannot place an empty order");
  });

  it("registers OrderPlaced on successful place", () => {
    const order = Order.create({
      customerId,
      items: [item],
      status: "DRAFT",
      currency: "BRL",
    }).value();
    order.place();
    expect(order.events).toContainEqual(expect.any(OrderPlaced));
  });

  it("forbids mutation on a non-draft order", () => {
    const order = draftOrderWith(item);
    order.place();
    expect(order.addItem(otherItem).isFail()).toBe(true);
  });
});
```

Diretrizes:

- Testes de dominio **nao** tocam banco, HTTP nem relogio real (injete clock se
  necessario). Se um teste de dominio precisa de mock de infra, o dominio esta vazando.
- Cubra explicitamente **casos de borda e de erro** de cada invariante (quantidade
  zero/negativa, moeda divergente, transicao proibida).
- Reconstrucao via mapper (`toDomain`) tambem deve produzir agregado valido — teste-a.

---

## 6. Seguranca

- **Validacao na fronteira do dominio**: todo dado externo vira Value Object validado
  antes de entrar. Isso barra entrada malformada/maliciosa no ponto de construcao
  (defense-in-depth alem da validacao de API).
- **Nunca confie em primitivo cru**: `Email`, `Cpf`, `Url` etc. validam formato e
  tamanho no `create`, evitando injecao/overflow logico corrente adentro.
- **Segredos fora do dominio**: entidades/VOs nunca carregam credenciais, tokens ou
  chaves. Nenhum hardcode de segredo em codigo de dominio (usar `.env`/config na
  infra). Nunca logar objetos de dominio que contenham dado sensivel sem mascarar.
- **Erros de dominio nao vazam interno**: mensagens de erro de invariante nao devem
  expor detalhes de estado sensivel; a application traduz para resposta segura na
  borda.
- **Imutabilidade** dos Value Objects previne mutacao inesperada de estado
  compartilhado (classe inteira de bugs e de manipulacao).
- **Copia defensiva** ao expor colecoes internas (`get items()` retorna copia), para
  que codigo externo nao altere o interior do agregado por referencia.
- Dados sensiveis **fora de fixtures e logs** de teste (regra do projeto).

---

## 7. Checklist (gate de implementacao / evaluate)

Modelagem:

- [ ] Cada conceito sem identidade e um Value Object imutavel, nao primitivo cru.
- [ ] Cada objeto com identidade estavel e Entity; igualdade por id.
- [ ] Cada fronteira de consistencia e um Aggregate com uma unica Root.
- [ ] Agregado e pequeno; referencias a outros agregados sao por id.

Validade:

- [ ] Constructors privados; instancias criadas via `static create` (Result) / `init`.
- [ ] Estado invalido e inatingivel: toda mutacao revalida invariantes.
- [ ] Invariante de conjunto vive na Aggregate Root, nao espalhada.

Comportamento:

- [ ] Entidades tem metodos de negocio (linguagem ubiqua), nao so getters/setters.
- [ ] Mutacao interna do agregado passa **so** pela raiz.
- [ ] Value Objects sao imutaveis (operacao retorna nova instancia).

Fronteiras:

- [ ] Repository e port no dominio + adapter na infra; um por Aggregate Root.
- [ ] Mapper isola modelo de dominio do modelo de persistencia.
- [ ] `domain/` nao importa framework/ORM/HTTP; dependencia aponta pra dentro.
- [ ] Eventos registrados na raiz e publicados apos commit.

Qualidade e seguranca:

- [ ] Uma classe por arquivo.
- [ ] Testes de dominio puros (sem IO/mock de infra), cobrindo bordas e erros; >=90%.
- [ ] Sem segredo hardcoded; dado sensivel fora de logs/fixtures; colecoes expostas
      com copia defensiva.
