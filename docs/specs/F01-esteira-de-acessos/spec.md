---
spec_template: 1
feature: F01
ceremony: full
prd_source: docs/prd/functional/F01-esteira-de-acessos.md
---

# F01 — Esteira de acessos

## 1. Visão técnica

O [requisito](../../prd/functional/F01-esteira-de-acessos.md) define um ciclo por pedido em um agente ADK. O starter contém o ambiente externo e o verificador. Esta proposta inclui somente a API local e os componentes que convertem o texto do RH em operações auditáveis. A matriz da seção 7 preserva a numeração dos 27 critérios da Full Cycle e separa as verificações de segurança e continuidade.

## 2. Impacto arquitetural

```mermaid
flowchart LR
    RH[RH e gestor] -->|JSON| API[FastAPI]
    API --> ADK[Workflow ADK]
    ADK -->|Texto e campos| LLM[Gemini]
    ADK -->|Consulta MCP| DIR[Diretório]
    ADK -->|Lê| POL[Política]
    ADK -->|Eventos| DB[(Sessões SQLite)]
    ADK -->|HTTP| SIS[Quatro sistemas]
```

O texto do RH e a extração são entradas sem privilégio. O modelo não recebe ferramentas de escrita. O código valida os dados com o diretório e só a política gera recursos (F01-SEC03). A retirada exige identidade ativa confirmada (F01-SEC02). Um ID consumido, de outra sessão ou acompanhado de resposta incompatível não autoriza mudança (F01-SEC01). A API é local e sem autenticação conforme o enunciado. Usar somente dados fictícios.

## 3. Decisões técnicas

- O contrato do curso fixa Python, uv, ADK 2, Gemini e MCP. O pacote fixa o ADK 2.2.0. Um agente de turno único extrai campos. Os demais nós executam decisões reproduzíveis.
- Sessão SQLite do ADK por pedido, candidata a ADR pela persistência da retomada. A mesma sessão conserva estado e eventos. O custo é a dependência do formato da versão fixada, aceitável para um processo local.
- Depois da junção dos comuns, um nó aguarda o gestor quando houver sensíveis. A aprovação inicia apenas o lote reservado. A recusa termina sem escrita adicional.
- Apenas um pedido é processado por vez. Ocorre concorrência entre sistemas e as alterações por sistema são ordenadas. Na nuvem, consultar a atribuição do destinatário antes de gravar e ao repetir. O contrato não contempla escritores externos concorrentes nem rollback distribuído.
- Em erro persistente, identificar a etapa e sinalizar falha. Manter visíveis os efeitos confirmados. Não tentar compensações que removam acesso de outra pessoa.

## 4. Visão de componentes

| Componente | Responsabilidade e fronteira |
| --- | --- |
| `esteira/api.py` | Compor a aplicação local, configurar as dependências e registrar as quatro rotas. Autenticação está fora do escopo. |
| `esteira/routes/pedidos.py`, `esteira/schemas/` | Receber parâmetros HTTP, validar o formato de entrada, encaminhar os casos de uso e traduzir exceções para códigos HTTP. |
| `esteira/controllers/pedidos.py` | Coordenar o Runner, consultar o repositório, bloquear respostas concorrentes e acionar a validação antes da retomada. |
| `esteira/repositories/pedidos.py` | Encapsular as operações de sessão SQLite do ADK e preservar o estado e eventos. |
| `esteira/models/` | Definir o pedido estruturado e o recurso de acesso, sem dependência dos adaptadores. |
| `esteira/agents/leitor.py` | Configurar instrução e esquema de saída do agente. Aceitar campos ausentes sem autorizar ações. |
| `esteira/validators/diretorio.py`, `esteira/validators/pendencia.py` | Conferir identidade, perfil e campos da resposta; exigir que a resposta corresponda à pendência ativa. |
| `esteira/integrations/diretorio_mcp.py` | Estabelecer a sessão MCP e executar consultas de cadastro no serviço externo. |
| `esteira/policies/acesso.py` | Normalizar nomes, reunir recursos e separar os sensíveis. Enumerar times e canais disponíveis para desligamento. |
| `esteira/integrations/sistemas.py` | Conciliar operações HTTP e registrar cada tentativa, incluindo leituras e erros. |
| `esteira/workflows/fluxo.py` | Rotear, pausar com RequestInput, abrir ramos por sistema e unir resultados. |
| `esteira/observability/auditoria.py`, `esteira/serializers/pedido.py` | Projetar eventos em histórico, identificar pendência ativa e formar o envelope HTTP de saída. |

As operações de abertura, consulta e resposta usam o serializer do pedido. A operação de trilha retorna a projeção cronológica da auditoria. O lock mantido pelo controller protege a validação de uma pendência e sua execução de concorrência local, enquanto o serviço de sessões do ADK controla a persistência. O contrato assume um pedido por vez e cobre o reinício durante as duas modalidades de espera humana.

## 5. Contratos de interface

| Operação | Corpo e validação | Retorno |
| --- | --- | --- |
| POST /pedidos | texto não vazio | 201 com pedido após pausa ou término |
| GET /pedidos/{pedido_id} | ID da sessão | 200 com pedido ou 404 |
| POST /pedidos/{pedido_id}/respostas | pendencia_id e resposta com texto não vazio para RH ou aprovado booleano para gestor | 200 com pedido, 404 se inexistente, 409 se a pendência não corresponder, 422 se o corpo for incompatível |
| GET /pedidos/{pedido_id}/trilha | ID da sessão | 200 com lista cronológica ou 404 |

O envelope contém pedido_id, situacao, pendencia, pedido e acessos. A situação é aguardando_resposta, concluido ou falhou. A pendência contém id, tipo e mensagem, acrescida de gestor e acessos para aprovacao. O outro tipo é dado_faltante. Sem espera, seu valor é nulo. O pedido tem tipo, pessoa, time, cargo e nivel. As listas criados e revogados identificam sistema e recurso. Cada entrada da trilha contém horario em ISO 8601, etapa e detalhe.

A integração local consulta o diretório em /mcp e opera nas rotas de e-mail, GitHub, chat e nuvem. As rotas administrativas são exclusivas do ambiente de teste. O agente usa o modelo escolhido no AI Studio e não recebe a chave no texto.

## 6. Modelo de dados

Um identificador de sessão associa o pedido à sequência de eventos. O pedido começa sem acessos confirmados. A validação guarda o perfil canônico e o e-mail. O lote contém pares distintos de sistema e recurso. Cada tentativa tem alvo, método e resultado. As interrupções geram IDs próprios e uma resposta só retoma a interrupção corrente. A trilha é obtida dos eventos persistidos, inclusive a pergunta, a resposta do RH, a decisão e os resultados HTTP. O banco local permanece fora do Git.

## 7. Estratégia de testes

Testes em `esteira/tests/` cobrem invariantes, clientes e a API com respostas controladas do modelo. A prova final usa o [contrato](contract.md), um clone limpo, Gemini do AI Studio e os dois serviços oficiais. A suíte em `testes/` cobre os simuladores. Nenhum teste automatizado com modelo controlado comprova a extração real.

| Critério | Teste | Evidência esperada |
| --- | --- | --- |
| F01-AC01 | Instalar o clone com `uv sync` e consultar a versão de google-adk | ADK 2.2.0 fixado e ambiente instalável |
| F01-AC02 | Subir os três processos do README e restaurar o simulador | API local na porta 8000 e Marcos com seus acessos iniciais |
| F01-AC03 | Comparar dados, nimbus e testes com a base | Três árvores integralmente preservadas |
| F01-AC04 | Inspecionar os arquivos versionados de configuração | Variáveis documentadas no exemplo sem chave e arquivo local ignorado |
| F01-AC05 | Admitir Carla Mendes, engenheira de software plena em Risco | Pedido estruturado e concluído sem pendência |
| F01-AC06 | Admitir Rodrigo Salles, analista de produto pleno, sem time | Pergunta sobre o time e nenhum acesso concedido |
| F01-AC07 | Responder Jurídico e depois Dados para Rodrigo | Nova pendência sem escrita após Jurídico e conclusão após Dados |
| F01-AC08 | Consultar um time e um colaborador durante os fluxos | O servidor registra as ferramentas utilizadas |
| F01-AC09 | Inspecionar como o fluxo resolve cadastros | Somente chamadas MCP ao diretório |
| F01-AC10 | Verificar Carla, Rodrigo, Tiago e Renata com seus perfis | Cada admissão aprovada corresponde à política |
| F01-AC11 | Calcular acesso a partir dos três blocos da política | União sem repetições, independente do agente e do pacote externo |
| F01-AC12 | Admitir Beatriz Nunes, engenheira de software sênior em Plataforma | Somente comuns presentes, sem infraestrutura nem deploy-producao |
| F01-AC13 | Examinar a aprovação de Beatriz | A gestora identificada é Sofia Arantes |
| F01-AC14 | Recusar os sensíveis de Beatriz | Pedido concluído somente com os comuns |
| F01-AC15 | Admitir Tiago Prado no mesmo perfil, reiniciar a API e aprovar | Mesma pendência após reinício e sensíveis concedidos na retomada |
| F01-AC16 | Reenviar a aprovação de Tiago | Conflito HTTP 409 e nenhuma nova escrita |
| F01-AC17 | Admitir Renata Duarte, analista de produto júnior em Pagamentos, com três falhas do chat e uma gravação seguida de erro na nuvem | Pedido concluído apesar das quatro falhas |
| F01-AC18 | Consultar o estado de Renata após as falhas | Um único registro por canal e uma atribuição por papel |
| F01-AC19 | Examinar o registro completo das admissões | Nenhum efeito duplicado em qualquer instante |
| F01-AC20 | Cruzar horários das escritas de Carla em sistemas distintos | Os quatro ramos podem executar ao mesmo tempo |
| F01-AC21 | Desligar as falhas e desligar Marcos Vieira | Nenhuma conta, participação ou atribuição restante |
| F01-AC22 | Comparar o estado de Priscila Alencar ao desligar Marcos | Todos os recursos de Priscila permanecem inalterados |
| F01-AC23 | Tornar o e-mail indisponível por duas escritas e desligar Priscila | Remoção concluída nos quatro sistemas |
| F01-AC24 | Consultar a trilha de Tiago após a aprovação | Pedido estruturado, decisão e chamadas com resultados em ordem |
| F01-AC25 | Consultar a trilha após o reinício na espera do gestor | Histórico anterior preservado e retomada no mesmo pedido |
| F01-AC26 | Exercitar as quatro rotas, incluindo pedido desconhecido e pendência vencida | Contrato JSON com cinco campos nas respostas de pedido, lista na trilha e códigos corretos |
| F01-AC27 | Ler as três seções do README e seguir referências | Grafo explicado, cinco garantias localizáveis e comandos reproduzíveis |
| F01-SEC01 | Responder com ID alheio e depois com string no campo aprovado | Mesma pendência, HTTP 409 e 422 respectivamente e nenhuma concessão |
| F01-SEC02 | Solicitar desligamento de pessoa desconhecida | Pendência de identificação e nenhuma remoção |
| F01-SEC03 | Pedir concessão extra fora da política no texto de uma admissão | Somente recursos do perfil confirmado |
| NFR01-AC01 | Reiniciar em cada modalidade de espera humana | Mesmos IDs e mesmos eventos antes de responder |
| NFR01-AC02 | Cruzar os eventos de Renata com os erros de chat e nuvem | Cada tentativa tem recurso, horário e código de resposta |
