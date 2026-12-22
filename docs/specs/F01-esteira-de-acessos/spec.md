---
spec_template: 1
feature: F01
ceremony: full
prd_source: docs/prd/functional/F01-esteira-de-acessos.md
---

# F01 — Esteira de acessos

## 1. Visão técnica

O [requisito](../../prd/functional/F01-esteira-de-acessos.md) define um ciclo por pedido em um agente ADK. O starter contém o ambiente externo e o verificador. A API processa cada mensagem até a próxima espera humana ou o encerramento. O painel opcional consome as mesmas rotas disponíveis no fluxo oficial. A matriz da seção 7 preserva a numeração dos 27 critérios da Full Cycle e separa as verificações de segurança e continuidade.

A primeira onda entrega a API independente do painel. Os [pacotes do PRD](../../prd/index.md#pacotes-e-dependências) ligam os seis passos ao [plano da API](plan.md).

### Fontes de decisão

| Entrada | Autoridade | Consequência |
| --- | --- | --- |
| Texto do RH | Agente de leitura com saída estruturada | Sugere campos do pedido. A extração não tem ferramentas de escrita |
| Dados de identidade | Validador e diretório MCP | Um campo desconhecido abre uma pergunta. Uma falha técnica de consulta não equivale a cadastro inexistente |
| Recursos | [Política fornecida](../../../dados/politica.json) e código de domínio | Produzem dois lotes disjuntos de pares sistema e recurso |
| Consentimento | Resposta booleana correlacionada à interrupção do gestor | Libera o lote reservado uma única vez ou encerra com os comuns |
| Resultado | Respostas recebidas dos sistemas e leituras de conciliação | Determinam os recursos confirmados e as tentativas da trilha |

A implementação preserva os IDs da [matriz de produto](../../prd/functional/F01-esteira-de-acessos.md#critérios-de-aceite) e mede a continuidade conforme [NFR01](../../prd/non-functional/NFR01-execucao.md).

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

### Roteamento e junção

```mermaid
flowchart TD
    Texto[Texto original ou complemento] --> Leitor[ler_pedido]
    Leitor --> Val{validar}
    Val -->|Campo inválido| RH[perguntar]
    RH -->|Resposta do RH| Comb[complementar]
    Comb --> Texto
    Val -->|Admissão| Ad[admitir]
    Val -->|Desligamento| Des[desligar]
    Ad --> Lote[Lote de trabalho]
    Des --> Lote
    Lote --> E[atender_email]
    Lote --> G[atender_github]
    Lote --> C[atender_chat]
    Lote --> N[atender_nuvem]
    E --> J[juntar]
    G --> J
    C --> J
    N --> J
    J --> K{consolidar}
    K -->|Falha ou sem reserva| F[finalizar]
    K -->|Comuns confirmados e reserva| A[solicitar_aprovacao]
    A --> D{decidir}
    D -->|Aprovado| Lote
    D -->|Recusado| F
```

O nó `validar` escolhe a rota pelo campo ausente ou pelo tipo de pedido. `admitir` guarda os sensíveis antes de enviar os comuns. `desligar` usa a abrangência completa de times e canais. Cada execução de `atender` instancia um ramo com listas próprias de tentativas e confirmações. Mesmo um ramo sem recursos retorna à junção. Uma falha reportada tem precedência sobre o pedido de aprovação.

### Retomada de uma decisão

```mermaid
sequenceDiagram
    participant RH as Cliente do RH
    participant API as API e controlador
    participant ADK as Runner e workflow
    participant DB as Sessão SQLite
    participant SIS as Sistemas
    RH->>API: POST /pedidos
    API->>DB: Criar sessão pelo ID do pedido
    API->>ADK: Executar com a mensagem do RH
    ADK->>SIS: Conceder lote comum em quatro ramos
    SIS-->>ADK: Efeitos e tentativas
    ADK->>DB: Persistir confirmados e RequestInput
    API-->>RH: 201 com pendência de aprovação
    Note over API,DB: Reinício preservando o mesmo arquivo SQLite
    RH->>API: GET /pedidos/{id}
    API->>DB: Obter sessão e reconstruir pendência
    API-->>RH: 200 com o mesmo ID de interrupção
    RH->>API: POST /pedidos/{id}/respostas
    API->>DB: Reler sessão dentro do lock
    alt ID consumido ou alheio
        API-->>RH: 409 sem chamar o Runner
    else Decisão válida
        API->>ADK: FunctionResponse adk_request_input
        ADK->>DB: Registrar resposta humana da pendência
        alt Aprovação
            ADK->>SIS: Executar apenas a reserva
        else Recusa
            Note over ADK: Preservar os comuns
        end
        ADK->>DB: Persistir resultado do pedido
        API-->>RH: 200 com situação final
    end
```

## 3. Decisões técnicas

- O contrato do curso fixa Python, uv, ADK 2, Gemini e MCP. O pacote fixa o ADK 2.2.0. Um agente de turno único extrai campos. Os demais nós executam decisões reproduzíveis. [ADR-0001](../../adr/ADR-0001-separar-interpretacao-e-politica.md)
- A persistência usa uma sessão SQLite do ADK por pedido. A mesma sessão conserva estado e eventos. O custo é a dependência do formato da versão fixada, aceitável para um processo local. [ADR-0002](../../adr/ADR-0002-persistir-sessoes-em-sqlite.md)
- Depois da junção dos comuns, um nó aguarda o gestor quando houver sensíveis. A aprovação inicia apenas o lote reservado. A recusa termina sem escrita adicional.
- Apenas um pedido é processado por vez. Ocorre concorrência entre sistemas e as alterações por sistema são ordenadas. Na nuvem, consultar a atribuição do destinatário antes de gravar e ao repetir. O contrato não contempla escritores externos concorrentes nem rollback distribuído. [ADR-0003](../../adr/ADR-0003-executar-sistemas-em-paralelo.md)
- Em erro persistente, identificar a etapa e sinalizar falha. Manter visíveis os efeitos confirmados. Não tentar compensações que removam acesso de outra pessoa.
- Na execução opcional por Compose, um gateway Nginx encaminha o transporte MCP no espaço de rede do diretório. Essa fronteira preserva o servidor oficial restrito ao loopback e adiciona um processo à implantação local. [ADR-0005](../../adr/ADR-0005-adaptar-transporte-mcp-no-compose.md)

### Identidade e correções

O leitor carrega a [instrução versionada](../../../esteira/config/prompts/ler_pedido.txt) de `esteira/config/prompts/ler_pedido.txt` via `importlib.resources`. O recurso faz parte do pacote Python. A instrução orienta a extração em português e o preenchimento de campos ausentes. A classe `Pedido` limita a saída a tipo, pessoa, time, cargo e nível. A validação, o cálculo de acesso e a aprovação permanecem em código. Alterar o prompt não autoriza um privilégio.

O validador compara termos inteiros após normalização de acentos, pontuação e variantes como “engenheira”, “plena”, “jr” e “sr”. Confere a pessoa no texto antes de consultar o diretório. Para admissão, consulta `consultar_time` e `listar_cargos`. Para desligamento, usa `consultar_colaborador` e exige situação ativa. A janela da sessão MCP é de 15 segundos. Uma resposta de ferramenta com erro ou sem objeto estruturado interrompe a integração.

Em uma correção, `complementar` acrescenta a resposta à entrada acumulada e envia o campo solicitado ao leitor. `_corrigir` preserva os valores já preenchidos dos demais campos. O validador confere o pedido resultante novamente. Assim, “Dados” pode corrigir o time sem apagar o nome de Rodrigo ou inventar um cargo.

### Política de admissão

| Bloco | GitHub | Chat | Nuvem |
| --- | --- | --- | --- |
| Todos, também com conta de e-mail | — | geral, avisos | leitura-basica |
| Pagamentos | pagamentos | pagamentos | pagamentos-leitura |
| Risco | risco | risco | risco-leitura |
| Plataforma | plataforma, infraestrutura | plataforma | infra-leitura |
| Dados | dados | dados | dados-leitura |
| Júnior | — | — | — |
| Pleno | — | — | deploy-homolog |
| Sênior | — | — | deploy-homolog, deploy-producao |
| Marcação sensível | infraestrutura | — | deploy-producao |

`admissao` une todos, time e nível, elimina repetições e ordena os pares. A diferença entre perfil e sensíveis forma o lote inicial. A interseção forma a reserva. Assim, Plataforma sênior resulta em oito comuns e dois reservados. A marcação sensível sozinha nunca inclui um recurso no perfil.

### Repetição e revogação

| Sistema | Concessão e efeito incerto | Desligamento |
| --- | --- | --- |
| E-mail | POST de conta. O conflito 409 dessa operação confirma que a conta já existe | Listar contas e remover apenas o endereço encontrado |
| GitHub | PUT do membro no time. A repetição mantém a mesma associação | Listar membros de cada time da política e remover o e-mail quando presente |
| Chat | POST com `Idempotency-Key` estável no formato `admissao:{email}:{canal}` | Listar registros de cada canal e remover todas as ocorrências do e-mail naquele canal |
| Nuvem | Antes de cada POST, listar as atribuições do e-mail. Se o papel existir, confirmar sem reenviar | Filtrar atribuições pelo endereço e excluir cada ID individualmente |

O cliente HTTP usa timeout de 15 segundos. Cada ramo tem um orçamento de 180 segundos por execução. Erros de transporte, 408, 429 e respostas de servidor a partir de 500 disparam nova tentativa após 100 ms, dobrando a espera até dois segundos. Em DELETE, 404 confirma ausência. Outros erros HTTP sem tratamento específico encerram o ramo. Um 504 após gravação na nuvem aparece na trilha, seguido por uma leitura que permite confirmar o efeito. O registro do simulador deve permanecer sem duplicações inclusive entre tentativas.

O limite de tempo pertence à implementação. A indisponibilidade prolongada pode encerrar o pedido com falha. O intervalo entre leitura e gravação na nuvem pressupõe um único escritor. Um novo POST de abertura cria outra sessão, mesmo quando o texto coincide.

## 4. Visão de componentes

| Componente | Responsabilidade e fronteira |
| --- | --- |
| `esteira/api.py` | Compor a aplicação local, configurar as dependências e registrar as quatro rotas. Autenticação está fora do escopo. |
| `esteira/routes/pedidos.py`, `esteira/schemas/` | Receber parâmetros HTTP, validar o formato de entrada, encaminhar os casos de uso e traduzir exceções para códigos HTTP. |
| `esteira/controllers/pedidos.py` | Coordenar o Runner, consultar o repositório, bloquear respostas concorrentes e acionar a validação antes da retomada. |
| `esteira/repositories/pedidos.py` | Encapsular as operações de sessão SQLite do ADK e preservar o estado e eventos. |
| `esteira/models/` | Definir o pedido estruturado e o recurso de acesso, sem dependência dos adaptadores. |
| `esteira/agents/leitor.py` e `esteira/config/prompts/ler_pedido.txt` | Configurar instrução e esquema de saída do agente. Aceitar campos ausentes sem autorizar ações. |
| `esteira/validators/diretorio.py`, `esteira/validators/pendencia.py` | Conferir identidade, perfil e campos da resposta. Exigir que a resposta corresponda à pendência ativa. |
| `esteira/integrations/diretorio_mcp.py` | Estabelecer a sessão MCP e executar consultas de cadastro no serviço externo. |
| `esteira/policies/acesso.py` | Normalizar nomes, reunir recursos e separar os sensíveis. Enumerar times e canais disponíveis para desligamento. |
| `esteira/integrations/sistemas.py` | Conciliar operações HTTP e registrar cada tentativa, incluindo leituras e erros. |
| `esteira/workflows/fluxo.py` | Rotear, pausar com RequestInput, abrir ramos por sistema e unir resultados. |
| `esteira/observability/auditoria.py`, `esteira/serializers/pedido.py` | Projetar eventos em histórico, identificar pendência ativa e formar o envelope HTTP de saída. |

As operações de abertura, consulta e resposta usam o serializer do pedido. A operação de trilha retorna a projeção cronológica da auditoria. O lock mantido pelo controller protege a validação de uma pendência e sua execução de concorrência local, enquanto o serviço de sessões do ADK controla a persistência. O contrato assume um pedido por vez e cobre o reinício durante as duas modalidades de espera humana.

### Processo e fronteiras de execução

`criar_api` carrega a política na inicialização e compartilha o cliente HTTP e o serviço de sessões pelo ciclo de vida da FastAPI. A aplicação ADK se chama `esteira` e usa o usuário lógico `rh`. O repositório cria um UUID por abertura. Em `Pedidos`, o mesmo `asyncio.Lock` serializa abertura e resposta no processo, desde a leitura da pendência até a próxima pausa ou conclusão. As consultas leem a sessão sem adquirir esse bloqueio. O lock não coordena processos distintos.

A execução direta usa os serviços oficiais em 8100 e 8765 e a API em 8000. Na composição opcional, `esteira/compose.yaml` aponta o cliente para `http://diretorio:8766/mcp`. O Nginx de `infra/simuladores/diretorio.conf` compartilha a rede do diretório, valida o Host e encaminha o transporte para o loopback em 8765. O servidor original atende as ferramentas e recebe o Origin para validação. O caminho nativo por uv permanece independente desse intermediário.

## 5. Contratos de interface

| Operação | Corpo e validação | Retorno |
| --- | --- | --- |
| POST /pedidos | texto não vazio | 201 com pedido após pausa ou término |
| GET /pedidos/{pedido_id} | ID da sessão | 200 com pedido ou 404 |
| POST /pedidos/{pedido_id}/respostas | pendencia_id e resposta com texto não vazio para RH ou aprovado booleano para gestor | 200 com pedido, 404 se inexistente, 409 se a pendência não corresponder, 422 se o corpo for incompatível |
| GET /pedidos/{pedido_id}/trilha | ID da sessão | 200 com lista cronológica ou 404 |

O envelope contém pedido_id, situacao, pendencia, pedido e acessos. A situação é aguardando_resposta, concluido ou falhou. A pendência contém id, tipo e mensagem, acrescida de gestor e acessos para aprovacao. O outro tipo é dado_faltante. Sem espera, seu valor é nulo. O pedido tem tipo, pessoa, time, cargo e nivel. As listas criados e revogados identificam sistema e recurso. Cada entrada da trilha contém horario em ISO 8601, etapa e detalhe.

A integração local consulta o diretório em /mcp e opera nas rotas de e-mail, GitHub, chat e nuvem. As rotas administrativas são exclusivas do ambiente de teste. O agente usa o modelo escolhido no AI Studio e não recebe a chave no texto.

### Validação e respostas

O corpo de abertura e a resposta textual usam `Texto`, com remoção de espaços nas extremidades e entre 1 e 8.000 caracteres. Os schemas rejeitam campos adicionais. `Decisao` exige um booleano JSON estrito. O objeto externo de resposta exige `pendencia_id` textual e exatamente uma variante de `resposta`. A validação da estrutura acontece antes de o controlador consultar a sessão.

```json
{"texto":"Admissão do Rodrigo Salles como analista de produto pleno."}
```

A API retorna 201 para a criação da sessão. Se `pendencia.tipo` for `dado_faltante`, copiar o ID retornado e enviar o complemento ao mesmo pedido.

```json
{"pendencia_id":"id-retornado-pela-api","resposta":{"texto":"É do time de Dados"}}
```

Para uma pendência de aprovação, a mensagem carrega o gestor e os recursos. A decisão negativa usa o mesmo endpoint.

```json
{"pendencia_id":"id-da-aprovacao","resposta":{"aprovado":false}}
```

| Situação | Resposta e efeito |
| --- | --- |
| ID de pedido inexistente com requisição válida | 404, “Pedido não encontrado.” |
| ID de pendência incorreto ou já respondido | 409, “Pendência inexistente ou já respondida.” A execução não é retomada |
| Variante válida para outro tipo de pendência | 422, “Resposta incompatível com a pendência.” |
| Texto em branco, chave adicional ou booleano como texto | 422 de validação antes de executar o caso de uso |
| Campo de negócio ausente ou desconhecido | Pedido em espera com nova pergunta. O status HTTP corresponde à operação de abertura ou retomada |
| Falha capturada no processamento | Examinar `situacao`, efeitos já confirmados e trilha. O código HTTP de abertura ou resposta, isoladamente, não prova conclusão |

## 6. Modelo de dados

Um identificador de sessão associa o pedido à sequência de eventos. O pedido começa sem acessos confirmados. A validação guarda o perfil canônico e o e-mail. O lote contém pares distintos de sistema e recurso. Cada tentativa tem alvo, método e resultado. As interrupções geram IDs próprios e uma resposta só retoma a interrupção corrente. A trilha é obtida dos eventos persistidos, inclusive a pergunta, a resposta do RH, a decisão e os resultados HTTP. O banco local permanece fora do Git.

### Campos de sessão e eventos

| Grupo | Dados | Regra de atualização |
| --- | --- | --- |
| Mensagem | `texto`, `pedido`, `campo`, `resposta_rh` | A pergunta indica o campo atual. O complemento entra no histórico e passa por nova leitura |
| Identidade | `email`, `gestor` | Derivados da conferência. No desligamento vale o e-mail ativo do diretório |
| Lotes | `sensiveis`, `confirmados` | Cada junção acumula confirmações. A decisão esvazia a reserva antes de encaminhar ou encerrar |
| Saída | `falha`, `situacao` | `finalizar` distingue falha de conclusão. O serializer apresenta espera quando há interrupção aberta |
| Correlação | ID da sessão, ID da chamada longa e ID da resposta | `historico` reconhece `adk_request_input` pendente e a resposta do usuário com o mesmo ID |

O plugin `Auditoria` incorpora as chamadas dos ramos e registra o pedido estruturado a partir da alteração de estado. `historico` combina essas entradas com perguntas, respostas do RH, aprovação solicitada, decisão e falhas. Ordena por horário UTC e expõe apenas `horario`, `etapa` e `detalhe` por evento. A trilha de uma chamada informa sistema, recurso, método, caminho e e-mail, além do status recebido ou da classe do erro de transporte. Falhas capturadas do provedor conservam a classe e, quando disponível, o código numérico.

O arquivo `var/pedidos.sqlite3` mantém as sessões entre reinícios no mesmo armazenamento. Restaurar os simuladores apaga o registro deles e repõe os acessos iniciais, sem reescrever as sessões SQLite. Uma pendência antiga pode continuar válida para a API. Após a restauração, consultar o histórico para auditoria e iniciar um novo ensaio em vez de retomar o anterior.

## 7. Estratégia de testes

Testes em `esteira/tests/` cobrem invariantes, clientes e a API com respostas controladas do modelo. A prova final usa o [contrato](contract.md), um clone limpo, Gemini do AI Studio e os dois serviços oficiais. A suíte em `testes/` cobre os simuladores. Nenhum teste automatizado com modelo controlado comprova a extração real.

### Ordem de verificação

1. Conferir o ambiente em clone limpo e comparar `dados/`, `nimbus/` e `testes/` com a revisão do starter. Validar a instalação e a presença da instrução do leitor no pacote distribuído.
2. Executar as suítes de domínio, transporte, API e simuladores. Os testes que ativam MCP e Nimbus exigem instâncias locais exclusivas. Registrar se alguma integração foi ignorada.
3. Percorrer os doze passos do enunciado na mesma instância, sem restaurar o simulador entre pedidos. Preservar a sessão e o armazenamento ao reiniciar a API.
4. Comparar a política ao consolidado e cruzar cada tentativa da trilha com o registro. A ordenação pode variar entre ramos paralelos. Conferir interseção dos intervalos de escrita, cardinalidade e resultado por recurso.
5. Exercitar as respostas indevidas, a pessoa desconhecida, o pedido de privilégio adicional e o reinício durante a pergunta ao RH. Registrar a revisão e o modo de execução das provas separadamente.

### Matriz de rastreabilidade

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
