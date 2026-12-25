from __future__ import annotations

import unittest
from pathlib import Path

from scripts.icm import (
    STAGE_IDS,
    STAGE_TERMINAL,
    load_toml,
    path_matches,
    valid_transition,
    validate_repository,
)

ROOT = Path(__file__).resolve().parents[1]


class ICMTemplateTests(unittest.TestCase):
    def test_template_defines_all_ten_stages_in_order(self) -> None:
        doc = load_toml(ROOT / ".icm" / "phases" / "phase-00.toml")
        self.assertEqual([row["id"] for row in doc["stages"]], STAGE_IDS)

    def test_fresh_template_is_structurally_valid(self) -> None:
        report = validate_repository(ROOT)
        self.assertTrue(report["passed"], report["errors"])
        self.assertEqual(report["current_stage"], "00")

    def test_terminal_stages_cannot_be_reopened(self) -> None:
        for terminal in STAGE_TERMINAL:
            self.assertFalse(valid_transition(terminal, "in_progress"))
            self.assertTrue(valid_transition(terminal, terminal))

    def test_forward_and_blocked_transitions(self) -> None:
        self.assertTrue(valid_transition("not_started", "in_progress"))
        self.assertTrue(valid_transition("in_progress", "complete"))
        self.assertTrue(valid_transition("blocked", "in_progress"))
        self.assertFalse(valid_transition("in_progress", "not_started"))

    def test_phase_must_be_started_before_completion(self) -> None:
        self.assertFalse(valid_transition("planned", "complete", phase=True))
        self.assertTrue(valid_transition("planned", "active", phase=True))

    def test_metadata_allowlist_is_narrow(self) -> None:
        self.assertTrue(path_matches(".icm/evidence/audit.toml", [".icm/**"]))
        self.assertFalse(path_matches("src/main.rs", [".icm/**"]))
        self.assertFalse(path_matches(".github/workflows/icm.yml", [".icm/**"]))

    def test_exception_state_is_distinct_from_completion(self) -> None:
        self.assertIn("accepted_with_exceptions", STAGE_TERMINAL)
        self.assertNotEqual("accepted_with_exceptions", "complete")


if __name__ == "__main__":
    unittest.main()
