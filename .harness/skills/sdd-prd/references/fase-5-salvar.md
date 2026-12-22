# Phase 5 — Approval, writing and reread

1. **Reviewable approval.** Present the candidate index and requirement tree
   or the exact delta for Append. Include scope sources, what stays/goes/is
   deferred, decisions still open, and the result of Phase 4. Wait for explicit
   approval before writing in the canonical project. General authorization
   to prepare an isolated playground permits a draft, not product signoff.
2. **Write the approved tree.** Preserve the nine sections of
   `docs/prd/index.md`, the functional files and applicable NFRs. In Append,
   preserve IDs and existing work, and apply the reviewed changes only.
   Record confirmed curation and decision links in the relevant PRD index
   sections and requirement files. Do not create or update a progress JSON.
   Keep operational execution state outside repositories. Do not record a
   pending decision as approved.
3. **Reread and verify.** Read the files back and run
   `python3 .harness/skills/sdd-prd/scripts/validate_prd.py docs/prd`. Compare
   them with the approved candidate and check the intended references exist.
   If material content differs, show the difference and return to review.
4. **Report.** Give paths, modes, the structural outcome, evidence sources
   and actual approval status. Hand the approved feature and its acceptance
   criteria to `sdd-spec`. Treat separately authorized drafts as such.
