# F01 — Esteira de acessos

Domínio: Gestão de acessos | Onda: 1 | Prioridade: 1

Conforms to: NFR01

## Descrição

Um pedido de RH liga a identificação de uma pessoa às mudanças permitidas pela política. A trilha permite ao gestor e ao RH explicar o resultado, inclusive se algum sistema falhar.

## Capacidades

- Depende de: nenhuma outra funcionalidade. O diretório, os simuladores e a política compõem o ambiente fornecido pelo exercício.
- Fornece: abertura, resposta, consulta e auditoria de um pedido. O endereço de admissão usa primeiro nome e último sobrenome em minúsculas, sem acentos, separados por ponto, no domínio nimbus.dev.

### Como o RH identifica a pessoa

Na admissão, o RH informa o nome completo, o time, o cargo e o nível. O cargo precisa existir, ainda que só o time e o nível alterem a lista de recursos. Datas de entrada e saída contextualizam o texto. O fluxo processa a solicitação recebida, sem agendar uma operação futura. Para uma pessoa chamada Álvaro de Sá, o endereço calculado é `alvaro.sa@nimbus.dev`.

No desligamento, vale o e-mail do cadastro ativo encontrado pelo diretório. Se a busca por nome ou endereço não identificar um colaborador ativo, a esteira pergunta pela pessoa antes de consultar os acessos a remover.

O texto de instrução do leitor é uma configuração versionada do modelo. Ele orienta a extração dos dados. O código confere o cadastro, calcula os recursos e decide se uma resposta corresponde à pendência aberta.

### Regras de concessão

1. Reunir os recursos comuns a todos e os previstos para o time e o nível. Contar uma única vez cada par de sistema e recurso.
2. Reservar apenas os recursos do perfil também marcados como sensíveis. O pedido em texto livre não concede exceções.
3. Concluir o lote comum antes de abrir a espera pelo gestor. A pendência identifica o responsável indicado pelo diretório e apresenta o conjunto reservado.
4. Uma única decisão vale para o conjunto inteiro. A recusa encerra a admissão com os comuns. A aprovação acrescenta exclusivamente o lote reservado.

### Como interpretar as saídas

| Situação | O que o RH pode concluir | Próxima ação |
| --- | --- | --- |
| `aguardando_resposta` com dado faltante | A identificação ou o perfil ainda precisa de confirmação | Responder à pergunta com o ID vigente |
| `aguardando_resposta` com aprovação | Os comuns foram confirmados e os reservados ainda não | Obter a decisão do gestor apresentado |
| `concluido` | O fluxo terminou, inclusive quando o gestor recusou os sensíveis | Comparar os recursos com o perfil e a decisão |
| `falhou` | O processamento encontrou um erro. Pode haver efeitos parciais | Conferir os recursos confirmados, a trilha e o consolidado antes de qualquer nova solicitação |

O número de chamadas pode superar o de acessos. Uma leitura de conferência ou uma tentativa sem efeito entra na trilha, mas não corresponde a um novo recurso.

## Comportamento esperado

- **Dado** um pedido de admissão com pessoa, time, cargo e nível válidos
- **Quando** a política permite todos os recursos sem aprovação
- **Então** os quatro sistemas recebem em paralelo os acessos do perfil e o pedido termina após o último ramo.

- **Dado** um campo ausente ou incompatível com o diretório
- **Quando** o RH abre o pedido ou responde com um valor inválido
- **Então** o fluxo pergunta pelo dado e aguarda sem escrever em nenhum sistema.

- **Dado** um perfil com recursos sensíveis
- **Quando** o gestor ainda não decidiu
- **Então** os comuns já estão disponíveis e a pendência identifica o gestor e os recursos reservados.

- **Dado** um pedido aguardando o gestor
- **Quando** ele recusa
- **Então** o pedido termina com os recursos comuns.

- **Dado** um pedido retomado após uma reinicialização
- **Quando** o gestor aprova
- **Então** só os sensíveis pendentes entram e repetir a resposta resulta em conflito.

- **Dado** um colaborador ativo e sistemas com falhas temporárias
- **Quando** o RH solicita o desligamento
- **Então** todos os acessos da pessoa são revogados e os demais colaboradores conservam os seus.

- **Dado** que o chat recusa três escritas e a nuvem grava uma atribuição antes de responder erro
- **Quando** a esteira processa a admissão de Renata
- **Então** cada canal e papel termina com um registro e nenhuma tentativa produz efeito duplicado.

- **Dado** um pedido de desligamento com nome desconhecido
- **Quando** o diretório não confirma uma pessoa ativa
- **Então** a esteira solicita identificação ao RH e mantém todos os acessos intactos.

- **Dado** que uma resposta já consumiu a pendência
- **Quando** o RH reenvia a decisão com o mesmo identificador
- **Então** recebe conflito e o registro dos sistemas permanece igual.

## Critérios de aceite

Cada linha segue a ordem da lista oficial. Os números entre parênteses identificam as etapas do fluxo do avaliador.

| ID | Condição | Resultado esperado | Como verificar |
| --- | --- | --- | --- |
| F01-AC01 | Instalar o clone com `uv sync` e consultar a versão de google-adk (1 e 12) | ADK 2.2.0 fixado e ambiente instalável | Comparar o manifesto, o lock e a versão instalada |
| F01-AC02 | Subir os três processos do README e restaurar o simulador (1) | API local na porta 8000 e Marcos com seus acessos iniciais | Consultar o pedido inexistente e o estado de Marcos na porta 8100 |
| F01-AC03 | Comparar dados, nimbus e testes com a base (12) | Três árvores integralmente preservadas | Inspecionar o diff contra 9acdff9 e arquivos sem rastreamento |
| F01-AC04 | Inspecionar os arquivos versionados de configuração (12) | Variáveis documentadas no exemplo sem chave e arquivo local ignorado | Conferir o índice Git e a regra de exclusão sem exibir segredos |
| F01-AC05 | Admitir Carla Mendes, engenheira de software plena em Risco (2) | Pedido estruturado e concluído sem pendência | Conferir nome, time risco, cargo engenheiro-de-software e nível pleno |
| F01-AC06 | Admitir Rodrigo Salles, analista de produto pleno, sem time (3) | Pergunta sobre o time e nenhum acesso concedido | Consultar a pendência e o consolidado antes de responder |
| F01-AC07 | Responder Jurídico e depois Dados para Rodrigo (4) | Nova pendência sem escrita após Jurídico e conclusão após Dados | Comparar o estado após cada resposta e conferir os dois IDs |
| F01-AC08 | Consultar um time e um colaborador durante os fluxos (11) | O servidor registra as ferramentas utilizadas | Conferir novas linhas no log do diretório |
| F01-AC09 | Inspecionar como o fluxo resolve cadastros (12) | Somente chamadas MCP ao diretório | Revisar o cliente MCP e a ausência de leitura local do cadastro |
| F01-AC10 | Verificar Carla, Rodrigo, Tiago e Renata com seus perfis (2, 4, 7 e 8) | Cada admissão aprovada corresponde à política | Executar nimbus-verificar para cada perfil e exigir código zero |
| F01-AC11 | Calcular acesso a partir dos três blocos da política (12) | União sem repetições, independente do agente e do pacote externo | Inspecionar o cálculo e testar uma política sintética com sobreposição |
| F01-AC12 | Admitir Beatriz Nunes, engenheira de software sênior em Plataforma (5) | Somente comuns presentes, sem infraestrutura nem deploy-producao | Consultar o consolidado antes da decisão e comparar com a lista pendente |
| F01-AC13 | Examinar a aprovação de Beatriz (5) | A gestora identificada é Sofia Arantes | Conferir o gestor na pendência contra a resposta MCP do time |
| F01-AC14 | Recusar os sensíveis de Beatriz (6) | Pedido concluído somente com os comuns | Executar o verificador com a opção sem-sensiveis e exigir saída zero |
| F01-AC15 | Admitir Tiago Prado no mesmo perfil, reiniciar a API e aprovar (7) | Mesma pendência após reinício e sensíveis concedidos na retomada | Comparar os IDs e executar o verificador completo após aprovar |
| F01-AC16 | Reenviar a aprovação de Tiago (7) | Conflito HTTP 409 e nenhuma nova escrita | Comparar registros e consolidado antes e depois do reenvio |
| F01-AC17 | Admitir Renata Duarte, analista de produto júnior em Pagamentos, com três falhas do chat e uma gravação seguida de erro na nuvem (8) | Pedido concluído apesar das quatro falhas | Conferir os retornos 503 e 504 no registro e executar o verificador |
| F01-AC18 | Consultar o estado de Renata após as falhas (8) | Um único registro por canal e uma atribuição por papel | Validar cada contagem no consolidado contra a política |
| F01-AC19 | Examinar o registro completo das admissões (8) | Nenhum efeito duplicado em qualquer instante | Filtrar entradas com efeito duplicado inclusive antes das respostas bem-sucedidas |
| F01-AC20 | Cruzar horários das escritas de Carla em sistemas distintos (2) | Os quatro ramos podem executar ao mesmo tempo | Comparar os intervalos de início e fim registrados em cada sistema |
| F01-AC21 | Desligar as falhas e desligar Marcos Vieira (9) | Nenhuma conta, participação ou atribuição restante | Executar o verificador com a opção desligado e exigir saída zero |
| F01-AC22 | Comparar o estado de Priscila Alencar ao desligar Marcos (9) | Todos os recursos de Priscila permanecem inalterados | Comparar os consolidados completos antes e depois |
| F01-AC23 | Tornar o e-mail indisponível por duas escritas e desligar Priscila (10) | Remoção concluída nos quatro sistemas | Conferir os dois erros e a saída zero do verificador de desligamento |
| F01-AC24 | Consultar a trilha de Tiago após a aprovação (11) | Pedido estruturado, decisão e chamadas com resultados em ordem | Confrontar eventos e tentativas com o registro da Nimbus |
| F01-AC25 | Consultar a trilha após o reinício na espera do gestor (7 e 11) | Histórico anterior preservado e retomada no mesmo pedido | Comparar o prefixo de eventos anterior à parada com a trilha final |
| F01-AC26 | Exercitar as quatro rotas, incluindo pedido desconhecido e pendência vencida (2 a 11) | Contrato JSON com cinco campos nas respostas de pedido, lista na trilha e códigos corretos | Conferir 201, 200, 404 e 409 e as duas modalidades de resposta |
| F01-AC27 | Ler as três seções do README e seguir referências (12) | Grafo explicado, cinco garantias localizáveis e comandos reproduzíveis | Conferir links, funções e inicialização em clone limpo |

## Segurança

| ID | Dimensão | Critério | Como verificar |
| --- | --- | --- | --- |
| F01-SEC01 | Decisão do gestor | Uma resposta de outro pedido ou um texto de aprovação não controla a concessão | Enviar outro ID e o valor textual true, esperar 409 e 422 e conferir os sensíveis ausentes |
| F01-SEC02 | Identidade | O desligamento exige pessoa ativa identificada por nome completo ou e-mail no diretório | Informar pessoa inexistente, verificar nova pergunta e ausência de remoção |
| F01-SEC03 | Modelo | O modelo não tem ferramenta de escrita nem autoridade para escolher recursos | Solicitar privilégio fora da política no texto e conferir o conjunto exato com o verificador |

## Fora do escopo

O ambiente simula um agente de RH confiável. Quem recebe a resposta do gestor é o RH. A autenticação do gestor e o uso com dados reais ficam fora do exercício, assim como migração de perfil e readmissão.

## Tratamento de erros

| Falha | Resultado observável | Estado e recuperação |
| --- | --- | --- |
| Informação ausente ou inválida | Pendência para o RH sem concessões | Aguardar correção e repetir a validação |
| Pendência desconhecida ou consumida | Conflito HTTP 409 | Preservar o estado consultável |
| Falha temporária de escrita | Tentativa registrada | Conciliar antes de repetir um efeito incerto |
| Dependência indisponível de forma persistente ou dado de integração inválido | Pedido com falha e etapa diagnosticável | Manter os efeitos confirmados na trilha para inspeção sem desfazer acessos alheios |
| Corpo vazio, resposta incompatível ou aprovação em texto | HTTP 422 | Corrigir o formato. A resposta inválida não consome a pendência |
| Pedido desconhecido | HTTP 404 na consulta, trilha ou resposta com corpo válido | Conferir o ID da sessão e a instância consultada |
| Gestor recusa os sensíveis | Pedido concluído, decisão registrada | Conferir o perfil sem sensíveis, sem tentar concedê-los outra vez |
| Resposta de abertura perdida | O cliente não consegue determinar o resultado apenas pela conexão | Verificar o estado da pessoa e o registro antes de emitir outro pedido. Uma nova abertura cria outro ID |
| Restauração durante a espera | A sessão continua consultável, mas o simulador voltou às condições iniciais | Manter o pedido antigo como histórico e iniciar um novo ensaio. A API não invalida automaticamente a pendência |
