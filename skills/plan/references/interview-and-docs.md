# Interview and documentation reference

This is an aid to the `plan` skill, not a rigid questionnaire.

## High-value decision areas

Choose only those relevant to the request:

- Outcome: what must change or be delivered?
- Audience/users and use context.
- Must-have behavior and acceptance criteria.
- Scope boundaries and non-goals.
- Existing project constraints, integrations, compatibility, and platform.
- Visual direction, interaction, responsiveness, and accessibility for design tasks.
- Data sensitivity, security, and privacy.
- Delivery environment, publishing, deployment, budget, and external dependencies.
- Verification method and acceptable evidence.

## Adaptive question policy

Ask when an answer could materially change scope, architecture, user experience, risk, or the definition of done. Recommend one default and explain it briefly. Use assumptions for low-impact details and record them. Do not ask for information already present in the prompt, repository, or existing docs.

## Suggested document types

- Quick task: `PLAN.md` only, plus the manifest.
- Product/feature: `PRD.md`, `ACCEPTANCE_CRITERIA.md`, and `IMPLEMENTATION_PLAN.md` if they add clarity.
- Software architecture: `TECHNICAL_DESIGN.md`, API/data/security notes as relevant.
- Visual product/UI work: `UI_UX_SPEC.md`, interaction and responsive states, accessibility, and visual-verification approach.
- Research: `RESEARCH_PLAN.md`, questions, source-quality criteria, and evidence/deliverable format.
- Content/media: `CONTENT_BRIEF.md`, audience, format, tone, deliverables, usage constraints, and review criteria.
- Data/automation: `DATA_SPEC.md` or `AUTOMATION_SPEC.md`, inputs, outputs, invariants, failure behavior, and validation.
- Deployment/operations: `DEPLOYMENT_PLAN.md`, environment, rollback/recovery, access, and acceptance checks.

These are options, not a required file list. Do not create a document when its contents fit clearly in `PLAN.md` and the manifest.
