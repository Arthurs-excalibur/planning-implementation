#!/usr/bin/env python3
"""Read-only validator for a planning-implementation manifest and plan folder.

Exit codes: 0 = valid, 1 = validation findings, 2 = invocation/I/O error.
Uses only the Python standard library.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PLAN_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$")
REQ_ID_RE = re.compile(r"^REQ-[A-Z0-9][A-Z0-9_-]*$")
TASK_ID_RE = re.compile(r"^TASK-[A-Z0-9][A-Z0-9_-]*$")
PRIORITIES = {"must", "should", "could"}
EXIT_VALID = 0
EXIT_INVALID = 1
EXIT_OPERATIONAL = 2


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.operational_error: bool = False

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    @property
    def ok(self) -> bool:
        return not self.errors


def _nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _string_array(value: Any, *, allow_empty: bool = True) -> bool:
    return (
        isinstance(value, list)
        and (allow_empty or bool(value))
        and all(_nonempty_string(item) for item in value)
    )


def _unique_ids(records: list[Any], field: str, pattern: re.Pattern[str], label: str, report: Report) -> set[str]:
    found: set[str] = set()
    for index, record in enumerate(records):
        location = f"{label}[{index}]"
        if not isinstance(record, dict):
            report.error(f"{location} must be an object")
            continue
        value = record.get(field)
        if not isinstance(value, str) or not pattern.fullmatch(value):
            report.error(f"{location}.{field} must match {pattern.pattern!r}")
            continue
        if value in found:
            report.error(f"duplicate {field}: {value}")
        found.add(value)
    return found


def _check_acyclic(records: list[Any], id_field: str, id_set: set[str], report: Report, label: str) -> None:
    graph: dict[str, list[str]] = {}
    for record in records:
        if not isinstance(record, dict):
            continue
        node = record.get(id_field)
        dependencies = record.get("dependencies", [])
        if isinstance(node, str):
            graph[node] = [d for d in dependencies if isinstance(d, str)] if isinstance(dependencies, list) else []

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            report.error(f"{label} dependencies contain a cycle involving {node}")
            return
        if node in visited:
            return
        visiting.add(node)
        for dependency in graph.get(node, []):
            if dependency in id_set:
                visit(dependency)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        if node not in visited:
            visit(node)


def _resolve_manifest_target(target: Path) -> tuple[Path, Path]:
    """Return (manifest path, plan directory); raise OSError for missing target."""
    if not target.exists():
        raise OSError(f"target does not exist: {target}")
    if target.is_dir():
        manifest_path = target / "manifest.json"
        plan_dir = target
    else:
        manifest_path = target
        plan_dir = target.parent
    if not manifest_path.is_file():
        raise OSError(f"manifest file not found: {manifest_path}")
    return manifest_path, plan_dir


def _safe_document_path(plan_dir: Path, value: str, report: Report) -> Path | None:
    relative = Path(value)
    if relative.is_absolute() or not value.strip() or ".." in relative.parts or "\\" in value or ":" in value:
        report.error(f"unsafe document path: {value!r}; paths must be relative and stay within the plan folder")
        return None
    try:
        root_resolved = plan_dir.resolve()
        candidate = (plan_dir / relative).resolve()
        if not candidate.is_relative_to(root_resolved):
            report.error(f"document path escapes the plan folder (possibly via symlink): {value!r}")
            return None
    except OSError as exc:
        report.error(f"cannot resolve document path {value!r}: {exc}")
        return None
    return candidate


def validate_manifest_data(data: Any, plan_dir: Path, report: Report) -> None:
    if not isinstance(data, dict):
        report.error("manifest root must be a JSON object")
        return

    schema_version = data.get("schema_version")
    if not isinstance(schema_version, int) or isinstance(schema_version, bool) or schema_version != 1:
        report.error("schema_version must be integer 1")
    for field in ("plan_id", "title", "task_type", "objective"):
        if not _nonempty_string(data.get(field)):
            report.error(f"{field} must be a non-empty string")
    plan_id = data.get("plan_id")
    if isinstance(plan_id, str) and not PLAN_ID_RE.fullmatch(plan_id):
        report.error("plan_id may contain only letters, numbers, underscores, and hyphens, and must start with a letter or number")
    # NOTE: plan_id uniqueness is validated only within a single manifest.
    # Cross-project uniqueness (required so the executor can safely match
    # execution-state.json files to their manifest) is a user responsibility
    # enforced by convention, not by this validator.

    created_at = data.get("created_at")
    if created_at is not None:
        if not _nonempty_string(created_at):
            report.error("created_at must be an ISO-8601 timestamp when provided")
        else:
            from datetime import datetime
            try:
                datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            except ValueError:
                report.error("created_at must be a valid ISO-8601 timestamp")

    scope = data.get("scope")
    if not isinstance(scope, dict):
        report.error("scope must be an object containing in_scope and out_of_scope")
    else:
        if not _string_array(scope.get("in_scope"), allow_empty=False):
            report.error("scope.in_scope must be a non-empty array of non-empty strings")
        if not _string_array(scope.get("out_of_scope")):
            report.error("scope.out_of_scope must be an array of non-empty strings (it may be empty)")

    if not _string_array(data.get("assumptions")):
        report.error("assumptions must be an array of non-empty strings (it may be empty)")

    documents = data.get("documents")
    if not _string_array(documents, allow_empty=False):
        report.error("documents must be a non-empty array of relative document paths")
        documents = []
    elif len(documents) != len(set(documents)):
        report.error("documents contains duplicate paths")

    if "PLAN.md" not in documents:
        report.error("documents must include PLAN.md")

    for document in documents:
        if not isinstance(document, str):
            continue
        candidate = _safe_document_path(plan_dir, document, report)
        if candidate is not None and not candidate.is_file():
            report.error(f"referenced document does not exist: {document}")

    requirements = data.get("requirements")
    if not isinstance(requirements, list) or not requirements:
        report.error("requirements must be a non-empty array")
        requirements = []

    requirement_ids = _unique_ids(requirements, "id", REQ_ID_RE, "requirements", report)
    for index, item in enumerate(requirements):
        if not isinstance(item, dict):
            continue
        label = f"requirements[{index}]"
        if not _nonempty_string(item.get("description")):
            report.error(f"{label}.description must be a non-empty string")
        priority = item.get("priority")
        if not isinstance(priority, str) or priority not in PRIORITIES:
            report.error(f"{label}.priority must be one of: {', '.join(sorted(PRIORITIES))}")
        if not _string_array(item.get("acceptance_criteria"), allow_empty=False):
            report.error(f"{label}.acceptance_criteria must be a non-empty array of non-empty strings")
        dependencies = item.get("dependencies")
        if not _string_array(dependencies):
            report.error(f"{label}.dependencies must be an array of requirement IDs")
        else:
            for dep in dependencies:
                if dep not in requirement_ids:
                    report.error(f"{label}.dependencies references unknown requirement ID {dep!r}")
        verification = item.get("verification")
        if not isinstance(verification, dict):
            report.error(f"{label}.verification must be an object")
        else:
            for field in ("method", "expected_evidence"):
                if not _nonempty_string(verification.get(field)):
                    report.error(f"{label}.verification.{field} must be a non-empty string")
    _check_acyclic(requirements, "id", requirement_ids, report, "requirement")

    tasks = data.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        report.error("tasks must be a non-empty array")
        tasks = []
    task_ids = _unique_ids(tasks, "id", TASK_ID_RE, "tasks", report)
    for index, item in enumerate(tasks):
        if not isinstance(item, dict):
            continue
        label = f"tasks[{index}]"
        if not _nonempty_string(item.get("description")):
            report.error(f"{label}.description must be a non-empty string")
        for field, allowed in (("dependencies", task_ids), ("requirement_ids", requirement_ids)):
            value = item.get(field)
            if not _string_array(value):
                report.error(f"{label}.{field} must be an array of IDs")
                continue
            for reference in value:
                if reference not in allowed:
                    report.error(f"{label}.{field} references unknown ID {reference!r}")
    _check_acyclic(tasks, "id", task_ids, report, "task")

    # Verify requirement-to-task coverage:
    # Every requirement should be covered by at least one task.
    # If a must-have requirement has no mapped task, report an error.
    # For should/could requirements, report a warning if unmapped.
    covered_requirement_ids: set[str] = set()
    for task in tasks:
        if isinstance(task, dict):
            req_ids = task.get("requirement_ids", [])
            if isinstance(req_ids, list):
                for rid in req_ids:
                    if isinstance(rid, str):
                        covered_requirement_ids.add(rid)

    for item in requirements:
        if isinstance(item, dict):
            rid = item.get("id")
            priority = item.get("priority")
            if isinstance(rid, str) and rid not in covered_requirement_ids:
                if priority == "must":
                    report.error(f"requirement {rid} ('must' priority) is not mapped to any task")
                else:
                    report.warning(f"requirement {rid} ('{priority}' priority) is not mapped to any task")


def validate_plan(target: Path) -> Report:
    report = Report()
    try:
        manifest_path, plan_dir = _resolve_manifest_target(target)
    except OSError as exc:
        report.error(str(exc))
        report.operational_error = True
        return report

    plan_md = plan_dir / "PLAN.md"
    if not plan_md.is_file():
        report.error("required file not found: PLAN.md")
    else:
        try:
            if not plan_md.read_text(encoding="utf-8").strip():
                report.error("PLAN.md must not be empty")
        except (OSError, UnicodeError) as exc:
            report.error(f"cannot read PLAN.md as UTF-8: {exc}")

    try:
        raw = manifest_path.read_text(encoding="utf-8")
    except OSError as exc:
        report.error(f"cannot read manifest: {exc}")
        report.operational_error = True
        return report
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        report.error(f"manifest is not valid JSON (line {exc.lineno}, column {exc.colno}): {exc.msg}")
        return report
    validate_manifest_data(data, plan_dir, report)
    return report


def _print_report(report: Report) -> None:
    for warning in report.warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    for error in report.errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if report.ok:
        print("VALID: documentation manifest and referenced files satisfy schema version 1")
    else:
        print(f"INVALID: {len(report.errors)} validation finding(s)", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="plan directory or path to manifest.json")
    args = parser.parse_args(argv)
    report = validate_plan(Path(args.target))
    _print_report(report)
    if getattr(report, "operational_error", False):
        return EXIT_OPERATIONAL
    return EXIT_VALID if report.ok else EXIT_INVALID


if __name__ == "__main__":
    raise SystemExit(main())
