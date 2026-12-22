# Papeis, permissoes e a dependency tree

> Referência interna de navegação de `sdd-evaluate`. Carregar nas Fases 3-4. A arvore de dependencia e o que separa falha REAL de
> falha em CASCATA — o valor central do e2e de navegacao.

## Papeis e permissoes (Fase 3)

- Enumerar os papeis do sistema: anonimo, autenticado, admin, dono-do-recurso, etc.
- Para cada papel: quais rotas pode acessar, quais sao negadas (redirect/403), quais sao condicionais (ownership).
- Marcar cada rota do `rotas.md` com os papeis que a alcancam.

## Dependency tree (Fase 4)

Montar a arvore de dependencia entre telas: uma tela DEPENDE de outra quando so e alcancavel apos ela.

```text
publico: / (home)  ->  /login
autenticado: /login -> /dashboard -> /projetos -> /projetos/:id -> /projetos/:id/editar
admin: /dashboard -> /admin -> /admin/usuarios
```

## Por que importa: falha real x cascata

> Se `/login` quebra, `/dashboard` e todos os descendentes falham — mas NAO por bug proprio, e por dependencia.
> Reportar "10 telas quebradas" e ruido. O certo: **1 falha raiz (`/login`) + N bloqueadas por dependencia**.

Regra de report:

- Percorrer a arvore em ordem topologica.
- Ao encontrar falha, marcar o no como `falhou` e os descendentes nao alcancados como `bloqueado` (nao `falhou`).
- So investiga-se a raiz; corrigida a raiz, re-testar a subarvore.

## Saida da fase

`dependency-tree.md` (arvore por papel) — ordena os test cases (Fase 5) e classifica os resultados (bloqueado vs falhou).
