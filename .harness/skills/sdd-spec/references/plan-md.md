> Mini-skill (uma responsabilidade): definir o formato do `plan.md` como **Implementation Steps (SI)** — a decomposicao da fase em incrementos com acoes tecnicas concretas + testes acoplados + criterios de aceite comportamentais. Reference de detalhe do Step 4.2 (Bloco 4 da Geracao). As specs transversais (autorizacao/erros/events/Data Model/API) vivem em `specs-transversais.md`, nao aqui.

# plan.md — Implementation Steps (SI<fase>.<inc>)

O `plan.md` NAO e mais "stages + numbered steps high-level sem testes". No modelo plan-phase (ver `plan-phase-4-blocos.md`), o plano decompoe a fase em **Implementation Steps** que o executor (`sdd-implement`) roda um por vez. Cada SI carrega acoes tecnicas concretas + seus testes + criterios de aceite. Isso REVISA a regra antiga "nao criar fases de teste no plan" e "nao incluir detalhes de implementacao nos steps": o MiniBrain exige acoes tecnicas concretas (verbo observavel, SEM codigo) e testes acoplados a cada SI.

## Estrutura do plano e de cada SI

Abra `../templates/plan.md` e preserve seus títulos `Dependências` e
`Passos de implementação`. Cada SI usa os campos Tipo, Depende de, Ações,
Testes e Critérios. Repita a estrutura do template conforme necessário.

```markdown
# Plano de implementação — F01 — Nome da feature

## Dependências

Estado e ferramentas exigidos, ordem dos SIs e dependências externas.

## Passos de implementação

### SI01.1 — Resultado observável

- Tipo: infraestrutura ou comportamento.
- Depende de: SI anterior ou condição de início independente.
- Ações: mudanças concretas e efeito esperado, sem código de aplicação.
- Testes: procedimento reproduzível e resultado observável.
- Critérios: IDs completos da origem, como F01-AC01 e F01-SEC01.
```

Um SI exclusivamente de infraestrutura explica seu gate objetivo e qual SI
de comportamento usa a capacidade criada. A cobertura completa dos critérios
fica nos passos correspondentes, na matriz da spec e em P0D quando full.

## Regras dos SI

- **Numeracao `SI<fase>.<inc>`** (ex.: `SI02.1`, `SI02.2`, `SI02.3`). O prefixo de fase amarra o SI a fase do PRD.
- **Teto ~5 acoes tecnicas + ~5 testes por SI** — checagem PROGRAMATICA de janela de contexto (nao so organizacao). SI pequeno = review humano viavel + Simplify barato + PR do tamanho certo. **Na duvida, SIs MENORES.**
- **Separar INFRA de COMPORTAMENTO** — marcar cada SI. SI de infra (Docker, migration base, filtro global, bootstrap) NAO carrega entidade/endpoint/ACL/erro de dominio; SI de comportamento carrega. Nao misturar os dois no mesmo SI.
- **Cada SI nasce com seus testes** — a guideline de testes (consultada no Bloco 1) decide o shape (unidade/integracao/e2e) e viaja ate aqui. Testes deixam de ser anexo posterior.
- **Mapa de dependencias explicito** — a ordem dos SIs sai do mapa (ex.: registro+canal depende dos SIs de entidade). O `sdd-implement` roda 1 SI por vez, na ordem do mapa, sem paralelo.
- **Escrita incremental** — gerar um SI por vez; manter qualquer checkpoint de contexto no diretório externo da execução, fora de working trees e caminhos ignorados. Não criar relatórios ou handoffs no projeto.

## Technical actions — verbo concreto, SEM codigo

Especificas o bastante para outro agente implementar sem ambiguidade, mas NUNCA codigo real de aplicacao. Especificar biblioteca/versao/comando quando pertinente (do `library-refs.md`), sem escrever a implementacao.

### Boa (concreta, acionavel)

```markdown
**SI02.3 — Rate limit no endpoint de login** (comportamento)

1. Configurar o guard de rate limit no modulo de auth com limite de 5 req/min por IP (lib `@nestjs/throttler` v6, do library-refs).
2. Aplicar o guard na rota POST /auth/login.
3. Retornar 429 com o erro de dominio "Muitas tentativas de login" ao estourar o limite.
```

### Ma (vazia — anti-exemplo)

```markdown
**SI02.3** - setupRateLimit
```

Leitura: a boa diz O QUE fazer com o detalhe suficiente (limite, rota, status, erro); a ma e um placeholder que nao guia implementacao nenhuma. Verbo concreto + alvo + resultado observavel.

## Criterios de aceite comportamentais — templates por tipo

Derivar de caminho feliz -> branches -> side effects -> limites, com trim de redundancia. Volume: min 1, tipico 3-7, max 10 por SI.

| Tipo              | Template do criterio                                                       |
| ----------------- | -------------------------------------------------------------------------- |
| Endpoint HTTP     | metodo + path + entrada -> status code + corpo de resposta + erro esperado |
| Atomicidade banco | operacao commita tudo-ou-nada; estado consistente apos falha parcial       |
| Side effect       | evento/job disparado com payload X quando a condicao Y ocorre              |
| Seguranca / authz | ator sem permissao -> 403 + erro de dominio; ator autorizado -> sucesso    |

Convencoes REST embutidas (regra de planejamento): selecao correta de status code, corpo = representacao ou nada, 204 No Content, 201 + Location header, distinguir acao de recurso. Elevar exemplo pontual a padrao da skill (nao ancorar num unico caso).

## Content Guidelines (PLAN)

- **DO:** decompor em SIs `SI<fase>.<inc>`; <=5 acoes + <=5 testes por SI; separar infra de comportamento; acoplar testes a cada SI; criterios de aceite comportamentais por template; mapa de dependencias explicito; escrita incremental; especificar lib/versao (sem codigo).
- **DON'T:** codigo real de aplicacao dentro das acoes; SI gigante (>5 acoes — quebrar em dois); misturar infra e comportamento no mesmo SI; criterio de aceite vago ("funciona corretamente"); action vazia tipo `setupRateLimit`; time estimates; repetir decisao de arquitetura (isso e da Secao 3 da spec) ou spec transversal (isso e de `specs-transversais.md`).

> Nota anti-drift: a regra antiga de `plan.md` (steps high-level, "sem testes no plan", "sem detalhe de implementacao") foi SUPERADA pelo modelo SI. Use o template versionado e as fases do SKILL.md como fonte do formato; esta referência aprofunda a decomposição dos SIs.
