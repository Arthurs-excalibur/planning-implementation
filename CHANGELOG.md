# Changelog

All notable changes to this project are documented in this file.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [1.0] – 2026-11-30

### Added
- `skills/plan/SKILL.md`: planning skill — classifies requests, investigates context, interviews adaptively, produces a validated plan package, and stops before implementation.
- `skills/implement/SKILL.md`: implementation skill — resolves and validates a plan, executes tasks with bounded retries, records evidence in a separate execution-state file, and reports completion honestly.
- `shared/documentation-contract.md`: canonical schema v1 contract for manifests and execution-state files, with worked examples.
- `shared/safety-boundaries.md`: shared safety and scope rules referenced by both skills.
- `shared/task-types.md`: task-type guidance table mapping work types to planning details and evidence examples.
- `scripts/validate_docs.py`: read-only validator for plan manifests and plan folders. Checks requirement-to-task mapping coverage. Exit codes: 0 valid, 1 invalid, 2 operational error.
- `scripts/validate_completion.py`: read-only validator for execution-state files against a manifest. Validates task checkpoint fields (`last_action`, `next_action`). Same exit-code contract.
- `.github/workflows/ci.yml`: multi-OS (Linux, macOS, Windows) and multi-version (Python 3.9–3.12) continuous integration pipeline.
- `tests/`: 27 unit tests covering both validators, including negative cases for null JSON roots, unmapped requirements, missing checkpoint fields, missing files, malformed structures, duplicate IDs, unknown references, dependency cycles, path traversal, absent evidence, and false completion claims.
- `tests/fixtures/`: valid and invalid plan fixtures for unit tests.
- `tests/scenarios/README.md`: 16 behavioral evaluation scenarios for real-agent trials, plus a trial record template.
- `tests/scenarios/RELEASE_STATUS.md`: build verification status log.

### Schema version
- Manifest and execution-state schema version: **1**.
- No breaking changes in this release (first release).

### Known limitations
- Real-agent behavioral trials on Antigravity and Hermes are pending (see `tests/scenarios/RELEASE_STATUS.md`).
- Cross-project `plan_id` uniqueness is enforced by convention, not by validators.
- Resumption fidelity depends on host agent context and tool limits.
