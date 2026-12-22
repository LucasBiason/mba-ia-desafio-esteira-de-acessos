# Overrides

> Mini-skill (uma responsabilidade): interpretar e resolver as instrucoes free-form do final da invocacao que sobrescrevem os defaults do implement-feature. Lida ao entrar no Step 3 (ou quando o input trouxer instrucao em linguagem natural). Cada override reconhecido e registrado before/after para "Overrides applied" (Step 7). O que nao e reconhecido, e contraditorio, ou ataca o immutable core, vai para "Overrides ignored".

## Tabela completa

| Default (implement-feature)         | Overrides reconhecidos                                                           | Efeito                                                                                                      |
| ----------------------------------- | -------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Hard-fail retry limit = 3           | `no retry limit`, `max 5 tries`                                                  | Ajusta o teto de retry de hard-fail no 5.3 (e a mesma politica no 6.1).                                     |
| Pausar entre SIs                    | `loop`, modo contínuo explícito; `pause between phases`                          | O contínuo já autorizado avança SI a SI sem nova pergunta; a pausa padrão espera a decisão após cada SI. |
| 1 checkpoint por SI, quando autorizado | `single commit at the end`, `no commits, just implement`                      | `single commit at the end` acumula para o commit final autorizado; `no commits` mantém o working tree.    |
| Run lint + typecheck + tests        | `skip tests`, `skip lint`, `skip typecheck`                                      | Pula a execução pedida e registra a lacuna; não transforma teste ausente em passou nem permite `completed`/`success` sem prova obrigatória.     |
| Implement all phases                | `only phases 1 and 2`, `skip phase 3`                                            | Posicoes de fase sao **ordinais**; labels `A/B/C` mapeiam para `1/2/3`.                                     |
| Abort tests on external dep missing | `stub missing services`, `stub OpenAI`, `assume empty response for missing APIs` | Substitui stubs **APENAS em código de teste**, nunca em módulos de produção. Verde com stub não comprova integração nem runtime real obrigatório; preserve a cobertura pendente.                                |

## Immutable core (nao pode ser sobrescrito)

- O **checklist final de AC e sua rastreabilidade ao PRD**.
- A **obediencia ao contrato de interface** (`contract.md`): nenhum override relaxa o contrato nem desativa o contract re-check (6.3b).
- Instrucoes que **desabilitariam o report** de AC sao logadas sob "Overrides ignored" com a razao — nunca aplicadas.
- Override que contradiz o contrato central (ex.: `simplify the spec, drop requirements`) e **ignorado**, logado sob "Overrides ignored", e a run prossegue com o spec completo.

## Regras de resolucao

- **Instrucoes ambiguas ou contraditorias** -> default vence; logado sob "Overrides ignored" com "ambiguous, kept default".
- **Overrides nao-reconhecidos** -> ignorados; logados sob "Overrides ignored".
- Todo override **reconhecido e aplicado** e registrado (before -> after) em "Overrides applied".
- Autorizações e modo contínuo já definidos na sessão permanecem válidos para o mesmo recorte. Não solicite novamente uma decisão existente. Os hard gates de branch, árvore limpa e fonte de aceite continuam válidos.

## Exemplos de logging (Step 7)

```
Overrides applied:
- Retry limit: 3 → unlimited
- Commit strategy: 1 checkpoint per SI → single commit at the end
- Validation: skip typecheck

Overrides ignored:
- "simplify the spec, drop requirements" (contradicts core contract; kept full spec)
- "ignore the interface contract" (immutable core; contract obeyed)
- "maybe run some tests" (ambiguous, kept default)
```
