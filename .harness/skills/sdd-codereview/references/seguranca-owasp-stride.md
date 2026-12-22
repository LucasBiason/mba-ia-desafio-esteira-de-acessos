# Seguranca no review — OWASP Top 10 + STRIDE + gate de rigor

> Mini-skill (uma responsabilidade): a dimensao de seguranca da revisao, com profundidade proporcional ao risco. Leia na etapa 4 quando o gate de rigor disparar. Seguranca e **dominio critico** -> achado relevante escala para humano (ver `ia-no-review.md`). O padrao concreto por stack vive no guideline `secops`.

## Gate de rigor (aplique so o nivel necessario)

| Situacao                              | Aplicar                 |
| ------------------------------------- | ----------------------- |
| PR pequeno (bug fix, feature interna) | Basico (secao 1)        |
| Endpoint publico novo                 | Basico + OWASP          |
| Mexe em auth, pagamento, PII / CPF    | Basico + OWASP + STRIDE |
| Altera CORS / CSP / dependencia core  | Basico + OWASP + STRIDE |

Nao aplicar STRIDE completo num CRUD interno (ruido). Nao pular OWASP num endpoint publico (risco).

## 1. Basico (sempre)

- Sem credencial hardcoded (o hook de scan de secret cobre, mas confirmar).
- Input validado no servidor (nao confiar no front).
- Sem SQL injection (query parametrizada), sem XSS (escape / CSP).
- Dado sensivel protegido; logs nao expoem PII / segredo.

## 2. OWASP Top 10 (endpoint publico / dado sensivel)

- **A01 Broken Access Control** — autorizacao em TODO endpoint; nao confiar so em "logado" (checar ownership / RBAC).
- **A02 Cryptographic Failures** — TLS em transito; sensivel cifrado em repouso; Argon2 / bcrypt p/ senha; AES-GCM p/ dados.
- **A03 Injection** — SQL parametrizada, shell escape, template com escape automatico.
- **A04 Insecure Design** — threat model, rate limit, separacao de privilegios.
- **A05 Security Misconfiguration** — CSP / HSTS / X-Content-Type-Options; debug OFF em prod; CORS restrito.
- **A06 Vulnerable Components** — auditoria de dependencia no CI (`pip-audit` / `npm audit` / `safety`); lockfile.
- **A07 Auth Failures** — MFA quando aplicavel; lockout em brute force; senha forte com hash.
- **A08 Software / Data Integrity** — lockfiles, SRI, assinatura de artefato.
- **A09 Logging / Monitoring Failures** — log de auth, correlation-id / trace_id, alerta.
- **A10 SSRF** — validar URL server-side, allowlist de host.

## 3. STRIDE (threat modeling — auth / pagamento / PII / endpoint publico novo)

- **S Spoofing** — auth forte, token com exp curta.
- **T Tampering** — HMAC, validacao server-side, integridade.
- **R Repudiation** — audit log imutavel, assinatura de operacao critica.
- **I Information Disclosure** — menor privilegio, mascarar PII em log.
- **D Denial of Service** — rate limit, timeout, circuit breaker.
- **E Elevation of Privilege** — separacao role / admin, token least-privilege.

## Regra de escalada

Achado de seguranca **relevante** (nao um nitpick de header) e por definicao **bloqueante** ou **escalado ao humano** — nunca "opcional / verde". Dominio de seguranca / auth / permissao / pagamento / PII exige decisao humana; o agente revisor sinaliza e para, nao aprova sozinho.

> Nota de projeto: para codigo de aplicacao, use este checklist + o guideline `secops` + os reviewers especializados por stack (reviewer de security). Quando o alvo for uma skill / agent (nao codigo de app), a auditoria de seguranca de agentes e outra skill / ferramenta do framework, nao esta.
