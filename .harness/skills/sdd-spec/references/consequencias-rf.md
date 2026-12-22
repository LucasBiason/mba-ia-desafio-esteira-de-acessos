> Mini-skill (uma responsabilidade): a 5a CATEGORIA de validacao do gate (Bloco 2) e a projecao de consequencias na Geracao (Bloco 4) — o COMPORTAMENTO DERIVADO de cada requisito funcional (o que a operacao produz em runtime), nao a completude textual do plano. Ler no Step 2/3 (gate) e no Step 4 (ao gerar SI + specs transversais). Regra-mae: ABSTRAIR O PADRAO, nao corrigir so o exemplo.

# 5a categoria de validacao — consequencias nao mapeadas dos requisitos funcionais

As 4 categorias classicas do gate validam **completude textual**: inconsistencia, ambiguidade, decisao faltante, dependencia/gap. Elas perguntam "o texto do plano esta completo?". Falta a pergunta que pega os bugs estruturais: **"o que essa operacao vai GERAR em runtime?"**. Sem ela, a skill deixa passar colisao de canal por prefixo de e-mail, race em contador, overflow de saldo — nao porque o texto estava incompleto, mas porque ninguem projetou a consequencia.

Efeito medido na aula-referencia: rodar esta categoria fez as decisoes de planejamento saltarem de 3-4 para **12**.

## Regra-mae: abstrair o PADRAO, nao corrigir o exemplo

O erro comum e "consertar" so o caso concreto que apareceu (ex.: adicionar validacao no campo `email`) e seguir. Isso resolve o SINTOMA e nao generaliza — o proximo campo unico terra o mesmo bug. A regra correta e **elevar o caso a um PADRAO da skill**: "todo campo `UNIQUE` projeta colisao", "toda operacao concorrente projeta race", "toda etapa que pode falhar projeta rollback". Ao encontrar uma consequencia num requisito, aplique a MESMA lente a TODOS os requisitos da fase, nao so ao que disparou o achado.

> Prompt-guia (auto-refino, ver `plan-phase-4-blocos.md`): "nao se baseie so neste exemplo; pense o PADRAO que deveria estar na skill". Correcao ancorada em um unico exemplo e falha de generalizacao.

## As 4 lentes de projecao (aplicar a CADA requisito funcional)

Para cada requisito funcional / operacao da fase, projetar:

### 1. Colisao / UNIQUE / overflow (violacao de CONSTRAINT)

- Olhar **UNIQUE explicitamente**: todo campo/combinacao unica projeta um caminho de colisao (2 escritas com o mesmo valor). Casa com a entrada de catalogo de erros de dominio (ver `specs-transversais.md`).
- **Overflow/limite**: campo numerico (saldo, contador, quota) projeta estouro de faixa / valor negativo proibido; string projeta truncamento em `varchar(N)`.
- **Constraint composta**: FK que aponta para linha que pode ter sumido (orfao), CHECK que a operacao pode violar.
- Ponto cego classico: **invariante DERIVADO de campo unico** (o handle gerado por prefixo de e-mail colide mesmo com e-mails diferentes) — projetar o invariante, nao so o campo.

### 2. Entidades relacionadas + side effects

- Ao criar/modificar/deletar, perguntar **quem mais e impactado**: cascatas (ON DELETE), contadores denormalizados, caches, agregados, indices.
- Side effect explicito: a operacao dispara evento/mensagem/job? (-> bloco events/messages em `specs-transversais.md`).
- Consistencia entre a entidade e seus relacionados apos a operacao (nao deixar par inconsistente).

### 3. Concorrencia / race condition

- Projetar **2 requests simultaneas na mesma operacao**: duplicacao (2 inserts passam pela checagem antes de qualquer commit), lost update (2 updates sobre a mesma linha), double-spend (2 debitos concorrentes no mesmo saldo).
- Definir a defesa no plano: constraint UNIQUE no banco (nao so checagem na app), lock otimista (version), transacao com nivel de isolamento adequado, idempotency key.
- Efeito assincrono na mesma entidade (2 eventos) tambem e race — casa com o bloco events/messages.

### 4. Casos de falha + rollback / compensacao

- **Cada etapa que pode falhar precisa de resposta**: rollback (transacao local), compensacao (saga, quando o efeito ja saiu para outro servico), ou resposta de erro de dominio ao ator.
- Operacao multi-etapa (grava banco -> publica evento -> chama servico externo): projetar a falha em cada ponto e o estado resultante (nao deixar meio-feito silencioso).
- Toda falha de dominio vira entrada no **catalogo de erros de dominio** (mensagem exata + trigger + codigo) e 1 teste de sad path na Secao 7.

## Onde isso pousa (gate x geracao)

- **No gate (Bloco 2):** a projecao vira **perguntas numeradas** quando expoe decisao faltante (ex.: "colisao de handle por prefixo — reindexar? sufixo numerico? rejeitar?") — o gate para e devolve antes de gerar. No lote, apenas decisão técnica de baixo risco admite proposta documentada; produto, segurança, contrato e alto impacto voltam ao orquestrador.
- **Na geracao (Bloco 4):** a consequencia projetada vira artefato concreto:
  - colisao/overflow -> constraint no Data Model (Secao 6) + entrada no catalogo de erros + teste de sad path (Secao 7);
  - side effect -> bloco events/messages (`specs-transversais.md`) + teste de integracao;
  - race -> decisao de defesa (UNIQUE/lock/idempotency) na Secao 3 (marca ADR se estrutural) + teste de concorrencia;
  - falha/rollback -> estrategia de compensacao no bloco events/messages + teste de rollback.

## Checklist programatico (rodar por requisito, na Geracao)

```text
para cada requisito funcional / operacao da fase:
  [ ] tem campo/combinacao UNIQUE?  -> projetar colisao (constraint + erro dominio + teste)
  [ ] tem campo numerico com faixa? -> projetar overflow/negativo (constraint + teste)
  [ ] altera entidade com relacionados/cascata/cache? -> projetar side effect (+ evento se assincrono)
  [ ] a operacao pode rodar concorrente? -> projetar race (defesa + teste de concorrencia)
  [ ] a operacao tem etapa que pode falhar? -> projetar rollback/compensacao (+ erro dominio + teste)
  ---
  aplicou a MESMA lente a TODOS os requisitos (nao so ao que disparou)?  -> se nao, voltar
```

## Conexao com o lint interno de sdd-spec

Esta 5a categoria tambem e auditada pelo `lint interno de sdd-spec` (gate de auditoria de plano antes de implementar): o lint cruza deliverables x decisoes x sumario e sinaliza requisito funcional SEM as 4 lentes projetadas (ex.: campo UNIQUE sem erro de colisao no catalogo; operacao concorrente sem defesa declarada). O sdd-spec PRODUZ a projecao; o lint interno de sdd-spec a AUDITA — a mesma regra em dois pontos do fluxo.
