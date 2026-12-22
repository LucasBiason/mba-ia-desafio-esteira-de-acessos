# Step 6 — Verificação global da implementação

> Mini-skill (uma responsabilidade): após o último SI concluído, verificar globalmente a implementação da fase antes do relatório. Isso não substitui a avaliação independente de `sdd-evaluate`. Execute os checks aplicáveis abaixo e o fechamento de `fechamento-fase.md`. Se o loop foi interrompido com SI pendente, registre a interrupção e suas evidências; não derive `success` de uma fase parcial.
>
> **Gatilho ADITIVO:** se o `spec.md` tem bloco NFR de seguranca (`NFR-SEC-*` / `NFR-PRIV-*` / `NFR-OBS-*`), LEIA `references/seguranca-no-implement.md` e rode a trilha transversal junto do 6.3, alimentando o 6.5. Se nao tem, pule.

## 6.1 — Full-suite validation

Roda a suite de validacao **completa no repo inteiro** (nao so arquivos tocados): lint, typecheck e a suite de testes completa como definida pelo projeto. **NAO filtra** para arquivos que esta run mudou.

- Se aparecem falhas que **nao foram flagradas** por-fase -> contam como **regressions**. Tenta corrigir ate o retry limit (mesma politica do hard-fail). Se ainda falhando, **NAO declara sucesso** — status vira `completed with regressions` e as falhas sao listadas sob `Regressions` no report.
- **Pre-existing failures** ja logadas no Step 5.3 permanecem categorizadas como pre-existing; **nao viram regressions**.

## 6.2 — Component Overview walk-through

Le o **Component Overview do spec.md** (ou secao equivalente de file-list) e, para cada arquivo listado, verifica: o arquivo existe, seu papel descrito esta visivel no conteudo, e seus contratos (exports, routes, schemas) batem com o spec dentro das regras de adaptacao do Step 5.2.

- Qualquer **arquivo faltando, export faltando, ou contrato faltando** -> adiciona a `Missing from spec` no report.
- **NAO declara sucesso** se esta lista for nao-vazia.

## 6.3 — AC re-check (rodando os testes de novo)

Para cada acceptance criterion carregado no Step 2:

- Localiza o(s) **teste(s) mapeado(s)** a ele via **Testing Strategy do spec.md** (ou equivalente).
- **Roda esses testes frescos agora** (nao apenas confia que passaram numa fase anterior).
- Marca o AC **`✓` apenas se o teste passa** neste re-check final.
- Se o teste **nao passa mais** -> marca `✗`, adiciona a `Regressions`, e **nao declara sucesso**.
- ACs **sem testes mapeados** permanecem `—` (no test) e mantêm o fechamento `incomplete`; não omita o critério do cálculo de prontidão. Quando o critério exigir prova manual ou inspeção em vez de teste automatizado, identifique a ação, a evidência e quem pode decidir, sem inventar aprovação.

> Se o `spec.md` tem bloco NFR de seguranca, o `seguranca-no-implement.md` (V.5) marca aqui tambem os ACs de seguranca — um NFR-* sem teste que passa reprova o Step 6 (alimenta o 6.5).

## 6.3b — Contract re-check (quando ha contract.md)

Se a feature tem `contract.md`, cruza cada contrato de interface (endpoint, payload, codigo de status, schema) contra o que foi de fato implementado:

- Superficie que diverge do contrato -> registra em `Contract violations`.
- **NAO declara sucesso** se `Contract violations` for nao-vazio — o contrato e restricao ativa e o override nao o relaxa (immutable core).

## 6.4 — Environment smoke check (quando aplicavel)

Para as superfícies de runtime da fase, siga `fechamento-fase.md`, passo 5. Quando houver build, exercite o **artefato compilado** (`dist`, `start:prod` ou equivalente), conecte às dependências reais aplicáveis e acione o comportamento da feature. O dev server não substitui o build. Verifique também que os assets não compiláveis usados pelo runtime foram incluídos no artefato; asset ausente é falha dura, nunca soft-fail. Para stacks sem build, use o entrypoint executável real.

- Se o ambiente **nao pode ser levantado** nesta run, loga cada smoke check pulado sob `Soft-fails`.
- **Não promova para `success`** se um smoke obrigatório não executou: registre `incomplete`, com causa e condição de retomada.
- Um soft-fail ambiental registra cobertura pendente, não prova de runtime executada. Preserve essa lacuna na passagem para a avaliação independente e no gate humano.

## 6.5 — Status decision e Bifurcacao de Cerimonia

O status final da run e determinado por **este step**, nao por se as fases commitaram:

- **`success`** — suite completa verde, todo item de Component Overview presente, todo teste de AC passa em 6.3, sem contract violations (6.3b quando aplicavel), todo smoke check obrigatório passou com prova. (E, se aplicavel, o gate de seguranca do `seguranca-no-implement.md` passou.)
- **`completed with regressions`** — fases commitaram mas 6.1, 6.3 ou 6.3b descobriram falhas que a skill nao conseguiu resolver.
- **`incomplete`** — falta item do Component Overview ou prova de verificação obrigatória, inclusive teste, typecheck, build ou smoke pulado por ambiente/override.
- **`aborted at SI <id>`** — run parou durante o Step 5 antes de chegar aqui.

> **Nunca reporta `success`** quando qualquer dos checks acima tem falha nao-resolvida, mesmo se cada fase individualmente commitou limpo.

### Passagem para avaliação independente

O Step 6 determina a prontidão do build e as lacunas. O Step 7 registra essa conclusão por critério. Em uma sessão separada, execute `sdd-evaluate <ID>` sobre a revisão indicada. Em full, a fonte de aceite é `contract.md`. Em lean, use a matriz da seção 7 da spec. Falhas de produto comprovadas seguem para triagem e correção em sessão própria.

Quando houver superfície de runtime, `success` continua sendo prontidão automática e deve ser relatado com avaliação independente pendente e `human-pending` até o resultado humano informado após automático clean, conforme `fechamento-fase.md`, passo 8. Não deduza `human-pass` nem declare a fase done pelo fechamento automático.

## Saida

Status final derivado (o unico canal de verdade do status). Alimenta o Step 7 (Final Report).

