> Mini-skill (uma responsabilidade): tratar ambiguidades e casos de borda, distinguindo o comportamento single-feature (PERGUNTA) do Batch Mode (AUTO-ACCEPT documentado). Ler ao encontrar ambiguidade em qualquer step.

# Edge Cases — single-feature (perguntar) vs batch (auto-accept)

A distincao central: no fluxo **single-feature** (interativo, Steps 1-6) varios edge cases PERGUNTAM ao usuario; no **Batch Mode** a linha correspondente da Auto-Accept Policy (ver `batch-mode.md`) sobrepoe e o sub-agent NUNCA pausa para perguntar — aplica somente propostas técnicas de baixo risco e documenta em Assumptions/Decisions. Questões de produto, segurança, contrato ou alto impacto voltam ao orquestrador e bloqueiam o rascunho afetado.

> **Batch Mode precedence:** qualquer edge case abaixo que instrua o sub-agent a "perguntar ao usuario", "confirmar" ou "aprofundar a entrevista" e sobreposto pela linha correspondente da Auto-Accept Policy. Edge cases de nivel de orquestrador ("Multiplos PRDs", "Referencia de feature ambigua", avisos de dependencia) sao resolvidos uma vez em B.1-B.3, antes do dispatch.

## Os 4 edge cases que divergem entre os modos

Estes sao os casos onde single-feature e batch se comportam de forma OPOSTA (single pergunta / batch auto-aceita). Sao a contraparte direta das linhas de mesma natureza na Auto-Accept Policy.

| Edge case                                                                                                                                    | single-feature (interativo — PERGUNTA)                                                                                                     | Batch Mode (auto-accept — NAO pergunta)                                                                                              |
| -------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| **No codebase patterns found** (codebase nao-vazio, mas o Pattern Discovery do Step 1.3 nao retornou nada)                                   | Pede ao usuario para **confirmar o uso de best practices da industria OU fornecer uma referencia** de padrao a seguir. Nao assume sozinho. | Fall back para best practices da industria para a stack detectada; **documenta como assumption explicita**.                          |
| **Feature requires new technologies not present in the codebase** (a feature exige nova dependencia/tecnologia que o codebase ainda nao usa) | **Lista as novas dependencias**, pede confirmacao ao usuario e **documenta em decisions**.                                                 | Propõe com fonte e impacto; a nova dependência continua pendente de aprovação do rascunho. Questão de alto impacto volta ao orquestrador.                                                   |
| **Multiple conflicting patterns in the codebase** (o codebase tem padroes concorrentes para a mesma coisa)                                   | **Apresenta ambos, pergunta qual seguir** e documenta a escolha.                                                                           | Escolhe o mais frequente (ou o mais recente em empate); **documenta a escolha**.                                                     |
| **Description too vague** (a definicao da feature no PRD e fina e deixa muitas decisoes em aberto)                                           | **Aprofunda a entrevista** (vai mais fundo, ramo por ramo) — **NAO assume defaults em silencio**.                                          | Bloqueia lacunas de produto, segurança ou contrato e devolve ao orquestrador; default técnico de baixo risco fica como proposta rastreável. |

Regra pratica: no single-feature, ambiguidade tecnica vira PERGUNTA (o usuario esta presente); no lote, uma decisão técnica de baixo risco pode virar proposta documentada. Lacuna obrigatória continua pendente e precisa de esclarecimento pelo orquestrador.

## Demais edge cases (comportamento unico, sem divergencia entre modos)

- **No PRD found:** PARE e mande gerar um antes com `sdd-prd`. Nao rode a skill sem PRD.
- **Feature not found in PRD:** lista as features disponiveis e pergunta qual era a intencao.
- **Ambiguous feature reference:** se o input casa varias features (ex.: "upload" casa F03 e F11), lista os candidatos e pede desambiguacao. (No batch, resolvido pelo orquestrador em B.1.)
- **Multiple PRD files in the project:** pergunta ao usuario qual PRD usar.
- **Dependency not yet implemented:** avisa (ex.: "F08 depends on F07, which is not yet implemented. Continue anyway?") e so segue se confirmado — a spec ainda pode ser gerada; ordem de implementacao e decisao do usuario. (No batch, tratado em B.3.)
- **Empty/scaffolded-only codebase (primeira feature):** pula o Pattern Discovery e pergunta as questoes transversais de stack inline no Step 2. Features seguintes leem o codebase.
- **PRD sem blocos Core Scope / Full Scope para a feature:** pula a scope question; assume full scope.
- **PRD so tem Core Scope (sem Full Scope additions):** assume scope = Core; nao pergunta.
- **Sanitizing feature name para kebab-case:** lowercase; espacos -> hifens; remove chars fora de `[a-z0-9-]`. Ex.: `F07. Background Video Processing Pipeline` -> `F07-background-video-processing-pipeline`.

## Edge cases exclusivos de Batch Mode

Detalhados em `batch-mode.md`; resumidos aqui para completude:

- **Cross-wave batch input:** rejeita apontando o Dependency Graph (waves rodam sequencialmente; o codebase acumula padroes entre waves). Nao auto-divide em dois batches — o usuario roda a wave anterior primeiro, implementa, depois roda a proxima.
- **Unknown wave reference:** lista as waves disponiveis e pede esclarecimento.
- **Batch contains a feature already spec'd:** o plano consolidado marca "already has spec"; default e pular. O usuario pode pedir regeneracao explicitamente na confirmacao.
- **Batch contains a feature whose external dependency is not implemented:** marca "dependency missing — will abort"; gera as demais e reporta a abortada no resultado final. Dependencia satisfeita por outra feature do mesmo batch nao conta como faltante.
- **Batch com multiplas Foundation em greenfield:** Foundations rodam sequencialmente na ordem do Dependency Graph ("Mode: sequential (Foundation detected)"). Nao-Foundation da mesma wave rodam em paralelo depois.
- **Sub-agent failure in batch:** os outros sub-agents continuam ate o fim. O relatorio final lista sucessos e falhas com motivo. Features falhas podem ser re-rodadas individualmente ou em batch menor.
- **PRD sem ondas documentadas em batch mode:** aceite `Ondas de execução` ou o alias legado `Execution Waves` na seção 8 e confira a tabela ID/Dependências/Onda. Se faltarem a onda ou seus membros, exponha a lacuna; não sintetize ondas.
- **Usuario recusa o plano consolidado (responde "no" em B.4):** aborta limpo. Nenhum sub-agent despachado, nenhum arquivo criado, nenhum estado parcial.
