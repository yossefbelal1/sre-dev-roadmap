#!/usr/bin/env python3
"""Unit tests for notify_telegram.py delivery hardening and workflow isolation."""

from __future__ import annotations

import contextlib
import email.message
import io
import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from typing import Any
from unittest import mock

try:
    import notify_telegram
except ImportError:  # pragma: no cover - when imported as scripts.test_notify_telegram
    from scripts import notify_telegram  # type: ignore[no-redef]

SCRIPT_DIR = Path(__file__).resolve().parent

REPO_ROOT = SCRIPT_DIR.parent
UPDATE_WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "update-progress.yml"
TEST_WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "test-dropbox-sync.yml"
TEST_BOT_TOKEN = "987654321:FAKE_TELEGRAM_TOKEN_FOR_UNIT_TESTS_ONLY"
TEST_CHAT_ID = "555000111"


def _make_http_error(
    code: int,
    *,
    token: str = TEST_BOT_TOKEN,
    headers: dict[str, str] | None = None,
    body: bytes = b"{}",
) -> urllib.error.HTTPError:
    msg = email.message.Message()
    for key, val in (headers or {}).items():
        msg[key] = val
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    return urllib.error.HTTPError(url, code, f"HTTP {code}", msg, io.BytesIO(body))


class _FakeOkResponse:
    def __init__(self, payload: dict[str, object] | None = None, status: int = 200) -> None:
        self.status = status
        self._body = json.dumps(payload or {"ok": True, "result": {"message_id": 42}}).encode(
            "utf-8"
        )

    def __enter__(self) -> Any:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return self._body


class NotifyTelegramHardeningTests(unittest.TestCase):
    def test_retry_on_429_honors_bounded_retry_after_header(self) -> None:
        sleeps: list[float] = []
        calls = 0

        def _fake_urlopen(req: object, timeout: float = 15.0) -> _FakeOkResponse:
            nonlocal calls
            calls += 1
            if calls == 1:
                raise _make_http_error(429, headers={"Retry-After": "4"})
            if calls == 2:
                raise _make_http_error(429, headers={"Retry-After": "120"})
            return _FakeOkResponse()

        with mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen):
            res = notify_telegram.send_telegram_message(
                bot_token=TEST_BOT_TOKEN,
                chat_id=TEST_CHAT_ID,
                text="<b>Progress Update</b>",
                max_attempts=4,
                max_retry_after_seconds=30.0,
                sleep_fn=sleeps.append,
            )

        self.assertTrue(res["ok"])
        self.assertEqual(calls, 3)
        self.assertEqual(sleeps, [4.0, 30.0])

    def test_retry_on_429_uses_json_retry_after_cap_when_header_missing(self) -> None:
        sleeps: list[float] = []
        calls = 0

        def _fake_urlopen(req: object, timeout: float = 15.0) -> _FakeOkResponse:
            nonlocal calls
            calls += 1
            if calls == 1:
                body = json.dumps({"ok": False, "parameters": {"retry_after": 95}}).encode("utf-8")
                raise _make_http_error(429, body=body)
            return _FakeOkResponse()

        with mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen):
            res = notify_telegram.send_telegram_message(
                bot_token=TEST_BOT_TOKEN,
                chat_id=TEST_CHAT_ID,
                text="<b>Progress Update</b>",
                max_attempts=3,
                max_retry_after_seconds=25.0,
                sleep_fn=sleeps.append,
            )

        self.assertTrue(res["ok"])
        self.assertEqual(calls, 2)
        self.assertEqual(sleeps, [25.0])

    def test_retry_on_5xx_with_exponential_backoff_and_exhaustion(self) -> None:
        sleeps: list[float] = []
        calls = 0

        def _fake_urlopen(req: object, timeout: float = 15.0) -> _FakeOkResponse:
            nonlocal calls
            calls += 1
            if calls < 3:
                raise _make_http_error(503)
            return _FakeOkResponse()

        with mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen):
            res = notify_telegram.send_telegram_message(
                bot_token=TEST_BOT_TOKEN,
                chat_id=TEST_CHAT_ID,
                text="<b>Test</b>",
                max_attempts=4,
                base_backoff_seconds=1.5,
                max_backoff_seconds=5.0,
                sleep_fn=sleeps.append,
            )

        self.assertTrue(res["ok"])
        self.assertEqual(calls, 3)
        self.assertEqual(sleeps, [1.5, 3.0])

        sleeps_exhausted: list[float] = []
        with (
            mock.patch(
                "urllib.request.urlopen",
                side_effect=lambda req, timeout=15.0: (_ for _ in ()).throw(_make_http_error(502)),
            ),
            self.assertRaises(notify_telegram.TelegramDeliveryError) as ctx,
        ):
            notify_telegram.send_telegram_message(
                bot_token=TEST_BOT_TOKEN,
                chat_id=TEST_CHAT_ID,
                text="<b>Test</b>",
                max_attempts=3,
                base_backoff_seconds=2.0,
                max_backoff_seconds=3.0,
                sleep_fn=sleeps_exhausted.append,
            )
        self.assertEqual(sleeps_exhausted, [2.0, 3.0])
        self.assertEqual(ctx.exception.http_status, 502)
        self.assertEqual(ctx.exception.error_class, "HTTPError_502")
        self.assertEqual(ctx.exception.attempts, 3)
        self.assertTrue(ctx.exception.retryable)
        self.assertNotIn(TEST_BOT_TOKEN, str(ctx.exception))

    def test_retry_on_urlerror_and_scrubs_bot_token_from_exception(self) -> None:
        sleeps: list[float] = []
        leaked_url = f"https://api.telegram.org/bot{TEST_BOT_TOKEN}/sendMessage"
        err = urllib.error.URLError(f"tunnel failed for {leaked_url}")

        with (
            mock.patch("urllib.request.urlopen", side_effect=err),
            self.assertRaises(notify_telegram.TelegramDeliveryError) as ctx,
        ):
            notify_telegram.send_telegram_message(
                bot_token=TEST_BOT_TOKEN,
                chat_id=TEST_CHAT_ID,
                text="<b>Test</b>",
                max_attempts=3,
                base_backoff_seconds=0.5,
                max_backoff_seconds=2.0,
                sleep_fn=sleeps.append,
            )

        self.assertEqual(sleeps, [0.5, 1.0])
        self.assertIsNone(ctx.exception.http_status)
        self.assertEqual(ctx.exception.error_class, "URLError")
        self.assertEqual(ctx.exception.attempts, 3)
        self.assertNotIn(TEST_BOT_TOKEN, str(ctx.exception))
        self.assertIn("[REDACTED]", str(ctx.exception))

    def test_retry_on_timeout_succeeds_on_subsequent_attempt(self) -> None:
        sleeps: list[float] = []
        calls = 0

        def _fake_urlopen(req: object, timeout: float = 15.0) -> _FakeOkResponse:
            nonlocal calls
            calls += 1
            if calls == 1:
                raise TimeoutError("timed out")
            return _FakeOkResponse()

        with mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen):
            res = notify_telegram.send_telegram_message(
                bot_token=TEST_BOT_TOKEN,
                chat_id=TEST_CHAT_ID,
                text="<b>Test</b>",
                max_attempts=3,
                base_backoff_seconds=1.25,
                sleep_fn=sleeps.append,
            )

        self.assertTrue(res["ok"])
        self.assertEqual(calls, 2)
        self.assertEqual(sleeps, [1.25])

    def test_fail_fast_on_non_retryable_4xx_without_leaking_token(self) -> None:
        for code in (400, 401, 403, 404):
            with self.subTest(code=code):
                sleeps: list[float] = []
                calls = 0

                def _fake_urlopen(
                    req: object,
                    timeout: float = 15.0,
                    status_code: int = code,
                ) -> _FakeOkResponse:
                    nonlocal calls
                    calls += 1
                    raise _make_http_error(status_code)

                with (
                    mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen),
                    self.assertRaises(notify_telegram.TelegramDeliveryError) as ctx,
                ):
                    notify_telegram.send_telegram_message(
                        bot_token=TEST_BOT_TOKEN,
                        chat_id=TEST_CHAT_ID,
                        text="<b>Test</b>",
                        max_attempts=4,
                        sleep_fn=sleeps.append,
                    )

                self.assertEqual(calls, 1)
                self.assertEqual(sleeps, [])
                self.assertEqual(ctx.exception.http_status, code)
                self.assertEqual(ctx.exception.error_class, f"HTTPError_{code}")
                self.assertEqual(ctx.exception.attempts, 1)
                self.assertFalse(ctx.exception.retryable)
                self.assertNotIn(TEST_BOT_TOKEN, str(ctx.exception))

    def _run_main_with_env(
        self,
        env_overrides: dict[str, str],
    ) -> tuple[int, str, str, str]:
        with tempfile.TemporaryDirectory() as tmp:
            summary_file = Path(tmp) / "step_summary.md"
            env = {
                "JOB_STATUS": "success",
                "INPUT_ITEM_ID": "sec-2-1",
                "INPUT_STATUS": "In Progress",
                "INPUT_EVIDENCE_URL": "",
                "INPUT_DRY_RUN": "false",
                "WORKFLOW_URL": "https://github.com/yossefbelal1/sre-dev-roadmap/actions/runs/42",
                "DASHBOARD_URL": "https://yossefbelal1.github.io/sre-dev-roadmap/sre-dev",
                "GITHUB_STEP_SUMMARY": str(summary_file),
            }
            env.update(env_overrides)
            stdout_buf = io.StringIO()
            stderr_buf = io.StringIO()
            with (
                mock.patch.dict(os.environ, env, clear=True),
                contextlib.redirect_stdout(stdout_buf),
                contextlib.redirect_stderr(stderr_buf),
            ):
                rc = notify_telegram.main()
            summary_text = (
                summary_file.read_text(encoding="utf-8") if summary_file.is_file() else ""
            )
            return rc, stdout_buf.getvalue(), stderr_buf.getvalue(), summary_text

    def test_main_sent_writes_step_summary_and_stdout(self) -> None:
        with mock.patch("urllib.request.urlopen", return_value=_FakeOkResponse()):
            rc, out, err, summary = self._run_main_with_env(
                {
                    "TELEGRAM_BOT_TOKEN": TEST_BOT_TOKEN,
                    "TELEGRAM_CHAT_ID": TEST_CHAT_ID,
                }
            )
        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        self.assertIn("[TELEGRAM OK]", out)
        self.assertIn('"outcome": "sent"', out)
        self.assertIn("### Telegram Notification Summary", summary)
        self.assertIn("- **Outcome:** `sent`", summary)
        self.assertIn("- **HTTP Status:** `200`", summary)
        self.assertNotIn(TEST_BOT_TOKEN, out + err + summary)
        self.assertNotIn(TEST_CHAT_ID, out + err + summary)

    def test_main_dry_run_skips_send_and_records_step_summary(self) -> None:
        with mock.patch("urllib.request.urlopen") as urlopen_mock:
            rc, out, err, summary = self._run_main_with_env(
                {
                    "TELEGRAM_BOT_TOKEN": TEST_BOT_TOKEN,
                    "TELEGRAM_CHAT_ID": TEST_CHAT_ID,
                    "INPUT_DRY_RUN": "true",
                }
            )
        urlopen_mock.assert_not_called()
        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        self.assertIn("[TELEGRAM SKIPPED]", out)
        self.assertIn('"outcome": "skipped_dry_run"', out)
        self.assertIn("- **Outcome:** `skipped_dry_run`", summary)
        self.assertIn("- **Mode:** `dry_run`", summary)
        self.assertIn("- **Attempts:** `0`", summary)
        self.assertNotIn(TEST_BOT_TOKEN, out + err + summary)
        self.assertNotIn(TEST_CHAT_ID, out + err + summary)

    def test_main_unconfigured_skips_send_and_records_step_summary(self) -> None:
        with mock.patch("urllib.request.urlopen") as urlopen_mock:
            rc, out, err, summary = self._run_main_with_env({})
        urlopen_mock.assert_not_called()
        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        self.assertIn("[TELEGRAM SKIPPED]", out)
        self.assertIn('"outcome": "skipped_unconfigured"', out)
        self.assertIn("- **Outcome:** `skipped_unconfigured`", summary)
        self.assertIn("- **Attempts:** `0`", summary)

    def test_main_failed_401_exits_nonzero_and_never_leaks_token(self) -> None:
        with mock.patch(
            "urllib.request.urlopen",
            side_effect=lambda req, timeout=15.0: (_ for _ in ()).throw(_make_http_error(401)),
        ):
            rc, out, err, summary = self._run_main_with_env(
                {
                    "TELEGRAM_BOT_TOKEN": TEST_BOT_TOKEN,
                    "TELEGRAM_CHAT_ID": TEST_CHAT_ID,
                }
            )
        self.assertEqual(rc, 1)
        self.assertIn("[TELEGRAM ERROR]", err)
        self.assertIn('"outcome": "failed"', out)
        self.assertIn('"http_status": 401', out)
        self.assertIn("- **Outcome:** `failed`", summary)
        self.assertIn("- **HTTP Status:** `401`", summary)
        self.assertIn("- **Error Class:** `HTTPError_401`", summary)
        self.assertNotIn(TEST_BOT_TOKEN, out + err + summary)
        self.assertNotIn(TEST_CHAT_ID, out + err + summary)

    def test_workflow_yaml_isolates_notify_telegram_job(self) -> None:
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed in current environment")

        update_wf = yaml.safe_load(UPDATE_WORKFLOW_PATH.read_text(encoding="utf-8"))
        self.assertEqual(update_wf["permissions"], {"contents": "read"})
        self.assertEqual(
            update_wf["concurrency"],
            {"group": "pages", "cancel-in-progress": False},
        )

        jobs = update_wf["jobs"]
        self.assertIn("update_and_deploy", jobs)
        self.assertIn("notify_telegram", jobs)

        deploy_job = jobs["update_and_deploy"]
        self.assertEqual(
            deploy_job["permissions"],
            {"contents": "write", "pages": "write", "id-token": "write"},
        )
        self.assertIn("committed_sha", deploy_job["outputs"])
        self.assertFalse(
            any("notify_telegram.py" in str(step.get("run", "")) for step in deploy_job["steps"])
        )

        notify_job = jobs["notify_telegram"]
        self.assertEqual(notify_job["needs"], "update_and_deploy")
        self.assertEqual(notify_job["if"], "always()")
        self.assertEqual(notify_job["permissions"], {"contents": "read"})

        checkout_step = notify_job["steps"][0]
        self.assertIn("needs.update_and_deploy.outputs.committed_sha", checkout_step["with"]["ref"])

        tg_steps = [
            step for step in notify_job["steps"] if "notify_telegram.py" in str(step.get("run", ""))
        ]
        self.assertEqual(len(tg_steps), 1)
        tg_step = tg_steps[0]
        self.assertNotIn("continue-on-error", tg_step)
        self.assertEqual(tg_step["env"]["JOB_STATUS"], "${{ needs.update_and_deploy.result }}")

        test_wf = yaml.safe_load(TEST_WORKFLOW_PATH.read_text(encoding="utf-8"))
        pr_paths = test_wf[True]["pull_request"]["paths"]
        self.assertIn("scripts/**", pr_paths)
        self.assertIn(".github/workflows/update-progress.yml", pr_paths)


if __name__ == "__main__":
    unittest.main(verbosity=2)
