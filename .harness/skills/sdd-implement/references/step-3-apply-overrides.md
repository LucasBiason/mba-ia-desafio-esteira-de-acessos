# Step 3 — Apply Overrides

> Mini-skill (uma responsabilidade): interpretar as instrucoes extras (separadas no Step 1) como overrides em linguagem natural sobre os defaults do implement-feature. A tabela completa e o immutable core estao em `references/overrides.md` — leia-a ao entrar aqui. Este step so descreve o mecanismo.

## Mecanismo

- Cada instrucao reconhecida ajusta um default e e **registrada before/after** para a secao "Overrides applied" do report final (Step 7).
- Instrucoes ambiguas ou contraditorias -> **default vence**; logado sob "Overrides ignored" com "ambiguous, kept default".
- Instrucoes que atacam o **immutable core** (o checklist final de AC, sua rastreabilidade ao PRD e a obediencia ao contrato de interface) sao logadas sob "Overrides ignored" com a razao — nunca aplicadas.

## Defaults sobrescriviveis (resumo — detalhe em overrides.md)

| Default                             | Exemplos de override                                                                                    |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------- |
| Hard-fail retry limit = 3           | "no retry limit", "max 5 tries"                                                                         |
| Pausar entre SIs                    | `loop` / modo contínuo explícito permite seguir no recorte já autorizado; `pause between phases` mantém a pausa entre SIs |
| 1 checkpoint por SI, quando autorizado | "single commit at the end", "no commits, just implement"                                             |
| Run lint + typecheck + tests        | "skip tests", "skip lint", "skip typecheck"                                                             |
| Implement all phases                | "only phases 1 and 2", "skip phase 3" — posicoes ordinais; labels `A/B/C` mapeiam para `1/2/3`          |
| Abort tests on external dep missing | "stub missing services", "assume empty response for missing APIs" — stubs **APENAS em codigo de teste** |

## Immutable core (nao pode ser sobrescrito)

- O **checklist final de AC e sua rastreabilidade ao PRD**.
- A **obediencia ao contrato de interface** (`contract.md`): nenhum override "relaxa" o contrato para fazer o codigo passar.
- Instrucoes que desabilitariam o report de AC ou o contract re-check sao logadas sob "Overrides ignored" com a razao. Ver `references/overrides.md` para a lista completa.

## Saida

Defaults ajustados; lista de before/after (Overrides applied) e lista de descartes (Overrides ignored) prontas para o Step 7. Preserve o modo contínuo e as autorizações já dados pelo usuário para o mesmo recorte; não repita perguntas resolvidas na sessão. Alimenta o Step 4.
