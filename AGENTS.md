# MiniBrain no projeto

O perfil, as stacks e as guidelines ativas ficam em `.harness/minibrain.json`.
Use as guidelines instaladas em `.harness/guidelines/` conforme a tarefa.

## Fluxo de desenvolvimento

1. `sdd-prd` registra objetivos, requisitos e critérios de aceite em `docs/prd/`.
2. `sdd-spec` recebe a feature aprovada, prepara a especificação e o plano e executa o lint estrito.
3. `sdd-implement` implementa e verifica a revisão construída.
4. `sdd-evaluate` avalia em sessão independente usando o contrato full ou a matriz lean.
5. `sdd-delivery` prepara a entrega, registra o resultado e atualiza o progresso da feature.

Consulte `sdd-design-docs` quando a feature exigir documentação de arquitetura e decisões.
`sdd-codereview` revisa a mudança, e `sdd-fix-runner` trata as falhas comprovadas.

Consulte o `SKILL.md` canônico da skill em `.harness/skills/` antes de executá-la.
Preserve alterações existentes e proteja credenciais. Mantenha a documentação de produto nos caminhos canônicos de PRD, spec e design. Comunique revisões e resultados no chat. Relatórios internos de avaliação e estados temporários ficam fora do repositório. As evidências QA de demonstração aprovadas integram `tests/evidencias/`; as execuções brutas ficam em `tests/evidencias/execucoes/`, ignoradas no Git.
O Synapse pode ser instalado separadamente quando o projeto usar um design system.
A governança do catálogo de skills é mantida no repositório do MiniBrain.


## Regras do Nimbus

- Preserve byte a byte `dados/`, `nimbus/` e `testes/` do starter. A solução só conversa com os simuladores pelo contrato HTTP/MCP, conforme o critério 12.
- Mantenha o backend em `esteira/` e o frontend em `frontend/`, cada um com seus testes em `tests/`. A composição geral fica em `infra/`; os casos de QA atravessam os serviços em `tests/e2e/`.
- Antes de cada commit, execute a suíte oficial `make test-oficial`. O pre-commit em `.harness/hooks/` confere as pastas protegidas e bloqueia commits com falha.
- A instrução do leitor Gemini vive em `esteira/config/prompts/ler_pedido.txt`. O modelo interpreta dados; decisões de acesso são código determinístico orientado pela política.
- Execute `./scripts/init.sh setup` para instalar as dependências travadas, `make gates` para os gates locais, `make up` e `make down` para o Compose. O gate de saúde usa `./scripts/init.sh health`.
- QA integrado usa `make test-e2e` exclusivamente com `NIMBUS_QA_ISOLADO=1`, portas e nome Compose próprios. Não execute a restauração de simuladores em um ambiente de homologação em uso.
- As chaves do Gemini chegam por ambiente. Não registre seus valores, dados pessoais reais, nem arquivos de configuração local.
- Mantenha os critérios, contratos e documentação arquitetural sincronizados com o código. A nota técnica não substitui o aceite humano ou o resultado oficial.
