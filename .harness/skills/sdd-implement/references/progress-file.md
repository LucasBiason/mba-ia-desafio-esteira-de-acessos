# Estado externo de implementação — retomada por SI

O registro operacional permite retomar os SIs sem depender da memória do chat. Ele pertence à execução, fora do repositório; não é documentação de produto nem arquivo de checkpoint Git.

## Destino e vínculo

- Use o diretório externo de execução já disponibilizado e autorizado na sessão ou pelo cliente. Resolva o caminho real e confirme que ele fica fora do checkout e dos demais repositórios envolvidos, inclusive por symlink. Não presuma acesso global ao filesystem nem crie um destino dentro do projeto, mesmo ignorado.
- Informe o destino no chat. Se não houver destino externo acessível, mantenha o resultado no chat e declare a persistência pendente; não anuncie retomada durável nem use `docs/` como fallback. Reaproveite o destino já definido, sem pedir novamente uma decisão existente.
- Um nome como `implement-state.md` dentro desse diretório é suficiente. Separe os registros por checkout, feature e fase; não use apenas o ID da feature para identificar uma execução.
- Registre o caminho real do checkout, a branch, o HEAD de origem e a revisão atual. Identifique spec, plano e fonte de aceite por caminho relativo e hash de conteúdo. Para trabalho sem commit, registre os caminhos e hashes do diff/arquivos pertinentes, sem copiar segredos.
- O registro, as provas, os logs, os resumos e os roteiros humanos ficam no mesmo destino externo quando forem indispensáveis. Não os crie, copie ou versione no consumer, em `docs/`, em diretório oculto ou ignorado.

## Quando escrever

- No preflight, localize o registro externo correspondente ao checkout e valide seu vínculo antes de reutilizar estados.
- Atualize o SI incrementalmente antes de avançar: status, critérios, verificações, resultado e observações. Após um checkpoint autorizado, registre seu hash **externamente**, sem criar um novo commit para guardar o registro.
- No fechamento, consolide as lacunas e o gate humano no registro externo e comunique o resultado no chat. A documentação de produto continua nos caminhos canônicos das skills de produto.

## Formato de referência

```text
# Implementação — <feature> / <fase>

Checkout real: <caminho confirmado>
Branch: <branch>
HEAD de origem: <hash>
Revisão atual: <HEAD e estado dos arquivos pertinentes>
Spec: <caminho relativo> / <hash de conteúdo>
Plano: <caminho relativo> / <hash de conteúdo>
Fonte de aceite: <contrato full ou matriz lean> / <hash de conteúdo>
Criado em: <ISO datetime>
Atualizado em: <ISO datetime>

### SI<fase>.<indice> — <título exato do plano>
Status: pending | in-progress | completed | aborted
Critérios: <IDs publicados>
Verificação: <comando/ação; resultado observado; prova externa, se necessária>
Artefatos da implementação: <caminhos relativos e revisão/hash pertinente>
Checkpoint: <hash do commit deste SI ou estratégia sem commit autorizada>
Pendências/observações: <descrição neutra, sem dados sensíveis>
```

## Uso na retomada

- Confirme primeiro checkout, feature, fase e versão dos documentos. Um registro de outro checkout ou plano não conclui SIs desta execução.
- Uma mudança de HEAD não apaga o histórico: compare os checkpoints e o diff pertinente. Se o plano, o contrato ou um arquivo afetado mudou, revalide apenas a evidência que deixou de ser aplicável.
- Aplique o Step 5.1 individualmente: estado `completed`, critérios, verificação observada e artefatos/commit correspondentes. Um commit da fase não prova os demais SIs; evidência ambígua mantém o item pendente.
- Sem commits, use o estado externo e os hashes dos arquivos pertinentes. Não refaça um SI já comprovado nem deduza conclusão sem prova.
- Um registro legado dentro do repo não deve ser atualizado, incluído no stage ou removido automaticamente. Preserve o arquivo existente; use apenas informação neutra comprovada para reconstruir o estado externo, sem copiar dados sensíveis.

## Fronteira de escrita e checkpoint

- Atualize somente a seção necessária no registro externo. A gravação depende do acesso real ao destino; estas instruções não concedem permissões globais.
- Não invoque helpers de progresso com destino no checkout, nem use `prd_progress.json` como diário de execução. Um helper que só grava no projeto não atende este contrato.
- O checkpoint Git contém somente os arquivos elegíveis da implementação. Antes do staging, confira procedência e necessidade de cada documento; retire artefatos internos do pacote sem apagar arquivos locais ou histórico do usuário.
- Não registre segredos, tokens, cookies, dados pessoais ou saída sensível. Relate a ocorrência com valores suprimidos quando isso for necessário.

## Saída

Estado externo vinculado ao checkout e à revisão, com prova por SI e referência aos checkpoints autorizados. Resultado no chat; nenhum novo relatório, evidência ou registro operacional dentro do repositório.
