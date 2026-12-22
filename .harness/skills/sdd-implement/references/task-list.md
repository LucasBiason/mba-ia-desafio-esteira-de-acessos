# Task List — Contrato de Execucao (Step 5)

> Mini-skill (uma responsabilidade): a task list e o **contrato de execucao** do Step 5. Ela materializa o que hoje seria implicito — a ordem, o estado e o gate de cada Implementation Step (SI). Sem esse contrato, o modelo pode "rodar tudo no final", acumular erro e estourar tokens. A ordem e o que roda entre cada SI **nao podem depender da interpretacao do modelo**; viram instrucao explicita aqui.

## Por que existe (nao depender de pista semantica)

Na execucao sem contrato, o comportamento certo (implementa 1 SI -> testa -> proximo) so aparece por acaso — a palavra "step" no plano **induz** execucao por etapas, mas isso e fragil (outro nome, outro modelo, outro dia, o comportamento muda). A task list **formaliza** o loop por instrucao explicita, reduzindo a variabilidade entre execucoes. E o esqueleto do Step 5, nao um enfeite.

## Formato do artefato (task list)

Um item por **Implementation Step (SI)** declarado no `plan.md`, na **ordem do mapa de dependencias** da fase. Cada item carrega identificador, titulo e status.

- **Identificador:** `SI<fase>.<indice>` (ex.: `SI02.1`, `SI02.2`) exatamente como no `plan.md`. Nao renumerar.
- **Titulo:** o titulo do SI no `plan.md` (curto, verbo concreto).
- **Status:** um de `pending` | `in-progress` | `completed`. Estado inicial de todo SI = `pending`.

Formato de referencia (checklist de contrato, mantido no report / rastreio efemero da run):

```text
Task list — Fase <N> (ordem = mapa de dependencias)
  [ ] SI<N>.1  <titulo>            status: pending
  [ ] SI<N>.2  <titulo>            status: pending
  [ ] SI<N>.3  <titulo>            status: pending
  ...
```

Marcacao de status ao longo da run:

```text
  [~] SI<N>.1  <titulo>            status: in-progress   <- exatamente UM item in-progress por vez
  [x] SI<N>.1  <titulo>            status: completed
```

Convencao dos marcadores: `[ ]` = pending, `[~]` = in-progress, `[x]` = completed. **No maximo um item `in-progress` a qualquer momento** — a invariante que garante "um SI por vez".

> A task list vive no chat e, quando houver destino externo confirmado, no registro operacional vinculado ao checkout/revisão. Não é arquivo a criar no consumer nem artefato versionado. A evidência individual de cada SI é conferida pelo Step 5.1; uma mensagem de fase ou progresso agregado não substitui essa prova. Sem destino externo, a persistência fica pendente.

## Regra dura — um SI por vez, sem paralelo

- Percorre a task list **na ordem do mapa de dependencias**, **um SI por vez**, **sem paralelo** — mesmo que subagentes pudessem ser lancados. O anti-padrao proibido e "implementar todos e testar no fim": ele acumula erro e difunde o diagnostico.
- **Exatamente um item `in-progress`** enquanto o loop roda. Antes de abrir o proximo SI, o anterior tem de estar `completed`.
- Nao pular um SI cujo mapa de dependencias aponta um predecessor ainda nao `completed`.
- Teste ou runtime obrigatório sem prova mantém o SI `in-progress`, com causa e retomada, mesmo quando o impedimento é ambiental ou anterior à execução. Não avance a sucessores que dependem desse SI.
- Somente SIs com conclusão individual comprovada no Step 5.1 entram como `completed` e não são reprocessados. Um checkpoint de outro SI ou da fase não conclui esse item.

## Como marcar status (o loop por SI)

Para cada SI, na ordem:

1. **Marcar `in-progress`** (`[~]`). Ler do `plan.md` o bloco daquele SI: descricao, technical actions, testes do SI, dependencias, criterios de aceitacao.
2. **Implementar as technical actions** no escopo do SI (segue as regras de 5.2: guideline de stack para os padroes, contrato como restricao ativa da superficie de interface, adaptacao logada em `Deviations`).
3. **Rodar SO os testes daquele SI** (ver "O que roda ENTRE cada SI" abaixo). Trava de retry vale aqui (hard-fail: retry ate o limite, default 3; soft-fail: skip + log; pre-existing failure: log, nao conta no budget) — regra completa em `references/step-5-execute-phases.md` 5.3.
4. So quando os testes do SI passam (todos os hard-fails resolvidos): **marcar `completed`** (`[x]`) e seguir para o commit do checkpoint (5.4).
5. **Avancar** para o proximo SI (5.5).

Um `completed` so e legitimo quando o checklist de "done" de 5.2 vale (arquivos existem com o conteudo descrito, contrato de interface do SI bate, validacao do SI passou). **Escrever os arquivos nao e `completed`.**

## O que roda ENTRE cada SI vs. NO FIM (o contrato)

A distincao e o coracao do contrato — o que roda a cada iteracao e barato e localizado; o custo alto (suite inteira, typecheck global, build) fica para o fechamento, **uma vez**.

**ENTRE cada SI** (a cada iteracao do loop, apos implementar as technical actions):

- Rodar **somente os testes daquele SI** (nao a suite inteira) — os testes acoplados ao SI no `plan.md`.
- Fazer o checkpoint autorizado do SI (5.4), staging **apenas** arquivos elegíveis da implementação. Nunca incluir registro externo, relatos ou provas; o hash do checkpoint é registrado externamente para a retomada.
- Marcar o SI `completed` na task list.

**NO FIM** (apos o ultimo SI `completed`, no Step 6 — Final Verification):

- Rodar **toda a suite de testes** (full-suite re-run).
- Typecheck / build do projeto (quando a stack tem: `tsc`, build do monorepo).
- Checar **deliverables x checklist** da fase e o Component Overview.
- Contract re-check + smoke check de runtime + derivacao do status (Step 6.5).

> Consequencia: nunca rodar a suite inteira a cada SI (custo desnecessario + janela de contexto) e nunca deixar o typecheck/build so para "quando der" (o fechamento e obrigatorio). O que roda entre vs. no fim e **instrucao explicita**, nao escolha do modelo.

## Trava de tentativas e gate humano

- Se os testes de um SI falham (hard-fail), a trava de retry do 5.3 vale: ler o erro, achar a causa-raiz, ficar no escopo, sem atalho. Apos o limite (default 3), **para e escala para intervencao humana** — nao queima tokens num loop travado. O SI permanece `in-progress` (nunca `completed` com teste vermelho).
- Overrides de retry (`no retry limit`, `max 5 tries`) e de autonomia (`pause between phases`) ajustam o comportamento do loop sem quebrar a invariante "um `in-progress` por vez" — ver `references/overrides.md`.

## Saida

A task list percorrida ate o fim (todo SI `completed` ou run abortada preservando os SIs ja commitados), pronta para o fechamento do Step 6. O estado final de cada SI (`completed` / `already committed` / abortado) alimenta o report do Step 7.
