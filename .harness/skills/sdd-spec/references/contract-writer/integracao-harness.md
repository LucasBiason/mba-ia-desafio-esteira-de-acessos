# Integração do contrato com o harness

O processo `contract-writer.md` integra a geração da `sdd-spec`. O rascunho
full reúne `spec.md`, `plan.md` e `contract.md` antes da revisão e aprovação.
Após aprovação, os arquivos ficam em `docs/specs/<id>-<slug>/`. A rastreabilidade
fica nos artefatos canônicos; não criar `prd_progress.json`. Estado operacional
indispensável fica fora dos repositórios, sem substituir os critérios do PRD.

O PRD fornece critérios funcionais, de segurança e de NFR. A spec define
contratos, dados e testes; o contrato transforma esses critérios em itens
P0D verificáveis. Nenhuma dessas etapas executa o aceite futuro.

Após `sdd-implement`, `sdd-evaluate` verifica a feature em sessão limpa,
independente do construtor. Em full, usa os itens do contrato; em lean,
usa a matriz da seção 7 e os SIs. A avaliação vincula cada critério à evidência
real e prepara o roteiro de aceite humano para o runtime aplicável.

Os itens API usam a ferramenta de HTTP/testes da stack escolhida, sem impor
Python a projetos de outra linguagem. UI e E2E com navegador seguem a guideline
Playwright instalada. A mecânica de executar o teste fica nas guidelines;
o contrato declara preparação, ação, asserção e modo. Ausência de ferramenta
ou serviço necessário vira pré-requisito pendente, nunca execução presumida.

Qualidades graduais exigem critério mensurável ou revisão separada. Se um
critério obrigatório do PRD for vago, resolva na origem antes de publicar:
não o exclua silenciosamente da cobertura P0D. Gates globais são referenciados,
sem duplicar implementação. Falhas observadas seguem a triagem de
`sdd-fix-runner`; a spec não cria tickets nem integrações de acompanhamento.
