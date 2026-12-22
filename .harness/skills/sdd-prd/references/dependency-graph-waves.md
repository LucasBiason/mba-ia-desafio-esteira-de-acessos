# Dependency graph and execution waves

Read during construction and validation. In section 8, use the table from
the index template and add one row per functional requirement in topological
order. Use the columns ID, Dependências and Onda. List dependencies using
feature IDs, or use Nenhuma for an independent feature. Make the table and
the functional index agree on each wave.

## Ordering

- A verified retrospective entry is Wave 0 with no implementation
  dependencies. The feature file carries evidence for existing behavior.
- For new work, an independent feature starts at Wave 1. A consumer uses
  one plus the highest wave of its immediate dependencies. Order independent
  items in the same wave by priority and then identifier.
- Foundation work precedes the features that consume it. Include the
  rationale and actual prerequisites. For example, a persistence-dependent
  flow waits for the agreed shared storage setup.
- Define priorities according to impact on the approved scope. Explain the
  priority scale and summarize intended execution order.

## Graph and verification

Use a Mermaid flowchart with feature IDs as node identifiers and each arrow
pointing from prerequisite to consumer. The set of nodes and edges must
match the table. Quote labels with punctuation when required by Mermaid.
Use the deterministic validation script before publishing. Separately check
that each consumed dependency has an observable integration condition in
section 9 and corresponding capability descriptions. The implementation
phase uses the resulting waves for sequencing.
