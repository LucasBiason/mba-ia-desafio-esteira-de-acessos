# Phase 2 — Structured interview and scope checkpoint

Ask one question per turn. Reuse evidenced answers, point to their source and
ask only about the gaps that affect scope, a commitment or an acceptance test.
Propose a concrete formulation with its consequences when the decision is open.

1. **Problem and opportunity.** Identify the affected actor, present workflow,
   cost or consequence of the problem, and the desired change. Record observed
   metrics and their source. If there is no baseline, specify the measurement
   method and leave the unmeasured result open.
2. **Scope and actors.** Confirm the product goal, roles and capabilities;
   split each significant flow into independently checkable outcomes. Include
   preconditions, success, rejection and recovery. Identify requirements of
   an assessed brief separately from product expansion. Confirm what is
   deferred and why.
3. **Dependencies and shared guarantees.** Identify what each requirement
   consumes and provides, what the first playable/usable version requires, and
   how cross-feature integration is demonstrated.
4. **Security applicability.** With `seguranca-owasp.md`, assess input, access
   and ownership, abuse prevention, data protection, credentials and dependencies.
   Ask for an observable outcome for each applicable dimension. If login is
   outside scope, record that premise and validate actual ownership boundaries.
   Read `privacidade-lgpd.md` for personal data, `observabilidade-otel.md` for a
   running service and `api-design-prd.md` for API product behaviour.
5. **Confirm scope.** Show an evidence-backed summary of actor, problem,
   proposed requirements, exclusions, primary evidence and unresolved decisions.
   Pause before constructing a canonical PRD until the user confirms. Mark
   a separately authorized candidate as pending approval instead of inventing
   a fictional interview or approval.

The output is a scope decision and the evidence needed to fill each section
of the templates. Keep facts, proposals and open measurements distinguishable.
