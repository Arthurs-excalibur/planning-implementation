import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FIXTURE = ROOT / "tests" / "fixtures" / "valid-plan"
sys.path.insert(0, str(SCRIPTS))
from validate_completion import validate_completion  # noqa: E402


class ValidateCompletionTests(unittest.TestCase):
    def _temp_plan(self, base: Path):
        plan = base / "plan"
        plan.mkdir()
        for name in ("manifest.json", "PLAN.md", "RESEARCH_PLAN.md", "execution-state.json"):
            (plan / name).write_bytes((FIXTURE / name).read_bytes())
        return plan

    def _rewrite_state(self, plan: Path, mutate):
        path = plan / "execution-state.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        mutate(data)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def test_valid_fixture_passes(self):
        report = validate_completion(FIXTURE, FIXTURE / "execution-state.json")
        self.assertTrue(report.ok, report.errors)

    def test_missing_requirement_state_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["requirements"].pop())
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("missing record" in error for error in report.errors))

    def test_verified_without_evidence_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["requirements"][0].update(evidence=[]))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("verified but has no evidence" in error for error in report.errors))

    def test_claimed_complete_with_incomplete_requirement_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["requirements"][0].update(status="not_verified", evidence=[]))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("claimed_complete is true" in error for error in report.errors))

    def test_blocked_without_explanation_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["tasks"][0].update(status="blocked", blocker=""))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("blocked but has no" in error for error in report.errors))

    def test_malformed_status_type_fails_without_crashing(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["requirements"][0].update(status=[]))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("status must be one of" in error for error in report.errors))

    def test_float_schema_version_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d.update(schema_version=1.0))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("schema_version must be integer 1" in error for error in report.errors))

    def test_boolean_attempt_count_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["tasks"][0].update(attempts=True))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("attempts must be a non-negative integer" in error for error in report.errors))

    def test_wrong_plan_id_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d.update(plan_id="some-other-plan"))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("plan_id must match" in error for error in report.errors))

    def test_missing_evidence_source_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            def mutate(data):
                data["requirements"][0]["evidence"][0].pop("source")
            self._rewrite_state(plan, mutate)
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("evidence[0].source" in error for error in report.errors))

    def test_null_json_root_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            (plan / "execution-state.json").write_text("null", encoding="utf-8")
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertFalse(report.ok)
            self.assertTrue(any("root must be a JSON object" in error for error in report.errors))

        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            (plan / "manifest.json").write_text("null", encoding="utf-8")
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertFalse(report.ok)
            self.assertTrue(any("root must be a JSON object" in error for error in report.errors))

    def test_missing_or_invalid_checkpoint_fields_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["tasks"][0].pop("last_action"))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("must contain field 'last_action'" in error for error in report.errors))

        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["tasks"][0].update(last_action=""))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("last_action must be a non-empty string or null" in error for error in report.errors))

        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d["tasks"][0].pop("next_action"))
            report = validate_completion(plan, plan / "execution-state.json")
            self.assertTrue(any("must contain field 'next_action'" in error for error in report.errors))

    def test_cli_exit_codes(self):
        valid = subprocess.run([sys.executable, str(SCRIPTS / "validate_completion.py"), str(FIXTURE)], capture_output=True, text=True)
        self.assertEqual(valid.returncode, 0, valid.stderr)
        with tempfile.TemporaryDirectory() as temp:
            plan = self._temp_plan(Path(temp))
            self._rewrite_state(plan, lambda d: d.update(claimed_complete="yes"))
            invalid = subprocess.run([sys.executable, str(SCRIPTS / "validate_completion.py"), str(plan)], capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 1)
        missing = subprocess.run([sys.executable, str(SCRIPTS / "validate_completion.py"), str(FIXTURE), "--state", str(FIXTURE / "no-state.json")], capture_output=True, text=True)
        self.assertEqual(missing.returncode, 2)


if __name__ == "__main__":
    unittest.main()
