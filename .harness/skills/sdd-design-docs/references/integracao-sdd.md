# Integração dos documentos de design no fluxo SDD

`sdd-prd → sdd-spec → sdd-implement → sdd-evaluate → sdd-delivery` é a esteira principal. `sdd-design-docs` apoia o fluxo quando a arquitetura, decisões ou diagramas exigem documentação própria. Ela não introduz etapas independentes para ADR ou API Design.

## Fontes e responsabilidades

- **PRD:** problema, atores, requisitos, critérios de aceite, restrições e candidatos a decisão. Não transforma hipótese técnica em decisão aceita.
- **Design Docs:** preflight e plano, análise de decisões ADR, diagramas C4/modelo conceitual e documento de arquitetura pelo gabarito. Os documentos orientam as specs sem repetir a narrativa de negócio.
- **Spec:** fecha contratos executáveis de cada feature e mantém decisões técnicas na seção 3. Quando uma decisão estrutural surge ou muda durante a spec, o processo ADR da fase 2 de Design Docs a analisa e registra; sincronize documentos e diagramas afetados.
- **API Design:** guideline `.harness/guidelines/api-design/GUIDELINE.md`, lida pela spec quando existem contratos de API. A arquitetura descreve responsabilidades e fronteiras; a spec descreve operações, schemas, autorização e erros.

Design Docs pode ocorrer antes de detalhar as features ou atualizar documentação existente depois de uma decisão da spec. O caminho efetivo depende dos insumos, sem obrigar uma spec inexistente para documentar a arquitetura inicial. Uma decisão confirmada sempre identifica sua fonte; recomendações ficam pendentes.

## Artefatos e vínculo

Arquitetura, C1/C2 e modelo conceitual ficam em `docs/design/`. ADRs qualificados ficam em `docs/adr/`, com índice, estados e links bidirecionais para a origem. Notas de pesquisa existentes em `docs/decisions/` preservam opções e recomendação; não substituem a evidência de aprovação da decisão.

Use `adr/integracao-spec.md` para promover candidatos da seção 3 sem criar outra seção na spec. A decisão continua na origem; o ADR expande contexto e consequências. O HLD referencia o ADR, em vez de incorporar seu documento inteiro.

## Guidelines utilizadas

Leia as guidelines instaladas conforme o escopo: `clean-arch` para fronteiras, `secops` para segurança, `ddd-tatico` para agregados e `.harness/guidelines/diagram-generation/GUIDELINE.md` para os diagramas. Guidelines não são skills invocáveis. Falta de uma guideline necessária é uma dependência a informar, nunca uma ferramenta cuja execução se possa inventar.

## Validação e handoff

Confira a coerência entre PRD, decisões, diagramas e specs; links relativos e nomes iguais nos documentos; ausência de detalhes secretos ou paths pessoais; resultado real das verificações e pendências. Entregue à `sdd-spec` os documentos e ADRs aplicáveis por feature, com lacunas explicitadas. Não há integração de tickets neste fluxo.
