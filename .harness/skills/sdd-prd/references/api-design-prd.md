# Candidate API requirements

Read in Phase 2 when the system exposes an API or relies on another service.

- Capture purpose, affected actors and supported operations per capability.
  Trace service-to-service exchanges to the relevant dependency. For each
  external service, state the expected outcome and behavior when it fails.
- Record known product constraints for access boundaries, validation and
  errors. Where applicable, specify what unauthorized participants see and
  how the system isolates the request and protects existing data.
- Express applicable outcomes in the feature capabilities and acceptance
  criteria. Add integration expectations in section 9 of the index.
- Record significant unresolved architectural choices as candidate
  decisions in the scope review. Detailed HTTP payloads, status codes,
  pagination and protocol contracts belong in `sdd-spec`.

For technical contracts, `sdd-spec` reads `.harness/guidelines/api-design/GUIDELINE.md` when applicable. API Design is a guideline; the PRD records product outcomes without prescribing unapproved HTTP details.
