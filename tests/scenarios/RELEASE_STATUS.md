# Version 1 verification status

Date: 2026-11-30

## Automated checks performed in this build session

- [x] Python standard-library unit tests pass (`22` tests).
- [x] Valid plan fixture passes `validate_docs.py`.
- [x] Valid execution-state fixture passes `validate_completion.py`.
- [x] Python bytecode compilation passes for validators and unit tests.
- [x] Negative tests cover missing files, malformed structures/types, duplicate IDs, unknown references, dependency cycles, path traversal, absent evidence, false completion claims, and exit-code behavior.
- [x] Validators are implemented as read-only operations.

## Not yet verified

- [ ] Real-agent behavioral trials in Antigravity.
- [ ] Real-agent behavioral trials in Hermes.
- [ ] Installation/discovery behavior on either target platform.
- [ ] Full end-to-end execution of the documented scenario matrix against a live agent.

These items require access to the target agent environments. The scenario specifications are provided in `README.md` (this directory) so those trials can be executed and recorded later. Do not claim cross-platform compatibility or full release readiness until these checks are completed.
