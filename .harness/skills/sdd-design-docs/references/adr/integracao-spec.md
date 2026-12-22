# Fontes da decisão, vínculo bidirecional e integração com a spec

Referência do processo ADR na fase 2 de `sdd-design-docs`. A fonte pode ser uma decisão confirmada no PRD, no documento arquitetural, na entrevista registrada ou na seção 3 de uma spec. Uma recomendação em `docs/decisions/` só vira escolha aceita com evidência de confirmação.

## Quando a origem é uma spec

1. Leia a seção **3. Technical Decisions** do `spec.md`. Campos NFR, modelo e pesquisa fornecem contexto, mas a escolha estrutural deve estar explícita nessa seção. Se aparecer apenas em outra parte, complete a seção 3 com a decisão confirmada e sua fonte antes de promover; não invente conteúdo para o preenchimento.
2. Localize `candidato a ADR`. Aceite marca no trade-off, coluna `ADR?` ou nota abaixo da tabela; textos legados podem citar a skill e continuam compreensíveis. O marcador recomendado é `candidato a ADR — fase de decisões da sdd-design-docs`.
3. Linha já vinculada por `-> ADR-NNNN` ou `[ADR-NNNN](...)` é idempotente: reutilize o registro. Mudança de decisão aceita segue o fluxo de substituição em `status-lifecycle.md`.
4. A ausência de marca não proíbe analisar uma decisão estrutural solicitada pelo usuário. Qualifique pelos 3 Es, registre a origem e, se confirmada, mantenha a seção 3 e o ADR alinhados. Sem candidato qualificado, relate a conclusão e siga para os diagramas, sem criar arquivo ADR vazio.

## Quando ainda não existe uma spec

Use o PRD, levantamento e documento de arquitetura como origem. A decisão precisa de contexto, escolha ou estado pendente, trade-offs e fonte verificável. Não crie um caminho fictício de spec. Quando `sdd-spec` detalhar a feature, ela deve consultar o ADR e incluí-lo na seção 3.

## Vínculos e ordem de escrita

- **ADR → origem:** frontmatter com `source:` e `source_section:`, e link no contexto. Se a fonte for spec, preserve também `feature:`, `spec:` e `spec_section:`. Campos de spec são opcionais quando ela ainda não existe.
- **Origem → ADR:** após escrever o ADR, adicione seu link na decisão de origem. Para spec, substitua só a marca da linha da seção 3 por `[ADR-NNNN](../../adr/ADR-NNNN-<slug>.md)`; preserve decisão e trade-off. Para PRD ou design doc, derive o caminho relativo da localização real.
- **Índice:** atualize `docs/adr/README.md` incrementalmente, com número, título, estado e feature quando aplicável.

Escreva o arquivo antes dos links, confira os alvos e nunca inclua caminhos absolutos pessoais. A decisão permanece na origem; o ADR amplia seu contexto e histórico. Não altere `plan.md` nem crie uma oitava seção na spec.

## Lote e fechamento

Qualifique cada decisão do lote, reutilize aprovações já existentes e apresente apenas escolhas ainda abertas. Reserve numeração sequencial pela varredura dos arquivos reais; escreva ADRs, vínculos e índice de forma coerente. Decisões de features dependentes devem respeitar seus contratos; lote de documentação não autoriza executar features de waves diferentes.

O relatório traz por decisão fonte, veredito dos 3 Es, estado, ADR criado ou reutilizado e vínculo atualizado. Lacuna de produto retorna ao PRD; lacuna do contrato da feature retorna à spec. Documentar não autoriza inventar alternativas, consequências ou aprovação.
