# Task-aware planning and verification

Use these as guidance, not a forced taxonomy or mandatory document list. Mixed tasks may combine several approaches.

| Work type | Typical planning details | Suitable evidence examples |
|---|---|---|
| Software/bug fix | Existing architecture, intended behavior, in/out of scope, dependencies, implementation tasks | Actual test output, build result, reproduced behavior, reviewed diff |
| UI/UX/design | Audience, hierarchy, visual direction, responsive states, interaction, accessibility, content, constraints | Rendered previews/screenshots actually inspected, interaction checks, checklist, accessibility checks |
| Research | Research questions, scope, source quality, recency, exclusions, synthesis format | Traceable sources/citations, coverage matrix, reproducible calculations, clearly labeled uncertainty |
| Content/media | Audience, platform, purpose, format, tone, required elements, factual/copyright constraints | Deliverable files, required-element checklist, preview or playback/format inspection where supported |
| Data analysis | Input data, schema, assumptions, transformations, privacy, expected output | Reproducible calculations, row/count checks, schema/invariant checks, sample inspection |
| Automation/operations | Trigger, inputs, actions, permissions, failure behavior, retries, rollback, external effects | Dry-run output, logs, test fixtures, idempotency/failure-path checks, observed action result |
| Mixed/other | Select only the domain constraints that materially affect the task | Evidence matched to each acceptance criterion |

Do not represent an attempted action as proof of success. If evidence cannot be obtained with the available tools, mark the requirement `not_verified` or `blocked` and say why.
