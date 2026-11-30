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
from validate_docs import validate_plan  # noqa: E402


class ValidateDocsTests(unittest.TestCase):
    def _copy_fixture(self, base: Path) -> Path:
        destination = base / "plan"
        destination.mkdir()
        for path in FIXTURE.iterdir():
            if path.is_file() and path.name != "execution-state.json":
                (destination / path.name).write_bytes(path.read_bytes())
        return destination

    def _rewrite(self, plan: Path, mutate):
        manifest_path = plan / "manifest.json"
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        mutate(data)
        manifest_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def test_valid_fixture_passes(self):
        report = validate_plan(FIXTURE)
        self.assertTrue(report.ok, report.errors)

    def test_invalid_fixture_fails(self):
        report = validate_plan(ROOT / "tests" / "fixtures" / "invalid-plan")
        self.assertFalse(report.ok)

    def test_duplicate_requirement_id_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._copy_fixture(Path(temp))
            self._rewrite(plan, lambda d: d["requirements"].append(dict(d["requirements"][0])))
            report = validate_plan(plan)
            self.assertTrue(any("duplicate id" in error for error in report.errors))

    def test_missing_document_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._copy_fixture(Path(temp))
            self._rewrite(plan, lambda d: d["documents"].append("MISSING.md"))
            report = validate_plan(plan)
            self.assertTrue(any("referenced document does not exist" in error for error in report.errors))

    def test_path_traversal_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._copy_fixture(Path(temp))
            self._rewrite(plan, lambda d: d["documents"].append("../outside.md"))
            report = validate_plan(plan)
            self.assertTrue(any("unsafe document path" in error for error in report.errors))

    def test_float_schema_version_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._copy_fixture(Path(temp))
            self._rewrite(plan, lambda d: d.update(schema_version=1.0))
            report = validate_plan(plan)
            self.assertTrue(any("schema_version must be integer 1" in error for error in report.errors))

    def test_malformed_priority_type_fails_without_crashing(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._copy_fixture(Path(temp))
            self._rewrite(plan, lambda d: d["requirements"][0].update(priority=[]))
            report = validate_plan(plan)
            self.assertTrue(any("priority must be one of" in error for error in report.errors))

    def test_windows_style_path_fails_on_any_platform(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._copy_fixture(Path(temp))
            self._rewrite(plan, lambda d: d["documents"].append(r"..\outside.md"))
            report = validate_plan(plan)
            self.assertTrue(any("unsafe document path" in error for error in report.errors))

    def test_task_dependency_cycle_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._copy_fixture(Path(temp))
            def mutate(data):
                data["tasks"][0]["dependencies"] = ["TASK-002"]
            self._rewrite(plan, mutate)
            report = validate_plan(plan)
            self.assertTrue(any("cycle" in error for error in report.errors))

    def test_unknown_requirement_reference_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = self._copy_fixture(Path(temp))
            self._rewrite(plan, lambda d: d["tasks"][0].update(requirement_ids=["REQ-999"]))
            report = validate_plan(plan)
            self.assertTrue(any("unknown ID 'REQ-999'" in error for error in report.errors))

    def test_cli_exit_codes_valid_invalid_and_missing(self):
        valid = subprocess.run([sys.executable, str(SCRIPTS / "validate_docs.py"), str(FIXTURE)], capture_output=True, text=True)
        self.assertEqual(valid.returncode, 0, valid.stderr)
        invalid = subprocess.run([sys.executable, str(SCRIPTS / "validate_docs.py"), str(ROOT / "tests/fixtures/invalid-plan")], capture_output=True, text=True)
        self.assertEqual(invalid.returncode, 1)
        missing = subprocess.run([sys.executable, str(SCRIPTS / "validate_docs.py"), str(ROOT / "does-not-exist")], capture_output=True, text=True)
        self.assertEqual(missing.returncode, 2)


if __name__ == "__main__":
    unittest.main()
