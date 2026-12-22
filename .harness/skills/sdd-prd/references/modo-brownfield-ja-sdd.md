# Append to an existing PRD

Use this mode when the project already has requirements. Confirm the target
files and product scope. Recognize `docs/prd/index.md` plus its requirements,
or the legacy `docs/PRD.md` layout. A progress file alone has insufficient
evidence to establish the mode.

1. Read the existing index, related requirement files and decisions. Preserve
   identifiers, unrelated accepted content and historical status.
2. Use the mandatory templates for new FRs and NFRs. Assign the next unused
   requirement number. Add links to new active FRs in sections 5, 6 and 9.
   Link new NFRs in section 4. Review scope changes in section 7.
3. Add dependencies, wave and Mermaid edges in section 8. Keep dependencies
   ahead of their consumer and update any affected wave consistently. If
   earlier files need revision, include the exact delta in the review.
4. Validate the complete staged tree. If the existing schema prevents a
   structural pass, identify the incompatible legacy fields and offer a
   separate migration for approval. Keep legacy files readable in the
   interim and describe the candidate structural status accurately.
5. Publish only the approved changes. Preserve progress for unrelated items.
   For a request limited to recovering local progress, use verified
   requirement identifiers and existing evidence, then review that delta
   without regenerating the PRD.
