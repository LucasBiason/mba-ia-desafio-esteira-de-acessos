# PRD — Esteira de acessos da Nimbus

## 1. Sumário executivo

O RH informa uma admissão ou um desligamento em português. A esteira verifica o cadastro, aplica a política e devolve ao RH um resultado auditável. O gestor decide sobre os acessos sensíveis. O escopo da API F01 segue o [enunciado original da Full Cycle](https://github.com/devfullcycle/mba-ia-desafio-esteira-de-acessos/blob/9acdff9c08c2ad96c88c8c4a427e42e9c7823b4e/README.md).

O painel local F02 é uma extensão de demonstração do produto. A avaliação oficial da API continua independente do painel.

## 2. Problema e oportunidade

Atualizar quatro sistemas manualmente deixa margem para contas esquecidas num desligamento. Repetir um pedido após um erro também pode duplicar acessos. Os simuladores reproduzem esses riscos. Não há medição do tempo gasto pelo RH nem meta de redução aprovada.

### O que precisa ser conferido

Uma solicitação pode terminar com menos recursos do que o perfil completo quando o gestor recusa os sensíveis. Também pode haver recursos já concedidos quando outro sistema falha. Para interpretar o resultado, o operador cruza três perspectivas.

| Pergunta | Fonte de referência | Exemplo de decisão |
| --- | --- | --- |
| O que cabia ao perfil? | Política, time e nível conferidos no diretório | Separar os acessos comuns dos que exigem aprovação |
| O que ocorreu neste pedido? | Situação, acessos confirmados e trilha da sessão | Identificar quem decidiu e qual chamada recebeu erro |
| O que existe agora? | Estado consolidado por e-mail e registro de tentativas | Distinguir uma gravação confirmada após erro de uma duplicação |

O simulador pode ser restaurado entre ensaios. Uma sessão anterior continua descrevendo o que aconteceu naquela execução. O estado atual da pessoa deve ser consultado novamente.

## 3. Público-alvo

O RH abre e completa pedidos. O gestor do time aprova ou recusa o conjunto sensível. Quem audita precisa reconstruir a decisão e distinguir uma tentativa que falhou de uma mudança de acesso confirmada.

| Ator | Decisão ou ação | Limite de responsabilidade |
| --- | --- | --- |
| RH | Informa admissão ou desligamento, corrige dados e encaminha a decisão do gestor | O texto não define permissões nem substitui a aprovação |
| Gestor indicado pelo diretório | Aceita ou recusa o conjunto de recursos pendentes | A decisão vale para uma pendência específica. O exercício confia no RH para encaminhá-la |
| Operador do laboratório | Executa cenários fictícios, provoca falhas e restaura o ambiente | Deve operar uma instância descartável. A restauração afeta todos os perfis do simulador |
| Avaliador | Compara política, trilha, registro, estado final e verificador | A aprovação da extensão visual é separada do contrato oficial |

## 4. Objetivos e métricas de sucesso

| Objetivo | Métrica e método | Linha de base, alvo ou decisão pendente |
| --- | --- | --- |
| Conceder o conjunto exato e revogar tudo | Comparar o consolidado por pessoa à política usando o verificador | Saída 0 em cada cenário oficial |
| Evitar duplicação | Examinar todos os efeitos no registro dos sistemas | Zero efeitos duplicados, inclusive antes do fim |
| Executar em paralelo | Cruzar início e fim das escritas dos quatro sistemas | Intervalos sobrepostos na admissão |
| Respeitar a decisão humana | Inspecionar o estado antes e depois da resposta | Zero sensíveis antes da aprovação ou após recusa |
| Operar o painel local | Confrontar as ações no navegador com a API, o diretório e os simuladores | Oito jornadas de negócio e uma complementar de teclado, seleção e restauração |

Requisitos não funcionais em [NFR01](non-functional/NFR01-execucao.md).

## 5. Histórias de usuário

- [F01](functional/F01-esteira-de-acessos.md) — Como RH, quero abrir um pedido em português, corrigir lacunas e acompanhar cada acesso até o fim.
- [F01](functional/F01-esteira-de-acessos.md) — Como gestor, quero decidir sobre os recursos sensíveis depois de conhecer a pessoa e os recursos solicitados.
- [F02](functional/F02-painel-operacional.md) — Como operador do laboratório, quero enviar pedidos, responder às pendências e conferir os efeitos sem montar requisições à mão.
- [F01](functional/F01-esteira-de-acessos.md) — Como responsável pelo desligamento, quero comprovar que a pessoa perdeu todos os acessos sem alterar os de terceiros.
- [F01](functional/F01-esteira-de-acessos.md) — Como auditor, quero reconstruir as tentativas e confrontá-las com a decisão humana, mesmo após uma falha de transporte.
- [F02](functional/F02-painel-operacional.md) — Como operador, quero distinguir o histórico do pedido do estado atual dos simuladores para interpretar uma restauração.

## 6. Funcionalidades

| ID | Funcionalidade | Domínio | Onda | Prioridade | Cerimônia | Arquivo |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | Processar e auditar admissões e desligamentos | Gestão de acessos | 1 | 1 | full | [F01](functional/F01-esteira-de-acessos.md) |
| F02 | Operar pedidos e simuladores no navegador | Operação local | 2 | 2 | full | [F02](functional/F02-painel-operacional.md) |

### Percursos de negócio

| Caso | Ponto de decisão | Resultado a conferir |
| --- | --- | --- |
| Admissão simples | Carla tem perfil completo de Risco, nível pleno | Oito acessos comuns, sem espera pelo gestor |
| Correção de cadastro | Rodrigo não informa o time e depois menciona Jurídico | Uma nova pergunta preserva o pedido. Dados permite concluir |
| Decisão humana | Beatriz e Tiago têm o mesmo perfil sênior em Plataforma | A recusa preserva oito comuns. A aprovação acrescenta dois sensíveis |
| Recuperação de falha | O chat está indisponível e a nuvem grava antes de responder erro | Renata termina com sete acessos e nenhum efeito duplicado |
| Revogação | Marcos sai antes de Priscila, cujo e-mail falha duas vezes | Cada desligamento deixa somente a pessoa correspondente sem acessos |

[Regras e cenários da API](functional/F01-esteira-de-acessos.md) · [Operação no navegador](functional/F02-painel-operacional.md)

## 7. Fora do escopo

A interface gráfica fica fora do enunciado e entra apenas em F02. O produto exclui autenticação, notificações, produção, dois pedidos simultâneos, readmissão, admissão de pessoa já ativa, mudança de perfil e reinício no meio das escritas. A retomada obrigatória ocorre durante uma espera humana. A redação das mensagens é livre dentro do contrato. Testes automatizados auxiliam a verificação, sem substituir os critérios do avaliador.

## 8. Grafo de dependências

| ID | Dependências | Onda |
| --- | --- | --- |
| F01 | Nenhuma | 1 |
| F02 | F01 | 2 |

### Fundação

O starter fornece os serviços externos, os dados e o verificador. F01 mantém a sessão e fornece as operações usadas por F02. A API funciona sozinha pelos comandos uv. A política independe da API, do modelo e da infraestrutura.

### Ondas de execução

- Onda 1: F01 — interpretar, validar, aplicar a política, conciliar efeitos e consultar a trilha. A saída exige os doze passos do avaliador.
- Onda 2: F02 — integrar o painel à API e aos simuladores. A saída exige as oito jornadas de uso, o cenário complementar de teclado e restauração e as inspeções de segurança do painel.

### Pacotes e dependências

| Pacote | Pré-requisito | Capacidade entregue ao próximo passo |
| --- | --- | --- |
| SI01.1 | Starter e uv | Ambiente instalável e cálculo dos dois lotes de acesso |
| SI01.2 | SI01.1 | Extração, correção e identidade confirmada via MCP |
| SI01.3 | SI01.1 e SI01.2 | Operações por sistema, conciliação e revogação individual |
| SI01.4 | SI01.3 | Orquestração, pausas, retomada e trilha pela API |
| SI01.5 | SI01.4 | Execução reproduzível pelo contrato público |
| SI01.6 | SI01.5 | Backend separado por responsabilidades com o contrato preservado |
| SI02.1 | F01 | Cliente independente e destinos de mesma origem |
| SI02.2 | SI02.1 | Abertura, consultas e correção pelo RH |
| SI02.3 | SI02.2 | Decisão, trilha e conferência do estado atual |
| SI02.4 | SI02.3 | Simulação de falhas, restauração e verificação no navegador |

Os [passos da API](../specs/F01-esteira-de-acessos/plan.md) e os [passos do painel](../specs/F02-painel-operacional/plan.md) detalham os entregáveis e a verificação de cada pacote.

### Legenda de prioridades

A prioridade 1 identifica tudo o que é obrigatório para o exercício. A prioridade 2 identifica a extensão de demonstração do produto.

### Diagrama

```mermaid
flowchart TD
    F01["Esteira de acessos"]
    F02["Painel operacional"]
    F01 --> F02
```

## 9. Critérios de aceite

- [F01](functional/F01-esteira-de-acessos.md#critérios-de-aceite) — F01-AC01 a F01-AC27 seguem a ordem dos critérios oficiais. A aplicação também protege a decisão do gestor e a identidade do colaborador.
- [F02](functional/F02-painel-operacional.md#critérios-de-aceite) — F02-AC01 a F02-AC09 e F02-SEC01 a F02-SEC02 cobrem operação, consulta, segurança e simulação local.

### Integração entre funcionalidades

**X01 — F01 → F02.** Ao consultar o ID de Tiago depois de reiniciar a API, o painel deve mostrar a mesma pendência. A aprovação pelo navegador precisa aparecer na trilha da F01 e liberar os dois recursos sensíveis no simulador. Conferir os IDs, a decisão e os acessos sem substituir o backend nem o diretório MCP.

| Escopo | Como decidir o aceite |
| --- | --- |
| API do exercício | Verificar cada um dos 27 critérios públicos em ordem, incluindo os casos de falha e a integridade do starter. Uma falha deixa a entrega incompleta |
| Controles adicionais da API | Conferir as três proteções de F01 e as duas condições de continuidade e rastreabilidade de NFR01 |
| Demonstração local | Verificar os onze itens do [contrato do painel](../specs/F02-painel-operacional/contract.md), incluindo teclado, origem das requisições e restauração. A integração X01 usa as mesmas observações de decisão e trilha |
