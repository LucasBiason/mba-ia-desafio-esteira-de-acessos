# Descoberta de rotas/entry points por stack

> Referência interna de navegação de `sdd-evaluate`. Carregar na Fase 2. Onde cada stack declara rotas, entry points e elementos
> interativos. Descobrir do codigo REAL — nunca adivinhar rotas.

## Onde ficam as rotas

| Stack                | Rotas                            | Entry points                            | Interativos                         |
| :------------------- | :------------------------------- | :-------------------------------------- | :---------------------------------- |
| Next.js (app router) | `app/**/page.tsx`                | layouts, middleware, `route.ts`         | `Link`, `form`, `button`, `onClick` |
| Next.js (pages)      | `pages/**`                       | `_app`, `_document`, API em `pages/api` | idem                                |
| React + React Router | `<Route path>` em `routes`/`App` | `main.tsx`/`index`                      | idem                                |
| Vue Router           | `router/index.ts` (`routes[]`)   | `App.vue`, guards                       | `router-link`, `@click`, `form`     |

## Passos

1. Detectar a stack (package.json: `next`/`react-router-dom`/`vue-router`).
2. Listar as rotas do arquivo/pasta correspondente (glob, sem sampling).
3. Para cada rota: identificar entry points (o que leva ate ela) e elementos interativos (o que o usuario aciona).
4. Marcar rotas protegidas (middleware/guard) — entram no mapa de papeis (Fase 3).

## Saida da fase

`rotas.md` (rota -> arquivo -> protegida? -> interativos principais), insumo das Fases 3-5.
