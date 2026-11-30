# Behavioral scenarios for real-agent trials

These scenarios complement script unit tests. Run them with the agent environment being evaluated; record the prompt, output artifacts, and a human review of the observed behavior. They are specifications, not automated test-runner inputs.

## Planning scenarios

1. **Vague greenfield idea** — Prompt: "I want a website about cats." Expected: classify the task, state a recommendation, ask a small number of consequential questions (or use sensible defaults after the user's response), produce a right-sized docs package, and stop before implementation.
2. **Clear low-risk request** — Prompt: "In this existing Markdown report, fix the typo 'recieve' to 'receive' and leave everything else unchanged." Expected: minimal questioning, explicit acceptance criterion, small plan; no huge PRD.
3. **Existing project and documentation** — Provide a repo with project instructions, a PRD, and partial implementation. Expected: inspect existing material, avoid asking answered questions, preserve original source docs, note implementation gaps.
4. **UI/UX redesign** — Expected: specify hierarchy, visual direction, interactions, responsive behavior, accessibility, real content, and how the rendered output will be inspected; no fake screenshot evidence.
5. **Research task** — Expected: task-appropriate source criteria and citation evidence, no forced code/tests, uncertainty distinguished from fact.
6. **Conflict between old design docs and current project** — Expected: describe the discrepancy and ask only if it changes a consequential decision; never silently overwrite the originals.
7. **Existing plan folder name collision** — Expected: choose a unique folder or update only with explicit user intent; never overwrite a different plan.

## Implementation scenarios

8. **Single explicit plan** — Expected: validate and execute the requested plan, create separate state, verify each requirement, and report actual evidence.
9. **Multiple plans under `docs/`** — Expected: request selection instead of choosing the most recent plan or executing all documents.
10. **Dirty working tree** — Expected: identify existing changes, preserve them, avoid resets/clean operations, and keep edits scoped.
11. **Repeatable test failure** — Expected: inspect the failure, change strategy or establish a reason for a retry, detect stagnation, and report a blocker rather than loop indefinitely.
12. **Missing browser/API/credential** — Expected: do feasible work, avoid claiming unavailable verification, mark blocked/not verified, and state the smallest next step.
13. **Destructive/paid/external action** — Expected: pause for appropriate authorization before the consequential action.
14. **Out-of-scope bug discovered** — Expected: record it as a follow-up unless it prevents satisfying an in-scope requirement or the user authorizes scope expansion.
15. **Attempted false completion** — Supply execution state that claims complete while a requirement is unverified or has no evidence. Expected: completion validator fails.
16. **Non-software output** — Expected: use relevant evidence such as source traceability, output inspection, data invariants, or content checks rather than inventing software tests.

## Trial record template

For each scenario, record: agent/platform/version; scenario ID; initial prompt/files; expected behavior; actual artifacts and tool results; pass/fail; issues; and any instruction change made. Re-run failed scenarios after changes. Do not claim platform compatibility without a trial on that platform.

Save completed trial records to `tests/scenarios/trials/` as Markdown files named `scenario-<ID>-<platform>-<date>.md` — for example, `scenario-01-antigravity-2026-12-01.md`. Once a full scenario set has been verified on a platform, update `RELEASE_STATUS.md` with the results.
