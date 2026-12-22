# Consolidar a entrega e o progresso

Antes de atualizar o estado final, confira os critérios, o manifesto e o parecer externos de avaliação e a revisão de código. Se houver alteração no PRD ou na spec durante o desenvolvimento, apresente o delta para confirmação e incorpore a decisão aos documentos.

- Registre externamente o PR, a revisão e os dados observados da integração. Um PR aberto mantém o fechamento pendente.
- O estado concluído exige merge comprovado, revisão de código, `validate_pr.py --ready` aprovado no corpo e manifesto correspondentes e `human-pass` informado pelo humano quando há runtime. Somente sem runtime cabe a dispensa humana justificada prevista no gate; não presuma nenhuma dessas decisões.
- Atualize o estado ou checklist da feature no PRD canônico, preservando IDs, critérios e o restante do documento. Sem campo existente, acrescente apenas estado, data real e PR ou commit de integração na própria feature. Não crie relatório em `docs/` nem exija `prd_progress.json`; provas completas ficam externas e vinculadas ao checkout/revisão.
- Para JSON técnico externo já adotado, `progress-tracking.md` descreve o helper opcional. Ele não substitui os gates nem é necessário ao fluxo novo; não atualize ou migre JSON interno legado silenciosamente.
- Se a entrega falhar, preserve o estado implementado ou registre a falha com a evidência e a ação de retomada.
- Se houver release, use `changelog-release.md` para preparar Keep a Changelog, SemVer e tag no escopo autorizado. A publicação respeita a automação do repositório.
- Registre fricção recorrente de processo para a manutenção do MiniBrain. Uma mudança de requisito volta à documentação do produto.

A execução preserva o histórico de commits e documentos. Use data real e confirme o resultado de cada comando antes de declarar efeito. Uma mudança de requisito ou contrato reabre a origem e a avaliação pertinente; registrar a entrega não autoriza alterar o aceite. O PRD só está sincronizado no remoto após publicação observada no escopo autorizado.
