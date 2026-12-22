# Plano de implementação — F01 Esteira de acessos

## Dependências

O starter da revisão 9acdff9 fornece os dados e os dois serviços. Os passos seguem a ordem abaixo. A primeira prova com modelo real exige chave e cota do AI Studio. As outras camadas podem ser exercitadas com uma saída de modelo controlada apenas nos testes.

## Passos de implementação

### SI01.1 — Preparar ambiente e regras de acesso

- Tipo: infraestrutura e domínio
- Depende de: checkout do starter com Python 3.12 e uv.
- Ações: fixar o SDK e o lock, isolar configuração, normalizar endereços, calcular a união da política e reservar sensíveis.
- Entregável: `pyproject.toml`, `uv.lock` e `esteira/policies/acesso.py`. A função de política recebe o perfil normalizado e separa recursos comuns e reservados.
- Testes: instalar com uv, conferir a versão e testar nomes acentuados, sobreposição e perfis sem e com sensíveis.
- Verificação de saída: Comparar em `esteira/tests/test_politica.py` o conjunto exato por time e nível. Exigir oito comuns e dois reservados em Plataforma sênior.
- Critérios: F01-AC01, F01-AC03, F01-AC04, F01-AC11.

### SI01.2 — Conferir identidade e perfil pelo MCP

- Tipo: comportamento
- Depende de: SI01.1.
- Ações: definir o esquema e as instruções do leitor, consultar o diretório, normalizar os IDs e indicar o dado ausente.
- Entregável: `esteira/agents/leitor.py`, `esteira/config/prompts/ler_pedido.txt`, `esteira/validators/diretorio.py` e `esteira/integrations/diretorio_mcp.py`. Empacotar a instrução e manter a validação em Python.
- Testes: consultar o MCP real para perfil válido, time inexistente, campo ausente e desligamento inválido. Conferir o log do diretório.
- Verificação de saída: Rever `esteira/tests/test_diretorio.py` e comparar o pedido interpretado com o retorno do MCP. Para Rodrigo, exigir nova pergunta após Jurídico e nenhuma escrita antes de Dados.
- Critérios: F01-AC06, F01-AC07, F01-AC08, F01-AC09, F01-AC13, F01-SEC02.

### SI01.3 — Conciliar alterações nos quatro sistemas

- Tipo: comportamento
- Depende de: SI01.1 e SI01.2.
- Ações: implementar operações HTTP distintas, retentativas auditadas, conferência de papéis e remoção restrita à pessoa.
- Entregável: `esteira/integrations/sistemas.py` com um fluxo por sistema, registro de tentativa e identificação do recurso afetado.
- Testes: simular falhas de transporte e usar os serviços reais com indisponibilidade e efeito seguido de erro. Verificar contagens, ausência de duplicação e isolamento.
- Verificação de saída: Confrontar `esteira/tests/test_sistemas_esteira.py` com os registros do simulador. Conferir que o 504 após gravação leva à leitura do papel e que o desligamento preserva terceiros.
- Critérios: F01-AC10, F01-AC17, F01-AC18, F01-AC19, F01-AC21, F01-AC22, F01-AC23, NFR01-AC02.

### SI01.4 — Orquestrar e retomar pedidos pela API

- Tipo: comportamento
- Depende de: SI01.3.
- Ações: montar o grafo ADK, ligar a sessão SQLite às rotas, juntar os ramos e traduzir eventos e respostas humanas.
- Entregável: `esteira/workflows/fluxo.py`, `esteira/controllers/pedidos.py`, `esteira/repositories/pedidos.py` e `esteira/routes/pedidos.py` com a mesma identidade de sessão entre chamadas.
- Testes: abrir e retomar via HTTP, testar as duas pausas após reinício, repetição, recusa, decisão inválida e falhas. Comparar as tentativas da trilha.
- Verificação de saída: Comparar IDs, eventos e acessos antes e depois de reiniciar apenas a API. Repetir a decisão e exigir 409 sem nova escrita. Localizar os casos de borda em `esteira/tests/test_api.py`.
- Critérios: F01-AC02, F01-AC05, F01-AC06, F01-AC07, F01-AC12, F01-AC13, F01-AC14, F01-AC15, F01-AC16, F01-AC20, F01-AC24, F01-AC25, F01-AC26, F01-SEC01, F01-SEC03, NFR01-AC01, NFR01-AC02.

### SI01.5 — Reproduzir o contrato pelo ponto de entrada

- Tipo: integração
- Depende de: SI01.4 e chave disponível para prova real de interpretação.
- Ações: substituir o enunciado pelo README de distribuição, conferir referências e executar o contrato num clone isolado.
- Entregável: [README de distribuição](../../../README.md) e [contrato de verificação](contract.md) com os pontos de entrada nativos e condições para uso de dados sintéticos.
- Testes: iniciar os três processos, usar Gemini real, conferir os sete perfis, as pausas e as árvores protegidas. Distinguir o ensaio com resposta controlada da validação com o modelo real.
- Verificação de saída: Conferir os três comandos públicos sem frontend. Validar efeitos pelos verificadores e pela trilha. Uma falha de cota deixa a prova de interpretação real pendente.
- Critérios: F01-AC01, F01-AC02, F01-AC03, F01-AC04, F01-AC05, F01-AC10, F01-AC26, F01-AC27, F01-SEC03.

### SI01.6 — Organizar as fronteiras do backend

- Tipo: refatoração arquitetural.
- Depende de: SI01.5.
- Ações: separar transporte HTTP, coordenação de pedidos, validação, modelos, política, persistência ADK, agente, workflow, adaptadores externos e projeções de saída. Preservar as rotas HTTP, a identidade dos eventos e das sessões, os comandos públicos, a política e as três árvores protegidas.
- Entregável: Separar as responsabilidades conforme a [visão de componentes](spec.md#4-visão-de-componentes), preservando os imports e comandos públicos.
- Testes: repetir a suíte local e o contrato completo com Gemini real em clone isolado, incluindo retomada em outra instância. Conferir as referências da documentação e a instalação dos pacotes pelo uv.
- Verificação de saída: Comparar o OpenAPI, os códigos de erro e os recursos concedidos com a versão anterior à reorganização. Repetir os 27 critérios públicos e os cinco controles adicionais do contrato.
- Critérios: todos os F01-AC01 a F01-AC27, F01-SEC01 a F01-SEC03 e NFR01-AC01 a NFR01-AC02.
