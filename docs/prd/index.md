# PRD — Esteira de acessos da Nimbus

## 1. Sumário executivo

O RH informa uma admissão ou um desligamento em português. A esteira verifica o cadastro, aplica a política e devolve ao RH um resultado auditável. O gestor decide sobre os acessos sensíveis. Esta versão candidata cobre o [enunciado original da Full Cycle](https://github.com/devfullcycle/mba-ia-desafio-esteira-de-acessos/blob/9acdff9c08c2ad96c88c8c4a427e42e9c7823b4e/README.md).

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

Requisitos não funcionais em [NFR01](non-functional/NFR01-execucao.md).

## 5. Histórias de usuário

- [F01](functional/F01-esteira-de-acessos.md) — Como RH, quero abrir um pedido em português, corrigir lacunas e acompanhar cada acesso até o fim.
- [F01](functional/F01-esteira-de-acessos.md) — Como gestor, quero decidir sobre os recursos sensíveis depois de conhecer a pessoa e os recursos solicitados.

## 6. Funcionalidades

| ID | Funcionalidade | Domínio | Onda | Prioridade | Cerimônia | Arquivo |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | Processar e auditar admissões e desligamentos | Gestão de acessos | 1 | 1 | full | [F01](functional/F01-esteira-de-acessos.md) |

## 7. Fora do escopo

O exercício exclui interface gráfica, autenticação, notificações, produção, dois pedidos simultâneos, readmissão, admissão de pessoa já ativa, mudança de perfil e reinício no meio das escritas. A retomada obrigatória ocorre durante uma espera humana. A redação das mensagens é livre dentro do contrato. Testes automatizados auxiliam a verificação, sem substituir os critérios do avaliador.

## 8. Grafo de dependências

| ID | Dependências | Onda |
| --- | --- | --- |
| F01 | Nenhuma | 1 |

### Fundação

O starter fornece os serviços externos, os dados e o verificador. Uma única funcionalidade compartilha a sessão do pedido. A configuração local e o domínio fazem parte dessa onda. A política independe da API, do modelo e da infraestrutura.

### Ondas de execução

- Onda 1: F01 — interpretar, validar, aplicar a política, conciliar efeitos e consultar a trilha. A saída exige os doze passos do avaliador.

### Legenda de prioridades

A prioridade 1 identifica tudo o que é obrigatório para o exercício.

### Diagrama

```mermaid
flowchart TD
    F01["Esteira de acessos"]
```

## 9. Critérios de aceite

- [F01](functional/F01-esteira-de-acessos.md#critérios-de-aceite) — F01-AC01 a F01-AC27 seguem a ordem dos critérios oficiais. A aplicação também protege a decisão do gestor e a identidade do colaborador.

### Integração entre funcionalidades

Não há outra funcionalidade de produto. Na integração de F01, o diretório fornece a identidade, a política determina os recursos e os quatro sistemas recebem somente operações autorizadas. O verificador e a trilha mostram o resultado por pedido.
