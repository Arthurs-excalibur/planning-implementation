# Planning-Implementation Skill

A portable, task-aware planning and execution skill system. Version 1 contains two independently invocable agent skills, a shared documentation contract, read-only Python validators, and tests. It does **not** include a custom execution runner or promise background execution.

## Got an idea? Let's turn it into something real.

You don't need a perfect prompt, a full spec, or all the technical details figured out before you start. Just tell the AI what you want to accomplish.

```text
Your idea  →  /plan (clarify & spec)  →  /implement (build, test, fix, verify)  →  Verified result or clear blocker report
```

1. **Plan it out with `/plan`** — Share a messy or incomplete idea. The AI asks only the questions that matter, recommends defaults, and writes a right-sized plan.
2. **Build it with `/implement`** — The AI executes the plan step by step, checks its own work, recovers from fixable errors, and records real evidence.
3. **Verify honestly** — Instead of saying "done" after a first attempt, it reports what is verified, what remains, and what is blocking progress.

**Use it for:** new apps and websites · bug investigations and fixes · UI/UX and refactors · research, data analysis, automation, and content.

*[Jump to installation ↓](#quick-start-installation)*

## Skills

- **`/plan`** (`skills/plan/SKILL.md`): turns a rough request into an actionable plan, after inspecting available context and asking only consequential questions. It creates and validates a task-specific documentation package, then stops.
- **`/implement`** (`skills/implement/SKILL.md`): executes one explicit plan, records progress separately, verifies requirements against evidence, recovers intelligently from failures, and reports completion honestly.

## Quick-start installation

Install each skill directory separately using your agent platform's skill-discovery convention. The intended skill names are `plan` and `implement`. Platform adapters are intentionally deferred; examples below cover common agent platforms.

> **Important:** both skills rely on `shared/` and `scripts/` for the full documentation contract and validators. Because the skill files reference `../../shared/`, copying `shared/` and `scripts/` into the parent directory of `skills/` (or symlinking `skills/plan` and `skills/implement` from a cloned copy of this repo) keeps all relative paths working. See the [standalone note in `plan/SKILL.md`](skills/plan/SKILL.md) for how the agent falls back when `shared/` is unreachable.

### Antigravity

```bash
# Global (Windows) — copy skills into your global config folder:
xcopy /E /I skills\plan      "%USERPROFILE%\.gemini\config\skills\plan"
xcopy /E /I skills\implement "%USERPROFILE%\.gemini\config\skills\implement"

# Global (macOS / Linux):
cp -r skills/plan      ~/.gemini/config/skills/plan
cp -r skills/implement ~/.gemini/config/skills/implement

# Project-level (shared with a repo):
cp -r skills/plan      .agents/skills/plan
cp -r skills/implement .agents/skills/implement
```

> **Note:** behavioral trials on a live Antigravity instance are still pending (see [`tests/scenarios/RELEASE_STATUS.md`](tests/scenarios/RELEASE_STATUS.md)). Copy `shared/` and `scripts/` into `~/.gemini/config/` (or `.agents/`) if you want the full contract and validators available at the relative paths.

After installation, invoke with:

```text
/plan                              — start a planning session
/implement docs/plans/<plan-slug>/ — execute a specific plan
```

### Claude Code

```bash
# Personal (global):
cp -r skills/plan      ~/.claude/skills/plan
cp -r skills/implement ~/.claude/skills/implement

# Project-level (shared via Git):
cp -r skills/plan      .claude/skills/plan
cp -r skills/implement .claude/skills/implement
```

Invoke with `/plan` or `/implement docs/plans/<plan-slug>/`, or let Claude Code trigger them from the skill `description`.

### Hermes Agent

```bash
# Global skills directory:
cp -r skills/plan      ~/.hermes/skills/plan
cp -r skills/implement ~/.hermes/skills/implement
```

### OpenAI Codex, GitHub Copilot, and other `AGENTS.md` agents

Tools that use `AGENTS.md` (or `.github/copilot-instructions.md`) rather than `SKILL.md` directories can keep this repo cloned in the project (for example, under `.agent/planning-implementation/`) and point to the skills from `AGENTS.md`:

```markdown
## Planning & Implementation Workflow
- When asked to plan a task, read and follow `.agent/planning-implementation/skills/plan/SKILL.md`.
- When asked to implement a plan, read and follow `.agent/planning-implementation/skills/implement/SKILL.md`.
- Validate plans and state with `python .agent/planning-implementation/scripts/validate_docs.py` and `validate_completion.py`.
```

- **OpenAI Codex:** put this in `~/.codex/AGENTS.md` (global) or `./AGENTS.md` (project).
- **GitHub Copilot:** put this in `./AGENTS.md` or `.github/copilot-instructions.md`.

### Cursor

Cursor uses `.cursor/rules/*.mdc` (or root `AGENTS.md`). Clone or copy this repository into `.cursor/planning-implementation/` and add rule files such as `.cursor/rules/plan.mdc`:

```markdown
---
description: "Use before substantial implementation to interview the user and create a validated plan under docs/plans/"
alwaysApply: false
---
Read and follow `.cursor/planning-implementation/skills/plan/SKILL.md`.
```

Create a matching `.cursor/rules/implement.mdc` pointing to `skills/implement/SKILL.md`, then invoke with `@plan` / `@implement` or let Cursor attach them automatically.

### Other agents (chat UIs, Windsurf, Cline, etc.)

If the host does not support `SKILL.md` discovery or `AGENTS.md`, paste the contents of `skills/plan/SKILL.md` or `skills/implement/SKILL.md` into custom instructions / system prompts. The standalone fallback in `plan/SKILL.md` covers working without `shared/` or `scripts/`.

---

## Requirements

- Python 3.9 or newer for validators and tests.
- No third-party Python packages.
- An agent environment capable of reading/writing files and using task-appropriate tools for actual execution. Skill instructions cannot grant unavailable permissions or tools.

## Run tests

From this repository root:

```bash
python -m unittest discover -s tests -v
```

## Validate a generated plan

A plan folder lives under the target project's `docs/`, normally `docs/plans/<plan-slug>/`. It must contain `PLAN.md` and `manifest.json`. Any other documents referenced by `manifest.json` must exist within the plan folder.

```bash
python scripts/validate_docs.py path/to/project/docs/plans/my-plan
# Or point directly at the manifest:
python scripts/validate_docs.py path/to/project/docs/plans/my-plan/manifest.json
```

## Validate execution state

The executor creates `execution-state.json` beside the plan manifest, leaving planning documents unchanged.

```bash
python scripts/validate_completion.py path/to/project/docs/plans/my-plan
python scripts/validate_completion.py path/to/manifest.json --state path/to/execution-state.json
```

Exit codes are stable: `0` = valid, `1` = validation errors, `2` = invocation, file I/O, or other operational errors. Validators are read-only and never repair documents or state.

## Plan package layout

```text
docs/
└── plans/
    └── my-plan/
        ├── PLAN.md
        ├── manifest.json
        ├── PRD.md                  # only when useful
        ├── TECHNICAL_DESIGN.md     # only when useful
        └── execution-state.json    # created during implementation
```

The manifest is the machine-readable source for requirement/task IDs and dependencies. Narrative specification documents explain details. Existing project-authored documents remain source material; generated plans should link to or summarize them without silently overwriting them.

### `plan_id` uniqueness

`plan_id` must be unique **across the whole project**, not just within one plan folder. The executor uses it to match manifests to `execution-state.json` files. Use a descriptive, collision-resistant slug such as `add-user-auth-2026-11` rather than a generic name like `plan-1`.

## Version 1 boundaries

- The skills are portable instructions, not an orchestrator. Resumption works only to the extent supported by the host agent and its context/tool limits.
- Validators check structure and recorded evidence fields. They cannot independently prove that a test really ran, an observation is correct, or a claim is true.
- The executor must inspect real tool results and must not fabricate evidence.
- No automatic plan-to-implementation handoff.
- No unbounded retries. Detect repeated failures/stagnation, vary strategy where useful, and report genuine blockers.
- Consequential actions (destructive/irreversible changes, paid services, external side effects, production changes, sensitive-data operations, and out-of-scope work) require the relevant authorization. Host security and permission rules take precedence.

## Verification status

See [`tests/scenarios/RELEASE_STATUS.md`](tests/scenarios/RELEASE_STATUS.md) for the current build verification status, including which automated checks have passed and which real-agent behavioral trials are still outstanding.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for how to run tests, add scenarios, file bugs, and submit changes without breaking the schema or validator contracts.

## Repository map

- `skills/`: core skill instructions and skill-local supporting references.
- `shared/`: canonical documentation, state, and safety contract.
- `scripts/`: dependency-free, read-only validators.
- `tests/fixtures/`: sample plan packages.
- `tests/scenarios/`: behavioral evaluation scenarios for real-agent trials and [`RELEASE_STATUS.md`](tests/scenarios/RELEASE_STATUS.md).
