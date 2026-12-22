# Phase 3 — Fill the mandatory templates

Read the three templates in `../templates/` and copy their structure. Generate
Brazilian Portuguese. Preserve the three existing destinations and stable IDs.
Fill real evidence into every section and remove all template markers. A
requested isolated candidate can have pending decisions, but state the reason
and missing measurement in natural language instead of pretending it is final.

## Index

The index contains all nine numbered sections from `templates/index.md`.
Include results and an indication of the scope in the summary. Make the
problem tangible with evidence and connect it to opportunities and the goals.
Section 4 links the NFRs and gives measurement methods. Sections 5, 6 and 9
use short summaries and links to the relevant FR details. The table in
section 6 has one row per feature and classifies it `lean` or `full`.
Section 7 records actual exclusions and reasons, including deferred work.

Use `decisions-gate-curadoria.md` before computing waves and
`dependency-graph-waves.md` for ordering. In section 8, keep the dependency
table with ID, dependencies and numeric wave, foundation rationale, waves,
priority legend and a Mermaid diagram matching the table. Wave 0 may mark
verified existing work with no dependencies, while work to execute starts
at Wave 1. The typical foundation supplies the shared project skeleton and
environments needed to run the approved scope. Follow existing decisions
and obtain confirmation where dependencies or priorities affect scope.
Section 9 links acceptance criteria. Identify cross-feature conditions
and expected outcomes for declared handoffs.

## Functional file

Follow `templates/feature.md`. State domain, wave, priority and a title with
the stable ID. Keep `Conforms to:` as a machine-readable compatibility marker
and validate each listed NFR. Describe the need and the capabilities. State
Consumes/Provides when present. Detail separate Dado/Quando/Então scenarios
for distinct outcomes, including denied scenarios and meaningful failures.

Assign stable IDs `F01-AC01`, factual conditions, outcomes and verification.
Security is a separate block with `F01-SEC01`-style criteria for the
applicable boundaries or an explicit justification for inapplicability.
Clarify out-of-scope behaviour and how errors affect the user and state.
A retrospective Wave 0 description records existing behaviour/evidence,
using description and capabilities, without proposing new work as done.

## NFR file

Use `templates/nfr.md` for a shared property that warrants measurement.
Give it an ID, explanation, criteria and measurement method covering the
environment and observable evidence. Keep `Applies to:` for older readers.
A qualitative boundary can have a binary criterion. A performance target
requires a source or explicit confirmation. Record a proposed measurement
when no baseline exists. Keep user-facing workflows and rights as functional
requirements when they form separate capabilities.

## Append

Create new requirement files for approved additions and update the relevant
summaries and dependency graph. Make changes to earlier files only when
explicitly requested and justified as part of the approved scope. Do not
renumber identifiers or mark proposals as already implemented.
