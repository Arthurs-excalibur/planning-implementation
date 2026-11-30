# Contributing

Thanks for your interest in improving this project.

## Ground rules

- **Keep validators read-only.** Neither `validate_docs.py` nor `validate_completion.py` should ever write, modify, or delete files. This is a hard invariant.
- **Preserve exit-code stability.** `0` = valid, `1` = validation findings, `2` = operational/I/O error. Tests and callers depend on these; never change them.
- **Don't break schema v1.** Existing manifests and execution-state files must continue to pass validation after your change. If you need a breaking change, increment `schema_version` and document it in `CHANGELOG.md`.
- **Run the tests before opening a PR.** From the repository root:
  ```bash
  python -m unittest discover -s tests -v
  ```
  All 22 tests must pass with no errors.
- **No third-party dependencies.** Both validators and all tests use only the Python standard library. Keep it that way.

## What's in scope

- Bug fixes in the validators.
- New validator checks that are backward-compatible (i.e. valid existing fixtures still pass).
- Improvements to skill instructions (`skills/plan/SKILL.md`, `skills/implement/SKILL.md`) that don't change the manifest or execution-state schema.
- New behavioral scenarios in `tests/scenarios/README.md`.
- Documentation fixes in `README.md`, `CHANGELOG.md`, or `shared/`.

## Adding or changing validator behavior

1. Add or update the relevant unit test in `tests/` first.
2. Update `tests/fixtures/` if the change affects what a valid or invalid fixture looks like.
3. Run all tests to confirm nothing regressed.
4. Update `shared/documentation-contract.md` if the schema changed.
5. Add an entry to `CHANGELOG.md`.

## Behavioral scenarios and trial records

Completed real-agent trial records should be saved to `tests/scenarios/trials/` as Markdown files named `scenario-<ID>-<platform>-<date>.md` (for example, `scenario-01-antigravity-2026-12-01.md`). Use the trial record template at the bottom of `tests/scenarios/README.md`. Update `tests/scenarios/RELEASE_STATUS.md` once a scenario set has been verified on a platform.

## Questions

Open an issue or discussion in the repository. Please include the platform, agent version, and a minimal reproduction when reporting a validator bug.
