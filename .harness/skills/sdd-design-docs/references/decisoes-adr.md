# Registrar uma decisão de arquitetura

Esta é a referência do processo ADR da fase 2 de `sdd-design-docs`. Localize decisão, motivação e trade-off no PRD, nos documentos existentes, na seção 3 da spec ou na entrevista. Registre a fonte e distinga escolha confirmada de recomendação pendente. O processo ADR integra esta skill e não depende da escolha de um modo.

1. Identifique escopo, feature quando houver e seção que fundamenta a decisão. Leia `adr/decision-check.md` e `adr/quando-adr.md` para qualificar pelos 3 Es; registre o veredito antes de escrever. Sem decisão qualificada, relate a conclusão e continue para a fase 3.
2. Para decisão qualificada, leia `adr/adr-template.md`. Se a escolha ainda estiver aberta, mantenha `proposed` e resolva a questão com a pessoa responsável. Use `adr/decisao-retroativa.md` para decisão já aplicada sem aprovação e `adr/decisions-output.md` para preservar a pesquisa e suas recomendações.
3. Derive o próximo número dos arquivos existentes conforme `adr/numbering-and-index.md`. Guarde o registro em `docs/adr/ADR-NNNN-<slug>.md`.
4. Preencha o template antes de atualizar índice e links bidirecionais conforme `adr/integracao-spec.md`. Se substituir outra decisão, siga `adr/status-lifecycle.md` e preserve o histórico aceito. Use `adr/edge-cases.md` nas ambiguidades.
5. Mostre o arquivo, as consequências e a forma de verificar que a implementação segue a decisão.

A decisão de produto permanece no PRD. A implementação da decisão permanece na spec e no código da feature.
