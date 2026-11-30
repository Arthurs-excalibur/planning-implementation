#!/usr/bin/env python3
"""Read-only validator for execution-state records against a plan manifest.

Exit codes: 0 = structurally valid, 1 = validation findings, 2 = invocation/I/O error.
This validates recorded evidence structure, not the truth of the evidence itself.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

# Ensure the scripts/ directory is on sys.path so this script can import
# validate_docs regardless of the working directory the caller uses.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from validate_docs import EXIT_INVALID, EXIT_OPERATIONAL, EXIT_VALID, Report, _resolve_manifest_target, _nonempty_string, validate_manifest_data

STATUSES = {"not_started", "in_progress", "verified", "blocked", "not_verified", "deferred"}


def _valid_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def _load_json(path: Path, label: str, report: Report) -> Any:
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        report.error(f"cannot read {label} {path}: {exc}")
        report.operational_error = True
        return None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        report.error(f"{label} is not valid JSON (line {exc.lineno}, column {exc.colno}): {exc.msg}")
        return None
    if not isinstance(data, dict):
        report.error(f"{label} root must be a JSON object")
        return None
    return data


def _records_by_id(value: Any, field: str, label: str, report: Report) -> dict[str, dict[str, Any]]:
    if not isinstance(value, list):
        report.error(f"{label} must be an array")
        return {}
    result: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            report.error(f"{label}[{index}] must be an object")
            continue
        identifier = item.get("id")
        if not _nonempty_string(identifier):
            report.error(f"{label}[{index}].id must be a non-empty string")
            continue
        if identifier in result:
            report.error(f"duplicate ID in {label}: {identifier}")
        result[identifier] = item
    return result


def _validate_evidence(value: Any, label: str, report: Report) -> None:
    if not isinstance(value, list):
        report.error(f"{label}.evidence must be an array")
        return
    for index, evidence in enumerate(value):
        item_label = f"{label}.evidence[{index}]"
        if not isinstance(evidence, dict):
            report.error(f"{item_label} must be an object")
            continue
        for field in ("description", "result", "source"):
            if not _nonempty_string(evidence.get(field)):
                report.error(f"{item_label}.{field} must be a non-empty string")
        if "verified_at" in evidence and not _valid_timestamp(evidence.get("verified_at")):
            report.error(f"{item_label}.verified_at must be a valid ISO-8601 timestamp when provided")


def _validate_records(
    state_records: dict[str, dict[str, Any]],
    expected_ids: set[str],
    label: str,
    report: Report,
) -> None:
    for missing in sorted(expected_ids - set(state_records)):
        report.error(f"{label} state is missing record for {missing}")
    for extra in sorted(set(state_records) - expected_ids):
        report.error(f"{label} state references unknown ID {extra}")
    for identifier, record in state_records.items():
        entry_label = f"{label}[{identifier}]"
        status = record.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            report.error(f"{entry_label}.status must be one of: {', '.join(sorted(STATUSES))}")
        evidence = record.get("evidence")
        _validate_evidence(evidence, entry_label, report)
        if status == "verified" and (not isinstance(evidence, list) or not evidence):
            report.error(f"{entry_label} is verified but has no evidence")
        if status == "blocked" and not _nonempty_string(record.get("blocker")):
            report.error(f"{entry_label} is blocked but has no non-empty blocker explanation")


def validate_completion(manifest_path: Path, state_path: Path) -> Report:
    report = Report()
    try:
        resolved_manifest, plan_dir = _resolve_manifest_target(manifest_path)
    except OSError as exc:
        report.error(str(exc))
        report.operational_error = True
        return report

    manifest = _load_json(resolved_manifest, "manifest", report)
    if manifest is None:
        return report
    # Reuse the same manifest contract so the state cannot validate against an invalid plan.
    validate_manifest_data(manifest, plan_dir, report)
    if report.errors:
        report.error("execution state cannot be validated against an invalid manifest")
        return report

    state = _load_json(state_path, "execution state", report)
    if state is None:
        return report
    if not isinstance(state, dict):
        report.error("execution state root must be a JSON object")
        return report

    schema_version = state.get("schema_version")
    if not isinstance(schema_version, int) or isinstance(schema_version, bool) or schema_version != 1:
        report.error("execution state schema_version must be integer 1")
    if state.get("plan_id") != manifest.get("plan_id"):
        report.error("execution state plan_id must match the manifest plan_id")
    if not _valid_timestamp(state.get("updated_at")):
        report.error("execution state updated_at must be a valid ISO-8601 timestamp")
    if not isinstance(state.get("claimed_complete"), bool):
        report.error("claimed_complete must be a boolean")
    if not _nonempty_string(state.get("summary")):
        report.error("summary must be a non-empty string")

    req_state = _records_by_id(state.get("requirements"), "id", "requirements", report)
    task_state = _records_by_id(state.get("tasks"), "id", "tasks", report)
    req_manifest_ids = {item["id"] for item in manifest["requirements"] if isinstance(item, dict) and isinstance(item.get("id"), str)}
    task_manifest_ids = {item["id"] for item in manifest["tasks"] if isinstance(item, dict) and isinstance(item.get("id"), str)}
    _validate_records(req_state, req_manifest_ids, "requirements", report)
    _validate_records(task_state, task_manifest_ids, "tasks", report)

    for identifier, record in task_state.items():
        entry_label = f"tasks[{identifier}]"
        attempts = record.get("attempts")
        if isinstance(attempts, bool) or not isinstance(attempts, int) or attempts < 0:
            report.error(f"{entry_label}.attempts must be a non-negative integer")

        if "last_action" not in record:
            report.error(f"{entry_label} must contain field 'last_action'")
        else:
            last_action = record.get("last_action")
            if last_action is not None and not _nonempty_string(last_action):
                report.error(f"{entry_label}.last_action must be a non-empty string or null")

        if "next_action" not in record:
            report.error(f"{entry_label} must contain field 'next_action'")
        else:
            next_action = record.get("next_action")
            if next_action is not None and not _nonempty_string(next_action):
                report.error(f"{entry_label}.next_action must be a non-empty string or null")

    if state.get("claimed_complete") is True:
        incomplete_reqs = sorted(identifier for identifier in req_manifest_ids if req_state.get(identifier, {}).get("status") != "verified")
        incomplete_tasks = sorted(identifier for identifier in task_manifest_ids if task_state.get(identifier, {}).get("status") != "verified")
        if incomplete_reqs:
            report.error("claimed_complete is true but requirements are not all verified: " + ", ".join(incomplete_reqs))
        if incomplete_tasks:
            report.error("claimed_complete is true but tasks are not all verified: " + ", ".join(incomplete_tasks))
        if report.errors:
            report.error("completion claim is not supported by the execution-state structure")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="plan directory or path to manifest.json")
    parser.add_argument("--state", help="execution-state JSON path (default: execution-state.json beside the manifest)")
    args = parser.parse_args(argv)
    target = Path(args.target)
    try:
        manifest_path, plan_dir = _resolve_manifest_target(target)
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_OPERATIONAL
    state_path = Path(args.state) if args.state else plan_dir / "execution-state.json"
    report = validate_completion(manifest_path, state_path)
    for warning in report.warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    for error in report.errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if report.ok:
        print("VALID: execution state is structurally consistent with the manifest")
    else:
        print(f"INVALID: {len(report.errors)} validation finding(s)", file=sys.stderr)
    if getattr(report, "operational_error", False):
        return EXIT_OPERATIONAL
    return EXIT_VALID if report.ok else EXIT_INVALID


if __name__ == "__main__":
    raise SystemExit(main())
