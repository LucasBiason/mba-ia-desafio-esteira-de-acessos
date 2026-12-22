# Correção delimitada ou replanejamento

A triagem responde se o problema cabe no comportamento aprovado ou exige mudar suas decisões. Leia o critério, o código e a evidência e explique causa e consequência.

| Situação | Próximo passo |
| --- | --- |
| Lógica ou integração desvia do contrato existente | Corrigir no recorte do defeito, executar o caso original e as regressões pertinentes. |
| Teste contradiz o requisito ou uma decisão aprovada | Localizar a fonte, registrar a divergência e ajustar o artefato correto sem enfraquecer o aceite. |
| Requisito, contrato público ou modelo de dados precisa mudar | Atualizar a origem e reabrir `sdd-spec` para revisar os SIs afetados. |
| A correção altera responsabilidades de múltiplos SIs ou exige ações fora do plano publicado | Reabrir `sdd-spec` com os SIs afetados antes de implementar; quantidade de arquivos, sozinha, não define mudança estrutural. |
| Decisão arquitetural nova | Registrar a escolha pelo processo ADR da fase 2 de `sdd-design-docs` e levar a consequência à spec. |
| Evidência insuficiente para decidir | Reproduzir, levantar a pergunta indispensável e manter as hipóteses identificadas. |

Para replanejar, entregue o problema, a causa comprovada, os critérios e arquivos afetados e a decisão que falta ou foi alterada. Preserve as etapas concluídas e as evidências que continuam válidas.

A correção delimitada termina com um diff verificável. Commit, push e PR seguem pela entrega autorizada. Conte as falhas consecutivas por episódio, mesmo quando a hipótese mudar ou a sessão for retomada. Na terceira falha, interrompa e apresente as tentativas e a condição de retomada à revisão humana; uma nova hipótese não autoriza a quarta tentativa.
