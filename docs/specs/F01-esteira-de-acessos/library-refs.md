# Referências técnicas — F01 Esteira de acessos

| Biblioteca ou ferramenta | Versão | Fonte consultada | Decisão que a fonte sustenta |
| --- | --- | --- | --- |
| Google ADK | 2.2.0 | [Distribuição oficial](https://pypi.org/project/google-adk/2.2.0/), módulos workflow, runners, events e sessions, 21/12/2026 | Usar Workflow, JoinNode, RequestInput e SqliteSessionService com o Runner |
| Gemini | gemini-3.1-flash-lite | [Modelo e suporte a saída estruturada](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite), 21/12/2026 | Propor o modelo para extração e permitir sua troca conforme a cota disponível |
| MCP Python | 1.20 até antes de 2 | [Servidor fornecido](../../../nimbus/diretorio_mcp.py) e cliente streamable_http do pacote instalado, 21/12/2026 | Usar as ferramentas de leitura em uma sessão HTTP local |
