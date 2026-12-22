> Mini-skill (uma responsabilidade): explorar o codebase em 2 camadas ANTES de escrever a spec, classificar o estado Foundation/Greenfield e tratar o caso de codebase vazio. Reference de detalhe do Step 1.3/1.4. Regra de ouro: o baseline e um chao, nao um teto.

# Codebase Pattern Discovery (2 camadas)

Quando houver código, localize padrões a partir do layout e dos manifests versionados. Leia os módulos e testes relacionados à feature. Em layouts atípicos, use Git com o caminho versionado exato. Aplique as exclusões de leitura durante a seleção de evidências.

## Layer 1 — Baseline (chao, nao teto)

Extrair no minimo estas 9 categorias:

1. Runtime / linguagem.
2. Framework e layout (estrutura de projeto).
3. DB e data access (ORM, driver, migrations).
4. Estrategia/lib de auth.
5. Estilo de API ou entry-point (REST/GraphQL/RPC/CLI/queue/event) e formato de resposta/erro.
6. Abordagem de validacao (schema, serializers, guards).
7. Framework/estilo de testes (unit e integracao).
8. Tratamento de erro (fronteira, exceptions, mapeamento HTTP).
9. Estrutura de pastas e convencoes de nome.

## Layer 2 — Broad exploration (tambem obrigatorio)

Capturar qualquer padrao adicional: decisoes arquiteturais, idioms, abstracoes recorrentes, logging/observabilidade, config, deploy, i18n, acessibilidade, camadas (clean-arch), modelagem tatica (ddd-tatico), etc. Nao se restringir a lista baseline. Relatorio tipico em projeto medio: **8-15 padroes**.

> Cruzamento com guidelines: ao nomear o padrao observado, referencie o guideline correspondente (`.harness/guidelines/python|fastapi|pytest|react|typescript|clean-arch|ddd-tatico`) para manter a spec alinhada — a spec cita o padrao, nao cola codigo.

## Foundation / Greenfield detection

- Se o PRD tem subseção **Fundação** (alias legado **Foundation Features**), procura arquivos caracteristicos que a feature deveria criar (schema/migration ORM p/ DB Foundation; modulo de sessao/middleware p/ auth; layout/template raiz p/ layout).
- **Nao** confiar em marcadores genericos (pasta `src/`, `package.json`) — qualquer scaffolding (`create-next-app`, `rails new`, `django-admin startproject`) ja os cria.
- **Estados:** Greenfield = zero Foundation implementadas; Partial Foundation = algumas; Foundation complete = todas.

## Empty codebase handling (Step 1.4)

- Se vazio ou so scaffolding (ex.: so `package.json` default, sem `src/`), **pula Layer 1/2** e planeja perguntar as questoes transversais de stack inline no Step 2 (perguntadas so 1x, na primeira feature; features seguintes acham as respostas no codebase).
- _Nota Batch:_ aplique a linha "Empty codebase: stack e escopo aprovados" da política do lote. Preserve a stack e o escopo aprovados; se faltarem, registre a lacuna em vez de escolher silenciosamente. A spec planeja somente os requisitos da feature, sem criação autônoma de projeto.

## Saida

Layer 1 + Layer 2 mapeadas (ou "empty — stack e escopo a confirmar") + estado Foundation classificado. Alimenta a apresentacao (1.6) e a entrevista (Step 2).
