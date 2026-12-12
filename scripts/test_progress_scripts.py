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

    def test_telegram_progress_dashboard_formatting_escaping_and_separation(self) -> None:
        token = "123456789:ABCDEFabcdef_0123456789xyz"
        # 1. Success -> Educational Progress Dashboard (HTML escaped, exact progress.json metrics)
        msg = notify_telegram.build_telegram_message(
            job_status="success",
            item_id="sec-2-1",
            status="In Progress",
            evidence_url=f"https://github.com/yossefbelal1/Hivebox/pull/1?t={token}",
            dry_run=False,
            workflow_url="https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/999",
            dashboard_url="https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev",
            progress_data=self.base_doc,
        )
        self.assertIn("<b>SRE Dev Progress Update</b>", msg)
        self.assertIn(
            "Module 2: Basics - DevOps Core -&gt; 2.1 Code - Python Fundamentals -&gt; Python DevOps Libraries (os, json, subprocess, requests, venv, pip) — Checkpoint &amp; Practical Recall Lab",
            msg,
        )
        # Strict official-Section math from static/data/progress.json (no fractional weights):
        self.assertIn("<b>25%</b> official sections (2/8, In Progress)", msg)
        self.assertIn("<b>25%</b> (2/8 sections)", msg)
        self.assertIn("<b>18%</b> (9/51 official sections)", msg)
        self.assertIn("M1: Needs Review (7/7 sections)", msg)
        self.assertIn("M2: In Progress (2/8 sections)", msg)
        self.assertIn("M7: Not Started (0/4 sections)", msg)
        self.assertIn("HiveBox Phase 2: Containerized CLI (v0.0.1)", msg)
        self.assertIn("<b>Next Recommended Step:</b>", msg)
        self.assertIn("not video completion alone", msg)
        self.assertIn('<a href="https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev">SRE Dev Dashboard</a>', msg)
        self.assertNotIn(token, msg)
        self.assertIn("[REDACTED]", msg)

        # 2. Dry-run preserves preview label without dropping dashboard structure
        dry_msg = notify_telegram.build_telegram_message(
            job_status="success",
            item_id="module-01",
            status="In Progress",
            evidence_url="",
            dry_run=True,
            workflow_url="https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/1001",
            dashboard_url="https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev",
            progress_data=self.base_doc,
        )
        self.assertIn("<b>[DRY RUN] SRE Dev Progress Update</b>", dry_msg)
        self.assertIn("Preview only (progress.json untouched)", dry_msg)

        # 3. HTML escaping of dynamic user/item strings
        unsafe_doc = copy.deepcopy(self.base_doc)
        unsafe_doc["experience_summary"]["learning_stage"] = "<script>alert(1)</script> & Stage"
        escaped_msg = notify_telegram.build_telegram_message(
            job_status="success",
            item_id="sec-2-1",
            status="In Progress",
            evidence_url="",
            dry_run=False,
            workflow_url="",
            dashboard_url="https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev",
            progress_data=unsafe_doc,
        )
        self.assertNotIn("<script>", escaped_msg)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt; &amp; Stage", escaped_msg)

        # 4. Missing/corrupt progress.json graceful handling (never invents percentages)
        missing_msg = notify_telegram.build_telegram_message(
            job_status="success",
            item_id="module-02",
            status="In Progress",
            evidence_url="",
            dry_run=False,
            workflow_url="https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/1002",
            dashboard_url="https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev",
            progress_data=None,
        )
        self.assertIn("percentages are omitted rather than guessed", missing_msg)
        self.assertNotIn("%</b>", missing_msg)

        # 5. Operational failure alert stays strictly separated from educational progress dashboard
        fail_msg = notify_telegram.build_telegram_message(
            job_status="failure",
            item_id="module-02<bad>",
            status="Completed",
            evidence_url="",
            dry_run=False,
            workflow_url="https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/1000",
            dashboard_url="https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev",
            progress_data=self.base_doc,
        )
        self.assertIn("[OPERATIONAL ALERT] SRE Dev Progress Workflow Failed", fail_msg)
        self.assertIn("module-02&lt;bad&gt;", fail_msg)
        self.assertNotIn("Main Modules:", fail_msg)
        self.assertNotIn("SRE Dev Dashboard", fail_msg)

    def test_load_progress_snapshot_handles_missing_and_corrupt_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            self.assertIsNone(notify_telegram.load_progress_snapshot(tmp_dir / "missing.json"))

            corrupt = tmp_dir / "corrupt.json"
            corrupt.write_text("{not valid json", encoding="utf-8")
            self.assertIsNone(notify_telegram.load_progress_snapshot(corrupt))

            bad_schema = tmp_dir / "bad.json"
            bad_schema.write_text('{"items": "not-a-list"}', encoding="utf-8")
            self.assertIsNone(notify_telegram.load_progress_snapshot(bad_schema))

    def test_send_telegram_message_uses_html_parse_mode(self) -> None:
        from unittest import mock

        captured: dict[str, object] = {}

        class _FakeResp:
            def __enter__(self) -> "_FakeResp":
                return self

            def __exit__(self, *args: object) -> None:
                return None

            def read(self) -> bytes:
                return b'{"ok": true, "result": {"message_id": 1}}'

        def _fake_urlopen(req: object, timeout: float = 15.0) -> _FakeResp:
            captured["req"] = req
            return _FakeResp()

        with mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen):
            res = notify_telegram.send_telegram_message(
                bot_token="123456:TESTTOKEN",
                chat_id="99999",
                text="<b>SRE Dev Progress Update</b>",
            )
        self.assertTrue(res["ok"])
        req_obj = captured["req"]
        sent_body = json.loads(req_obj.data.decode("utf-8"))  # type: ignore[attr-defined]
        self.assertEqual(sent_body["parse_mode"], "HTML")
        self.assertTrue(sent_body["disable_web_page_preview"])

    def test_official_section_counts_and_strict_progress_math(self) -> None:
        items = self.base_doc["items"]
        expected_counts = {1: 7, 2: 8, 3: 8, 4: 8, 5: 8, 6: 8, 7: 4}
        all_sections = [it for it in items if it.get("category") == "section"]
        self.assertEqual(len(all_sections), 51)
        for mod_num, expected_total in expected_counts.items():
            mod_secs = notify_telegram._get_module_sections(items, mod_num)
            self.assertEqual(len(mod_secs), expected_total, f"Module {mod_num} section count mismatch")
        m1_sum = notify_telegram.summarize_group(notify_telegram._get_module_sections(items, 1))
        m2_sum = notify_telegram.summarize_group(notify_telegram._get_module_sections(items, 2))
        overall_sum = notify_telegram.summarize_group(all_sections)
        self.assertEqual((m1_sum["completed"], m1_sum["total"], m1_sum["strict_pct"]), (7, 7, 100))
        self.assertEqual((m2_sum["completed"], m2_sum["total"], m2_sum["strict_pct"]), (2, 8, 25))
        self.assertEqual((overall_sum["completed"], overall_sum["total"], overall_sum["strict_pct"]), (9, 51, 18))

        # Completing a supporting activity must NOT change official section percentages
        mutated = copy.deepcopy(self.base_doc)
        for it in mutated["items"]:
            if it["category"] == "supporting":
                it["status"] = "Completed"
        self.assertEqual(
            notify_telegram.summarize_group(notify_telegram._get_module_sections(mutated["items"], 2))["strict_pct"],
            25,
        )
        self.assertEqual(
            notify_telegram.summarize_group([it for it in mutated["items"] if it["category"] == "section"])["strict_pct"],
            18,
        )

    def test_module_completion_gate_enforced(self) -> None:
        # Module 1 has all 7 Sections + Quiz Completed, but interview-m1 and hivebox-phase-1 are Needs Review.
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="module-01",
                status="Completed",
                evidence_url="https://github.com/yossefbelal1/Hivebox",
                notes="Attempt closing module-01 while interview and HiveBox Phase 1 remain Needs Review.",
                confirm_completed=True,
                actor="tester",
                run_id="301",
                source="workflow_dispatch",
                now_utc=self.now,
            )

        # Module 2 has incomplete official Sections, Quiz, and Interview.
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="module-02",
                status="Completed",
                evidence_url="https://github.com/yossefbelal1/Hivebox/pull/6",
                notes="Attempt closing module-02 before Sections and Quiz pass.",
                confirm_completed=True,
                actor="tester",
                run_id="302",
                source="workflow_dispatch",
                now_utc=self.now,
            )

        # Once all gates for Module 1 pass, module-01 -> Completed must succeed.
        doc = update_progress.apply_update(
            self.base_doc,
            item_id="interview-m1",
            status="Completed",
            evidence_url="https://github.com/yossefbelal1/sre-dev-roadmap",
            notes="Verified Module 1 Interview Questions responses.",
            confirm_completed=True,
            actor="tester",
            run_id="303",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        doc = update_progress.apply_update(
            doc,
            item_id="hivebox-phase-1",
            status="Completed",
            evidence_url="https://github.com/yossefbelal1/Hivebox",
            notes="Verified HiveBox Phase 1 setup.",
            confirm_completed=True,
            actor="tester",
            run_id="304",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        final_doc = update_progress.apply_update(
            doc,
            item_id="module-01",
            status="Completed",
            evidence_url="https://github.com/yossefbelal1/Hivebox",
            notes="All Module 1 gates verified.",
            confirm_completed=True,
            actor="tester",
            run_id="305",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        m1 = next(i for i in final_doc["items"] if i["id"] == "module-01")
        self.assertEqual(m1["status"], "Completed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
