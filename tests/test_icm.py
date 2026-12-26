from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import icm  # noqa: E402


class ICMTemplateTests(unittest.TestCase):
    def test_template_contract(self) -> None:
        self.assertEqual(icm.command_template_check(type("Args", (), {"root": str(ROOT)})()), 0)

    def test_stage_transition_rules(self) -> None:
        self.assertEqual(icm.next_stage("06-audit", "pass", None), "07-remediate")
        self.assertEqual(icm.next_stage("07-remediate", "complete", True), "06-audit")
        self.assertEqual(icm.next_stage("07-remediate", "complete", False), "08-verify")
        self.assertEqual(icm.next_stage("08-verify", "fail", None), "07-remediate")
        self.assertEqual(icm.next_stage("08-verify", "pass", None), "09-deliver")
        self.assertIsNone(icm.next_stage("09-deliver", "complete", None))

    def test_safe_path_rejects_traversal_and_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / ".icm/runs/demo/stages").mkdir(parents=True)
            self.assertRaises(icm.ICMError, icm.safe_run_file, root, "demo", ".icm/runs/demo/../../outside")
            (root / ".icm/runs/demo/stages/link.md").symlink_to(root / "outside.md")
            self.assertRaises(icm.ICMError, icm.safe_run_file, root, "demo", ".icm/runs/demo/stages/link.md")

    def test_full_lifecycle_with_reaudit_after_code_change(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            self._seed_repo(repo)
            self._git(repo, "init", "-b", "main")
            self._git(repo, "config", "user.name", "ICM Test")
            self._git(repo, "config", "user.email", "icm-test@example.invalid")
            self._git(repo, "add", ".")
            self._git(repo, "commit", "-m", "initial ICM baseline")

            self._run(repo, "init", "--run-id", "lifecycle-test", "--title", "Exercise the ICM lifecycle",
                      "--change-type", "bugfix", "--risk", "high", "--security-relevant", "yes",
                      "--actor-login", "requester", "--actor-kind", "human")
            self._git(repo, "add", ".icm/runs")
            self._git(repo, "commit", "-m", "initialize ICM run")

            # First pass: Stage 07 changes implementation and must return to Stage 06.
            self._complete_current(repo, actor="requester", actor_kind="human")
            self._complete_current(repo, actor="researcher", actor_kind="agent")
            self._complete_current(repo, actor="investigator", actor_kind="agent")
            self._complete_current(repo, actor="planner", actor_kind="human")
            self._complete_current(repo, actor="builder", actor_kind="agent")
            self._complete_current(repo, actor="auditor", actor_kind="human", extra=("--audit-outcome", "findings"))
            (repo / "src.txt").write_text("remediated implementation\n")
            self._git(repo, "add", "src.txt")
            self._git(repo, "commit", "-m", "implement remediation")
            self._complete_current(repo, actor="fixer", actor_kind="agent", extra=("--implementation-changed", "yes"))

            # Re-audit must use a human distinct from both implementation actors.
            self._complete_current(repo, actor="second-auditor", actor_kind="human", extra=("--audit-outcome", "pass"))
            self._complete_current(repo, actor="fixer", actor_kind="agent", extra=("--implementation-changed", "no"))
            self._complete_current(repo, actor="verifier", actor_kind="human", extra=("--result", "pass"))
            self._complete_current(repo, actor="owner", actor_kind="human")

            try:
                result = self._run(repo, "validate", "--run-id", "lifecycle-test")
            except subprocess.CalledProcessError as exc:
                self.fail(f"completed lifecycle failed validation: {exc.stderr or exc.stdout or exc}")
            self.assertIn("ready_for_integration", result.stdout)
            manifest = json.loads((repo / ".icm/runs/lifecycle-test/run.json").read_text())
            self.assertEqual(manifest["status"], "ready_for_integration")
            self.assertEqual(manifest["candidate_sha"], manifest["events"][-1]["candidate_sha"])
            self.assertEqual(manifest["events"][-1]["stage"], "09-deliver")
            self.assertEqual(sum(e["stage"] == "06-audit" for e in manifest["events"]), 2)

    def test_audit_rejects_any_declared_implementation_contributor(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            self._seed_repo(repo)
            self._git(repo, "init", "-b", "main")
            self._git(repo, "config", "user.name", "ICM Test")
            self._git(repo, "config", "user.email", "icm-test@example.invalid")
            self._git(repo, "add", ".")
            self._git(repo, "commit", "-m", "initial ICM baseline")
            self._run(repo, "init", "--run-id", "contributors-test", "--title", "Check all implementers", "--actor-login", "requester")
            self._git(repo, "add", ".icm/runs")
            self._git(repo, "commit", "-m", "initialize run")
            for actor in ("requester", "researcher", "investigator", "planner"):
                self._complete_current(repo, actor=actor, actor_kind="agent", run_id="contributors-test")
            self._complete_current(
                repo, actor="builder", actor_kind="agent", run_id="contributors-test",
                extra=("--implementation-contributor", "second-builder"),
            )
            report = json.loads((repo / ".icm/runs/contributors-test/run.json").read_text())
            implementation_event = next(event for event in report["events"] if event["stage"] == "05-implement")
            self.assertEqual(implementation_event["implementation_contributors"], ["builder", "second-builder"])
            with self.assertRaises(subprocess.CalledProcessError):
                self._complete_current(
                    repo, actor="second-builder", actor_kind="human", run_id="contributors-test",
                    extra=("--audit-outcome", "pass"),
                )

    def test_audit_rejects_implementer_and_candidate_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            self._seed_repo(repo)
            self._git(repo, "init", "-b", "main")
            self._git(repo, "config", "user.name", "ICM Test")
            self._git(repo, "config", "user.email", "icm-test@example.invalid")
            self._git(repo, "add", ".")
            self._git(repo, "commit", "-m", "initial ICM baseline")
            self._run(repo, "init", "--run-id", "drift-test", "--title", "Check candidate drift", "--actor-login", "builder")
            self._git(repo, "add", ".icm/runs")
            self._git(repo, "commit", "-m", "initialize run")
            for actor in ("requester", "researcher", "investigator", "planner", "builder"):
                self._complete_current(repo, actor=actor, actor_kind="agent", run_id="drift-test")
            # The report decision must match the CLI, and the implementer cannot self-audit.
            report = self._current_report(repo)
            self._fill_report(report, decision="findings")
            self._git(repo, "add", ".icm/runs")
            self._git(repo, "commit", "-m", "prepare audit evidence")
            with self.assertRaises(subprocess.CalledProcessError):
                self._run(repo, "complete", "--run-id", "drift-test", "--actor-login", "builder",
                          "--actor-kind", "human", "--audit-outcome", "pass")
            self._fill_report(report, decision="pass")
            self._git(repo, "add", ".icm/runs")
            self._git(repo, "commit", "-m", "correct audit decision")
            with self.assertRaises(subprocess.CalledProcessError):
                self._run(repo, "complete", "--run-id", "drift-test", "--actor-login", "builder",
                          "--actor-kind", "human", "--audit-outcome", "pass")
            # Add a non-ICM path after the candidate. A different reviewer must still be blocked by drift.
            (repo / "src.txt").write_text("candidate changed after implementation\n")
            self._git(repo, "add", "src.txt")
            self._git(repo, "commit", "-m", "unreviewed code drift")
            with self.assertRaises(subprocess.CalledProcessError):
                self._run(repo, "complete", "--run-id", "drift-test", "--actor-login", "auditor",
                          "--actor-kind", "human", "--audit-outcome", "pass")

    def test_untouched_template_report_cannot_be_completed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            self._seed_repo(repo)
            self._git(repo, "init", "-b", "main")
            self._git(repo, "config", "user.name", "ICM Test")
            self._git(repo, "config", "user.email", "icm-test@example.invalid")
            self._git(repo, "add", ".")
            self._git(repo, "commit", "-m", "initial ICM baseline")
            self._run(repo, "init", "--run-id", "placeholder-test", "--title", "Reject placeholders", "--actor-login", "tester")
            self._git(repo, "add", ".icm/runs")
            self._git(repo, "commit", "-m", "initialize run")
            with self.assertRaises(subprocess.CalledProcessError):
                self._run(repo, "complete", "--run-id", "placeholder-test", "--actor-login", "tester")

    def _seed_repo(self, destination: Path) -> None:
        for relative in (".icm/config.toml", "scripts/icm.py", "templates/stages"):
            source = ROOT / relative
            target = destination / relative
            if source.is_dir():
                shutil.copytree(source, target)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        config_path = destination / ".icm/config.toml"
        config = config_path.read_text().replace("mode = true", "mode = false").replace('slug = "your-project"', 'slug = "test-project"')
        config_path.write_text(config)

    def _git(self, repo: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=repo, text=True, capture_output=True, check=False)
        if result.returncode != 0:
            raise AssertionError(result.stderr or result.stdout)
        return result.stdout

    def _run(self, repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(repo / "scripts/icm.py"), *args], cwd=repo,
                              text=True, capture_output=True, check=True, timeout=60)

    def _current_report(self, repo: Path) -> Path:
        manifest = json.loads((repo / ".icm/runs/drift-test/run.json").read_text())
        return repo / manifest["next_artifact"]

    def _fill_report(self, path: Path, *, decision: str | None = None) -> None:
        content = path.read_text()
        content = "\n".join(line for line in content.splitlines() if "<!-- TODO:" not in line)
        if path.name.startswith("06-audit"):
            content = content.replace("decision: pass|findings", f"decision: {decision or 'pass'}")
        elif path.name.startswith("07-remediate"):
            content = content.replace("implementation_changed: yes|no", f"implementation_changed: {decision or 'no'}")
        elif path.name.startswith("08-verify"):
            content = content.replace("result: pass|fail", f"result: {decision or 'pass'}")
        content += "\nEvidence: a reviewer inspected the exact code and recorded the outcome.\n"
        path.write_text(content)

    def _complete_current(self, repo: Path, *, actor: str, actor_kind: str, extra: tuple[str, ...] = (), run_id: str = "lifecycle-test") -> None:
        report = self._current_report_for(repo, run_id)
        decision = None
        if "--audit-outcome" in extra:
            decision = extra[extra.index("--audit-outcome") + 1]
        elif "--implementation-changed" in extra:
            decision = extra[extra.index("--implementation-changed") + 1]
        elif "--result" in extra:
            decision = extra[extra.index("--result") + 1]
        self._fill_report(report, decision=decision)
        self._git(repo, "add", ".icm/runs")
        self._git(repo, "commit", "-m", f"prepare {report.name}")
        args = ["complete", "--run-id", run_id, "--actor-login", actor, "--actor-kind", actor_kind]
        args.extend(extra)
        self._run(repo, *args)
        self._git(repo, "add", ".icm/runs")
        self._git(repo, "commit", "-m", f"record {report.name}")

    def _current_report_for(self, repo: Path, run_id: str) -> Path:
        manifest = json.loads((repo / f".icm/runs/{run_id}/run.json").read_text())
        return repo / manifest["next_artifact"]


if __name__ == "__main__":
    unittest.main()
