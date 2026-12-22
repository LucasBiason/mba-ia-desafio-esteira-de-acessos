# decision-check — o gate "isto e um ADR?" (regra dos 3 Es)

> Referência interna: decidir se uma decisao merece virar ADR ou fica em codigo/PR/spec. Etapa 2 do sdd-design-docs. Rodar SEMPRE antes de gerar, mesmo para linha ja marcada `candidato a ADR` no spec (a marca e um sinal, nao um veredito). Fundamento: e arquitetural a decisao que **afeta estrutura, caracteristicas nao-funcionais, dependencias, interfaces ou tecnicas de construcao** do sistema.

## A regra (os 3 Es)

Uma decisao vira ADR se, e somente se, passa nos **tres Es** — o mesmo filtro que o `sdd-prd` usa ao sugerir Potential ADRs. Aqui o sdd-design-docs o re-aplica na leitura crítica da fonte da decisão:

1. **Estrutural** — afeta como o sistema e construido ou integrado (estrutura, dependencias, interfaces, tecnicas de construcao).
2. **Evidente** — outros desenvolvedores (e a IA) precisarao entender o **porque** no futuro.
3. **Estavel** — tende a durar meses/anos; nao muda toda hora.

**Passou nos 3 -> e ADR.** Faltou 1 E -> o valor do ADR cai -> NAO e ADR. Excesso de ADR fraco ("documentite") vira ruido, piora a manutencao e **confunde a IA** (sinais fracos geram respostas erradas).

**O que NAO qualifica:** "existem alternativas reais" e "ha trade-off" **nao decidem** se algo e ADR — quase toda escolha tem alternativas e algum trade-off (qual lib de datas tem tres opcoes e mesmo assim nao e ADR). Alternativas e trade-offs sao **conteudo** do ADR (secoes Considered Options / Consequences do `adr-template.md`), nao gatilho. So importam **depois** que os 3 Es ja qualificaram a decisao.

## Regua-resumo (atalho)

Se a decisao implica em **performance**, **seguranca**, **custo**, **interoperabilidade** ou **manutencao** de longo prazo -> forte candidata (passa o "Estrutural" e tende a passar os outros dois). Ver a regua completa de faixas no `sdd-prd` (adr-candidatos-regras).

## Lente operacional: os 5 criterios estruturais (desempate do "E1 Estrutural")

Quando o "Estrutural" ficar ambiguo, use estes cinco como criterio de desempate — **basta 1 verdadeiro** para o "Estrutural" contar como sim:

1. **Estrutura do sistema** — muda a forma do sistema: monolito vs servico, fronteiras de modulo, camadas, request/response vs event-driven.
2. **Irreversibilidade** — desfazer exige migracao de dados, reescrita ampla, ou quebra de contrato com terceiros (nao troca numa PR). Reforca tambem o "Estavel".
3. **Escopo transversal** — afeta mais de uma feature/servico/time, OU estabelece uma **convencao/contrato compartilhado** usado atraves de fronteiras (mesmo que cada uso seja reversivel).
4. **Contrato de borda** — formato de API publica, esquema de evento, protocolo de integracao, versionamento externo.
5. **Tecnologia de base** — banco, broker, framework de auth, linguagem/runtime, cloud provider.

Exemplos canonicos que **viram ADR** (E1 disparado por qual criterio):

- Sessao opaca (server-side) vs JWT stateless — (1) estrutura + (2) irreversivel.
- RBAC vs ABAC para autorizacao — (1) estrutura + (3) transversal.
- Monolito vs microsservico para um bounded context — (1) estrutura.
- Postgres vs DynamoDB para o store principal — (5) tecnologia de base + (2) irreversivel.
- REST vs gRPC no contrato entre servicos — (4) contrato de borda.
- Estrategia de entrega de mensagens (at-least-once vs exactly-once) — (1) estrutura + (4) contrato.

## NAO vira ADR — detalhe de implementacao

Nao e ADR quando algum E falha — tipicamente uma decisao **local + reversivel + sem contrato compartilhado + sem ser tecnologia de base** (falha "Estrutural" e/ou "Estavel"). **A existencia de alternativas NAO basta** para promover.

- **Local** — cabe numa funcao/classe/modulo, sem efeito transversal.
- **Reversivel** — trocavel numa PR, sem migracao nem quebra de contrato (falha "Estavel").
- **Sem contrato compartilhado** — nenhum outro time/servico depende do formato dessa escolha.

Exemplos que **nao viram ADR** (viram comentario no codigo, PR ou nota no spec):

- Nome de uma variavel/endpoint/tabela.
- Usar `map` em vez de `for`; extrair um helper interno.
- Formatacao/lint (linter/formatter, tamanho de linha) -> vai para guideline de engenharia.
- **Qual lib de datas / de logging quando o uso e local** — tem alternativas, mas e reversivel, local e sem contrato compartilhado. (Se a MESMA escolha vira padrao imposto a todos os servicos, ai (3) transversal dispara e VIRA ADR — ver fronteira.)
- Decisao temporaria / PoC ("subir Redis so pra testar") -> issue/spike; bug/hotfix -> changelog/postmortem (o ADR so entra para a resposta ESTRUTURAL ao incidente, nunca para o incidente em si).

## Exemplos de fronteira (o gate julga pelos 3 Es + a lente estrutural)

O veredito de cada caso e sempre explicavel por qual E (ou criterio estrutural) dispara — nunca por "quantos itens marquei".

| Caso                                                                    | Veredito           | Por que (E / criterio estrutural)                                |
| ----------------------------------------------------------------------- | ------------------ | ---------------------------------------------------------------- |
| Escolher lib de logging **padronizada para todos os servicos**          | **ADR**            | Estrutural via (3) transversal — vira convencao compartilhada    |
| Escolher a mesma lib **num script isolado**                             | nao                | falha Estrutural — local, reversivel, sem contrato               |
| Convencao de nomenclatura de eventos **no barramento compartilhado**    | **ADR**            | Estrutural via (3) transversal + (4) contrato de borda           |
| **Taxonomia de codigos de erro compartilhada entre times** (reversivel) | **ADR**            | Estrutural via (3) transversal — convencao, ainda que reversivel |
| Estrutura de pastas **interna de um servico**                           | nao                | falha Estrutural — local, reversivel                             |
| Introduzir cache (Redis) numa rota critica                              | **ADR**            | Estrutural via (5) tecnologia de base + (2) irreversivel         |
| Ajustar TTL de um cache ja existente                                    | nao                | falha Estavel — reversivel, sem contrato                         |
| Migrar de REST sincrono para fila entre dois servicos                   | **ADR**            | Estrutural via (1) + (4) + (2) irreversivel                      |
| Paginacao offset vs cursor **numa API publica**                         | **ADR**            | Estrutural via (4) contrato de borda — afeta consumidores        |
| Paginacao num endpoint interno de admin                                 | nao (ou nota leve) | Estrutural fraco — local, baixo impacto                          |

## Diagnostico (os 3 Es + lente como checklist)

Nao e um motor de contagem — e o filtro dos 3 Es escrito como checklist. **Falhou 1 E = nao e ADR.**

```
[ ] E1 ESTRUTURAL — afeta como o sistema e construido/integrado?
      (desempate: dispara >=1 dos 5 criterios estruturais? estrutura / irreversivel /
       transversal / contrato de borda / tecnologia de base)
[ ] E2 EVIDENTE   — alguem (dev ou IA) precisara entender o PORQUE no futuro?
[ ] E3 ESTAVEL    — tende a durar meses/anos, nao muda toda hora?

Veredito:
- Os 3 Es = sim                      -> E ADR. Prossiga para numeração e template dentro da fase 2 (adr-template.md).
- Qualquer E = nao                   -> NAO e ADR. Registre em codigo/PR/nota no spec; reporte, nao crie arquivo.
- Fronteira (E1 ambiguo)             -> cria ADR se o criterio estrutural ambiguo for (3) transversal ou (4) contrato
  de borda (perder esse registro custa caro); nos demais, nota leve. Na duvida entre ruido e perder um contrato
  compartilhado, prefira registrar o contrato.
```

Regra de ouro do gate: **"alternativas existirem nunca basta"** — o que qualifica sao os 3 Es (significancia estrutural, evidencia do porque, estabilidade), nao a quantidade de opcoes.

## Saida

Por decisao avaliada: veredito (ADR / nao-ADR / fronteira) + o(s) E(s)/criterio(s) que dispararam ou falharam. So as decisoes com veredito ADR seguem para numeração e escrita dentro da fase 2. As reprovadas entram no relatorio final (para o usuario saber que a marca do spec nao virou ADR, e por que).
