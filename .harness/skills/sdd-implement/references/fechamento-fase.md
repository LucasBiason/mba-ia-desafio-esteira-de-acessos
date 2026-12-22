# Fechamento da Fase — Validacao Global (apos o ultimo SI)

> Mini-skill (uma responsabilidade): depois que o **ultimo SI** esta `completed`, rodar um passe de
> validação global da implementação sobre a fase inteira e produzir o relatorio final consolidado.
> Este step existe porque os testes por-SI (barato, localizado) podem perder regressoes, quebras de
> tipagem cruzada e falhas de build que so aparecem no conjunto. E o "NO FIM" do contrato de execucao
> (o "ENTRE cada SI" vive em `references/task-list.md` e `references/si-loop.md`). Execute cada gate aplicável à stack confirmada e ao plano aprovado. Ausência legítima de build ou typecheck fica `não aplicável`, com justificativa; um requisito pulado ou indisponível continua pendente, sem inventar comandos para produzir verde.

Ordem fixa (fase do ciclo): **suite completa -> typecheck/TSC -> build do monorepo -> checar deliverables
-> relatorio final consolidado**. A ordem e o que roda **nao dependem da interpretacao do modelo**.

## 1. Suite completa (full-suite re-run)

- Roda a suite de validacao **completa no repo inteiro** (nao so os arquivos tocados): lint,
  typecheck e todos os testes como o projeto define. **NAO filtra** por arquivo desta run.
- Falhas nao flagradas por-SI -> contam como **regressions**. Tenta corrigir ate o retry limit
  (mesma politica do hard-fail do loop). Se ainda falha -> status `completed with regressions`,
  listadas sob `Regressions`.
- Pre-existing failures ja logadas no loop permanecem categorizadas como pre-existing; **nao viram
  regressions**.

## 2. Typecheck / TSC

- Roda a checagem de tipos da stack (`tsc` em TypeScript/monorepo Node; o equivalente na stack).
  Critico em monorepo TypeScript — pega tipagem cruzada que os testes de cada SI nao pegam.
- Saida nao-zero e tratada como hard-fail global (retry ate o limite; senao entra em `Regressions`).

## 3. Build do monorepo

- Roda o build do projeto (`build` do monorepo). Detecta quebras que testes e typecheck nao pegam
  (config de bundler, imports circulares, artefatos ausentes).
- Aqui tambem cabem comandos de alinhamento/formatacao que o projeto exigir no fechamento.

## 4. Checar deliverables x deliverable checklist

- Le o **deliverable checklist** da fase (do `plan.md`, cruzado com o Component Overview do `spec.md`).
- Para cada deliverable/arquivo listado: existe, o papel descrito esta visivel, e os contratos
  (exports, rotas, schemas) batem dentro das regras de adaptacao do 5.2.
- Deliverable/arquivo/export/contrato faltando -> `Missing from spec`. Lista nao-vazia **impede
  status `success`** (vira `incomplete`).
- **Contract re-check** (quando ha `contract.md`): cada superficie de interface (endpoint, payload,
  status code, schema) e cruzada contra o implementado; divergencia -> `Contract violations`
  (immutable core — nao relaxa por override; lista nao-vazia impede `success`).

## 5. Gate de execucao real (smoke check de runtime — contra o ARTEFATO BUILDADO)

> **Regra dura (fase do ciclo): "teste verde em TS != produto no build".** 100+ testes verdes NAO provam
> o produto: os testes rodam sobre a fonte (TypeScript/dev-server), o app roda o **artefato buildado**
> (`dist`/JavaScript). Um asset nao-TS ausente do build (template Handlebars, `.json`, `.hbs`) da erro
> SILENCIOSO — nenhum teste pega, so o runtime do build quebra (500 no primeiro endpoint). Por isso o
> smoke NAO roda contra o `start:dev`/TS: roda contra o que sera implantado.

- Se a fase produz superficies de runtime nao exercitadas nos testes (app, endpoint, migration, CLI),
  faz um **exercicio final** contra ambiente local, mas **a partir do ARTEFATO BUILDADO** quando a
  stack tem etapa de build (rodar o `dist` / `start:prod`, nao o `start:dev` em TS): subir o app do
  build, conectar ao **banco real**, `GET /` = 200, migration roda, e **bater no primeiro endpoint
  real da fase** (nao so o health-check). Erro de config = falha explicita, nao "teste verde".
- **Check de assets nao-TS no dist (fase do ciclo).** Antes/durante o smoke, verificar que os assets
  nao-compilaveis que o runtime carrega (templates Handlebars/`.hbs`, `.json`, arquivos estaticos)
  foram **copiados para o `dist`** e estao sob `watch` no dev. Concreto em NestJS: `nest-cli.json`
  declara `compilerOptions.assets` (com `watchAssets: true`); a lista de assets do build cobre TODO
  arquivo nao-TS que o codigo le em runtime. Asset que o codigo carrega mas nao esta no dist ->
  **falha do smoke** (nao soft-fail): e o bug silencioso que os testes nao pegam.
- Ambiente que nao pode ser levantado -> cada smoke check pulado vai para `Soft-fails`; **nao** faz
  upgrade para `success`: verificação obrigatória sem execução mantém `incomplete`, com causa e retomada.
  **Asset ausente do dist NAO e soft-fail** — e falha dura de build (o produto quebra em runtime).

## 6. Gate de seguranca (ADITIVO — so se o spec tem bloco NFR)

- Se o `spec.md` tem bloco NFR de seguranca (`NFR-SEC-*` / `NFR-PRIV-*` / `NFR-OBS-*`), LEIA
  `references/seguranca-no-implement.md` e rode a trilha transversal aqui, alimentando a decisao de
  status. **Um NFR sem teste que passa reprova o fechamento**, mesmo com toda a validacao funcional
  verde — nao ha "success com ressalva de seguranca". Se o spec nao tem esse bloco, pule (economia).

## 7. Decisao de status + relatorio final consolidado

Status derivado **exclusivamente** deste fechamento (nunca de "as fases commitaram"):

- **`success`** — suite completa verde, typecheck e build verdes, todo deliverable presente, todo
  teste de AC passa no re-check, sem contract violations, todo smoke check obrigatório passou com prova, e (se
  aplicavel) o gate de seguranca passou.
- **`completed with regressions`** — SIs commitaram mas a suite/AC/contract descobriram falhas nao
  resolvidas.
- **`incomplete`** — falta deliverable ou prova de uma verificação obrigatória, inclusive teste, typecheck, build ou smoke pulado por ambiente/override.
- **`aborted at SI <N>`** — a run parou no loop antes de chegar aqui (trava de tentativas escalada,
  dependencia faltando).

> **`success` confirma somente a verificação da implementação.** A avaliação de aceite em sessão independente permanece obrigatória em lean e full. Não declare fase/feature concluída; `sdd-evaluate` abre o gate humano somente após automático clean.

O **relatorio final consolidado** (chat efemero, formato em `references/step-7-final-report.md`) traz
o status, o checklist de AC re-checado contra testes rodados de novo, `Missing from spec`,
`Contract violations`, `Regressions`, `Deviations`, `Soft-fails`, `Pre-existing failures`,
`Overrides applied/ignored` e o resumo do estado externo consolidado. Esse registro permanece no destino externo confirmado, vinculado ao checkout e à revisão; suas observações são comunicadas no chat, sem gerar memória versionada no projeto.

## 8. Preparar o gate humano para a avaliação independente

Quando há runtime, prepare o roteiro no chat ou no destino externo confirmado, se um arquivo executável for indispensável. Use `.http`/Postman ou o equivalente da superfície, com happy path, sad paths e inspeção do estado persistido aplicável. Use dados sintéticos, sem copiar tokens ou segredos.

Entregue o roteiro à sessão independente de `sdd-evaluate`, tanto em lean quanto em full. O resultado permanece `human-pending` enquanto a avaliação automática ou a decisão humana não foram concluídas. A IA não concede `human-pass`, não executa o roteiro em lugar do humano e não declara a feature concluída. `skip human test` só cabe sem runtime e com motivo; a regra normativa é `sdd-evaluate/references/teste-humano-gate.md`.

Uma decisão humana já informada precisa corresponder à revisão avaliada e só é registrada após automático clean. `human-fail` segue à triagem; não desaparece ao produzir um novo checkpoint. `sdd-delivery` verifica avaliação, revisão e integração antes de consolidar o progresso.

## Passagem para avaliação

O fechamento comunica no chat a prontidão, os testes e as lacunas para `sdd-evaluate`, indicando o registro externo e sua revisão quando disponíveis. A sessão avaliadora segue o contrato em full e a matriz da spec em lean. O formato do gate humano não autoriza gravar relatório, roteiro ou evidência no repo; esses dados continuam no chat ou no destino externo confirmado.

## Saida

Status de verificação da implementação, relatório no chat e roteiro preparado quando aplicável. Estado e provas ficam no destino externo confirmado, ou a persistência é declarada pendente. A execução termina com a passagem à avaliação independente, sem conceder aceite nem conclusão da entrega.
