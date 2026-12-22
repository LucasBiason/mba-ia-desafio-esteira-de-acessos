# quando-adr — Regras de ouro: quando registrar (e quando NAO)

> Referência interna: dar as REGRAS DE OURO que separam decisao que MERECE ADR de decisao trivial. Complementa `decision-check.md` (o gate dos 3 Es operacional): aqui ficam as REGRAS acionaveis (necessario / opcional / NAO e ADR), com exemplos de fronteira. Ler junto ao gate (etapa 2), especialmente ao triar em batch para nao poluir o registro. O veredito final e sempre dos 3 Es de `decision-check.md`; este arquivo mostra COMO aplica-los na pratica.

## As tres faixas

Toda decisao candidata cai em UMA das tres faixas. A faixa nao substitui o gate — ela ANTECIPA o veredito para triagem rapida; o gate dos 3 Es (`decision-check.md`) confirma.

### 1. ADR NECESSARIO (passa os 3 Es — materializa)

Registrar SEMPRE que a decisao e **Estrutural + Evidente + Estavel** ao mesmo tempo. Sinais fortes (dispara >=1 dos 5 criterios estruturais de `decision-check.md`):

- **Tecnologia de base** — banco (Postgres vs DynamoDB), broker (Kafka vs SQS), framework de auth, linguagem/runtime, cloud provider.
- **Estrutura do sistema** — monolito vs microsservico para um bounded context, request/response vs event-driven, fronteiras de modulo/camada.
- **Contrato de borda** — REST vs gRPC entre servicos, formato de evento no barramento, versionamento de API publica, paginacao offset vs cursor numa API publica.
- **Estrategia com consequencia de longo prazo** — sessao opaca vs JWT stateless, at-least-once vs exactly-once na entrega de mensagem, estrategia de cache (introduzir Redis numa rota critica).
- **Convencao/contrato compartilhado** — taxonomia de codigos de erro entre times, convencao de nomenclatura de eventos no barramento, lib de logging padronizada para TODOS os servicos (ainda que cada uso seja reversivel, a convencao e transversal).

Regra pratica: se **desfazer exige migracao de dados, reescrita ampla ou quebra de contrato com terceiros** (nao troca numa PR), e ADR — a irreversibilidade reforca o "Estavel".

### 2. ADR OPCIONAL (zona de fronteira — julgue pelo custo de perder)

Fica entre o necessario e o trivial: um E e ambiguo (tipicamente o "Estrutural"). Decida pelo **custo de NAO ter o registro**:

- **Registra** quando o E1 ambiguo dispara por **(3) transversal** ou **(4) contrato de borda** — perder um contrato compartilhado custa caro; na duvida entre ruido e perder o contrato, registre o contrato.
- **Nota leve** (comentario/PR/nota no spec, sem arquivo ADR) quando o impacto e local e o registro so adicionaria ruido.

Exemplos de fronteira:

| Caso                                                  | Decisao    | Por que                                        |
| ----------------------------------------------------- | ---------- | ---------------------------------------------- |
| Paginacao offset vs cursor **numa API publica**       | ADR        | (4) contrato de borda — afeta consumidores     |
| Paginacao num endpoint **interno de admin**           | nota leve  | Estrutural fraco — local, baixo impacto        |
| Lib de logging **padronizada para todos os servicos** | ADR        | (3) transversal — vira convencao compartilhada |
| A mesma lib **num script isolado**                    | nao (nota) | local, reversivel, sem contrato                |
| Introduzir Redis numa rota critica                    | ADR        | (5) tecnologia de base + (2) irreversivel      |
| Ajustar TTL de um cache **ja existente**              | nao (nota) | falha Estavel — reversivel, sem contrato       |

### 3. NAO E ADR (reprova o gate — nunca cria arquivo)

Decisao **local + reversivel + sem contrato compartilhado + sem ser tecnologia de base**. Falha "Estrutural" e/ou "Estavel". Vai para comentario no codigo, corpo da PR ou nota no spec — NUNCA vira ADR.

Regra de ouro citavel: **"mexer num botao" nao e ADR.** Ajuste de UI, renomear um campo, trocar a cor/label de um elemento, mover um arquivo, extrair um helper interno — nada disso muda como o sistema e construido ou integrado.

Exemplos que NAO viram ADR:

- **Mexer num botao / ajuste de UI** — trocar texto, cor, posicao, comportamento local de um componente. Zero impacto estrutural.
- Nome de variavel, endpoint, tabela ou classe.
- Usar `map` em vez de `for`; extrair um helper; refatorar dentro de um modulo.
- Formatacao/lint (linter, formatter, tamanho de linha) -> vai para guideline de engenharia, nao ADR.
- **Qual lib de datas / logging quando o uso e local** — tem alternativas, mas e reversivel, local e sem contrato. (So vira ADR se a MESMA escolha for imposta como padrao a todos os servicos — ai (3) transversal dispara.)
- Decisao temporaria / PoC ("subir Redis so pra testar") -> issue/spike, nao ADR.
- Bug/hotfix -> changelog/postmortem. O ADR so entra para a resposta ESTRUTURAL ao incidente, nunca para o incidente em si.

## A armadilha das alternativas (a regra de ouro do gate)

**A existencia de alternativas ou de trade-off NAO qualifica.** Quase toda escolha tem alternativas e algum trade-off — "qual lib de datas" tem tres opcoes e mesmo assim nao e ADR. Alternativas e trade-offs sao **conteudo** do ADR (secoes Considered Options / Consequences do `adr-template.md`), nao **gatilho**. So importam DEPOIS que os 3 Es ja qualificaram a decisao.

Corolario: nao promova a ADR para "documentar que pensou". Excesso de ADR fraco vira "documentite" — ruido que confunde a IA (sinais fracos geram respostas erradas) e piora a manutencao. Menos ADRs fortes valem mais que muitos fracos.

## Como este arquivo se liga ao gate

- `decision-check.md` = o **gate** (checklist dos 3 Es + os 5 criterios estruturais de desempate + a saida veredito).
- `quando-adr.md` (este) = as **regras de ouro** que dizem, na leitura fria, em qual faixa a decisao cai antes de rodar o checklist.
- Ordem: ao triar uma linha da Secao 3, classifique-a numa faixa (necessario / opcional / nao) com este arquivo, depois confirme com o checklist dos 3 Es de `decision-check.md`. Faixa e checklist divergiram? O checklist manda (e a fonte normativa do veredito).
