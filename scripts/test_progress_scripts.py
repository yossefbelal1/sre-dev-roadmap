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
        items_by_id = {item["id"]: item for item in self.base_doc["items"]}
        statuses = {item_id: item["status"] for item_id, item in items_by_id.items()}
        self.assertEqual(statuses["module-01"], "Completed")
        self.assertEqual(statuses["ext-1-1"], "Needs Review")
        self.assertEqual(statuses["module-02"], "In Progress")
        self.assertEqual(statuses["module-03"], "Not Started")
        self.assertEqual(statuses["hivebox-phase-1"], "Completed")
        self.assertEqual(items_by_id["hivebox-phase-1"]["governance_note"]["status"], "Needs Review")
        self.assertEqual(statuses["hivebox-phase-2"], "Completed")
        self.assertEqual(statuses["hivebox-phase-3"], "Not Started")
        self.assertEqual(statuses["m2-python-libs-coursework"], "Completed")
        self.assertEqual(statuses["m2-python-libs-recall"], "Completed")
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

    def test_reject_direct_module_completed_and_blocked_to_completed(self) -> None:
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="module-03",
                status="Completed",
                evidence_url="",
                notes="Direct module completion without workflow should fail.",
                confirm_completed=True,
                actor="tester",
                run_id="101",
                source="workflow_dispatch",
                now_utc=self.now,
            )

        blocked_doc = update_progress.apply_update(
            self.base_doc,
            item_id="sec-3-1",
            status="Blocked",
            evidence_url="",
            notes="Temporarily blocked on prerequisite.",
            confirm_completed=False,
            actor="tester",
            run_id="101b",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                blocked_doc,
                item_id="sec-3-1",
                status="Completed",
                evidence_url="",
                notes="Cannot jump from Blocked directly to Completed.",
                confirm_completed=True,
                actor="tester",
                run_id="101c",
                source="workflow_dispatch",
                now_utc=self.now,
            )

    def test_reject_completed_without_explicit_confirmation(self) -> None:
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="interview-m2",
                status="Completed",
                evidence_url="",
                notes="Confirmed closure without flag",
                confirm_completed=False,
                actor="tester",
                run_id="102",
                source="workflow_dispatch",
                now_utc=self.now,
            )

    def test_learning_workflow_8_states_without_evidence_url(self) -> None:
        step_studied = update_progress.apply_update(
            self.base_doc,
            item_id="sec-2-8",
            status="Studied",
            evidence_url="",
            notes="Studied 2.8 Docker CLI Basics (11/11 subtopics); ready for Adaptive Section Assessment.",
            confirm_completed=False,
            actor="tester",
            run_id="103a",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        s28 = next(it for it in step_studied["items"] if it["id"] == "sec-2-8")
        self.assertEqual(s28["study_stages"], {"studied": True, "quiz_completed": False, "reviewed": False})
        # Studied alone (even 8/8 sections & 111/111 subtopics) must NOT increase Reviewed/Completed official percentage
        m2_sum_studied = notify_telegram.summarize_group(
            notify_telegram._get_module_sections(step_studied["items"], 2)
        )
        self.assertEqual((m2_sum_studied["completed"], m2_sum_studied["studied"], m2_sum_studied["strict_pct"]), (2, 8, 25))
        self.assertEqual(next(it for it in step_studied["items"] if it["id"] == "module-02")["status"], "In Progress")

        step_quiz = update_progress.apply_update(
            step_studied,
            item_id="sec-2-8",
            status="Quiz Completed",
            evidence_url="",
            notes="Completed Adaptive Section Assessment on 2.8.",
            confirm_completed=False,
            actor="tester",
            run_id="103b",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        s28_q = next(it for it in step_quiz["items"] if it["id"] == "sec-2-8")
        self.assertEqual(s28_q["study_stages"], {"studied": True, "quiz_completed": True, "reviewed": False})

        step_rev = update_progress.apply_update(
            step_quiz,
            item_id="sec-2-8",
            status="Reviewed",
            evidence_url="",
            notes="Reviewed all 5 quiz answers with ChatGPT.",
            confirm_completed=False,
            actor="tester",
            run_id="103c",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        s28_r = next(it for it in step_rev["items"] if it["id"] == "sec-2-8")
        self.assertEqual(s28_r["study_stages"], {"studied": True, "quiz_completed": True, "reviewed": True})
        m2_sum_rev = notify_telegram.summarize_group(
            notify_telegram._get_module_sections(step_rev["items"], 2)
        )
        self.assertEqual((m2_sum_rev["completed"], m2_sum_rev["strict_pct"]), (3, 38))

        # Completing educational interview item without evidence_url works via confirmation
        iv_done = update_progress.apply_update(
            step_rev,
            item_id="interview-m2",
            status="Completed",
            evidence_url="",
            notes="Solved and reviewed all Module 2 interview questions.",
            confirm_completed=True,
            actor="tester",
            run_id="103d",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        iv = next(it for it in iv_done["items"] if it["id"] == "interview-m2")
        self.assertEqual(iv["status"], "Completed")
        self.assertEqual(iv["evidence_urls"], [])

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
            "Module 2: Basics - DevOps Core -&gt; 2.1 Code - Python Fundamentals -&gt; Track A: Original Roadmap",
            msg,
        )
        # Strict official-Section math from static/data/progress.json (no fractional weights):
        self.assertIn("<b>25%</b> official sections (2/8, In Progress)", msg)
        self.assertIn("111/111 subtopics checked", msg)
        self.assertIn("18%</b> reviewed (9/51 official sections;", msg)
        self.assertIn("SRE Dev Extension (Track B):", msg)
        self.assertIn("M1: Completed (7/7 sections)", msg)
        self.assertIn("M2: In Progress (2/8 reviewed,", msg)
        self.assertIn("M7: Not Started (0/4 sections)", msg)
        self.assertIn("Python DevOps Libraries Integrated Practical Lab (os, json, subprocess, requests) (2026-12-13)", msg)
        self.assertIn("<b>Latest Confirmed Update:</b>", msg)
        self.assertIn("<b>Next Recommended Step:</b> Complete Adaptive Section Assessment for 2.1 Code - Python Fundamentals", msg)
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

        # Completing Track B extension_section items must NOT change Track A official 51-section %
        mutated = copy.deepcopy(self.base_doc)
        for it in mutated["items"]:
            if it["category"] in {"supporting", "extension_section", "lab"}:
                it["status"] = "Completed"
                if it["study_stages"] is not None:
                    it["study_stages"] = {"studied": True, "quiz_completed": True, "reviewed": True}
        self.assertEqual(
            notify_telegram.summarize_group(notify_telegram._get_module_sections(mutated["items"], 2))["strict_pct"],
            25,
        )
        self.assertEqual(
            notify_telegram.summarize_group([it for it in mutated["items"] if it["category"] == "section"])["strict_pct"],
            18,
        )

        # Verify Module 7 has module_quiz=None (Not Applicable) in completion_manifest
        m7_spec = self.base_doc["completion_manifest"]["modules"]["module-07"]
        self.assertIsNone(m7_spec["module_quiz"])

    def test_module_completion_gate_enforced_and_derived(self) -> None:
        # 1. Direct module-03 -> Completed must be rejected (derived from learning workflow only).
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.apply_update(
                self.base_doc,
                item_id="module-03",
                status="Completed",
                evidence_url="",
                notes="Attempt direct closure of module-03.",
                confirm_completed=True,
                actor="tester",
                run_id="301",
                source="workflow_dispatch",
                now_utc=self.now,
            )

        # 2. Module 1 stays Completed while SRE Dev Extension ext-1-1 remains Needs Review,
        #    and hivebox-phase-1 keeps its separate fork:false governance_note as Needs Review.
        m1 = next(i for i in self.base_doc["items"] if i["id"] == "module-01")
        ext1 = next(i for i in self.base_doc["items"] if i["id"] == "ext-1-1")
        hb1 = next(i for i in self.base_doc["items"] if i["id"] == "hivebox-phase-1")
        self.assertEqual(m1["status"], "Completed")
        self.assertEqual(ext1["status"], "Needs Review")
        self.assertEqual(hb1["status"], "Completed")
        self.assertEqual(hb1["governance_note"]["status"], "Needs Review")

        # Updating ext-1-1 independently does NOT regress or change module-01 status or Track A math.
        before_track_a = notify_telegram.summarize_group(
            [i for i in self.base_doc["items"] if i["category"] == "section"]
        )["strict_pct"]
        ext_updated = update_progress.apply_update(
            self.base_doc,
            item_id="ext-1-1",
            status="Reviewed",
            evidence_url="",
            notes="Completed Adaptive Section Assessment review for Track B Extension 1.1 independently.",
            confirm_completed=False,
            actor="tester",
            run_id="302",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        self.assertEqual(next(i for i in ext_updated["items"] if i["id"] == "module-01")["status"], "Completed")
        after_track_a = notify_telegram.summarize_group(
            [i for i in ext_updated["items"] if i["category"] == "section"]
        )["strict_pct"]
        self.assertEqual(before_track_a, after_track_a)

        # 3. Module 3 derivation test: closing ext-3-1 alone keeps module-03 Not Started/unchanged,
        #    and closing Track A gates (sections, quiz, interview, HiveBox) derives Completed even if ext-3-1 stays Needs Review.
        doc = update_progress.apply_update(
            self.base_doc,
            item_id="ext-3-1",
            status="Needs Review",
            evidence_url="",
            notes="Started Track B extension 3.1 independently.",
            confirm_completed=False,
            actor="tester",
            run_id="303",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        self.assertEqual(next(i for i in doc["items"] if i["id"] == "module-03")["status"], "Not Started")

        for idx, cid in enumerate(self.base_doc["completion_manifest"]["modules"]["module-03"]["official_sections"], start=1):
            doc = update_progress.apply_update(
                doc,
                item_id=cid,
                status="Reviewed",
                evidence_url="",
                notes=f"Reviewed {cid} Adaptive Section Assessment (>=90%, 0 critical gaps).",
                confirm_completed=False,
                actor="tester",
                run_id=f"31{idx}",
                source="workflow_dispatch",
                now_utc=self.now,
            )
        for gate_id in ("quiz-m3", "interview-m3", "hivebox-phase-3"):
            doc = update_progress.apply_update(
                doc,
                item_id=gate_id,
                status="Completed",
                evidence_url="",
                notes=f"Completed {gate_id}.",
                confirm_completed=True,
                actor="tester",
                run_id=f"32-{gate_id}",
                source="workflow_dispatch",
                now_utc=self.now,
            )
        m3 = next(i for i in doc["items"] if i["id"] == "module-03")
        ext3 = next(i for i in doc["items"] if i["id"] == "ext-3-1")
        self.assertEqual(m3["status"], "Completed")
        self.assertEqual(ext3["status"], "Needs Review")
        self.assertEqual(next(i for i in doc["items"] if i["id"] == "lab-m3")["status"], "Not Started")
        self.assertEqual(next(i for i in doc["items"] if i["id"] == "gate-r0")["status"], "Not Started")
        self.assertTrue(any(h["item_id"] == "module-03" and h["source"] == "gate-derivation-engine" for h in doc["history"]))

    def test_module_2_reconciliation_111_subtopics_and_python_libs_split(self) -> None:
        m2_secs = notify_telegram._get_module_sections(self.base_doc["items"], 2)
        cov_checked, cov_total = notify_telegram._summarize_subtopic_coverage(m2_secs)
        self.assertEqual((cov_checked, cov_total), (111, 111))

        # Even with 111/111 checked and sec-2-8 Studied, reviewed/completed count stays 2/8 (25%) and module-02 stays In Progress.
        studied_all = copy.deepcopy(self.base_doc)
        studied_all = update_progress.apply_update(
            studied_all,
            item_id="sec-2-8",
            status="Studied",
            evidence_url="",
            notes="Module 2 tracker PDF shows 11/11 checked for 2.8 (111/111 total).",
            confirm_completed=False,
            actor="tester",
            run_id="401",
            source="workflow_dispatch",
            now_utc=self.now,
        )
        m2_sum = notify_telegram.summarize_group(notify_telegram._get_module_sections(studied_all["items"], 2))
        self.assertEqual((m2_sum["completed"], m2_sum["studied"], m2_sum["strict_pct"]), (2, 8, 25))
        self.assertEqual(next(i for i in studied_all["items"] if i["id"] == "module-02")["status"], "In Progress")

        # Coursework vs Integrated Practical Recall Lab remain strictly separated
        items_by_id = {i["id"]: i for i in studied_all["items"]}
        self.assertEqual(items_by_id["m2-python-libs-coursework"]["status"], "Completed")
        self.assertEqual(items_by_id["m2-python-libs-recall"]["status"], "Completed")
        next_step = notify_telegram._next_recommended_step(studied_all["items"], items_by_id["module-02"])
        self.assertIn("Python Fundamentals", next_step)
        self.assertNotIn("Python DevOps Libraries Integrated Practical Lab", next_step)

    def test_track_b_labs_do_not_block_track_a_module_2_completion(self) -> None:
        doc = copy.deepcopy(self.base_doc)
        module_spec = doc["completion_manifest"]["modules"]["module-02"]

        # Close only the official Track A sections, quiz, and interview.
        for section_id in module_spec["official_sections"]:
            section = next(i for i in doc["items"] if i["id"] == section_id)
            if section["status"] not in {"Reviewed", "Completed"}:
                doc = update_progress.apply_update(
                    doc,
                    item_id=section_id,
                    status="Reviewed",
                    evidence_url="",
                    notes=f"Completed the official adaptive review for {section_id}.",
                    confirm_completed=False,
                    actor="tester",
                    run_id=f"m2-{section_id}",
                    source="workflow_dispatch",
                    now_utc=self.now,
                )

        for gate_id in ("quiz-m2", "interview-m2"):
            doc = update_progress.apply_update(
                doc,
                item_id=gate_id,
                status="Completed",
                evidence_url="",
                notes=f"Completed official Track A gate {gate_id}.",
                confirm_completed=True,
                actor="tester",
                run_id=f"m2-{gate_id}",
                source="workflow_dispatch",
                now_utc=self.now,
            )

        items_by_id = {item["id"]: item for item in doc["items"]}
        self.assertEqual(items_by_id["module-02"]["status"], "Completed")
        self.assertEqual(items_by_id["m2-linux-tools-rca"]["status"], "Needs Review")
        self.assertEqual(items_by_id["m2-bash-healthcheck-lab"]["status"], "Not Started")
        self.assertEqual(items_by_id["m2-api-security-inspector"]["status"], "In Progress")
        self.assertEqual(items_by_id["gate-r0"]["status"], "Not Started")

    def test_adaptive_section_assessment_metadata_and_90_percent_gate(self) -> None:
        doc = copy.deepcopy(self.base_doc)
        sec = next(i for i in doc["items"] if i["id"] == "sec-2-1")

        # Score 85% (<90%) must fail Reviewed gate when assessment_metadata is present
        sec["status"] = "Reviewed"
        sec["assessment_metadata"] = {
            "section_id": "2.1",
            "question_count": 18,
            "topic_coverage": {"covered": 14, "total": 14},
            "score": 85,
            "critical_gaps": [],
            "remediation_status": "required",
            "assessment_date": "2026-12-12",
        }
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.validate_document(doc)

        # Score >=90% with non-empty critical_gaps must also fail Reviewed gate
        sec["assessment_metadata"]["score"] = 92
        sec["assessment_metadata"]["critical_gaps"] = ["Recursion base-case reasoning"]
        with self.assertRaises(update_progress.ProgressValidationError):
            update_progress.validate_document(doc)

        # Score >=90% and 0 critical_gaps passes validation
        sec["assessment_metadata"]["critical_gaps"] = []
        sec["assessment_metadata"]["remediation_status"] = "none"
        update_progress.validate_document(doc)

    def test_2027_manifest_keeps_51_official_11_extensions_and_track_b_isolation(self) -> None:
        items = self.base_doc["items"]
        official_sections = [i for i in items if i["category"] == "section"]
        extension_sections = [i for i in items if i["category"] == "extension_section"]
        self.assertEqual(len(official_sections), 51)
        self.assertEqual(len(extension_sections), 11)
        for mod_id, spec in self.base_doc["completion_manifest"]["modules"].items():
            self.assertEqual(spec["official_practical_labs"], [], f"{mod_id} unexpectedly includes official practical labs")
            for lab_id in spec["extension_labs"]:
                lab = next(i for i in items if i["id"] == lab_id)
                self.assertNotEqual(lab["track"], "Track A: Original Roadmap")
        recall = next(i for i in items if i["id"] == "m2-python-libs-recall")
        self.assertEqual(recall["status"], "Completed")
        self.assertIn("venv/pip", recall["notes"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
