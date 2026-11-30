# Execution and evidence reference

## Evidence record shape

Each evidence item should be specific enough for a reviewer to understand what was observed:

```json
{
  "kind": "test",
  "description": "Run the targeted test suite",
  "result": "passed: 18 tests, exit code 0",
  "source": "command: python -m unittest tests.test_example -v",
  "verified_at": "2026-11-30T06:00:00Z"
}
```

This is an example only. Record the real command, source, output artifact, URL/citation, or observable state. Do not fabricate `verified_at`, a command, or results. Use UTC ISO-8601 timestamps when the environment can provide them.

## Completion vocabulary

- **verified:** acceptance criteria checked with evidence.
- **incomplete:** remaining work that is possible but not yet finished.
- **blocked:** progress requires an unavailable capability, prerequisite, authorization, or consequential user decision.
- **not verified:** output may exist, but sufficient proof is unavailable.
- **deferred:** explicitly postponed; not complete.

## Retry record

A useful failure record includes the attempted action, actual error/result, diagnosis, what changed in the next attempt, and the next action. Repeating the same command without new evidence is not meaningful recovery unless there is a clear transient-failure rationale.
