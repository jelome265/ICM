from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import icm  # noqa: E402


class ICMPathHardeningTests(unittest.TestCase):
    def test_run_directory_rejects_symlinked_icm_parent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            outside = root / "outside"
            outside.mkdir()
            (root / ".icm").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(icm.ICMError):
                icm.run_directory(root, "demo")

    def test_run_directory_rejects_symlinked_runs_parent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / ".icm").mkdir()
            outside = root / "outside"
            outside.mkdir()
            (root / ".icm" / "runs").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(icm.ICMError):
                icm.run_directory(root, "demo")

    def test_safe_run_file_rejects_symlinked_stage_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = root / ".icm" / "runs" / "demo"
            run.mkdir(parents=True)
            outside = run / "other"
            outside.mkdir()
            (run / "stages").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(icm.ICMError):
                icm.safe_run_file(root, "demo", ".icm/runs/demo/stages/report.md")


class ICMManifestShapeTests(unittest.TestCase):
    def _git(self, root: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=root, text=True, capture_output=True, check=False)
        if result.returncode != 0:
            raise AssertionError(result.stderr or result.stdout)
        return result.stdout.strip()

    def test_malformed_event_after_delivery_does_not_crash_validation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._git(root, "init", "-b", "main")
            self._git(root, "config", "user.name", "ICM Test")
            self._git(root, "config", "user.email", "icm-test@example.invalid")
            run = root / ".icm" / "runs" / "damaged"
            artifact = run / "stages" / "09-deliver-01.md"
            artifact.parent.mkdir(parents=True)
            report = "\n".join(f"## {heading}" for heading in icm.REQUIRED_HEADINGS["09-deliver"]) + "\nEvidence recorded.\n"
            artifact.write_text(report, encoding="utf-8")
            self._git(root, "add", ".")
            self._git(root, "commit", "-m", "commit delivery artifact")
            revision = self._git(root, "rev-parse", "HEAD")
            relative = ".icm/runs/damaged/stages/09-deliver-01.md"
            event = {
                "sequence": 1,
                "stage": "09-deliver",
                "artifact": relative,
                "artifact_sha256": hashlib.sha256(report.encode("utf-8")).hexdigest(),
                "revision": revision,
                "actor": {"login": "reviewer", "kind": "human"},
                "completed_at": "2026-12-25T00:00:00Z",
                "candidate_sha": None,
            }
            manifest = {
                "schema_version": 1,
                "run_id": "damaged",
                "project_slug": "test-project",
                "base_sha": revision,
                "candidate_sha": None,
                "status": "ready_for_integration",
                "current_stage": None,
                "next_artifact": None,
                "events": [event, "malformed-event"],
            }
            (run / "run.json").write_text(json.dumps(manifest), encoding="utf-8")
            self._git(root, "add", ".")
            self._git(root, "commit", "-m", "write malformed manifest")
            with patch.object(icm, "STAGES", ("09-deliver",)):
                errors = icm.validate_manifest(root, "damaged", {"project": {"slug": "test-project"}})
            self.assertTrue(errors)
            self.assertTrue(any("event 1 is not an object" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
