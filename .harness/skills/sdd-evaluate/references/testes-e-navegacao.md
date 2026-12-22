# Verificar testes e navegação

Leia os critérios e o plano antes de selecionar a evidência. Escolha a camada que observa a regra afetada e reuse os testes existentes que cobrem o mesmo risco. A seleção de testes e a navegação são fases internas do processo de avaliação.

| Necessidade | Referência |
| --- | --- |
| Decidir o que precisa de teste | `testes/worth-not-worth.md` |
| Distribuir testes por unidade, integração e E2E | `testes/pyramid.md` |
| Revisar o excesso de mocks e a evidência | `testes/mock-health.md` e `testes/audit-two-passes.md` |
| Descobrir as rotas reais da aplicação | `navegacao/discovery-por-stack.md` |
| Mapear acesso por perfil e dependências entre telas | `navegacao/roles-e-dependency-tree.md` |
| Executar a jornada e registrar a prova | `navegacao/execucao-e-provas.md` |

Para uma aplicação com interface, verifique os papéis previstos, os caminhos principais, o acesso recusado e a mudança de estado observável. Um erro de login pode bloquear as telas posteriores. Registre a causa raiz e marque como bloqueadas as jornadas que não puderam ser alcançadas.

Confronte respostas, conteúdo renderizado, estado persistido e comportamento após reinício conforme o critério. Uma etapa sem execução fica pendente com motivo. Anexe evidência ao relatório de avaliação e encaminhe falhas de produto para `sdd-fix-runner`.

## Fundação de serviços FastAPI

Quando o diff cria ou altera essa fundação, consulte `.harness/guidelines/fastapi/references/toolkit-contract.md` e confronte a versão/origem instalada com a spec. Verifique os cenários pertinentes do contrato: middleware e autorização, DTOs, transação/rollback, preparação explícita repetível, preservação após reinício e separação entre `/health` e dependências. Não confunda o checker de camadas com a execução desses cenários. Não use a fonte antiga ou uma cópia de teste para provar o artefato avaliado; registre os testes realmente executados no manifesto externo, sem fabricar aceite humano.

## Riscos adicionais quando a implementação os introduz

- Em UI com cargas assíncronas concorrentes, controle a ordem das respostas: um GET antigo que termina depois de um POST não pode apagar da tela o registro recém-criado. Exercite a corrida real com respostas atrasadas quando esse fluxo existir.
- Em scripts que iniciam servidor local, readiness deve corresponder ao processo/instância iniciado pelo run. Uma resposta 200 de outra instância já na porta não prova que a inicialização funcionou; confira também saída antecipada do filho quando aplicável.
- Em scripts de parada com arquivo de PID, verifique a identidade e posse do processo antes de sinalizar. PID obsoleto/reutilizado ou de outro projeto não autoriza matar aquele processo. Use processos sintéticos isolados para observar a preservação do processo alheio.

Selecione essas verificações a partir do diff e do risco; não são exigências para toda aplicação. Registre o cenário efetivamente executado e os limites da conclusão no manifesto/parecer externos. Verdes convencionais não dispensam procurar as fronteiras que o diff alterou.
