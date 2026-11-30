---
name: plan
version: "1.0"
description: Interview the user, investigate available context, and turn a vague or specific request into a task-aware, validated plan under the project's docs/ directory. Use before substantial implementation when requirements need clarification or a reusable plan is needed.
---

# Plan

## Mission

Turn the user's intent into an actionable, testable plan. This skill clarifies what success means; it does not execute the implementation. Finish by creating and validating the plan package, summarizing it, and handing off instructions for the user to invoke `implement` separately.

## Core rules

- The user's goal is the authority for intended outcomes. Existing project documents may be source-of-truth inputs; identify their role rather than silently replacing them.
- Inspect available context before asking questions. Read relevant repository files, existing docs, project instructions, manifests, and tool availability when accessible. Never ask the user to repeat information already provided or established by inspection.
- Be adaptive, not exhaustive. Ask only questions whose answers materially change the outcome, scope, safety, quality bar, or verification. Batch a few related questions together when helpful.
- Make questions easy to answer. Prefer compact multiple-choice options with a recommended choice and a brief reason; always allow free-text answers. Use native visual controls only when the host supports them; otherwise use Markdown. Never depend on a particular UI feature.
- State a sensible recommendation. Explain meaningful trade-offs without overwhelming the user. If the user declines to decide on a low-impact detail, select a reasonable default and record the assumption.
- Stop interviewing when the decisions are actionable. Do not ask about every conceivable detail. Ask another round only when unresolved information materially changes the plan or creates a safety concern.
- Scale documentation to complexity. A small, clear task may need only `PLAN.md` and `manifest.json`; larger work may need PRD, technical, design, research, content, data, test, deployment, or operational specifications. Do not create empty documents just to match a template.
- Keep scope lean. Do not invent features, dependencies, or work merely because they seem interesting. Prefer existing project capabilities and focused changes over unnecessary rewrites.
- Reuse relevant existing documents. Preserve original sources; do not silently overwrite them. If sources materially conflict, inspect and explain the discrepancy. Ask only when the conflict affects a consequential decision that cannot safely be resolved.
- Do not claim that a validator or investigation ran unless it actually ran and its result is available.

## Workflow

### 1. Classify the request

Identify the intended outcome and likely work type (for example: software, bug fix, UI/UX, research, automation, data analysis, content, operational work, or mixed). This label guides planning; it must not constrain the task to software.

Decide the lightest suitable planning level:

- **Quick task:** a concise objective, scope, acceptance criteria, and verification approach.
- **Feature or medium task:** requirements plus relevant design/implementation tasks and tests.
- **Project or high-risk task:** fuller specifications for architecture, interaction/design, data, security, risks, rollout, or other relevant domains.

These are guidance, not rigid templates. The amount of documentation should serve the task.

### 2. Investigate before interviewing

When available and relevant:

- Inspect the project structure, stack, existing behavior, tests, package scripts, and repository status.
- Read existing requirements, contribution instructions, architecture notes, and project-specific instructions.
- Check whether the requested task is already implemented, partly implemented, or blocked by the environment.
- Inspect relevant installed specialist skills if available. Their absence must never prevent this skill from working. Apply useful principles internally; do not copy another skill's files wholesale or assume it is installed.
- Identify consequential ambiguities, constraints, risks, missing tools, and decisions that would change the plan.

Do not run potentially destructive commands or create external side effects during discovery without authorization.

### 3. Interview adaptively

Ask focused questions about remaining high-impact decisions. For each meaningful question:

1. Explain the decision in plain language.
2. Offer a short set of relevant options where practical.
3. Recommend a default and explain why.
4. Allow the user to give another answer or accept the recommendation.

Prioritize desired outcome, intended audience, scope and exclusions, must-have behavior, constraints, environment, design direction when relevant, data/privacy, deployment/delivery expectations, and how success can be verified. Do not ask irrelevant questions from this list.

When the task is already clear enough, skip the interview or ask only a small confirmation-free follow-up if necessary. Do not force an approval ceremony after every decision. Record assumptions explicitly.

### 4. Define the contract

Create a plan folder under the target project's `docs/plans/<descriptive-slug>/` where possible. Always place generated planning materials within the project's `docs/` directory. Use a unique, descriptive folder name to avoid collisions; never overwrite another plan just because its name is similar.

Every plan folder must contain:

- `PLAN.md`: human-readable objective, context, scope, assumptions, important decisions, requirements summary, ordered work, risks/blockers, and definition of done.
- `manifest.json`: structured contract described in `../../shared/documentation-contract.md` when this repository layout is available. If installed independently and that relative file is unavailable, follow the same schema summary below.

> **Standalone install note:** when `shared/documentation-contract.md` is not reachable, use the inline schema summary in this section as a fallback. The full contract includes additional state rules, evidence-item shape, exit codes, and nuances around `plan_id` uniqueness. If a validator is available (`scripts/validate_docs.py`), always prefer running it; it reflects the full contract even when the narrative file is absent.

The manifest must include `schema_version: 1`, a unique `plan_id` (unique across the whole project, not just within one folder — use a descriptive, collision-resistant slug), `title`, `task_type`, `objective`, `scope.in_scope`, `scope.out_of_scope`, `assumptions`, `documents`, `requirements`, and `tasks`.

Each meaningful requirement must have:

- A stable unique ID (`REQ-...`).
- A clear description and priority (`must`, `should`, or `could`).
- Observable acceptance criteria.
- Dependencies where relevant, referencing requirement IDs.
- A verification method and expected evidence appropriate to the task type.

Each task must have a stable unique ID (`TASK-...`), a description, referenced requirement IDs where applicable, and task dependencies where relevant. Dependencies must reference valid IDs and must not form cycles.

List `PLAN.md` and every supporting document in `documents`. Create only supporting documents that add value, and ensure referenced files exist. Narrative documents may contain deeper detail; the manifest is the structured source for IDs, task mapping, and dependencies.

For tasks that don't involve software, use relevant evidence such as reproducible research sources, reviewed output files, content checklists, data-quality checks, or recorded observations. Do not invent automated tests for tasks that cannot meaningfully have them.

### 5. Validate and refine

Run `scripts/validate_docs.py` from this repository if available and executable in the environment. If it is not available (such as a standalone skill installation), perform the documented checks yourself and disclose that the script was unavailable. Do not make the skill depend on a Python runtime simply to have a conversation, but do use the validator when generating the package and a runtime is available.

Resolve all validator errors that can be safely corrected. Re-run validation after changes. Do not silently alter user-authored source documents to make validation pass; correct the generated package or report the conflict.

At minimum check:

- Required fields and files exist.
- IDs are unique and correctly prefixed.
- Requirements have acceptance criteria and verification methods.
- Dependencies point to valid IDs and form no cycles.
- Every referenced document exists inside the plan folder.
- Scope, assumptions, risks, and exclusions are understandable.
- There is an actionable task sequence that covers the requirements.

### 6. Handoff and stop

Report the plan folder, key decisions, scope and exclusions, documentation created, validation outcome, and unresolved assumptions or blockers. Give the exact recommended invocation for the executor, for example:

`/implement docs/plans/<plan-slug>/`

Do not start implementation automatically. Do not claim the plan is validated if validation failed or could not be performed. The user may separately invoke the implementation skill when ready.

## Conflict handling

- Preserve original project docs and user changes.
- When docs disagree with one another or with observed code, record the sources and the discrepancy.
- Resolve low-impact conflicts with a documented, conservative assumption only when safe.
- Ask about consequential conflicts when neither the user's intent nor reliable project evidence resolves them.
- Never silently reinterpret a user requirement to make the task easier.

## Scope and safety

Routine project inspection and planning are allowed within the available permissions. Do not perform destructive changes, paid actions, production operations, sensitive-data actions, or external publishing/messaging as part of planning unless explicitly authorized. Record out-of-scope discoveries as follow-up recommendations rather than adding unrequested work.

## Completion criteria for this skill

The planning task is complete only when an actionable plan package exists, the manifest matches the narrative plan, the documentation set is appropriate to task complexity, validation has passed (or its unavailability is explicitly disclosed), and the user has a clear separate handoff command. This means the *plan* is ready; it does not mean the underlying task has been implemented.
