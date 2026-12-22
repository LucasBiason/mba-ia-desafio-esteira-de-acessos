# Security requirements in the PRD interview

Use OWASP Top 10 and ASVS as reference checklists for an applicable surface.
Identify assets, actors, trust boundaries, plausible misuse and the expected
product behavior under failure. Confirm the relevant controls before writing.

| Surface | Questions to resolve |
| --- | --- |
| Identity and session | Which actors need to identify themselves? What are isolation, credential lifecycle and session requirements? |
| Authorization and data scope | Which objects does each actor control? How does the system reject cross-actor access? |
| Inputs and outputs | Which sources can submit input and what do they control? What is rejected and how does the visible output encode user data? |
| Storage and transport | What data needs protection in transit or at rest? Where are configurations and credentials provided? |
| Abuse and operations | How are repeated calls, input failures and sensitive workflows bounded? What does diagnosis record and what information can be exposed? |
| Dependencies and integration | What can an external caller or service influence? How does the product fail safely and preserve state? |

State applicability explicitly. A local tool without login still has storage
and input boundaries. A conversation identifier can define request isolation
without being evidence of authentication. Explain why each omitted control
is outside the confirmed scope. Confirm requirements with the user before
recording unverified controls and service-level targets.

Fill the feature template's Segurança section with stable SEC criteria for
local boundaries, including a negative check and observed state where
applicable. Use the NFR template for cross-cutting requirements. Its
Descrição records relevant threats and scope, Critérios de aceite contains
observable checks, and Método de medição names environment, evidence and
approval condition. Use the next NFR identifier and link it to the relevant
FRs through the compatibility markers. Keep architecture candidates in the
scope review for the appropriate design or specification work.
