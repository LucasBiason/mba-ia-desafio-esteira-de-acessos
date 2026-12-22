---
name: sdd-delivery
description: "Conclui uma entrega revisada com auditoria do diff, segredos e caminhos locais, staging seletivo, changelog, commits convencionais, push e Pull Request com evidências de avaliação. Confere mudanças de PRD e spec, integração e versão SemVer quando aplicável. Use when: concluir uma feature, preparar o PR ou release após testes e revisão. NÃO use para: ações sem permissão humana explícita para commit ou push, implementar funcionalidade (use sdd-implement), corrigir defeitos (use sdd-fix-runner) ou emitir aceite técnico (use sdd-evaluate). Keywords: sdd-delivery, commit, push, pr, pull request, changelog, release, tag, semver, entrega, fechar feature, fechar features."
domain: sdd
tags:
  [
    sdd,
    git,
    commit,
    pr,
    github-flow,
    git-flow,
    fechamento,
    harness,
    conventional-commits,
  ]
version: 1.0.0
risk_tier: high
based_on: Spec-Driven Development + harness engineering (Conventional Commits + Git Flow + GitHub Flow; regra sem atribuicao de IA)
permissions:
  files:
    read: ["docs/**", ".harness/**", "AGENTS.md", "README*", "CHANGELOG*", ".github/**", "**/package.json", "**/pyproject.toml", "**/go.mod", "**/Cargo.toml", "**/composer.json", "**/Gemfile", "**/pom.xml", "**/*.csproj", "**/Dockerfile", "**/docker-compose*.yml", "**/compose*.yaml"]
    deny_read: [".vault/**", "**/.vault/**", ".env*", "**/.env*", "**/*.pem", "**/*.key", "**/id_rsa", "**/id_ed25519", "**/.netrc"]
    write: ["docs/prd/**", "docs/specs/**", "docs/design/**", "CHANGELOG.md"]
    deny_write:
      [
        ".vault/**",
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        "**/.env*",
        "**/SOUL.md",
        "**/MEMORY.md",
      ]
  network: { allow: ["github.com", "api.github.com"], deny: "*" }
  shell:
    allow: ["git", "gh", "python3", "ls", "find", "cat", "head", "grep"]
    deny: "*"
references:
  - references/conventional-commits.md
  - references/git-flow-branches.md
  - references/correcao-de-base.md
  - references/pr-github-flow.md
  - references/guardrails-permissao.md
  - references/progress-tracking.md
  - references/changelog-release.md
  - references/fechamento-pos-merge.md
  - scripts/close_feature.py
  - templates/pull-request.md
  - scripts/validate_pr.py
---
# sdd-delivery

Recebe uma mudança implementada e revisada, com os critérios e as evidências de avaliação. Prepara o pacote de entrega, publica as ações autorizadas e registra o resultado observável de integração e versão.

## Fluxo

```mermaid
flowchart TB
    A["Entrega revisada e evidências de avaliação"] --> B["Conferir status, diff, branch e escopo"]
    B --> C{"Há falha crítica ou mudança pendente de requisito?"}
    C -->|"Sim"| D["Resolver pela spec, correção ou avaliação"]
    C -->|"Não"| E["Auditar segredos, caminhos locais e arquivos da feature"]
    E --> F["Preparar changelog e commit convencional"]
    F --> G{"Ações de publicação autorizadas?"}
    G -->|"Falta decisão"| H["Apresentar o pacote e aguardar a decisão necessária"]
    G -->|"Sim"| I["Staging seletivo, commit e push"]
    I --> J["Criar ou atualizar PR com escopo e laudo de avaliação"]
    J --> K["Registrar PR e estado de integração"]
    K --> L{"Merge e aceite comprovados?"}
    L -->|"Sim"| M["Consolidar o progresso da feature"]
    L -->|"Pendente"| N["Registrar entrega para revisão"]
    M --> O{"Release faz parte da entrega?"}
    O -->|"Sim"| P["Confirmar versão SemVer e publicar pelo fluxo do repositório"]
    O -->|"Não"| Q["Relatar evidência da entrega"]
    P --> Q
    N --> Q
```

## 1. Conferir o pacote

Leia `references/guardrails-permissao.md` e o estado real de Git. Identifique branch, base, arquivos alterados, alterações de terceiros e o recorte da feature. Use a estratégia de branch do repositório e preserve as mudanças locais fora da entrega.

Consuma explicitamente o manifesto externo v1 por feature de `sdd-evaluate` e o parecer externo; confira revisão, fontes, arquivos, resultados por critério e verificações suplementares de risco. Um risco reprovado impede automático clean mesmo com a matriz aprovada. Valide todas as features realmente incluídas usando `scripts/validate_pr.py`, sem inventar uma avaliação para cumprir o template. Confira a revisão de código. Uma falha crítica comprovada ou critério ainda sem aceite impede declarar a entrega pronta. Encaminhe o problema à correção ou à etapa de especificação afetada e mantenha a evidência do impedimento.

Verifique se o desenvolvimento alterou requisitos, decisões ou contratos. Mostre os deltas de PRD e spec, confirme escolhas novas e registre os documentos que a entrega precisa levar.

## 2. Auditar o diff e selecionar arquivos

Varra o diff e os arquivos candidatos por credenciais, tokens de teste e caminhos locais indevidos. Registre apenas a ocorrência e a localização de um segredo, com o valor suprimido.

Monte uma lista explícita de arquivos das funcionalidades incluídas. Exclua temporários, artefatos locais, build e conteúdo sem relação com a entrega. Não criar nem versionar relatórios de trabalho, validação, entrega, QA, telas ou evidências no consumidor, mesmo ignorados. `docs/` admite somente PRD, spec, design e enunciados originais; preserve README e changelog de distribuição. Antes do staging, confira a procedência e a necessidade de cada documento. Use staging por caminho e confira o diff staged antes do commit. Quando houver alterações misturadas no mesmo arquivo, use o recorte apropriado e confira o conteúdo resultante.

Consulte `references/conventional-commits.md` para a mensagem e `references/changelog-release.md` para a entrada Keep a Changelog baseada nas alterações verificadas.

## 3. Publicar no escopo autorizado

Reaproveite as autorizações fornecidas na sessão para commit, push, PR e release. Quando uma ação material ainda não estiver autorizada, apresente o pacote concreto e peça apenas a decisão que falta.

Prepare e revise o pacote local sem usar rede. Para publicar no GitHub, confirme o remoto exato, o repositório e a ação autorizada, e confira a permissão real de rede do cliente. A allowlist declarativa limita os destinos a `github.com` e `api.github.com`; `deny: "*"` registra a negação dos demais destinos. Esse YAML documenta requisitos, não implementa uma ACL, não concede autorização de publicação e não altera as permissões do cliente.

Se o remoto ou a API usar outro host, inclusive GitHub Enterprise ou outro provedor, mantenha o pacote offline e registre a configuração pendente. Não amplie a allowlist nem libere acesso automaticamente. Se o cliente bloquear a conexão aos destinos permitidos, registre o impedimento e a condição de retomada sem afirmar publicação.

Use um commit convencional que descreva o conteúdo staged, com autoria única do usuário, sem coautores nem atribuição de IA. Confira o hash e o diff confirmado. Faça push somente na branch de trabalho autorizada.

O corpo do PR usa obrigatoriamente `templates/pull-request.md` versionado, mesmo se o repositório tiver outro template: incorpore os campos locais sem remover o contrato v1. Leia `references/pr-github-flow.md`. Prepare o corpo em diretório externo, gere a matriz com `scripts/validate_pr.py --render`, preencha as seções e valide com `--body`. A avaliação publica/resume os resultados por feature, critério e teste e a tabela de riscos suplementares, distinguindo passou/falhou/não executado/bloqueado e aceite humano separado. Não publicar caminhos absolutos, dados pessoais ou segredos.

Revalide o corpo exato antes de criar ou atualizar o PR; `--ready` é obrigatório antes de declarar aceite/conclusão. Pendências reais permanecem explícitas; um PR para revisão pode ter gate humano pendente. O texto final explica problema, comportamento e escopo a um revisor sem acesso à conversa. Verifique o destino e o corpo retornado antes de afirmar publicação.

## 4. Progresso, integração e versão

Leia `references/fechamento-pos-merge.md` e `references/progress-tracking.md`. O fluxo padrão usa a feature no PRD canônico; não exige nem cria `prd_progress.json`. Mantenha o registro operacional e as provas no diretório externo da execução, vinculados ao checkout e à revisão. Um PR aberto permanece em revisão.

Somente após merge comprovado, revisão de código, `validate_pr.py --ready` aprovado e `human-pass` do runtime aplicável, atualize o estado ou checklist já existente da feature no PRD. Sem runtime, use apenas a dispensa humana justificada admitida pelo gate. Se não houver campo de entrega, acrescente metadados mínimos na própria feature: estado, data real e referência pública da integração. Preserve IDs, requisitos e critérios. As provas completas continuam externas; não crie outro documento em `docs/`. O helper JSON é opcional para estado técnico externo já adotado, nunca pré-condição do fechamento.

Pergunte se a entrega terá release quando essa decisão ainda estiver aberta. Sugira a versão SemVer a partir da mudança de compatibilidade e do conteúdo real. Confirme a tag escolhida e respeite a automação de release do repositório. Use timestamp real e confira tag, changelog e publicação.

## 5. Relato final

Informe o que foi entregue, o commit, a branch, o PR e a versão efetivamente publicados. Aponte a evidência da avaliação e qualquer etapa que aguarda decisão ou integração. Em falha parcial, registre quais efeitos foram confirmados para permitir retomar sem duplicar PR, tag ou release.

## Reference Index

| Recurso | Quando consultar |
| --- | --- |
| `references/guardrails-permissao.md` | Resolver autorização, recorte e arquivos elegíveis |
| `references/conventional-commits.md` | Redigir e conferir o commit |
| `references/git-flow-branches.md` | Confirmar a estratégia de branch do projeto |
| `references/correcao-de-base.md` | Diagnosticar uma base incorreta sem perder trabalho |
| `references/pr-github-flow.md` | Criar ou atualizar o PR com as evidências |
| `references/progress-tracking.md` | Atualizar o PRD canônico e tratar estado técnico legado opcional |
| `references/changelog-release.md` | Preparar Keep a Changelog, SemVer e publicação |
| `references/fechamento-pos-merge.md` | Consolidar o estado após integração e aceite |
| `templates/pull-request.md` | Contrato v1 obrigatório do corpo de todo PR |
| `scripts/validate_pr.py` | Gerar a matriz e bloquear corpo, fonte ou resultado divergente |
| `scripts/close_feature.py` | Opcional: atualizar JSON técnico externo já adotado, após os gates |
