# Edge Cases

> Mini-skill (uma responsabilidade): resolver as ambiguidades deterministicas do implement-feature. Leia ao encontrar uma ambiguidade em qualquer step. Cada caso tem comportamento unico e deterministico — a skill nao "julga" o que e aceitavel, aplica a regra.

## Abortes antes de comecar (Steps 1, 2, 4)

- **No PRD found:** aborta antes de comecar (`"No PRD found. Pass the path explicitly."`).
- **No spec.md or plan.md:** aborta antes de comecar (`"spec.md/plan.md missing in <folder>."`).
- **Dependency feature not implemented:** aborta no Step 4 com mensagem clara (`"F<target> depends on F<N>, which is not implemented yet."`).
- **Ambiguous feature reference:** lista candidatos, aborta perguntando qual.

## Contrato ausente ou divergente

- **Sem contract.md:** em `ceremony: full`, pare e devolva a pendência à `sdd-spec` antes de instalar dependências, gravar progresso ou implementar. Em lean, o contrato separado é dispensado e a matriz da seção 7 da spec continua obrigatória. Em legado sem cerimônia, identifique a fonte de aceite antes de seguir; não desative a restrição de aceite como soft-fail.
- **Spec e contrato divergem na interface.** Registre endpoints, payloads, status ou schema em conflito. Encaminhe o ajuste dos documentos para `sdd-spec` antes de implementar.
- **Contrato exige superficie impossivel no codebase atual (ex.: dependencia de interface ausente):** trata como contract violation nao-resolvida -> impede `success`; registra em `Contract violations`.

## Durante a execucao (Step 5 / 6)

- **Working tree com alterações no início, inclusive não relacionadas:** o preflight interrompe a entrada. Preserve as alterações e informe a condição de retomada em árvore limpa ou checkout isolado preparado pelo usuário; não faça commit, stash, remoção ou limpeza para contornar a trava.
- **Phase name contains special characters:** fallback para `feat(F<ID>): implement phase <N>`.
- **Retomada após execução parcial:** confirme cada SI pelo progresso e sua evidência, conforme Step 5.1. Nunca pule a fase inteira por um checkpoint. Mudanças não commitadas permanecem preservadas. A exceção de retomada sem commits exige a conferência integral de origem, documentos, diff e hashes descrita no preflight; alteração desconhecida mantém o bloqueio.
- **Hard fail past the retry limit on a step that isn't part of any AC:** aborta mesmo assim — a skill nao pode julgar quais falhas sao "aceitaveis". Um `skip tests` autorizado suspende a execução, mas preserva a verificação pendente e não concede `completed` ou `success`.
- **External tool emits warnings, not errors:** warnings nao sao falhas. So saidas **nao-zero** contam.
- **Override contradicts the core contract** (ex.: `simplify the spec, drop requirements`): ignora, loga sob `Overrides ignored`, prossegue com o spec completo.

## Descoberta e conteudo faltante

- **Validation commands not discoverable:** se `package.json` / arquivos de config nao revelam comandos lint/typecheck/test, registre cada comando faltante e a cobertura pendente; não marque o SI `completed` sem prova obrigatória.
- **PRD has no AC content for this feature:** pare antes de implementar e encaminhe à `sdd-spec`; aceite vazio não comprova conclusão.
- **PRD has no dependency content:** pula o Step 4 e prossegue.
- **Commit-message style is inconsistent in recent history:** fallback Conventional Commits `feat(F<ID>): <phase name>`.

## Regra pratica

A skill nunca inventa julgamento sobre "o que e aceitavel": ou tem regra (aplica), ou aborta com mensagem clara, ou soft-fail com log. Nada fica silencioso.
