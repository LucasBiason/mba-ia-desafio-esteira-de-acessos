> O processo atual preserva todos os critérios publicados da feature no PRD. Confirme com o usuário e atualize a origem quando a entrevista revelar divisão ou alteração de escopo.

> Mini-skill (uma responsabilidade): conduzir a entrevista tecnica relentless, uma pergunta por vez, ate entendimento compartilhado das decisoes que PRD/codebase nao respondem. **Lote:** subagentes não entrevistam o usuário diretamente. Reutilizam decisões comprovadas, registram defaults técnicos de baixo risco como propostas e devolvem lacunas de produto, segurança ou contrato ao orquestrador, que esclarece antes de fechar o gate (ver `batch-mode.md`).

# Step 2 — Interview

## Como conduzir

- Percorre cada ramo da arvore de decisao resolvendo dependencias entre decisoes uma a uma. Para cada pergunta, **de a resposta recomendada**.
- **Uma pergunta por vez.**
- Se da para responder explorando codebase/PRD, **explore/leia em vez de perguntar**.

## Scope question (perguntar primeiro, quando aplicavel)

- Preserve todos os critérios publicados da feature, inclusive em layouts legados com `Core Scope` e `Full Scope additions`.
- Uma entrega parcial exige confirmar o recorte e atualizar os critérios no PRD antes de detalhar a spec. A preparação de um lote não altera o escopo aprovado.

## Anti-redundancy rule

NAO perguntar o que ja e observavel em:

- Definicao da feature no PRD (Consumes, Provides, Core Scope, Capabilities, Experience, Error Handling);
- Criterios de aceite do PRD;
- Padroes do Step 1.3 (Codebase Pattern Discovery);
- Um `spec.md`/`plan.md` ja gerado para outra feature do mesmo projeto (quando existem e relevantes).

Focar em: arquitetura interna; detalhes de schema (colunas, indices, constraints); assinaturas de endpoint; regras de validacao nao especificadas em Capabilities; nomes de novos arquivos; escolha entre libs quando nao ha padrao; edge cases nao cobertos por Error Handling.

## Partial PRD specifications

Quando o PRD menciona uma capability mas omite um detalhe (ex.: "chunked upload" sem chunk size), **pergunta o detalhe faltante** em vez de assumir default.

## Empty codebase: stack e escopo aprovados

Se o Step 1.4 sinalizou codebase vazio, perguntar as questoes transversais de stack inline: framework, ORM, auth, API style, validacao, testes, tratamento de erro, estrutura de pastas. Alinhe as recomendacoes ao guideline pertinente (`.harness/guidelines/<stack>`), sem colar codigo.

## Saida

Decisoes tecnicas esclarecidas por ramo da arvore de decisao, prontas para o Step 3.
