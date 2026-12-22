# Sub-skill — Observabilidade (OpenTelemetry) na entrevista do PRD

> Observabilidade = entender o sistema "de fora" sem conhecer as entranhas. OpenTelemetry (OTel) e o padrao vendor-neutral. Definir no PRD garante instrumentacao e SLOs como requisito desde o inicio (nao remendo pos-producao). Tres sinais: **traces/spans** (unidade de trabalho + caminho da requisicao), **metrics** (numericos agregados), **logs**.

**Gatilho:** o sistema roda em producao / e um servico (nao um script isolado).

## Perguntas de entrevista

**Sinais/cobertura** — quais sinais (traces/metrics/logs)? Qual backend/coletor (OTel Collector, vendor)? Quais fluxos criticos precisam de tracing ponta a ponta?
**O que instrumentar** — quais endpoints HTTP/gRPC? Quais dependencias (DB, APIs de terceiros, cache) e filas entram no trace? Ha workers async que propagam contexto?
**Correlacao** — todo log tera `trace_id`/`span_id`? Como propaga o contexto entre servicos (W3C Trace Context)?
**Convencoes** — seguir as **Semantic Conventions** (HTTP/DB/messaging)? Quais resource attributes (`service.name`, `service.version`, `deployment.environment`)?
**Structured logging** — logs em JSON com campos padronizados? Como evitar PII em logs (cruza com LGPD)?
**SLIs/SLOs** — quais SLIs (latencia p95/p99, taxa de erro, disponibilidade, throughput)? SLOs alvo (ex.: 99,9%, p95<300ms)? Error budget/alertas?
**Health** — endpoints de liveness e readiness? O que cada um verifica?

## Checklist

- [ ] Sinais definidos + backend/coletor · [ ] `service.name/version/environment` como resource
- [ ] Endpoints HTTP/gRPC instrumentados (Semantic Conventions) · [ ] DB/cache/APIs/filas no trace · [ ] Propagacao W3C entre servicos e workers
- [ ] Logs JSON com `trace_id`/`span_id` · [ ] Sem PII/segredos em logs/traces (cruza LGPD + OWASP A09)
- [ ] SLIs definidos · [ ] SLOs alvo + alertas/error budget · [ ] Metricas de negocio · [ ] Health (liveness) + readiness

## NFR output

When confirmed scope requires shared telemetry, use the mandatory NFR
template and name the linked features in `Applies to:`. In Descrição,
define the signals and relevant data boundaries. In Critérios de aceite,
state the agreed observable behavior. In Método de medição, name the
collection method, environment, evidence and any already confirmed
thresholds. Where there is no baseline, record the proposed measurement.
Leave the choice of instrumentation and collector to technical design
unless a prior project decision already constrains it.
