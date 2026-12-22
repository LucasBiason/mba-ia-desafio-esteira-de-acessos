# Preflight — Conferir ambiente e plano

> Mini-skill (uma responsabilidade): antes de escrever qualquer linha de codigo, deixar o ambiente
> num estado seguro e conhecido. O preflight e o **gate de entrada** da skill de implementacao —
> se qualquer trava dispara, a run **aborta ou pausa** antes de tocar o codebase. E o ponto onde
> a abordagem tradicional (fase do ciclo) impede a IA de comecar numa condicao insegura (branch errada, workspace sujo,
> plano incompleto). No MiniBrain esta etapa lê ou cria o registro de progresso que habilita o
> `continue` e a retomada por SI mediante estado externo vinculado ao checkout e à revisão.

O preflight roda **uma unica vez por fase**, na ordem abaixo. Cada bloco e uma trava independente:
qualquer falha PARA (aborta ou pede intervencao humana) — nunca "resolve sozinho e segue".

## 0. Documentos publicados e lint da spec

Resolva a feature em `docs/specs/`. Use os caminhos reais da feature e da raiz do projeto.

```sh
python3 .harness/skills/sdd-spec/scripts/lint_spec.py "<pasta-da-feature>" --project-root . --strict
```

Para uma spec atual, acrescente `--require-template`. O lint verifica `spec.md`, `plan.md`, a origem no PRD e, em cerimônia full, `contract.md`. Execute esse portão de leitura antes de qualquer instalação ou escrita. Depois do lint, aplique também `step-4-preflight-dependency.md` para conferir as dependências funcionais antes de liberar o loop.

Se o alvo ainda for rascunho ou o lint reprovar, mostre a saída e encaminhe o problema à `sdd-spec` antes de instalar dependências, gravar progresso ou executar um SI.

## 1. Branch dedicada (trava de git — ABORTA)

- Inspeciona a branch atual (`git status` / `git rev-parse --abbrev-ref HEAD`).
- **Se a branch atual e `main`, `master` ou `dev`/`develop` -> ABORTA** com mensagem clara:
  **"Preflight: on protected branch `<branch>`. Create a dedicated branch first (e.g. `feature/<fase>-<slug>`)."**
  - Esta skill não cria nem troca branch. Informe a condição necessária para retomar na branch de trabalho adequada, preservando o estado existente.
- **Se ha arquivos nao commitados / working tree sujo -> ABORTA** com:
  **"Preflight: unverified local changes block implementation. Resolve their scope before continuing."**
  Não misturar mudança local sem procedência com a implementação automatizada (rastreabilidade). Uma retomada pode preservar exclusivamente o diff já pertencente à mesma execução: confira checkout, HEAD de origem, hashes dos documentos e hashes atuais de todos os arquivos alterados contra o registro externo. Registre também o índice Git. Qualquer arquivo novo sem vínculo ao registro dessa execução, alteração de origem desconhecida, conflito ou hash divergente interrompe a retomada; não faça stage, commit, stash ou limpeza para contornar o bloqueio. A exceção não vale para árvore suja em uma execução nova.
- Branch dedicada + workspace limpo são pré-condições de uma execução nova: sem elas, nada é implementado. Na retomada de uma execução sem commits já autorizada, aplique a exceção restrita de retomada descrita acima.

> Racional: uma execução nova exige branch de trabalho e árvore limpa; uma retomada sem commit só admite alterações próprias vinculadas ao registro externo e conferidas por hash.
> A skill não faz commit, stash ou limpeza para contornar o preflight. Os checkpoints posteriores por SI respeitam a autorização já fornecida e a estratégia de commits escolhida.

## 2. node_modules / dependencias (validacao — instala se faltar)

- Le o projeto para ver se as dependencias ja estao instaladas (`node_modules/` em stack Node;
  o equivalente por stack: `.venv`/site-packages para Python, `target/` para Rust, etc.).
- **Se faltar**, confira o comando do projeto, o lockfile e a autorização já existente para instalar e acessar a rede. Prefira instalação reproduzível sem alterar versões (`npm ci`, `pnpm install --frozen-lockfile`, equivalente da stack). A declaração `network: deny` não autoriza acesso por um subprocesso. Sem acesso autorizado ou cache suficiente, registre o impedimento e pare antes dos SIs. Não gere ou atualize lockfile para contornar uma dependência ausente.
- Se o install falhar -> loga e ABORTA (o ambiente nao esta pronto para implementar).

## 3. Sanidade do plano (validacao — ABORTA se incompleto)

Antes de montar a task list, confere que o `plan.md` da fase tem materia-prima suficiente:

- **Tem Step Implementations (SIs)?** — a fase precisa estar decomposta em SIs (`SI<fase>.<indice>`).
  Sem SIs, nao ha loop -> ABORTA: **"Preflight: plan has no Implementation Steps to execute."**
- **Tem deliverables requeridos?** — o deliverable checklist da fase (o que o fechamento vai conferir).
  Use a lista correspondente de componentes/arquivos do spec. Se não houver fonte verificável para os deliverables, devolva a lacuna à `sdd-spec` antes de implementar.
- **Tem mapa de dependencias?** — a ordem em que os SIs rodam. Ausencia nao aborta; usa a ordem
  textual do `plan.md` e loga sob `Soft-fails`.

> A sanidade e leve: **existência** de SIs e deliverables verificáveis (dura); mapa explícito ou ordem sem ambiguidade. O objetivo e nao
> entrar no loop com um plano vazio ou malformado — falha barata detectada cedo.

## 4. Resolver o estado externo da execução

- Use o diretório externo já definido na sessão ou disponibilizado pelo cliente. Confirme o caminho real fora do checkout e dos demais repositórios envolvidos, conforme `references/progress-file.md`; não crie progresso na pasta da feature, em `docs/` ou em arquivo ignorado.
- **Se houver registro externo**, confira checkout, branch, revisão e hashes de spec/plano/fonte de aceite. Depois valide a conclusão de **cada SI** pelo Step 5.1: estado, evidência e arquivos/commit correspondentes. Um checkpoint da fase não conclui seus outros passos.
- **Se não houver registro**, inicialize-o apenas no destino externo acessível e autorizado, vinculando os documentos e a revisão. Se esse destino não estiver disponível, mantenha o resultado no chat e informe a persistência pendente, sem prometer retomada durável ou criar um fallback no consumer.

## Modelo e contexto

- Use o modelo configurado na sessão. Preserve a granularidade dos SIs e carregue a documentação necessária por etapa.
- **Gate de saude de contexto:** se o plano/decisoes nao estao atualizados, a skill deve RECUSAR
  implementar (o output seria um rascunho sobre base velha). Preferir sessao nova/clear quando o
  plano ja existe, em vez de reusar sessao inchada.

## Saida

Ambiente seguro e conhecido: branch dedicada + workspace limpo, dependencias instaladas, plano
com SIs validado e estado externo localizado/inicializado, ou persistência explicitamente pendente no chat. Libera a montagem da task list e o loop por SI sem criar artefatos operacionais no consumer.
Se qualquer trava dura disparou -> a run nao entra no loop (aborta com mensagem, ou pausa para
intervencao humana no caso da branch).
