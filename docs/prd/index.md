# PRD — Esteira de acessos da Nimbus

## 1. Sumário executivo

O RH informa uma admissão ou um desligamento em português. A esteira verifica o cadastro, aplica a política e devolve ao RH um resultado auditável. O gestor decide sobre os acessos sensíveis. O escopo da API F01 segue o [enunciado original da Full Cycle](https://github.com/devfullcycle/mba-ia-desafio-esteira-de-acessos/blob/9acdff9c08c2ad96c88c8c4a427e42e9c7823b4e/README.md).

O painel local F02 é uma extensão de demonstração do produto. A avaliação oficial da API continua independente do painel.

## 2. Problema e oportunidade

Atualizar quatro sistemas manualmente deixa margem para contas esquecidas num desligamento. Repetir um pedido após um erro também pode duplicar acessos. Os simuladores reproduzem esses riscos. Não há medição do tempo gasto pelo RH nem meta de redução aprovada.

## 3. Público-alvo

O RH abre e completa pedidos. O gestor do time aprova ou recusa o conjunto sensível. Quem audita precisa reconstruir a decisão e distinguir uma tentativa que falhou de uma mudança de acesso confirmada.

## 4. Objetivos e métricas de sucesso

| Objetivo | Métrica e método | Linha de base, alvo ou decisão pendente |
| --- | --- | --- |
| Conceder o conjunto exato e revogar tudo | Comparar o consolidado por pessoa à política usando o verificador | Saída 0 em cada cenário oficial |
| Evitar duplicação | Examinar todos os efeitos no registro dos sistemas | Zero efeitos duplicados, inclusive antes do fim |
| Executar em paralelo | Cruzar início e fim das escritas dos quatro sistemas | Intervalos sobrepostos na admissão |
| Respeitar a decisão humana | Inspecionar o estado antes e depois da resposta | Zero sensíveis antes da aprovação ou após recusa |
| Operar o painel local | Confrontar as ações no navegador com a API, o diretório e os simuladores | Oito jornadas previstas, incluindo consulta móvel com erro 404 |

Requisitos não funcionais em [NFR01](non-functional/NFR01-execucao.md).

## 5. Histórias de usuário

- [F01](functional/F01-esteira-de-acessos.md) — Como RH, quero abrir um pedido em português, corrigir lacunas e acompanhar cada acesso até o fim.
- [F01](functional/F01-esteira-de-acessos.md) — Como gestor, quero decidir sobre os recursos sensíveis depois de conhecer a pessoa e os recursos solicitados.
- [F02](functional/F02-painel-operacional.md) — Como operador do laboratório, quero enviar pedidos, responder às pendências e conferir os efeitos sem montar requisições à mão.

## 6. Funcionalidades

| ID | Funcionalidade | Domínio | Onda | Prioridade | Cerimônia | Arquivo |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | Processar e auditar admissões e desligamentos | Gestão de acessos | 1 | 1 | full | [F01](functional/F01-esteira-de-acessos.md) |
| F02 | Operar pedidos e simuladores no navegador | Operação local | 2 | 2 | full | [F02](functional/F02-painel-operacional.md) |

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
