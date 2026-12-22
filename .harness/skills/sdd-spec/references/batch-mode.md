> Mini-skill (uma responsabilidade): orquestrar a geracao de multiplas specs da MESMA wave em paralelo, com auto-accept, sem entrevista interativa. Lida so quando o input dispara batch. E um wrapper fino de orquestracao sobre as fases da SKILL.md. **Precedence:** os grupos `(Batch Mode)` adaptam a entrevista e a divisão de trabalho. A revisão dos rascunhos e o gate de publicação da SKILL.md continuam obrigatórios.

# Batch Mode

## Ativacao (automatica)

Quando o input casa qualquer uma:

- Multiplos IDs (`F01 F02 F03`);
- Referencia a wave (`wave 3`);
- Mix na mesma wave (`wave 3 F04`);
- Multiplos nomes, ou nomes misturados com IDs, desde que **todos resolvam para a mesma wave**.

Input single-feature (`F03`, `Video Upload`) continua no fluxo interativo.

## Same-wave rule

- Todas as features de um batch devem pertencer a **mesma wave** (Dependency Graph do PRD).
- Input **cross-wave** (ex.: `wave 3 wave 4`, ou `F04 F05` onde F04 e wave 3 e F05 e wave 4) e **rejeitado** com a mensagem verbatim: "Features from different waves cannot be generated in the same batch. Later-wave specs are richer when generated after earlier waves are implemented, so the codebase has more patterns to observe. Run wave N first."
- Misturar `wave N` com nomes/IDs extras so e permitido se **toda** feature listada pertence a wave N; qualquer outlier rejeita.
- Wave desconhecida -> rejeita listando as waves disponiveis. ID/nome desconhecido -> rejeita listando as features.

## Orchestration flow (Step 1 adaptado; cada subagente gera e audita um rascunho; o orquestrador conduz a aprovação e publicação)

- **B.1 Resolve the batch:** localiza PRD (regras do 1.1; sem PRD -> `sdd-prd`; multiplos -> pergunta ANTES — primeira pausa interativa possivel); faz parse do input em lista (expande waves, merge, dedup); resolva a seção 8 `Grafo de dependências`, aceitando `Dependency Graph` legado, e a subseção `Ondas de execução` ou `Execution Waves`; para input de onda, confira seus membros contra a tabela ID/Dependências/Onda e rejeite se a onda não estiver documentada, sem sintetizar dados; nome ambiguo -> lista candidatos e pede desambiguacao ANTES (segunda pausa possivel); ID/nome inexistente -> rejeita com lista; valida same-wave; para cada target, checa se `docs/specs/<id>-<kebab>/spec.md` ja existe -> marca "already has spec".
- **B.2 Greenfield and Foundation classification:** aplica a deteccao de estado (ver `codebase-pattern-discovery.md`) uma vez p/ o batch. Classifica cada target: **Foundation, not implemented** -> roda sequencial (scaffolding compartilhado impede paralelismo); **Non-Foundation, ou Foundation ja implementada** -> elegivel ao pool paralelo.
- **B.3 Dependency readiness:** para cada target, checa dependencias (Dependency Graph). Se uma dependencia nao esta implementada E nao esta no batch atual -> marca "dependency missing — will abort". Dependencias satisfeitas por outra feature do mesmo batch sao aceitaveis (spec'd juntas; ordem de implementacao e decisao do usuario).
- **B.4 Present consolidated draft plan and await confirmation:** mostra o plano e espera confirmacao explicita. Template inclui linhas por feature com scope tag e status, `Mode: parallel (N sub-agents)` ou `sequential (Foundation detected)`, `Codebase state`, `Defaults: somente propostas técnicas de baixo risco; lacunas de alto impacto serão devolvidas`, `Destination:` e `OK to proceed? (yes/no)`. So segue em "yes" explicito; em "no"/negativo/ambiguo -> aborta limpo sem despachar nem criar arquivos. Features "already has spec" sao puladas por default (usuario pode pedir regeneracao na resposta, ex.: "yes, regenerate F07").
- **B.5 Dispatch sub-agents:** **Fase sequencial** (so Foundations, quando greenfield ou Partial Foundation): despacha Foundations uma de cada vez, esperando cada uma terminar, na ordem do Dependency Graph. **Fase paralela:** despacha todos os demais numa unica mensagem com multiplas chamadas Agent, sem cap de concorrencia. Cada prompt de sub-agent inclui: ID da feature + path do PRD; instrução para resolver escopo, preencher os templates e auditar o rascunho; nenhuma publicação definitiva pelo subagente. Cada sub-agent faz sua propria Pattern Discovery (1.3) independentemente — sem compartilhar entre sub-agents.
- **B.6 Collect and report:** reúne resultados e pede aprovação explícita de cada rascunho elegível antes de publicar os arquivos correspondentes e revalidá-los. Falhas de sub-agent sao isoladas — os outros continuam; features falhas podem ser re-rodadas individualmente.

## Scope tags (B.4)

- `(Core + Full)` — feature tem ambos os blocos. Se o usuário quiser desmembrar o escopo, valide primeiro o recorte e seus critérios no PRD.
- `(full scope)` — so um bloco.
- `(full scope — no Core/Full split)` — nenhum bloco.

## Status tags (B.4)

`new` · `already has spec (skip / regenerate?)` · `dependency missing — will abort` · `Foundation, will run sequentially` · `already implemented (Foundation), skipping`.

## Auto-Accept Policy

Cada subagente aplica os defaults de baixo risco e devolve questões de alto impacto ao orquestrador:

| Decision                                                              | Default                                                                                                                |
| --------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Scope (Core vs Core+Full, quando ambos os blocos existem)             | Cobrir todos os critérios da feature; desmembrar no PRD antes se necessário.                                           |
| Decisoes tecnicas de baixo risco com recomendacao clara do sdd-spec | Registrar a recomendação como proposta rastreável                                                                                                 |
| Dependencia ainda nao implementada (aviso do 1.2)                     | Orquestrador trata em B.3 — sub-agent nunca recebe feature com dependencia externa nao satisfeita; pula o aviso do 1.2 |
| Warnings de Foundation greenfield (Cenarios 2/3 do 1.2)               | Orquestrador trata em B.2 — sub-agent pula                                                                             |
| Feature requer nova tecnologia ausente no codebase                    | Propõe a dependência com fonte e impacto, pendente de aprovação do rascunho.                                                   |
| Multiplos padroes conflitantes no codebase                            | Escolhe o mais frequente (ou o mais recente em empate); documenta                                                      |
| Referencia de feature ambigua                                         | Nao ocorre — orquestrador desambigua em B.1 antes do dispatch                                                          |
| Empty codebase: stack e escopo aprovados (1.4)                                        | Preservar stack e escopo aprovados; se ausentes, registrar pendência. Não criar processo autônomo de geração de projeto                                      |
| Partial PRD specifications (detalhe tecnico omitido, ex.: chunk size) | Default somente quando técnico de baixo risco; registre proposta. Se afetar produto, segurança ou contrato, devolva ao orquestrador                                         |
| Descricao vaga demais                                                 | Bloqueie decisões de produto, segurança ou contrato; para decisão técnica de baixo risco, registre o default como proposta     |
| Nenhum padrao encontrado (codebase nao-vazio, discovery vazio)        | Best practices da stack; documenta como assumption explicita                                                           |

Todas as demais regras do sdd-spec (conteudo PRD-driven, aderencia a padroes, validacao SPEC/PLAN, kebab-case, estrutura de arquivos, marca de ADR na Secao 3) permanecem inalteradas.

**Documentation requirement:** sempre que um sub-agent aplica um Auto-Accept default para decisao que o PRD nao respondeu, DEVE registrar sob "Assumptions"/"Decisions" da spec.
