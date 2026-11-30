# Shared documentation and execution contract (schema version 1)

This file is the canonical narrative contract for the `/plan` and `/implement` skills. The machine-readable manifest is the canonical record of requirement/task IDs, priorities, dependencies, and verification expectations; supporting documents provide detail. Original project-authored requirements remain source material and must not be silently overwritten.

## Plan folder

Store each plan in a unique folder under the target project's `docs/`, normally `docs/plans/<plan-slug>/`. Required files:

- `PLAN.md`: readable plan, context, goal, scope, assumptions, requirements summary, task sequence, risks, and definition of done.
- `manifest.json`: schema version 1 manifest.

`documents` lists `PLAN.md` and all supporting specification files that the plan references. Optional documents are created only when useful. All listed document paths must be relative to the plan folder, exist, and remain within that folder (including after resolving symlinks).

## Manifest format

```json
{
  "schema_version": 1,
  "plan_id": "cat-website",
  "title": "Cat Website",
  "task_type": "software",
  "objective": "Build the agreed cat website",
  "created_at": "2026-11-30T06:00:00Z",
  "scope": {
    "in_scope": ["Responsive cat profile browsing"],
    "out_of_scope": ["Paid hosting setup"]
  },
  "assumptions": ["Use the existing project framework"],
  "documents": ["PLAN.md", "PRD.md"],
  "requirements": [
    {
      "id": "REQ-001",
      "description": "Visitors can browse cat profiles",
      "priority": "must",
      "acceptance_criteria": ["Profile cards show the agreed information"],
      "dependencies": [],
      "verification": {
        "method": "Browser inspection and relevant tests",
        "expected_evidence": "Observed profile details and actual test results"
      }
    }
  ],
  "tasks": [
    {
      "id": "TASK-001",
      "description": "Implement cat profile browsing",
      "requirement_ids": ["REQ-001"],
      "dependencies": []
    }
  ]
}
```

The example is illustrative. `created_at` is optional; if included, it must be a valid ISO-8601 timestamp. `plan_id` is a unique, stable identifier that must be unique **across the whole project** (not just within one plan folder), because the executor uses it to match manifests to `execution-state.json` files. Use a descriptive, collision-resistant slug such as `add-user-auth-2026-11` rather than a generic name like `plan-1`. `task_type` is an open string, not a closed list: examples include software, research, design, content, data, automation, and mixed.

### Required manifest fields

- `schema_version`: integer `1`.
- `plan_id`, `title`, `task_type`, `objective`: non-empty strings.
- `scope`: object with `in_scope` and `out_of_scope` arrays of non-empty strings; `in_scope` must contain at least one item.
- `assumptions`: array of strings (may be empty).
- `documents`: non-empty array of safe, relative file paths; must include `PLAN.md`.
- `requirements`: non-empty array. Each record contains `id` matching `REQ-[A-Z0-9][A-Z0-9_-]*`, `description`, `priority` (`must`, `should`, or `could`), a non-empty `acceptance_criteria` array, a `dependencies` array, and `verification.method` plus `verification.expected_evidence` as non-empty strings.
- `tasks`: non-empty array. Each record contains `id` matching `TASK-[A-Z0-9][A-Z0-9_-]*`, `description`, `requirement_ids` array, and `dependencies` array.

All IDs are unique within their collection. Requirement dependencies point to requirement IDs; task dependencies point to task IDs; task `requirement_ids` point to requirement IDs. Dependencies must be acyclic. A task's `requirement_ids` may be empty for supporting work that doesn't directly implement a single requirement, but should usually be mapped.

Priorities communicate importance; they do not by themselves make unfinished in-scope requirements count as complete. Before implementation, explicitly revise the scope/plan if the user authorizes dropping a requirement. Never quietly skip it.

## Execution state format

The executor creates `execution-state.json` beside `manifest.json`, not inside the manifest. Planning docs stay unchanged during ordinary execution.

```json
{
  "schema_version": 1,
  "plan_id": "cat-website",
  "updated_at": "2026-11-30T06:00:00Z",
  "requirements": [
    {
      "id": "REQ-001",
      "status": "verified",
      "evidence": [
        {
          "kind": "test",
          "description": "Ran the relevant test",
          "result": "passed: exit code 0",
          "source": "command: python -m unittest -v",
          "verified_at": "2026-11-30T06:00:00Z"
        }
      ]
    }
  ],
  "tasks": [
    {
      "id": "TASK-001",
      "status": "verified",
      "attempts": 1,
      "evidence": [
        {
          "kind": "test",
          "description": "Ran the relevant test",
          "result": "passed: exit code 0",
          "source": "command: python -m unittest -v",
          "verified_at": "2026-11-30T06:00:00Z"
        }
      ],
      "last_action": "Ran and inspected the relevant test",
      "next_action": null
    }
  ],
  "claimed_complete": true,
  "summary": "All scoped requirements verified with evidence."
}
```

The examples above do not grant the right to claim completion; they show the record shape only. The actual evidence must be observed and recorded by the agent.

### State rules

- `schema_version` is integer `1`; `plan_id` must match the manifest; `updated_at` is a valid ISO-8601 timestamp.
- The `requirements` and `tasks` arrays must contain exactly one state record for every corresponding manifest ID, with no duplicates or unknown IDs.
- Status values: `not_started`, `in_progress`, `verified`, `blocked`, `not_verified`, `deferred`.
- `attempts` is a non-negative integer, not a boolean.
- Each evidence item must contain non-empty `description`, `result`, and `source` strings. `kind` and `verified_at` are recommended; if provided, `verified_at` must be a valid ISO-8601 timestamp.
- A `verified` record must have at least one complete evidence item. A `blocked` record must include a non-empty `blocker` explanation.
- `claimed_complete` is boolean. If true, every manifest requirement and task must be `verified` with evidence. The validator checks the structure of this claim, not the truth of the underlying evidence.
- Incomplete, blocked, deferred, or unverified work means `claimed_complete` must be false.

## Exit codes

Both validators use `0` for valid input, `1` for input validation findings, and `2` for invocation, I/O, or operational errors. They are read-only; they do not fix, write, reformat, or delete files.
