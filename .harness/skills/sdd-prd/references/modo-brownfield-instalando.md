# Brownfield with a new PRD

Use this mode for an implemented system without an existing SDD PRD. Confirm
which existing capabilities the user wants to document.

1. Inventory necessary, non-sensitive evidence in the source tree, existing
   documentation and relevant local history. Identify stack, app boundaries,
   workflows, integrations, test coverage and known operational constraints.
   Start with documented components and versioned manifests, then inspect the
   source modules needed to verify each claimed capability. Use Git with the
   exact tracked path for unusual layouts and apply the read exclusions.
2. Distinguish current capability, expected product behavior and requested
   changes. Cite file paths or documents for current capabilities and resolve
   contradictory evidence with the user.
3. Use the mandatory templates. Document verified capabilities as
   retrospective Wave 0 entries without implementation dependencies. State
   behavior and evidence in Descrição and Capacidades. New capabilities or
   changes get active requirements, criteria and waves derived from the
   dependency graph.
4. Use the structural gate. Review whether the proposed requirements reflect
   the chosen product scope and whether the code supports each claim.
5. After approval, save the PRD and record verified existing and pending
   entries in local progress. Use `sdd-design-docs` for architecture,
   diagrams and decisions when requested.
