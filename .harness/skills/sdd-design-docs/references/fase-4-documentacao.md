# Fase 4 — documento pelo gabarito e validação conjunta

Leia `design-doc-template.md` antes de escrever. O documento reúne contexto técnico, decisões da fase 2 e diagramas da fase 3. `architecture.md` aprofunda o HLD; um modelo conceitual extenso pode ficar em arquivo separado, sempre referenciado.

## Construção

1. Preencha o gabarito com fatos e decisões rastreáveis. Adapte o alcance ao plano: documento completo para visão do sistema ou atualização das partes afetadas para pedido pontual. Uma seção não aplicável exige razão concreta, sem texto vazio.
2. Inclua links relativos para PRD, specs, ADRs e documentos complementares. Preserve os identificadores de features e critérios de aceite. Os ADRs mantêm contexto, opções e consequências completas em `docs/adr/`; o HLD usa um resumo e link.
3. Mantenha contratos completos, payloads e erros nas specs. Quando aplicável, elas seguem `.harness/guidelines/api-design/GUIDELINE.md`. A arquitetura descreve recursos e fronteiras em alto nível, sem reintroduzir uma skill API Design.
4. Não altere decisões aceitas ao redigir. Se surgir divergência, retorne à fase 2 e sincronize origem, ADR e diagramas.

## Validação e fechamento

- Compare texto, tabelas, setas, modelo e estados ADR. Confirme se cada componente e decisão tem fonte, responsabilidade e limite claros.
- Confira links locais, numeração do índice ADR, idempotência e resultado de renderização. Corrija inconsistências e mostre pendências sem declarar verificações não executadas.
- Apresente a leitura consolidada ao usuário, com o que mudou, decisões reaproveitadas, artefatos criados e o que permanece sem evidência. Reutilize aprovações existentes; uma escolha ainda aberta continua pendente.
- Publique somente os documentos do plano em `docs/**`, preservando os arquivos anteriores e o histórico. Exiba os caminhos relativos e a finalidade de cada arquivo.
- Faça o handoff para `sdd-spec` por feature: links do terreno arquitetural, ADRs aplicáveis, limites e questões pendentes. A skill não implementa código nem cria tickets.

O resultado relata o que foi de fato produzido e verificado. Lacuna bloqueante impede afirmar arquitetura aprovada; lacuna não bloqueante permanece identificada no documento e no relatório.
