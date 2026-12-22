# Step 5 — Executar os SIs da fase

> Mini-skill (uma responsabilidade): executar cada SI da fase selecionada, na ordem do plano. Subdividido em 5.1 a 5.5. A unidade de trabalho, validação, retomada e checkpoint é o SI. Todas as regras de Git e a fonte de aceite da cerimônia continuam válidas.

## 5.1 — Skip if already done

- Leia os IDs exatos dos SIs no `plan.md` e seu registro externo. Confira o vínculo ao checkout, à revisão e aos hashes dos documentos, conforme `progress-file.md`.
- Para pular **um SI**, confirme individualmente seu estado `completed`, os arquivos e critérios realizados e a evidência da validação pertinente: comando ou ação, resultado observado e revisão/artefato correspondente. Confira que a evidência continua aplicável ao estado atual.
- Quando houver checkpoint, localize o commit desse SI e confira seu diff. A mensagem deve identificar a feature e o ID exato do SI; a mensagem, sozinha, não comprova conclusão. Uma busca inicial no histórico pode ser ampliada quando o checkpoint não estiver nos commits recentes.
- Um commit que menciona apenas a feature, a fase ou seu ordinal **nunca** conclui a fase nem seus demais SIs. O primeiro checkpoint da fase não permite pular seus sucessores.
- Se o progresso ou a evidência individual estiver ausente, ambígua ou desatualizada, mantenha o SI `pending`/`in-progress` e verifique o que falta sem descartar trabalho existente. Não transforme uma suposição em `completed`.
- Um override sem commits usa o registro individual e a comprovação dos artefatos; ausência de commit não autoriza deduzir conclusão nem exige refazer trabalho já comprovado.

## 5.2 — Implement

- Leia as seções de `spec.md`, `plan.md` e da fonte de aceite relevantes ao SI atual.
- Consulte o **guideline de stack** pertinente ao SI (python/fastapi/pytest, react/typescript, clean-arch, playwright).
- Edite/crie os arquivos para cumprir somente as ações desse SI.

### O que conta como `completed` para um SI

Tudo o seguinte, nao apenas "escrevi o codigo":

- Todo arquivo atribuído ao SI no plano e no **Component Overview do spec.md** existe e contém o conteúdo descrito.
- Todo contrato (API, schema, function signature) desse SI bate com o que foi escrito. A fonte de aceite full ou lean restringe o comportamento e a interface — divergência é uma **contract violation**, não uma adaptação aceitável.
- As verificações obrigatórias em 5.3 passaram com prova. Testes pulados ou indisponíveis não contam como aprovação.
- Se o SI produz **comportamento em runtime não coberto por testes unitários**, exercite-o contra um ambiente local e registre a prova. Um impedimento ambiental fica explícito em `Soft-fails` com a verificação pendente; não equivale a prova executada. O fechamento exige o smoke do artefato compilado quando houver build.

> Escrever código sem validar não basta para `completed`. O estado da fase e o aceite humano permanecem separados do checkpoint de um SI.

### Adaptacao a divergencias (esperada)

Adapta quando a realidade diverge do spec em **detalhe interno** (coluna `pinned` no DB vs `isPinned` no spec, nome de arquivo de componente diferente, path levemente diferente, tipos estruturalmente compativeis). Specs nunca sao 100% fieis a realidade — adaptacao e esperada. **Registra cada adaptacao numa lista `Deviations`** para o report final. **NAO aborta em divergencias menores.**

> Distincao load-bearing: adaptacao vale para **detalhe interno**; a **superficie de interface** fixada no `contract.md` (endpoints, payloads, codigos de status, schema) NAO e adaptavel — divergi-la e contract violation.

### Aborta a run inteira apenas em

- **Feature de dependencia faltando** (geralmente pego no Step 4; se descoberto no meio da fase, aborta aqui).
- **Hard fail alem do retry limit** no 5.3 abaixo.

Dependencias externas faltantes necessarias **apenas por testes** (ex.: credencial de servico externo indisponivel) **NAO abortam** a run — soft-fail no teste afetado. O codigo de implementacao que chama o servico ainda e escrito.

## 5.3 — Validate

Descubra os comandos nos manifests/configurações da stack e execute **somente os testes e verificações focais atribuídos ao SI**. A suíte completa, typecheck global e build global pertencem ao fechamento. Um build ou check focal explicitamente previsto no SI (por exemplo, produzir o artefato para provar o boot no SI de infraestrutura) deve executar nesse SI; essa exceção não exige repetir a suíte global.

- **Hard fail** = saída **não zero** atribuível ao código desta execução. A primeira saída não zero já conta como tentativa 1; pare na terceira falha atribuível ao SI no mesmo episódio (ou no limite explicitamente configurado). Cada retry lê o erro, ajusta o código e repete a verificação focal. Ao atingir o limite, **pare e escale para intervenção humana**, mantendo o SI `in-progress`; registre o estado e o impedimento, sem avançar aos SIs seguintes.
- Registre cada tentativa com comando, código de saída, hipótese, revisão/hash e resultado. Retomar a skill, mudar a hipótese ou abrir outra sessão não zera o contador do mesmo SI/episódio. Após o limite, só retome com decisão humana ou plano revisto que resolva o bloqueio, identificando essa decisão. Não execute uma quarta tentativa automática por interpretar três retries além da primeira falha.
- **Soft fail** = a validacao **nao consegue executar** neste ambiente (e2e requerendo browser/servidor ausente; teste de integracao requerendo credencial externa nao setada; suite explicitamente marcada como nao-executavel; comando nao encontrado). Registre em `Soft-fails` a causa e condição de retomada. Continue apenas as ações autorizadas do SI atual; uma verificação obrigatória sem prova mantém o SI `in-progress` e impede avançar a sucessores.
- **Pre-existing failure** = validacao falha, mas a falha **nao e atribuivel** a codigo que esta run mudou (mexeu em arquivos nao-relacionados; ja existia no branch antes desta run). Comprove a origem por baseline e registre em `Pre-existing failures`, sem contar no retry budget. Se a falha impedir a validação obrigatória do SI, a conclusão continua pendente.

> Warnings sem saida nao-zero **nunca** sao falhas.

## 5.4 — Commit

Após validação comprovada, ou para preservar um checkpoint parcial explicitamente autorizado (sem marcar o SI concluído quando há verificações obrigatórias pendentes):

- Confira a autorização de commit já fornecida. Reaproveite-a para o mesmo escopo; se faltar ou houver recusa, não execute staging nem commit; preserve o diff e registre a estratégia sem commits e seus hashes. Continue as verificações e os SIs já autorizados. A ausência de autorização de Git não exige nova pergunta nem invalida testes comprovados.
- **Stage apenas os arquivos elegíveis da implementação desse SI** e confira o diff staged (nunca `git add -A` / `git add .`). O estado operacional, as provas, os relatórios e os roteiros ficam fora do repo e nunca entram no checkpoint. Confira procedência e necessidade de cada documento antes de incluí-lo.
- Faça um checkpoint que identifique a feature e o **ID exato do SI**, respeitando o estilo do projeto. Fallback: `feat(F<ID>): <SI-id> <titulo>`. Confira o hash e o diff resultantes e registre essa referência somente no estado externo para a retomada.
- Commit **no branch atual**. **Nao cria nem troca branch. Nao pula hooks** (`--no-verify` proibido).

Se um override desabilitou commits (`no commits, just implement` / `single commit at the end`), pula este sub-step e mantem as mudancas no working-tree (ou acumula para o commit final unico).

## 5.5 — Proceed

Atualize o estado externo, ou comunique no chat a pendência de persistência, e siga a política de `si-loop.md`: no padrão, aguarde a decisão para o próximo SI; com modo contínuo já autorizado, avance sem pedir a mesma autorização novamente. Uma falha acima do limite ou dependência ausente interrompe o loop e produz o relato parcial no chat. Não execute o fechamento como se o último SI estivesse concluído.

## Saida

SIs individualmente implementados, validados e registrados, com checkpoint quando autorizado, ou execução interrompida preservando seu estado. O fechamento global começa após o último SI concluído; o relatório de interrupção identifica os SIs pendentes.
