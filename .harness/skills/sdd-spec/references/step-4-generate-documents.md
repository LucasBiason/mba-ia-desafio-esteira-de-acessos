# Geração com templates

Abra os arquivos em `../templates/` e preencha seus campos em um rascunho. Resolva lacunas de escopo antes de gerar. Ajuste a profundidade ao impacto e preserve as sete seções, explicando inaplicabilidade quando necessário.

- `spec.md`: use `spec-md-7-secoes.md` para orientar o conteúdo. Aplique `mapeamento-prd-spec.md` à rastreabilidade. Decisões estruturais recebem a marca `candidata a ADR` para `sdd-design-docs`.
- `plan.md`: use `plan-md.md` para decompor em ações verificáveis, com dependências, testes e IDs do PRD por SI. Prefira decompor passos com mais de cinco ações ou cinco testes. Mantenha infraestrutura e comportamento em passos distintos quando isso explicitar o gate.
- `contract.md`: use o template na cerimônia `full`, seguindo `contract-writer.md` para preparar cenário, item e execução. Garanta cobertura P0D de todos os critérios vinculados ao PRD da feature.
- `library-refs.md`: se uma decisão depender de versão ou contrato de biblioteca, verifique a documentação correspondente à versão adotada. Registre a fonte verificável e qual decisão sustenta. Explicite a lacuna se a fonte necessária não estiver disponível.

Use `specs-transversais.md` para documentar matriz de autorização, catálogo de erros ou eventos quando se aplicarem. Projete consequências de unicidade, concorrência, efeitos colaterais e recuperação de falha conforme `consequencias-rf.md`. Use `seguranca-no-spec.md` quando houver risco, superfície sensível ou critérios de segurança. Eleve uma nova necessidade de produto ou proteção ao PRD antes de completar a cobertura.

Entregue o rascunho para auditoria antes de gravar a spec no destino definitivo.


## Gate arquitetural para serviços FastAPI

Este bloco aplica-se somente quando a stack confirmada do serviço é FastAPI. Nesse caso, leia a guideline instalada `.harness/guidelines/fastapi/GUIDELINE.md` e suas referências `references/toolkit-contract.md` e `references/service-templates.md` antes de desenhar as interfaces. Se a guideline estiver ausente, solicite sua instalação por `minibrain guidelines add fastapi`, sem afirmar que foi consultada. O padrão do usuário exige router/view → controller → validators → repository ORM → serializer, precedido de autenticação pelo middleware.

Na seção 4 da spec, mapeie cada caso de uso às classes e aos arquivos dessas camadas. Identifique quem valida permissão, campos e invariantes, quem escreve o modelo, quem abre a transação e quem serializa a resposta. Confirme pacote, versão, origem disponível e API do toolkit em library-refs.md; biblioteca ausente é uma dependência a resolver, não licença para inventar seus exports ou presumir publicação. Separe infraestrutura genérica dos tipos, permissões e clientes do toolkit do projeto. Na seção 5, inclua response_model, Swagger e erros. /health vem do toolkit e mede apenas atividade; /ready é separado e opcional, com callback de prontidão explicitado quando necessário.

Na seção 6, identifique ORM, constraints, locks, migração e preservação de dados. Não proponha SQL textual para INSERT, UPDATE ou DELETE. SQL de consulta exige necessidade documentada. A spec deve nomear os serviços por domínio do PRD, não agrupar tudo em uma aplicação genérica.

O plano identifica os templates de serviço a preencher e inclui um gate verificável de separação das camadas e um teste de contrato por rota. main.py somente compõe create_app e routers; o lifespan e REQUIRED_SECRETS pertencem ao toolkit. Configuração fica em parameters.py; preparação por componente em bootstrap.py e comando explícito fora do servidor HTTP. Não gerar wrappers de módulos antigos nem executar preparação ao importar a app ou consultar /health. O contrato de avaliação exige recusa de permissão, rollback e concorrência quando aplicáveis. Arquivos monolíticos e pastas sem responsabilidade definida são divergências a corrigir antes da implementação.

### Fundação operacional FastAPI dos projetos do Lucas

Especificar Makefile como interface operacional, comandos suportados e seleção de ambiente validada; Dockerfile com desenvolvimento/produção separados; entrypoint com dispatch e exec; Compose com override dev, healthchecks e dependências saudáveis. A pasta scripts/ na raiz é reservada aos portões operacionais gerenciados do MiniBrain; não colocar lógica ou scripts da aplicação ali. Configuração em configs, importação/massa em dados, testes na aplicação. Preservar volumes e .env existentes. A validação deve cobrir os comandos documentados, build dos modos e smoke da API após recriação. Usar convenções de sistemas de referência sem copiar código corporativo ou segredos.
