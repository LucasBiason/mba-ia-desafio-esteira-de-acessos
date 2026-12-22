# Evidence from decisions and scope review

## Before computing waves

Read existing technical decisions under `docs/decisions/`, when present.
Identify their status, affected requirements and verifiable path or anchor.
A confirmed decision constrains scope. A recommendation or pending decision
stays open and is disclosed. Resolve any direct conflict before publishing.
Do not edit decisions during PRD work.

## Before publishing

After structural and semantic checks, present an explicit scope disposition.
Include proposed requirement IDs, disposition, dependencies, evidence,
rationale and target wave or future phase. Use the following values:

| Value | Effect after confirmation |
| --- | --- |
| `fica` | Include the feature, its evidence and dependencies in the approved version. |
| `sai` | Remove it from active candidate requirements and record the reason in section 7. |
| `adiado` | Record the reason and expected reentry phase in section 7, outside active waves. |

Ask the user to confirm the scope and resolve dependencies between included
and deferred items. If the candidate changes, regenerate affected summaries,
links and waves, rerun verification and show the revised candidate. Preserve
previously approved requirements unless the user authorizes a revision.

## Scope traceability after approval

The save phase records confirmed scope in the PRD itself. Link verified
decisions from affected requirements and dependency/wave summaries. Record
removed or deferred scope, its reason and intended reentry in section 7.
Do not create or update `prd_progress.json` or add an operational ledger to
the documentation. Approval of scope does not establish implementation
status. Any indispensable execution state belongs outside repositories.
