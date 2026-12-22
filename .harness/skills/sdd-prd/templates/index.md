# PRD — {{produto}}

## 1. Sumário executivo

{{problema, público, proposta, resultado esperado e limites aprovados}}

## 2. Problema e oportunidade

{{dor concreta, efeito observado, fonte e oportunidade. Se não há linha de base medida, declare isso}}

## 3. Público-alvo

{{perfis, objetivos, jornadas, dificuldades e direitos relevantes}}

## 4. Objetivos e métricas de sucesso

| Objetivo | Métrica e método | Linha de base, alvo ou decisão pendente |
| --- | --- | --- |
| {{objetivo}} | {{métrica e como medir}} | {{origem do número ou medição pendente}} |

Requisitos não funcionais: {{vincule cada NFR, por exemplo [NFR01](non-functional/NFR01-exemplo.md), ou explique por que não se aplica}}

## 5. Histórias de usuário

- [F01](functional/F01-exemplo.md) — {{como perfil, quero capacidade para obter resultado}}

## 6. Funcionalidades

| ID | Funcionalidade | Domínio | Onda | Prioridade | Cerimônia | Arquivo |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | {{resultado}} | {{domínio}} | 1 | 1 | lean | [F01](functional/F01-exemplo.md) |

## 7. Fora do escopo

{{decisões explícitas, razões e eventual destino do trabalho adiado}}

## 8. Grafo de dependências

| ID | Dependências | Onda |
| --- | --- | --- |
| F01 | — | 1 |

### Fundação

{{base compartilhada, o que ela entrega e por que vem primeiro; justificar se não houver fundação separada}}

### Ondas de execução

- Onda 1: F01 — {{sequência e condição de saída}}

### Legenda de prioridades

{{significado dos níveis de prioridade usados}}

### Diagrama

```mermaid
flowchart TD
    F01["{{nome}}"]
```

## 9. Critérios de aceite

- [F01](functional/F01-exemplo.md#critérios-de-aceite) — {{síntese com IDs e resultado que o usuário pode verificar}}

### Integração entre funcionalidades

{{critério de integração por dependência: provedor, consumidor, entrada e resultado observável. Sem dependências, justifique}}
