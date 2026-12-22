# Phase 1 — Preflight and mode confirmation

1. Identify the intended project, its primary product sources and the boundary
   between this project and other work. Verify that the three required
   templates under `templates/` are readable and nonempty, and that the
   read-only validator under `scripts/` exists. A missing input is a blocker.
2. Detect the likely mode from files, not from the user's wording alone.
   Empty/scaffolding only indicates greenfield. Existing code without an
   SDD tree indicates brownfield. An existing PRD and feature files indicate
   Append. A progress file alone is not evidence of existing functionality.
3. Read the applicable mode document. Ask the user to confirm the mode and the
   intended product or assessed scope. In Append, enumerate the documents
   that can change and retain unrelated files. If the current PRD uses an old
   layout, preserve it and ask before applying a migration.
4. Inventory evidence with a small table: source, what it supports and what
   remains unknown. Record restrictions, affected user groups, product
   goals, existing code or workflows and decisions already recorded. Compare
   sources when the user discusses a larger product than the assessed brief.
   Preserve the distinction in the proposed scope.
5. Report the confirmed target and mode, primary inputs and open questions.
   Proceed to Phase 2 when the product and scope are identifiable. Skip
   unrelated projects, credentials and private data.
