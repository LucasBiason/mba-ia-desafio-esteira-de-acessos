# Revisão no fluxo SDD

`sdd-implement` produz o código a partir da spec e do plano. `sdd-evaluate` executa os critérios de aceite em sessão independente. `sdd-codereview` confronta o diff com a spec, o PRD, os ADRs e os contratos. A entrega segue por `sdd-delivery` quando os bloqueios foram resolvidos.

Use os guias da stack e o recorte do diff para escolher os revisores necessários. Cada achado precisa de localização, comportamento que quebra e evidência. A revisão de complexidade usa `simplificacao.md` dentro desta skill.

Quando uma falha precisa de alteração, `sdd-fix-runner` recebe o problema e o critério. Uma mudança estrutural pode reabrir `sdd-spec`. A sessão que implementou fornece evidências ao revisor e preserva a independência do veredito.

## Resolver e vincular a revisão

Identifique o checkout, a revisão base e a revisão alvo. Para branch/PR, use o merge-base e o diff completo até a revisão alvo, incluindo renomes, remoções e manifests/lockfiles. Para alterações locais, inclua o diff staged, o unstaged e os arquivos novos pertinentes, sem alterar o índice. Registre os hashes dos documentos e dos arquivos não commitados; não confunda `git diff` vazio com ausência de alterações staged ou novas. Filtre caminhos de segredos antes de abrir conteúdo. Sem acesso ao diff ou à fonte de aceite, mantenha a revisão incompleta. Um card externo é opcional; nenhum ticket é criado.
