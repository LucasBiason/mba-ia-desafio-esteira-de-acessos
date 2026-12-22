# Corpo obrigatório do Pull Request

Use sempre `../templates/pull-request.md`, versionado como `minibrain:pr-template:v1`. Um template já existente no consumidor pode acrescentar campos dentro das seções canônicas; não substitui o contrato, não remove a matriz nem seus estados. A descrição final precisa servir a um revisor sem histórico da conversa: problema, comportamento final, features incluídas, limites, mudanças reais de requisitos, qualidade e pendências. Evite cronologia do agente, tentativas abandonadas, nomes locais de pessoas e atribuição de IA. Autoria única, sem coautores.

## Preparação externa e validação

1. Confirme o diff da entrega, revisão de código e cada feature realmente incluída. Consuma explicitamente `evaluation.json` e o parecer externo de `sdd-evaluate`, no diretório de evidências autorizado na sessão. Não criar laudo/manifesto falso para cumprir o formato. Um resultado legado só pode ser normalizado a partir das provas existentes; lacunas permanecem não executadas/bloqueadas ou voltam à avaliação.
2. O manifesto associa cada feature à fonte de aceite com hash e arquivos avaliados. Em lean, cobre cada par critério/teste da seção 7; em full, cada vínculo critério/item P0D. O CLI confere fonte, revisão Git, conteúdo dos arquivos/provas e cobertura integral. A revisão avaliada deve existir e ser ancestral do HEAD. O SHA-256 de cada fonte/arquivo deve corresponder tanto ao blob Git `revision:path` quanto ao arquivo atual, em bytes brutos, incluindo EOL; hashes só da working tree não vinculam a avaliação à revisão. Commit posterior de entrega pode avançar o histórico se os hashes avaliados permanecem iguais. Conteúdo avaliado alterado ou histórico sem essa revisão exige reavaliação proporcional e novo manifesto.
3. Gere o rascunho **fora do consumidor**:

   ```sh
   python3 .harness/skills/sdd-delivery/scripts/validate_pr.py --root "$PROJECT_ROOT" --manifest "$EVIDENCE_DIR/evaluation.json" --feature F01 --render > "$EVIDENCE_DIR/pull-request.md"
   ```

4. Preencha resultado, escopo/requisitos, qualidade/revisão, pendências/limitações e changelog. Preserve a matriz derivada e a tabela de `supplemental_results` sob cada feature, com **passou/falhou/não executado/bloqueado**, observações executadas, provas relativas com hash e **aceite humano separado**. Inclua mudanças de PRD/spec confirmadas e links relativos canônicos. Mantenha cada feature visível; não resumir toda a entrega numa única feature se o diff incluir várias.
5. Inclua nas observações/qualidade trechos sanitizados e resultados que permitam avaliar as asserções sem acesso à sua máquina. Arquivos relativos e hashes identificam a prova; não são links públicos. Só adicionar anexos ou URLs reais já publicados no escopo autorizado. Nunca inventar URL, anexar segredo ou usar `file://`, caminhos absolutos locais ou nomes/dados pessoais. Registre os limites dos cenários: cobertura da matriz não garante ausência de bugs.
6. Valide o **corpo exato** antes de publicar:

   ```sh
   python3 .harness/skills/sdd-delivery/scripts/validate_pr.py --root "$PROJECT_ROOT" --manifest "$EVIDENCE_DIR/evaluation.json" --feature F01 --body "$EVIDENCE_DIR/pull-request.md"
   ```

Repita `--feature` em ambos os comandos para cada feature incluída. O CLI falha se faltar template/seção, resultado, cobertura, prova de passou/falhou, integridade, revisão ou se o corpo mudar/omitir a matriz. Também detecta candidatos a caminhos absolutos POSIX de arquivo/múltiplos segmentos, drives Windows e UNC, indicadores comuns de segredos, credenciais ou parâmetros de autenticação em URLs e coautoria/atribuição. Conteúdo derivado da matriz é escapado; comentários extras ou HTML livre no corpo são rejeitados para impedir ocultação visual das linhas. Use Markdown nas seções. URLs HTTP(S) e notação explícita de endpoint ou método HTTP são tratadas como rotas, não como caminhos de arquivo. A sintaxe não resolve toda ambiguidade de linguagem: isso não substitui inspeção manual de privacidade, revisão semântica das provas nem leitura do diff. Os próprios argumentos `--manifest`/`--body` também rejeitam caminhos protegidos e symlinks para eles antes de ler conteúdo.

Use `--ready` antes de declarar aceite/conclusão ou pronto para merge: exige automático clean e `human-pass` informado pelo humano, ou `skip human test` justificado sem runtime. Um PR em rascunho/para revisão pode registrar `human-pending`, testes não executados ou bloqueios, mas não declarar a feature concluída. A IA nunca concede o aceite humano. Resultados suplementares falhos ou inconclusivos participam do mesmo estado automático e bloqueiam `--ready`; uma matriz verde não os anula. Se um risco exige `requires_human_decision: true`, skip de runtime não substitui a decisão explícita. Falhas críticas de produto impedem declarar pronta a entrega; encaminhe à correção.

## Publicação autorizada

Confira remoto exato, base, branch de trabalho, PR existente e autorização persistente da sessão, conforme `guardrails-permissao.md`. Preserve a allowlist `github.com`/`api.github.com` e negação dos demais; YAML não é ACL nem altera permissões reais do cliente. Preparação e validação locais não usam rede. Sem condição de publicação, mantenha o corpo revisável externo e informe o impedimento.

Para texto multilinha, use argumento estruturado ou arquivo de corpo externo com quebras reais (`--body-file` no cliente gh). Crie/atualize o PR existente, preserve discussão/histórico e confira link **e conteúdo retornado**. Um push ou PR não observado no destino não pode ser declarado publicado. Não criar relatórios de entrega, QA ou evidências no consumidor, mesmo ignorados. A abertura do PR registra revisão; integração e aceite têm gates próprios.
