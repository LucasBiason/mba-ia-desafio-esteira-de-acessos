# Loop por SI — Um Step Implementation por Vez

> Mini-skill (uma responsabilidade): percorrer a task list **um SI por vez, sem paralelo**, na ordem
> do mapa de dependencias. Este e o coracao da execucao (fase do ciclo): para cada SI, ler o plano ->
> carregar boas praticas on-demand -> implementar as technical actions no escopo -> carregar o guia
> de testes e rodar **so os testes daquele SI** -> tratar a trava de 3 tentativas -> marcar `completed`
> e atualizar o estado externo. A distincao "o que roda ENTRE cada SI vs. NO FIM" e o contrato de
> execucao e vive em `references/task-list.md` — aqui esta o **corpo do loop**.

## Invariante do loop (nao depender da interpretacao do modelo)

- **Um SI por vez, sem paralelo** — mesmo que subagentes pudessem ser lancados ("haveria outras
  consequencias"). O anti-padrao proibido e "implementar todos e testar no fim": acumula erro,
  difunde o diagnostico e estoura tokens.
- **Exatamente um item `in-progress`** a qualquer momento. Antes de abrir o proximo SI, o atual tem
  de estar `completed`.
- **Ordem = mapa de dependencias.** Nao pular um SI cujo predecessor ainda nao esta `completed`.

## Passos por SI (na ordem)

Para cada SI da task list, na ordem:

1. **Marcar `in-progress`** (`[~]`). Ler do `plan.md` o bloco daquele SI: descricao, technical
   actions, testes do SI, dependencias, criterios de aceitacao.
2. **Carregar boas praticas on-demand** — so o guideline de stack pertinente ao SI atual (python/
   fastapi/pytest, react/typescript, clean-arch, playwright). Nao carregar guideline que o SI nao usa
   (o guia é selecionado conforme a stack confirmada do SI).
3. **Implementar as technical actions** no escopo do SI. O `contract.md` (quando presente) e restricao
   ativa da superficie de interface; adaptacao a divergencia interna e logada em `Deviations`
   (regras completas em `references/step-5-execute-phases.md` 5.2).
4. **Carregar o guia de testes** do projeto e **escrever + rodar SO os testes daquele SI** — a suíte global fica para o fechamento. Execute também um build/check focal quando o plano do SI o exigir para comprovar seu runtime. O guia de testes e carregado como skill/reference no
   momento de escrever os testes, nao antes.
5. **Trava de tentativas** (ver abaixo). Só marque `completed` (`[x]`) com prova dos testes e verificações obrigatórias do SI. Um teste pulado, indisponível ou falho mantém o SI `in-progress`, com causa e condição de retomada; não libera seus sucessores.
6. **Atualizar o estado externo disponível** — status do SI, testes, resultados e observações, vinculados ao checkout/revisão (`references/progress-file.md`), **antes** de avançar. Sem destino externo acessível, comunique esses dados e a persistência pendente no chat; não crie arquivo no consumer nem prometa retomada durável.
7. **Commit do checkpoint autorizado** (5.4): stage **apenas** os arquivos elegíveis da implementação do SI; nunca `git add -A`. Estado, relatórios, roteiros e provas ficam externos e não entram no commit. Registre o hash resultante no estado externo, sem novo commit para esse registro.
   O commit por checkpoint protege a codebase e permite reinicio sem perda. **A skill nao decide
   sozinha commitar coisas fora do escopo do SI, e nao abre PR** — o PR e passo humano.
8. **Avancar** para o proximo SI.

> Um `completed` so e legitimo quando o checklist de "done" de 5.2 vale (arquivos existem com o
> conteudo descrito, contrato de interface do SI bate, validacao do SI passou). **Escrever os
> arquivos nao e `completed`.** Marcar `completed` com teste vermelho e proibido.

## Trava de 3 tentativas + escalonamento humano (gate anti-desperdicio)

O gate central da fase do ciclo. Se os testes de um SI **falham (hard-fail)**:

1. **Ler o erro**, procurar a **causa-raiz**, ficar no **escopo** do SI, **sem atalho**.
2. Ajustar o codigo e **re-rodar so os testes daquele SI**. A primeira execução que falhou já é a tentativa 1; cada nova execução com falha atribuível ao SI incrementa o mesmo contador.
3. Repetir ate o limite. **Default = 3 tentativas** (ajustavel por override `no retry limit` / `max N`).
4. **Ao atingir o limite -> PARA e escala para intervencao humana** ("pedir ajuda aos
   universitarios"): a run **pausa** para o humano resolver, o SI permanece `in-progress` (nunca
   `completed` com teste vermelho). Nao queimar tokens num loop travado — esse e o motivo do gate.

Distincao de falhas (regra completa em `references/step-5-execute-phases.md` 5.3):

- **hard-fail** (saida nao-zero atribuivel a codigo desta run) -> conta no budget de retry.
- **soft-fail** (validacao nao consegue executar: e2e sem browser, credencial externa ausente) ->
  skip + log, **não** conta no budget. O código pode ser escrito, mas a verificação obrigatória continua pendente e não permite marcar o SI `completed`.
- **pre-existing failure** (já falhava antes desta run) -> confirme a origem com baseline e registre, sem contar no budget. Se comprometer uma verificação obrigatória deste SI, preserve a pendência; ausência de atribuição não é prova de aprovação.

## Carregamento nao-deterministico de skills auxiliares

- A skill **pode decidir sozinha** carregar auxiliares (ex.: o guia de testes) — comportamento
  **nao-deterministico** ("pode haver execucoes em que ele nao carrega agora"). A instrucao explicita
  do passo 4 reduz essa variabilidade, mas a skill **preve** o ponto de decisao: se os testes do SI
  falham por padrao de teste nao reconhecido, reforcar o carregamento do guia antes de contar a
  tentativa como perdida.

## Modo padrao vs. modo continuo (politica de controle entre SIs)

- **Modo padrao (default):** ao marcar `completed` + atualizar estado externo, a skill **pergunta ao
  usuario se continua** para o proximo SI. Pausa entre SIs (override `pause between phases`).
- **Modo continuo (explicito, `loop`/sem Stop):** segue sem parar — mas **ainda** marca `completed`
  **e** atualiza o estado externo **antes** de avancar (senao "esquece" e sai dos trilhos). O continuo
  **precisa ser pedido explicitamente** e **nao e recomendado**: mesmo com janela de 1M "nao ha como
  saber" se havera problema; a IA e melhor executando uma tarefa por vez.

## Gestao de janela de contexto (embutida no loop — fase do ciclo/20)

**Um SI por vez** e a defesa primaria de janela: mantem sobra para investigar/corrigir quando um SI
agarra. A política completa (limites observados do cliente, registro antes da compactação, retomada e telemetria como **métrica de qualidade**, nunca erro de teste) vive na **fonte de verdade unica** `references/janela-de-contexto.md` — LEIA-A ao gerir a
janela durante o loop. Nao duplicar a regra aqui (anti-drift).

## Gate de execução real por SI que produz runtime

Se o SI produz superficie de runtime (rota HTTP, migration, comando CLI, pagina UI) que os testes
unitarios nao exercitam, **exercita de verdade** antes de declarar `completed`: subir o app/dev
server, conectar ao **banco real** (nao so rodar dentro do container sem conexao), confirmar o boot.
Erro de config vira **falha explicita no boot**, nao bug latente. Se o ambiente nao pode ser
levantado nesta run, loga sob `Soft-fails` — **nunca** declara `completed` em silencio. Fail-fast de
env tipado (porta como numero, validada) e o padrao que o SI deve produzir.

## Retroalimentacao do plano (quando o SI expoe lacuna)

Quando a execucao expoe uma lacuna do plano (env var ausente, `localhost` em vez do host do banco,
`.env` nao carregado nos testes, padrao de teste nao reconhecido), **registra em `observacoes fora
de escopo` no estado externo** — essas observacoes retroalimentam as decisoes tecnicas / rules / o
plano da proxima fase (conecta com `close-feature`). A skill nao corrige o plano sozinha no meio do
loop; ela captura a lacuna para o passo de fechamento e para o humano.

## Saida

Task list percorrida ate o fim (todo SI `completed`, ou run pausada/abortada preservando os SIs ja
commitados e o estado externo atualizado). Alimenta o fechamento da fase (`references/fechamento-fase.md`).
