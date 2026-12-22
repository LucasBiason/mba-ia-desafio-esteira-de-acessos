# Fase 2 — análise de decisões e processo ADR

ADR é uma etapa de `sdd-design-docs`. O processo identifica decisões e seu impacto antes dos diagramas e da consolidação do documento. Leia `decisoes-adr.md` e apenas as referências `adr/` necessárias ao caso.

1. Levante decisões no PRD, documentos arquiteturais, pesquisa técnica, entrevista e seção 3 das specs existentes. Registre contexto, fonte, opções realmente avaliadas, escolha confirmada ou pendente e consequências conhecidas.
2. Avalie os **3 Es** de `adr/decision-check.md`: Estrutural, Evidente e Estável. Para Estrutural ambíguo, use os cinco critérios de desempate: estrutura, irreversibilidade, alcance transversal, contrato de borda e tecnologia de base. `adr/quando-adr.md` detalha as faixas necessário, opcional e fora do escopo.
3. Registre a classificação por decisão e sua justificativa. A avaliação é qualitativa e rastreável; somar pontos ou contar alternativas não substitui os 3 Es. Decisões locais e reversíveis permanecem como nota no documento ou na spec, sem ADR.
4. Compare com o histórico: ADR equivalente já registrado é reutilizado; decisão aceita alterada requer novo ADR e transição de estado. Quando a escolha ainda não foi confirmada, apresente opções e trade-offs ao usuário. Use aprovação prévia como evidência; um rascunho pendente permanece `proposed`.
5. Para as decisões qualificadas e com informação suficiente, derive a numeração de `adr/numbering-and-index.md`, preencha `adr/adr-template.md` e aplique `adr/status-lifecycle.md`. O arquivo vem antes dos links no índice e na origem.
6. Atualize índice e vínculos bidirecionais segundo `adr/integracao-spec.md`. Decisões tomadas implicitamente durante implementação seguem `adr/decisao-retroativa.md`; não converta a escolha da IA em decisão aprovada sem o veredito humano.

## Saída e passagem

Relate decisões avaliadas, critério, estado, arquivo ADR ou razão para não gerar, origem e pendências. Sem decisões que passem nos 3 Es, a fase termina com essa conclusão explícita e o processo segue para a fase 3. Diagramas só podem apresentar como definida a arquitetura compatível com decisões confirmadas; alternativas pendentes devem ser identificadas.
