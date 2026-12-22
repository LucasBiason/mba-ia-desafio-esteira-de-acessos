# Conventional Commits (checkpoints por SI, sem atribuicao de IA)

> Mini-skill (uma responsabilidade): redigir a mensagem de commit. Leia na etapa 3. Preserve os checkpoints por SI da implementação e a estratégia já autorizada, sem atribuição de IA.

## Formato

```text
<type>(<scope>): <descricao no imperativo, minuscula, sem ponto final>

[corpo opcional: o que e por que, nao o como]

[footer opcional: requisito e SI do PRD/spec - NUNCA atribuicao de IA]
```

## Types

| Type       | Uso                           |
| ---------- | ----------------------------- |
| `feat`     | Nova funcionalidade           |
| `fix`      | Correcao de bug               |
| `docs`     | Documentacao                  |
| `style`    | Formatacao (nao afeta logica) |
| `refactor` | Refatoracao                   |
| `test`     | Testes                        |
| `chore`    | Manutencao                    |
| `perf`     | Performance                   |
| `ci`       | CI/CD                         |

Breaking change: `type(scope)!: ...` ou footer `BREAKING CHANGE: <descricao>`.

## Scope

Area afetada: `auth`, `api`, `ui`, `db`, `sdd`, etc. Coerente com o modulo/feature (ID do PRD/spec quando houver, ex.: `F02`).

## Exemplos

```text
feat(auth): add JWT refresh token endpoint
fix(api): handle null response in user service
refactor(utils): extract date formatting to helper
test(auth): add unit tests for login flow
chore(deps): update dependencies to latest
```

## Checkpoints e pacote de entrega

- `sdd-implement` percorre os SIs e usa um checkpoint por SI quando autorizado. A mensagem identifica a feature e o ID exato, por exemplo `feat(F02-auth): SI03.1 add server-side session`.
- Preserve os commits existentes e a estratégia escolhida pelo usuário, inclusive um commit final único ou execução sem commits. Não reescreva o histórico para impor outra granularidade.
- `sdd-delivery` prepara somente os commits ainda necessários ao pacote autorizado, como changelog e documentos alterados, após conferir o diff staged e os checkpoints já existentes.

## Regra DURA: sem atribuicao de IA

- **Autoria única do usuário; proibido qualquer trailer `Co-Authored-By`**, inclusive humano, e atribuição de IA em commit ou PR: `Generated with Claude Code`, emoji de robô ou footer que mencione Claude/Anthropic/Copilot/GPT como autor/gerador.
- Vale **mesmo** que a CLI/harness sugira o trailer por padrao. Os commits sao do usuario, nao de uma IA. A mensagem termina no corpo tecnico.
- Fonte canonica: regra global `commit-no-ai-attribution`.

## Boas praticas

- Descricao no **imperativo** ("add", "fix", "remove"), nao no passado.
- Corpo explica **por que** quando nao e obvio; nao repete o diff.
- Quando útil, referencie os IDs do requisito e do SI publicados no PRD/spec, sem depender de serviços externos de acompanhamento.
- Docs tecnicas do projeto sao pt-BR sem emoji; mensagens de commit seguem o padrao do repo (em geral en/pt curto), sempre sem emoji de IA.
