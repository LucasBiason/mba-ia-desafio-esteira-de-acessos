# Plano de implementação — F01 Esteira de acessos

## Dependências

O starter da revisão 9acdff9 fornece os dados e os dois serviços. Os passos seguem a ordem abaixo. A primeira prova com modelo real exige chave e cota do AI Studio. As outras camadas podem ser exercitadas com uma saída de modelo controlada apenas nos testes.

## Passos de implementação

### SI01.1 — Preparar ambiente e regras de acesso

- Tipo: infraestrutura e domínio
- Depende de: checkout do starter com Python 3.12 e uv.
- Ações: fixar o SDK e o lock, isolar configuração, normalizar endereços, calcular a união da política e reservar sensíveis.
- Testes: instalar com uv, conferir a versão e testar nomes acentuados, sobreposição e perfis sem e com sensíveis.
- Critérios: F01-AC01, F01-AC03, F01-AC04, F01-AC11.

### SI01.2 — Conferir identidade e perfil pelo MCP

- Tipo: comportamento
- Depende de: SI01.1.
- Ações: definir o esquema e as instruções do leitor, consultar o diretório, normalizar os IDs e indicar o dado ausente.
- Testes: consultar o MCP real para perfil válido, time inexistente, campo ausente e desligamento inválido. Conferir o log do diretório.
- Critérios: F01-AC06, F01-AC07, F01-AC08, F01-AC09, F01-AC13, F01-SEC02.

### SI01.3 — Conciliar alterações nos quatro sistemas

- Tipo: comportamento
- Depende de: SI01.1 e SI01.2.
- Ações: implementar operações HTTP distintas, retentativas auditadas, conferência de papéis e remoção restrita à pessoa.
- Testes: simular falhas de transporte e usar os serviços reais com indisponibilidade e efeito seguido de erro. Verificar contagens, ausência de duplicação e isolamento.
- Critérios: F01-AC10, F01-AC17, F01-AC18, F01-AC19, F01-AC21, F01-AC22, F01-AC23, NFR01-AC02.

### SI01.4 — Orquestrar e retomar pedidos pela API

- Tipo: comportamento
- Depende de: SI01.3.
- Ações: montar o grafo ADK, ligar a sessão SQLite às rotas, juntar os ramos e traduzir eventos e respostas humanas.
- Testes: abrir e retomar via HTTP, testar as duas pausas após reinício, repetição, recusa, decisão inválida e falhas. Comparar as tentativas da trilha.
- Critérios: F01-AC02, F01-AC05, F01-AC06, F01-AC07, F01-AC12, F01-AC13, F01-AC14, F01-AC15, F01-AC16, F01-AC20, F01-AC24, F01-AC25, F01-AC26, F01-SEC01, F01-SEC03, NFR01-AC01, NFR01-AC02.

### SI01.5 — Reproduzir o contrato pelo ponto de entrada

- Tipo: integração
- Depende de: SI01.4 e chave disponível para prova real de interpretação.
- Ações: substituir o enunciado pelo README de distribuição, conferir referências e executar o contrato num clone isolado.
- Testes: iniciar os três processos, usar Gemini real, conferir os sete perfis, as pausas e as árvores protegidas. Distinguir o ensaio com resposta controlada da validação com o modelo real.
- Critérios: F01-AC01, F01-AC02, F01-AC03, F01-AC04, F01-AC05, F01-AC10, F01-AC26, F01-AC27, F01-SEC03.

### SI01.6 — Organizar as fronteiras do backend

- Tipo: refatoração arquitetural.
- Depende de: SI01.5.
- Ações: separar transporte HTTP, coordenação de pedidos, validação, modelos, política, persistência ADK, agente, workflow, adaptadores externos e projeções de saída. Preservar as rotas HTTP, a identidade dos eventos e das sessões, os comandos públicos, a política e as três árvores protegidas.
- Testes: repetir a suíte local e o contrato completo com Gemini real em clone isolado, incluindo retomada em outra instância. Conferir as referências da documentação e a instalação dos pacotes pelo uv.
- Critérios: todos os F01-AC01 a F01-AC27, F01-SEC01 a F01-SEC03 e NFR01-AC01 a NFR01-AC02.
