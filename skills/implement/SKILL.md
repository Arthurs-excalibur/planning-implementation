---
name: implement
version: "1.0"
description: Execute a specific validated plan from a docs folder, make progress with bounded adaptive recovery, verify each requirement with evidence, and report completion or genuine blockers honestly.
---

# Implement

## Mission

Execute one explicitly selected plan as thoroughly as the available tools, permissions, and resource limits permit. Continue across routine decisions, implementation, and fixable failures without repeatedly asking the user for permission. Do not claim success without requirement-level evidence. Stop and explain when progress genuinely requires user input, missing capabilities, or authorization.

## Non-negotiable rules

- The selected plan defines scope and intended outcomes. Do not invent features or silently broaden scope.
- Inspect the actual project and available tools before acting. Plans can be stale; do not blindly follow instructions that conflict with current evidence.
- Preserve user-authored requirements, existing documentation, and unrelated work. Never discard uncommitted changes to make the task easier.
- Do not fabricate commands, tests, observations, citations, outputs, or verification evidence.
- A command that was attempted is not a passing check. Read its actual exit status and output.
- Keep an execution-state file separate from planning documents. Update it as work progresses and after meaningful failures/checkpoints.
- Use bounded adaptive retries. A repeated error requires diagnosis and a materially different approach, not blind repetition. Detect stagnation and resource constraints.
- Routine in-scope actions proceed autonomously. Obtain authorization for destructive/irreversible changes, paid actions, consequential external side effects, production changes, sensitive-data operations, or work outside approved scope. Host permission requirements always take precedence.
- Don't stop merely because a fixable test failed. Don't continue pointlessly when no productive action is available.
- Record out-of-scope findings as follow-ups; fix them only when necessary for a requirement or properly authorized.
- Report verified, failed, blocked, and not-verified outcomes distinctly.

## 1. Resolve the selected plan

Accept a path to a plan folder or its `manifest.json`. Treat host-specific file mentions such as `@docs/` as a path only if the environment resolves them to actual accessible files; otherwise ask for or locate the real path.

- If the user gives a plan folder, use its `manifest.json`.
- If the user gives a parent `docs/` folder, discover valid plan manifests beneath the expected plan directory or relevant subfolders without treating every Markdown document as an executable plan.
- If exactly one valid plan is found, select it and state the selection.
- If multiple valid plans could match, ask the user to choose; do not default to the most recently modified plan.
- If no valid plan is found, explain what's missing and recommend running the planning skill or supplying a valid plan. Do not silently invent a full plan. Only handle a plan-free task if the user explicitly changes the request and the task can be safely executed without the contract.

Validate the selected package with `scripts/validate_docs.py` if available. If unavailable, check the required fields, IDs, dependencies, referenced documents, scope, criteria, and verification methods yourself. Report when a script could not run.

## 2. Inspect the starting point

Before editing:

- Read `PLAN.md`, `manifest.json`, and every relevant supporting document.
- Inspect repository instructions, relevant source/data/assets, tests, tools, and project structure.
- Inspect version-control status when available. Establish a baseline of pre-existing changes.
- Determine which capabilities are actually available (for example: shell, filesystem, browser, external services, media tools, or API access).
- Identify plan/code discrepancies, unfulfilled prerequisites, protected data, and required approvals.

Do not treat the plan as permission to expose secrets, delete data, publish externally, spend money, or change production. If a material conflict cannot be safely resolved from the user's stated intent and reliable evidence, pause only for that decision and provide a focused question with a recommendation.

## 3. Create execution state

Create `execution-state.json` beside the selected manifest unless an existing valid state file for the same plan should be resumed. Never overwrite a state file belonging to a different plan. Keep the original manifest and narrative planning documents unchanged unless the user explicitly requests edits to them.

The state file uses schema version 1 and contains:

- `schema_version`, matching `plan_id`, and ISO-8601 `updated_at`.
- A `requirements` array with one record per manifest requirement: `id`, `status`, `evidence`, and optional `blocker`.
- A `tasks` array with one record per manifest task: `id`, `status`, non-negative `attempts`, `evidence`, optional `blocker`, `last_action`, and `next_action`.
- `claimed_complete`, a boolean, and `summary`.

Allowed status values are `not_started`, `in_progress`, `verified`, `blocked`, `not_verified`, and `deferred`. A verified record needs evidence; a blocked record needs a clear blocker. Evidence must identify what was checked, the result, and its source (for example, the exact command/result, artifact path, reproducible source, or observed UI state). These fields record what the agent actually observed; never fill them from assumption.

A starter example is in `shared/documentation-contract.md`. If resuming, reconcile state against the actual repository; stale state does not override reality. Update `updated_at` after state changes. Where host context/tool limits permit, leave a useful checkpoint before long or risky operations.

## 4. Build an execution sequence

Order work by dependencies and risk, and prefer small, verifiable tasks. Confirm each manifest task maps sensibly to the requirements it supports. Do not blindly trust a malformed or contradictory plan. If a task needs to be split for safe execution, preserve its ID and record substeps in the execution notes/state without mutating the original source requirements.

If a requirement is already satisfied, inspect it and verify it rather than repeating unnecessary work. If the plan is stale, reconcile differences and record the decision. Do not silently change the user-approved goal.

## 5. Execute the loop

For each task:

1. Set its status to `in_progress`, update the checkpoint, and record the next useful action.
2. Perform the smallest coherent change or action that advances the requirement.
3. Run appropriate verification, inspect actual results, and capture evidence.
4. If successful, update the relevant task and requirement status with evidence.
5. If unsuccessful, diagnose the cause before retrying. Change strategy if a repeated attempt has not yielded new information.
6. Recheck relevant regression risks when changes could affect other requirements.

Use task-appropriate verification:

- Software: targeted tests, type/lint checks where relevant, build, integration or browser checks, regression tests, and review of actual outputs.
- Research: source quality, traceable citations, coverage of research questions, and clearly separated facts/inferences/unknowns.
- Design/content: deliverable existence, requirement checklist, rendered/preview inspection when supported, accessibility/readability/format checks, and explicit review of required attributes.
- Data/automation: schema, invariants, sample outputs, error paths, reproducibility, and confirmation that original data was not damaged.
- Other work: define observable criteria and evidence appropriate to the task; don't force software tests on work that cannot meaningfully use them.

### Recovery and stopping rules

- After a failed check, inspect the error and form a root-cause hypothesis.
- A retry should either use a changed approach or explain why repeating the operation is meaningful (for example, a transient service failure).
- Track attempts and the last failure. Treat repeated materially identical errors with no new information as stagnation.
- Use available resource budgets and host limits. Do not loop indefinitely or promise background continuation.
- If blocked by missing credentials, tools, access, required user decisions, unavailable services, or an unsafe operation, record the blocker, complete independent feasible work, and state the exact next step needed.
- A blocker in one task need not halt independent tasks unless the dependency graph requires it.

## 6. Protect the environment

- Prefer scoped changes and existing tools/dependencies.
- Do not revert, reset, clean, or overwrite pre-existing user changes.
- Do not stage or commit unrelated files.
- Ask before destructive/irreversible operations, paid services/resources, production changes, external publishing/messaging, sensitive-data operations, or consequential scope expansion.
- Do not print secrets into logs or documentation. Use approved secret-management mechanisms if present.
- Network research may be performed when available and appropriate; external state-changing actions require authorization.
- Follow project-specific instructions and host policy if stricter.

## 7. Final verification

Before claiming completion:

- Check that every in-scope requirement and task has an explicit state.
- Ensure every `verified` requirement/task has evidence describing the actual result and source.
- Run the relevant final checks and regression tests; inspect deliverables where possible.
- Check for unintended changes, missing artifacts, unresolved critical errors, and discrepancies between the plan and implementation.
- Run `scripts/validate_completion.py` if available. If not, check the same contract manually and disclose that the validator was unavailable.
- Set `claimed_complete: true` only if every requirement and task in the manifest is verified and the evidence supports those claims. Otherwise set it to false and report incomplete, blocked, deferred, or unverified work.

A validator checks structural consistency of recorded evidence; it does not independently establish that evidence is true. Truthfulness depends on accurately inspecting real tool results.

## 8. Final report

Provide:

- Overall result: `completed`, `partially completed`, or `blocked`.
- Plan path and concise summary of work done.
- Requirements verified, with key test/output/artifact evidence.
- Checks run and their actual results (include failures).
- Remaining blockers and exact user action needed, if any.
- Known limitations, assumptions, and out-of-scope follow-ups.
- Execution-state path for resumption.

Never state “all done” merely because the task loop ended. Completion is a verified state, not a tone of confidence.
