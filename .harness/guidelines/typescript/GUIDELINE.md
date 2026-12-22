---
name: typescript-guideline
stack: typescript
tipo: guideline
based_on: "TypeScript strict conventions + typescript-eslint recommended-type-checked/strict-type-checked (Context7)"
version: 1.0.0
---

# GUIDELINE: TypeScript

How-to tecnico para escrever, revisar e validar codigo TypeScript nesta stack.
Consumido por `implement-feature` (fazer do jeito certo) e por `evaluate` (validar).
Foco: tipos, generics, narrowing, async e eliminacao de `any`.

---

## 1. Visao geral / Quando aplicar

Aplicar este guideline sempre que o alvo for codigo `.ts`/`.tsx` (Node, browser,
libs, edge). O objetivo e usar o compilador como rede de seguranca: tudo que
pode ser garantido em tempo de compilacao NAO deve virar checagem em runtime nem
teste defensivo. Um tipo bem modelado torna estados invalidos impossiveis de
representar.

Regras de ouro:

- `strict: true` sempre ligado. Sem excecoes por arquivo.
- Zero `any`. Fronteira nao tipada entra como `unknown` e e estreitada por guard.
- Prefira modelar dominio com union discriminada a flags booleanas soltas.
- Deixe o compilador inferir tipos locais; anote fronteiras (params, retorno
  publico, tipos de export).

### tsconfig minimo esperado

```jsonc
{
  "compilerOptions": {
    "strict": true, // liga o pacote strict inteiro
    "noUncheckedIndexedAccess": true, // arr[i] vira T | undefined
    "exactOptionalPropertyTypes": true, // { x?: T } != { x: T | undefined }
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "noImplicitReturns": true,
    "verbatimModuleSyntax": true, // import type explicito
    "isolatedModules": true,
    "target": "ES2022",
    "moduleResolution": "bundler", // ou "nodenext" em libs Node
    "skipLibCheck": true,
  },
}
```

`strict: true` ja implica `noImplicitAny`, `strictNullChecks`,
`strictFunctionTypes`, `strictBindCallApply`, `strictPropertyInitialization`,
`useUnknownInCatchVariables` e `alwaysStrict`. Nunca desligue peca por peca.

---

## 2. Convencoes

### Nomenclatura e arquivos

- `PascalCase` para tipos, interfaces, classes, enums e type aliases.
- `camelCase` para variaveis, funcoes e metodos.
- `UPPER_SNAKE_CASE` apenas para constantes verdadeiramente globais/imutaveis.
- Sem prefixo `I` em interfaces (`User`, nao `IUser`) nem `T` em tipos.
- Um artefato exportado principal por arquivo; nome do arquivo reflete o artefato.

### type vs interface

- `interface` para formatos de objeto que podem ser estendidos/implementados e
  para contratos publicos de API (melhores mensagens de erro, declaration merging
  quando necessario).
- `type` para unions, tuplas, mapeamentos, funcoes e composicoes (`A & B`).
- Nao misture os dois estilos para o mesmo conceito no mesmo modulo.

### import type

Com `verbatimModuleSyntax`, separe imports de tipo dos de valor:

```typescript
import type { User } from "./user";
import { createUser } from "./user-factory";
```

### readonly e imutabilidade

- Marque campos que nao mudam com `readonly`; use `ReadonlyArray<T>` / `readonly T[]`
  em params que nao devem ser mutados.
- Use `as const` para literais que devem manter o tipo estreito.

```typescript
const ROLES = ["admin", "editor", "viewer"] as const;
type Role = (typeof ROLES)[number]; // "admin" | "editor" | "viewer"
```

### Enums

Prefira union de string literais ou objeto `as const` a `enum`. `enum` numerico
gera codigo em runtime e comparacoes inseguras; se precisar de enum, use
`const enum` com cautela ou a union acima.

```typescript
// Preferir
type Status = "open" | "closed" | "pending";

// Em vez de: enum Status { Open, Closed, Pending }
```

---

## 3. Padroes (com exemplos idiomaticos)

### 3.1 Union discriminada + exhaustive check

Modele variantes com uma propriedade discriminante (`kind`, `type`, `status`) e
force a cobertura total com `never` no `default`. Se um novo caso surgir, o
compilador quebra o build.

```typescript
type Shape =
  { kind: "circle"; radius: number } | { kind: "square"; side: number };

function assertNever(x: never): never {
  throw new Error(`Caso nao tratado: ${JSON.stringify(x)}`);
}

function area(shape: Shape): number {
  switch (shape.kind) {
    case "circle":
      return Math.PI * shape.radius ** 2;
    case "square":
      return shape.side ** 2;
    default:
      return assertNever(shape); // erro de compilacao se faltar caso
  }
}
```

### 3.2 Narrowing e type guards

Estreite antes de acessar. Use guards da linguagem (`typeof`, `instanceof`, `in`,
igualdade com literal) e, quando o formato for complexo, um type predicate
(`x is T`).

```typescript
type Fish = { swim: () => void };
type Bird = { fly: () => void };

function isFish(pet: Fish | Bird): pet is Fish {
  return "swim" in pet;
}

function move(pet: Fish | Bird): void {
  if (isFish(pet)) {
    pet.swim(); // aqui pet e Fish
  } else {
    pet.fly(); // aqui pet e Bird
  }
}
```

Assertion functions para pre-condicoes que devem interromper o fluxo:

```typescript
function assertDefined<T>(
  v: T | null | undefined,
  msg: string,
): asserts v is T {
  if (v === null || v === undefined) throw new Error(msg);
}

function greet(name?: string): string {
  assertDefined(name, "name e obrigatorio");
  return `Ola, ${name.toUpperCase()}`; // name: string
}
```

### 3.3 unknown na fronteira (nunca any)

Toda entrada nao confiavel (JSON, `fetch`, `catch`, args dinamicos) e `unknown`.
Valide com um schema (ex.: Zod/Valibot) ou com guards manuais e so entao trafegue
o tipo estreito no dominio.

```typescript
interface Shape {
  label: string;
  value: number;
}

function isShape(raw: unknown): raw is Shape {
  return (
    typeof raw === "object" &&
    raw !== null &&
    "label" in raw &&
    typeof (raw as Record<string, unknown>).label === "string" &&
    "value" in raw &&
    typeof (raw as Record<string, unknown>).value === "number"
  );
}

function parseShape(json: string): Shape {
  const raw: unknown = JSON.parse(json);
  if (!isShape(raw)) throw new Error("payload invalido");
  return raw; // Shape, sem any vazando
}
```

Preferencia forte: schema declarativo em vez de guard manual em I/O real.

```typescript
import { z } from "zod";

const ShapeSchema = z.object({ label: z.string(), value: z.number() });
type Shape = z.infer<typeof ShapeSchema>;

function parseShape(json: string): Shape {
  return ShapeSchema.parse(JSON.parse(json)); // lanca ZodError se invalido
}
```

### 3.4 Generics com constraint

Generics preservam a relacao entre entrada e saida. Sempre restrinja o parametro
com `extends` para o minimo necessario; nao deixe o generic mais amplo do que o
codigo usa.

```typescript
// Preserva o tipo do elemento
function first<T>(items: readonly T[]): T | undefined {
  return items[0];
}

// Constraint: so aceita objetos, e a chave deve existir no objeto
function pluck<T extends object, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}

const user = { id: 1, name: "Ana" };
const name = pluck(user, "name"); // name: string
```

Evite parametro de tipo que aparece uma unica vez na assinatura: se `T` so
aparece no retorno ou so num param, provavelmente ele deveria ser `unknown` ou um
tipo concreto. Nao use generic como disfarce de `any`.

### 3.5 Tipos utilitarios e mapeados

Componha tipos derivados em vez de duplicar formatos.

```typescript
type User = { id: string; name: string; email: string };

type UserPatch = Partial<Omit<User, "id">>; // atualizacao parcial sem id
type UserPublic = Pick<User, "id" | "name">; // projecao
type UserKeys = keyof User; // "id" | "name" | "email"

// Mapeamento com transformacao
type Nullable<T> = { [K in keyof T]: T[K] | null };
```

`satisfies` para validar um literal contra um tipo SEM perder a inferencia
estreita do literal:

```typescript
const config = {
  port: 3000,
  host: "localhost",
} satisfies Record<string, string | number>;

config.port; // number (nao string | number)
```

### 3.6 Async correto

- Toda funcao `async` retorna `Promise<T>`; anote o `T`.
- Nunca deixe promise "flutuando": `await`, `.catch()`, ou marque descarte
  intencional com `void`.
- Paralelize com `Promise.all` / `Promise.allSettled`; nao aguarde em serie sem
  necessidade.
- Erros de `await` sao `unknown` no `catch` (com `useUnknownInCatchVariables`):
  estreite antes de usar.

```typescript
async function loadUser(id: string): Promise<User> {
  const res = await fetch(`/api/users/${id}`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const raw: unknown = await res.json();
  return UserSchema.parse(raw);
}

async function loadMany(ids: readonly string[]): Promise<User[]> {
  return Promise.all(ids.map((id) => loadUser(id))); // paralelo
}

async function safeRun(): Promise<void> {
  try {
    await loadUser("42");
  } catch (err: unknown) {
    const msg = err instanceof Error ? err.message : String(err);
    logger.error(msg);
  }
}

// Descarte explicito de uma promise que nao vamos aguardar
void trackAnalytics();
```

### 3.7 Result / erros de dominio

Para erros esperados (validacao, regra de negocio), prefira um tipo `Result`
discriminado a lancar excecao; reserve `throw` para falhas realmente
excepcionais. Isso deixa o caminho de erro visivel no tipo.

```typescript
type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };

function divide(a: number, b: number): Result<number, "DIV_BY_ZERO"> {
  if (b === 0) return { ok: false, error: "DIV_BY_ZERO" };
  return { ok: true, value: a / b };
}

const r = divide(10, 0);
if (r.ok) console.log(r.value);
else console.error(r.error);
```

---

## 4. Anti-padroes

- `any` explicito ou implicito. Se precisa de valor aberto, use `unknown` e
  estreite. (`@typescript-eslint/no-explicit-any`, familia `no-unsafe-*`.)
- Type assertion `as` para "calar" o compilador. Assertion mascara bug; use guard
  ou corrija o tipo. `as const` e `as unknown as X` (ultimo recurso documentado)
  sao as unicas excecoes aceitaveis.
- `!` (non-null assertion) para fingir que algo nao e null. Prefira narrowing,
  `??`, ou `assertDefined`. (`no-non-null-assertion`.)
- `@ts-ignore`. Se for inevitavel, use `@ts-expect-error` com comentario
  explicando o porque (falha se o erro sumir). (`ban-ts-comment`.)
- Promise flutuante (async chamado sem `await`/`void`).
  (`no-floating-promises`, `no-misused-promises`.)
- `enum` numerico e comparacoes de enum entre tipos diferentes.
  (`no-unsafe-enum-comparison`.)
- Tipos "gordos" com muitos campos opcionais que representam varios estados
  mutuamente exclusivos: modele como union discriminada.
- `Function`, `Object`, `{}` como tipos. Use assinaturas explicitas.
  (`no-unsafe-function-type`, `no-empty-object-type`.)
- `JSON.parse(...)` usado direto sem validar (retorna `any` e contamina o fluxo).
- Generic com um unico uso disfarcando `any`.

---

## 5. Testes

- Runner tipado (Vitest ou Jest com `ts-jest`/`@swc/jest`). Testes tambem sob
  `strict`; sem `any` em fixtures.
- Cobertura minima 90% (linha e branch), incluindo casos de erro/borda: null,
  undefined, array vazio, caminho de `Result` de falha, cada `case` da union.
- Type-level tests para APIs publicas e utilitarios genericos: verifique que o
  tipo inferido e o esperado (via `expectTypeOf` do Vitest ou `tsd`). O tipo faz
  parte do contrato tanto quanto o comportamento.
- Prefira builders/factories tipadas a objetos literais soltos nas fixtures.
- Erros: valide a instancia/`code` do erro, nao a string da mensagem.

```typescript
import { describe, it, expect, expectTypeOf } from "vitest";

describe("divide", () => {
  it("retorna erro em divisao por zero", () => {
    const r = divide(1, 0);
    expect(r.ok).toBe(false);
    if (!r.ok) expect(r.error).toBe("DIV_BY_ZERO");
  });

  it("infere o tipo de retorno correto", () => {
    expectTypeOf(first([1, 2, 3])).toEqualTypeOf<number | undefined>();
  });
});
```

Gate de qualidade (rodar antes de concluir): `tsc --noEmit`, ESLint com
`recommended-type-checked` (ou `strict-type-checked`) e a suite de testes com
cobertura. Zero erros/warnings.

---

## 6. Seguranca

- Nunca faca hardcode de segredos; leia de `process.env` validado por schema no
  boot. Tipe o env e falhe rapido se faltar variavel.

```typescript
const Env = z.object({
  DATABASE_URL: z.string().url(),
  NODE_ENV: z.enum(["development", "test", "production"]),
});
export const env = Env.parse(process.env); // falha no startup se invalido
```

- Toda entrada externa (HTTP body, query, headers, mensagens de fila, webhooks) e
  `unknown` e passa por validacao antes de uso. Type != validacao em runtime.
- Nao confie em `as` para dados de rede: assertion nao valida nada em runtime.
- Nunca logue payloads/segredos crus; mascare campos sensiveis.
- `eval`, `Function(string)` e `child_process` com input concatenado sao
  proibidos (`no-implied-eval`). Sanitize/parametrize sempre.
- Deps: fixe versoes e rode auditoria; evite libs que exigem `any` para funcionar.
- Em erros, nao vaze stack/detalhes internos para o cliente; retorne mensagem
  neutra e logue o detalhe no servidor.

---

## 7. Checklist (gate de aceite)

- [ ] `tsc --noEmit` sem erros; `strict: true` e flags extras (secao 1) ligadas.
- [ ] Zero `any` (explicito ou implicito); fronteiras usam `unknown` + validacao.
- [ ] Sem `as` para calar o compilador; sem `!`; sem `@ts-ignore`
      (so `@ts-expect-error` justificado).
- [ ] Unions discriminadas com `default` -> `assertNever` (exhaustiveness).
- [ ] Generics com `extends` e sem parametro de tipo de uso unico.
- [ ] Nenhuma promise flutuante; `catch` estreita `unknown` antes de usar.
- [ ] I/O externo validado por schema/guard; env tipado e validado no boot.
- [ ] Nomenclatura e `import type` conforme secao 2; `readonly`/`as const` onde cabe.
- [ ] Testes tipados, casos de erro/borda cobertos, cobertura >= 90%,
      type-level tests para APIs publicas.
- [ ] ESLint `recommended-type-checked`/`strict-type-checked` sem violacoes.
- [ ] Sem segredos hardcoded; sem log de dados sensiveis.
