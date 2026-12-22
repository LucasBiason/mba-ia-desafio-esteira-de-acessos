# Changelog

## [Unreleased]

### Adicionado

- API de admissão e desligamento com extração estruturada por Google ADK, validação via MCP, concessões comuns e aprovação humana de acessos sensíveis.
- Persistência da sessão em SQLite e trilha auditável com resultados e tentativas por sistema.
- Painel React para pedidos, pendências, consulta de trilha e administração dos simuladores locais.
- Composição Docker, identidade visual, verificação isolada por navegador e relatório de evidências de demonstração.
- Harness de engenharia com regras das stacks Python e TypeScript, PRD, especificações, contratos e decisões arquiteturais.

### Alterado

- Organização por responsabilidades do backend e separação do frontend, infraestrutura e QA geral.
- Instrução do leitor transferida para arquivo de configuração versionado, preservando seu conteúdo original.
- Ampliação das especificações, testes e verificações de qualidade.

### Corrigido

- Transporte do diretório MCP no Compose, preservando o servidor original e o contrato HTTP/MCP.
