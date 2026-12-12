#!/usr/bin/env python3
"""Unit and governance tests for privacy_guard.py and update_progress.py."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import notify_telegram  # noqa: E402
import privacy_guard  # noqa: E402
import update_progress  # noqa: E402

REPO_ROOT = SCRIPT_DIR.parent
PROGRESS_PATH = REPO_ROOT / "static" / "data" / "progress.json"


class ProgressGovernanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base_doc = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
        self.now = datetime(2026, 12, 13, 10, 30, 0, tzinfo=timezone.utc)

    def test_baseline_progress_json_valid_and_no_unearned_completions(self) -> None:
        update_progress.validate_document(self.base_doc)
        statuses = {item["id"]: item["status"] for item in self.base_doc["items"]}
        self.assertEqual(statuses["module-01"], "Needs Review")
        self.assertEqual(statuses["module-02"], "In Progress")
        self.assertEqual(statuses["module-03"], "Not Started")
        self.assertEqual(statuses["hivebox-phase-1"], "Needs Review")
        self.assertEqual(statuses["hivebox-phase-2"], "Completed")
        self.assertEqual(statuses["hivebox-phase-3"], "Not Started")
        self.assertEqual(statuses["gate-r0"], "Not Started")
        self.assertEqual(self.base_doc["experience_summary"]["operational_experience_years"], 0)

    def test_privacy_guard_passes_on_clean_repo(self) -> None:
        violations = privacy_guard.run_all_checks(REPO_ROOT, PROGRESS_PATH)
        self.assertEqual(violations, [], f"Unexpected privacy violations: {violations}")

    def test_reject_unknown_item_id(self) -> None:
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="non-existent-module",
                status="In Progress",
                evidence_url="https://github.com/yossefbelal1/Hivebox",
                notes="Attempt invalid ID",
                confirm_completed=False,
                actor="tester",
                run_id="100",
                source="workflow_dispatch",
                now_utc=self.now,
            )

    def test_reject_invalid_status_transition_not_started_to_completed(self) -> None:
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="module-03",
                status="Completed",
                evidence_url="https://github.com/yossefbelal1/Hivebox/pull/99",
                notes="Skipping directly to Completed should fail",
                confirm_completed=True,
                actor="tester",
                run_id="101",
                source="workflow_dispatch",
                now_utc=self.now,
            )

    def test_reject_completed_without_explicit_confirmation(self) -> None:
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="module-02",
                status="Completed",
                evidence_url="https://github.com/yossefbelal1/Hivebox/pull/88",
                notes="Confirmed closure without flag",
                confirm_completed=False,
                actor="tester",
                run_id="102",
                source="workflow_dispatch",
                now_utc=self.now,
            )

    def test_reject_completed_without_evidence_url(self) -> None:
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="module-02",
                status="Completed",
                evidence_url="",
                notes="Confirmed without evidence URL",
                confirm_completed=True,
                actor="tester",
                run_id="103",
                source="workflow_dispatch",
                now_utc=self.now,
            )

    def test_reject_non_https_evidence_url(self) -> None:
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="module-02",
                status="In Progress",
                evidence_url="http://localhost:3000/test",
                notes="Localhost URL must be rejected",
                confirm_completed=False,
                actor="tester",
                run_id="104",
                source="workflow_dispatch",
                now_utc=self.now,
            )

    def test_reject_duplicate_noop_update(self) -> None:
        step1 = update_progress.apply_update(
            self.base_doc,
            item_id="hivebox-phase-3",
            status="In Progress",
            evidence_url="https://github.com/yossefbelal1/Hivebox/pull/30",
            notes="Started FastAPI REST implementation for /version and /temperature.",
            confirm_completed=False,
            actor="tester",
            run_id="105",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                step1,
                item_id="hivebox-phase-3",
                status="In Progress",
                evidence_url="https://github.com/yossefbelal1/Hivebox/pull/30",
                notes="Started FastAPI REST implementation for /version and /temperature.",
                confirm_completed=False,
                actor="tester",
                run_id="106",
                source="workflow_dispatch",
                now_utc=self.now,
            )

    def test_reject_private_or_secret_strings_in_notes(self) -> None:
        bad_token = "ghp_" + ("A" * 24)
        for bad_note in [
            "Synced from Youssef-Kamel-DevOps-Master-Profile.md",
            f"Leaked token {bad_token}",
            "Contact user@example.com for details",
            "Local file C:\\Users\\Example\\secret.txt",
        ]:
            with self.assertRaises(update_progress.ProgressValidationError):
                update_progress.apply_update(
                    self.base_doc,
                    item_id="module-02",
                    status="In Progress",
                    evidence_url="https://github.com/yossefbelal1/Hivebox",
                    notes=bad_note,
                    confirm_completed=False,
                    actor="tester",
                    run_id="107",
                    source="workflow_dispatch",
                    now_utc=self.now,
                )

    def test_valid_two_step_transition_preserves_history(self) -> None:
        initial_history_len = len(self.base_doc["history"])
        step1 = update_progress.apply_update(
            self.base_doc,
            item_id="gate-r0",
            status="In Progress",
            evidence_url="https://github.com/yossefbelal1/Hivebox/issues/40",
            notes="Gate R0 operational checks underway.",
            confirm_completed=False,
            actor="yossefbelal1",
            run_id="201",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        step2 = update_progress.apply_update(
            step1,
            item_id="gate-r0",
            status="Completed",
            evidence_url="https://github.com/yossefbelal1/Hivebox/pull/41",
            notes="Gate R0 verified: Python inspector, 8 Linux RCA logs, and HiveBox CLI documented.",
            confirm_completed=True,
            actor="yossefbelal1",
            run_id="202",
            source="workflow_dispatch",
            now_utc=datetime(2026, 12, 14, 9, 0, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(len(step2["history"]), initial_history_len + 2)
        self.assertEqual(step2["history"][0], self.base_doc["history"][0])
        gate_r0 = next(i for i in step2["items"] if i["id"] == "gate-r0")
        self.assertEqual(gate_r0["status"], "Completed")
        self.assertEqual(gate_r0["completion_date"], "2026-12-14")
        self.assertEqual(len(gate_r0["evidence_urls"]), 2)

    def test_privacy_guard_detects_forbidden_profile_file_in_temp_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "static" / "data").mkdir(parents=True)
            prog = root / "static" / "data" / "progress.json"
            prog.write_text(json.dumps(copy.deepcopy(self.base_doc)), encoding="utf-8")
            (root / "Youssef-Kamel-DevOps-Master-Profile.md").write_text("private", encoding="utf-8")
            violations = privacy_guard.run_all_checks(root, prog)
            self.assertTrue(any("Master-Profile" in v for v in violations))

    def test_cli_dry_run_does_not_mutate_file(self) -> None:
        import subprocess
        before = PROGRESS_PATH.read_text(encoding="utf-8")
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_DIR / "update_progress.py"),
                "--file",
                str(PROGRESS_PATH),
                "--update",
                "--item-id",
                "module-01",
                "--status",
                "In Progress",
                "--notes",
                "Dry-run verification of workflow_dispatch validation path.",
                "--confirm-completed",
                "false",
                "--dry-run",
                "true",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("[PROGRESS DRY-RUN OK]", proc.stdout)
        self.assertEqual(PROGRESS_PATH.read_text(encoding="utf-8"), before)

    def test_telegram_notification_formatting_and_secret_scrubbing(self) -> None:
        token = "123456789:ABCDEFabcdef_0123456789xyz"
        msg = notify_telegram.build_telegram_message(
            job_status="success",
            item_id="module-02",
            status="Completed",
            evidence_url=f"https://github.com/yossefbelal1/Hivebox/pull/1?t={token}",
            dry_run=False,
            workflow_url="https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/999",
            dashboard_url="https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev",
        )
        self.assertIn("[UPDATED]", msg)
        self.assertIn("module-02", msg)
        self.assertIn("https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev", msg)
        self.assertNotIn(token, msg)
        self.assertIn("[REDACTED]", msg)

        fail_msg = notify_telegram.build_telegram_message(
            job_status="failure",
            item_id="module-02",
            status="Completed",
            evidence_url="",
            dry_run=False,
            workflow_url="https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/1000",
            dashboard_url="https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev",
        )
        self.assertIn("[FAILED]", fail_msg)
        self.assertNotIn("Dashboard:", fail_msg)


if __name__ == "__main__":
    unittest.main(verbosity=2)
