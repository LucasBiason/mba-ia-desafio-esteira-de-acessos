# Phase 4 — Structural and semantic validation

Run the structural gate on the complete candidate tree from the project root:

```bash
python3 .harness/skills/sdd-prd/scripts/validate_prd.py path/to/candidate/docs/prd
```

The gate reads Markdown and exits nonzero for missing or empty mandatory
sections, leftover template markers, missing links, invalid BDD and criterion
tables, duplicate identifiers or mismatched dependency waves and Mermaid
edges. Fix structural findings and repeat. Track up to three correction
attempts. If the findings persist, stop and present the remaining blockers.

Perform a semantic review even when the script passes:

| Check | Evidence to show |
| --- | --- |
| Scope and modes | Named source, exclusions and pending decisions. Separate reported product expansion from the assessed requirements. |
| Goals | Affected actor, problem, outcome, source and method of measurement. No unverified numerical commitments. |
| Active FRs | Meaningful capability, preconditions, normal and rejection paths, observable acceptance rows and error behaviour. |
| Security and NFRs | Applicable boundaries and negative tests. Justified exclusions. Method, environment and signal for each shared requirement. |
| Integration | Match Consumes to Provides and acceptance evidence across the edges. |
| Consistency | The three summaries link to the same active features. Retrospective entries have evidence and are distinguishable. |

Use `decisions-gate-curadoria.md` to present the proposed scope, dependencies
and impact of deferrals. Explicitly separate output of the script, remaining
semantic questions and decisions required from the user. If scope changes,
return to Phase 3, recalculate and rerun the gate. A structural pass gives
no assurance of product acceptance and does not permit publication.
