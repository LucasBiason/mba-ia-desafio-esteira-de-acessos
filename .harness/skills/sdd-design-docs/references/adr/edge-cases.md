# Casos de fronteira do processo ADR

Referência interna da fase 2 de `sdd-design-docs`. Na dúvida, registre a lacuna e resolva a decisão na fonte; nunca invente uma escolha para completar o template.

| Caso | Como resolver |
| --- | --- |
| Nenhum candidato qualificado | Registre a análise e prossiga à fase 3 sem ADR vazio. A ausência de marca na spec não substitui o gate dos 3 Es. |
| Candidato sem trade-off ou contexto necessário | Aponte a lacuna na fonte e complemente pela entrevista ou spec. Não invente alternativas avaliadas. Se só uma opção foi de fato discutida, registre esse limite explicitamente. |
| Decisão de segurança só no NFR ou modelo | Se existe spec, registre a escolha confirmada também na seção 3 antes do vínculo. Se a arquitetura está sendo definida antes da spec, use a fonte confirmada do PRD/design doc. |
| Pedido de ADR para decisão local e reversível | Aplique os 3 Es e explique a reprovação. Registre nota no documento/spec quando útil; não crie ADR para satisfazer uma contagem. |
| Escolha ainda em aberto | Use `proposed`; não declare `accepted` sem evidência. Reutilize uma confirmação existente em vez de exigir outra. |
| Decisão implícita tomada pela IA | Prepare registro retroativo e peça veredito sobre a escolha conforme `decisao-retroativa.md`. A autorização para documentar não é aprovação automática da escolha implícita. |
| ADR equivalente já vinculado | Reutilize-o e preserve idempotência; não crie duplicata. |
| Decisão aceita mudou | Atualize a escolha na fonte com confirmação e crie novo ADR que substitui o anterior. Preserve conteúdo/histórico e mantenha os estados do índice. |
| `docs/adr/` ausente | Crie o diretório, primeiro número `0001`, e índice com a primeira linha válida. |
| Índice e arquivos divergem | Arquivos são a fonte da numeração. Corrija o índice incrementalmente e relate a divergência. |
| Dois arquivos com mesmo número | Não renumere um ADR aceito e já vinculado em silêncio. Corrija apenas rascunho novo ainda não vinculado; se ambos já publicados, reporte conflito e prepare a reconciliação preservando os links. |
| Títulos e slugs parecidos | O número distingue os arquivos; acrescente qualificador de escopo quando útil. Nunca reutilize número antigo. |
| Origem movida ou renomeada | Corrija `source:`/`spec:` e links nos dois sentidos, preservando a decisão. |
| Decisão sem origem verificável | Registre a lacuna; não aceite nem atribua aprovação fictícia. Se falta escopo de produto, retorne ao PRD. |
| Lote com fontes de várias features | Separe decisões e fontes, confirme dependências, qualifique cada uma e reserve numeração global. Um lote de documentação não muda a ordem de execução das features. |
