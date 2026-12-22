# Seguranca no Implement (ADITIVO)

> Mini-skill (uma responsabilidade): verificar, na implementacao, que os testes vinculados a cada NFR de seguranca existem E passam — e fazer disso um gate do Step 6. E a contraparte no implement da trilha `seguranca-no-spec` do spec-writer: o spec ja transformou os requisitos transversais em artefatos concretos (bloco NFR apos a Secao 1, colunas [PII], contratos de endpoint com authz, decisoes candidatas a ADR, migrations e **testes nomeados** na Secao 7). Esta trilha **verifica** que esses testes existem e passam.
>
> **Quando ler esta reference:** no Step 6 (Final Verification), junto do 6.3 e alimentando o 6.5, **somente quando o `spec.md` tem o bloco NFR** (`NFR-SEC-*` / `NFR-PRIV-*` / `NFR-OBS-*`). Se o spec nao tem esse bloco, **pule** (economia de tokens).
>
> **Regra dura load-bearing:** _"Um NFR sem teste que passa reprova o Step 6, mesmo que toda a verificacao funcional padrao (6.1-6.3) tenha passado."_ **Nao ha "success com ressalvas de seguranca".**

## Fluxo (V.1-V.6)

- **V.1 Coletar NFRs e seus testes vinculados:** le o bloco NFR da Secao 1 do `spec.md` e a coluna "Verificado por" (mais a tabela de rastreabilidade `NFR-* -> funcao de teste` que fecha a Secao 7). Monta a lista `(NFR-id, categoria, funcao(oes) de teste esperada(s))`.
- **V.2 Verificar EXISTENCIA:** para cada teste vinculado, confirma que a **funcao de teste existe** no codebase (nome + arquivo). Teste esperado ausente -> registra em `Missing security tests` (alimenta 6.2 Component-Overview-style + gate 6.5). Um NFR sem funcao de teste correspondente e um gap que reprova.
- **V.3 Verificar EXECUCAO/PASSAGEM:** roda cada teste de seguranca **fresco agora** (nao confia em fase anterior). **`skip`/`xfail`/`ignored` contam como NAO passou** — um teste de seguranca pulado nao satisfaz o NFR (registra sob `Soft-fails` E marca o NFR como nao-verificado para o gate). Falha de execucao por dependencia externa (ex.: sem credencial) e soft-fail funcional, mas o NFR permanece **nao-verificado** para efeito do gate de seguranca.
- **V.4 Cruzar a rastreabilidade 1:1:** cruza a tabela `NFR -> teste` do spec de forma **1:1**. Todo NFR precisa de pelo menos um teste que passa; todo teste de seguranca precisa apontar para um NFR. Desalinhamentos (NFR orfao, teste orfao) vao para o report.
- **V.5 Marcar os ACs de seguranca no 6.3:** os acceptance criteria de seguranca (os que o PRD/spec vinculou a `NFR-*`) sao marcados no AC re-check do 6.3: `✓` so se o teste do NFR passou em V.3; `✗` se falhou; `—` so se genuinamente nenhum teste cobre (o que ja e um gap que reprova).
- **V.6 Gate no 6.5:** se qualquer NFR ficou sem teste que passa (ausente em V.2, ou skip/xfail/fail em V.3), o Step 6.5 **NAO pode retornar `success`** — mesmo com 6.1-6.3 funcionais verdes. O status rebaixa para `completed with regressions` (teste falhou/pulou) ou `incomplete` (teste ausente), com a razao de seguranca explicita.

## Testes nomeados exigidos (espelham a Secao 7 do spec)

A cobertura minima que esta trilha procura e roda, por categoria (OWASP como referencia de risco):

| Categoria      | Funcao(oes) de teste esperada(s) | O que garante                                    |
| -------------- | -------------------------------- | ------------------------------------------------ |
| AuthZ (A01)    | `test_authz_*`                   | nao-dono recebe 403/404; sem sessao recebe 401   |
| Injecao (A03)  | `test_injection_*`               | payload malicioso rejeitado; query parametrizada |
| Rate limit     | `test_rate_limit_*`              | 429 apos o limite; janela respeitada             |
| LGPD direitos  | `test_lgpd_rights_*`             | acesso/export/delete do titular funcionam        |
| Retencao       | `test_retention_*`               | dado expurgado/anonimizado no prazo              |
| Log correlacao | `test_log_has_trace_id`          | todo log tem `trace_id`/`span_id`                |
| Log sem PII    | `test_log_no_pii`                | nenhum log carrega valor `[PII]`/`[SENSIVEL]`    |
| Health         | `test_health`                    | `/health`=200 e `/ready` reflete dependencias    |

Cada teste presente no spec (Secao 7) mas ausente/pulado/falho na implementacao e um gap que o gate V.6 penaliza.

> **Ancoragem dos nomes (autoritativo = o spec da feature):** os nomes/prefixos acima sao ILUSTRATIVOS e espelham a coluna `Verificado por` do bloco NFR. A fonte autoritativa dos nomes de teste e o `spec.md` daquela feature (bloco NFR + a tabela de rastreabilidade `NFR -> funcao de teste` que fecha a Secao 7) — leia os nomes REAIS de la, nao dependa dos exemplos. Nota: o spec pode ter DUAS grafias para o mesmo teste — a Secao 7 usa a forma concreta longa (ex.: `test_log_line_contains_trace_id`, `test_log_never_contains_pii`, `test_authz_non_owner_gets_403_or_404`) enquanto a coluna `Verificado por` do bloco NFR usa a forma curta (`test_log_has_trace_id`, `test_log_no_pii`, `test_authz_*`). O cruzamento 1:1 (V.4) ANCORA na coluna `Verificado por` que a V.1 le; trate as duas grafias como o MESMO teste para nao gerar falso "teste orfao".

## Tabela de saida da trilha transversal (entra no report)

```
Security/Privacy/Observability verification (Step 6, NFR gate):
NFR-SEC-01 (AuthZ)      ✓ test_authz_non_owner_gets_403_or_404  passed
NFR-SEC-02 (Injection) ✗ test_injection_sql_payload_is_rejected FAILED (gate)
NFR-SEC-03 (Rate limit) — test_rate_limit_blocks_after_threshold MISSING (gate)
NFR-PRIV-01 (LGPD)     ✓ test_lgpd_export_returns_all_user_data passed
NFR-OBS-01 (trace_id)  ⨯ test_log_has_trace_id                  SKIPPED → counts as not-passed (gate)
...
Security gate: FAILED — status cannot be `success`.
```

## Checklist de saida (rodar no Step 6, antes do 6.5)

- [ ] Bloco NFR do `spec.md` lido; lista `(NFR, categoria, teste)` montada (V.1)
- [ ] Cada teste vinculado existe no codebase (V.2) — ausentes em `Missing security tests`
- [ ] Cada teste de seguranca rodado fresco agora (V.3) — `skip`/`xfail` contam como NAO passou
- [ ] Rastreabilidade `NFR -> teste` cruzada 1:1 (V.4) — sem NFR orfao nem teste orfao
- [ ] ACs de seguranca marcados no 6.3 (V.5)
- [ ] Gate aplicado no 6.5 (V.6): nenhum NFR sem teste que passa -> senao status != `success`
- [ ] Nenhum "success com ressalva de seguranca" emitido

> **Fontes do lado do spec:** o bloco NFR, as colunas `[PII]`/`[SENSIVEL]`, os contratos de endpoint com authz e a Secao 7 (Testing Strategy) vem da trilha `seguranca-no-spec` do `spec-writer`. Esta trilha nao inventa requisitos — ela **verifica** os que o spec fixou.
