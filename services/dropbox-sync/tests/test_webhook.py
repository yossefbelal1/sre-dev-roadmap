"""Tests for Dropbox webhook challenge verification, HMAC auth, dedup, and size limits."""

from __future__ import annotations

import hashlib
import json

import httpx
import pytest

from conftest import FakeDropboxClient, sign_dropbox_body
from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore


async def test_get_webhook_valid_challenge(http_client: httpx.AsyncClient) -> None:
    challenge = "abcDEF_123.-~"
    response = await http_client.get("/webhooks/dropbox", params={"challenge": challenge})
    assert response.status_code == 200
    assert response.text == challenge
    assert response.headers["content-type"].startswith("text/plain")
    assert response.headers.get("x-content-type-options") == "nosniff"


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"challenge": ""},
        {"challenge": "a" * 257},
        {"challenge": "bad\nline"},
        {"challenge": "bad\x00null"},
        {"challenge": "<script>alert(1)</script>"},
        {"challenge": "has space"},
    ],
)
async def test_get_webhook_rejects_invalid_challenge(
    http_client: httpx.AsyncClient,
    params: dict[str, str],
) -> None:
    response = await http_client.get("/webhooks/dropbox", params=params)
    assert response.status_code == 400
    assert response.headers.get("x-content-type-options") == "nosniff"


async def test_post_webhook_valid_hmac_acks_without_calling_dropbox(
    http_client: httpx.AsyncClient,
    test_settings: SyncSettings,
    sync_store: SyncStore,
    fake_client: FakeDropboxClient,
) -> None:
    payload = {"list_folder": {"accounts": ["dbid:acct-1", "dbid:acct-2"]}}
    raw_body = json.dumps(payload).encode("utf-8")
    sig = sign_dropbox_body(raw_body, test_settings.dropbox_app_secret)

    response = await http_client.post(
        "/webhooks/dropbox",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Dropbox-Signature": sig.upper(),
            "X-Dropbox-Delivery": "delivery-001",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "accepted"
    assert body["duplicate"] is False
    assert isinstance(body["job_id"], int)
    assert fake_client.calls == []

    jobs = sync_store.list_jobs()
    assert len(jobs) == 1
    assert jobs[0].id == body["job_id"]
    assert jobs[0].delivery_key == "delivery:delivery-001"
    assert jobs[0].account_ids == ["dbid:acct-1", "dbid:acct-2"]
    assert jobs[0].status == "pending"


async def test_post_webhook_rejects_missing_or_invalid_signature(
    http_client: httpx.AsyncClient,
    test_settings: SyncSettings,
    sync_store: SyncStore,
) -> None:
    raw_body = json.dumps({"list_folder": {"accounts": ["dbid:acct-1"]}}).encode("utf-8")

    missing_sig_resp = await http_client.post(
        "/webhooks/dropbox",
        content=raw_body,
        headers={"Content-Type": "application/json"},
    )
    assert missing_sig_resp.status_code == 401

    wrong_sig = sign_dropbox_body(raw_body, "wrong-secret-value")
    invalid_sig_resp = await http_client.post(
        "/webhooks/dropbox",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Dropbox-Signature": wrong_sig,
        },
    )
    assert invalid_sig_resp.status_code == 401

    malformed_sig_resp = await http_client.post(
        "/webhooks/dropbox",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Dropbox-Signature": "short",
        },
    )
    assert malformed_sig_resp.status_code == 401
    assert sync_store.list_jobs() == []


async def test_post_webhook_request_id_deduplication(
    http_client: httpx.AsyncClient,
    test_settings: SyncSettings,
    sync_store: SyncStore,
) -> None:
    raw_body = json.dumps({"list_folder": {"accounts": ["dbid:acct-1"]}}).encode("utf-8")
    sig = sign_dropbox_body(raw_body, test_settings.dropbox_app_secret)
    headers = {
        "Content-Type": "application/json",
        "X-Dropbox-Signature": sig,
        "X-Dropbox-Delivery": "req-dup-123",
    }

    first = await http_client.post("/webhooks/dropbox", content=raw_body, headers=headers)
    second = await http_client.post("/webhooks/dropbox", content=raw_body, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["duplicate"] is False
    assert second.json()["duplicate"] is True
    assert second.json()["job_id"] == first.json()["job_id"]
    assert len(sync_store.list_jobs()) == 1


async def test_post_webhook_pending_payload_coalescing_and_completed_reenqueue(
    http_client: httpx.AsyncClient,
    test_settings: SyncSettings,
    sync_store: SyncStore,
) -> None:
    raw_body = json.dumps({"list_folder": {"accounts": ["dbid:acct-1"]}}).encode("utf-8")
    sig = sign_dropbox_body(raw_body, test_settings.dropbox_app_secret)
    headers = {
        "Content-Type": "application/json",
        "X-Dropbox-Signature": sig,
    }

    first = await http_client.post("/webhooks/dropbox", content=raw_body, headers=headers)
    second = await http_client.post("/webhooks/dropbox", content=raw_body, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    first_id = first.json()["job_id"]
    assert first.json()["duplicate"] is False
    assert second.json()["duplicate"] is True
    assert second.json()["job_id"] == first_id
    assert len(sync_store.list_jobs()) == 1

    # Once the active job completes, a fresh payload without delivery header creates a new job.
    sync_store.complete_job(first_id)
    third = await http_client.post("/webhooks/dropbox", content=raw_body, headers=headers)
    assert third.status_code == 200
    assert third.json()["duplicate"] is False
    assert third.json()["job_id"] != first_id
    assert len(sync_store.list_jobs()) == 2
    expected_sha = hashlib.sha256(raw_body).hexdigest()
    assert all(j.payload_sha256 == expected_sha for j in sync_store.list_jobs())


async def test_post_webhook_rejects_oversized_payload(
    http_client: httpx.AsyncClient,
    test_settings: SyncSettings,
    sync_store: SyncStore,
) -> None:
    oversized_account = "a" * (test_settings.dropbox_webhook_max_bytes + 64)
    raw_body = json.dumps({"list_folder": {"accounts": [oversized_account]}}).encode("utf-8")
    sig = sign_dropbox_body(raw_body, test_settings.dropbox_app_secret)

    response = await http_client.post(
        "/webhooks/dropbox",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Dropbox-Signature": sig,
        },
    )
    assert response.status_code == 413
    assert sync_store.list_jobs() == []


@pytest.mark.parametrize(
    "raw_body",
    [
        b"{not valid json",
        b"[]",
        b"{}",
        b'{"list_folder": "not-an-object"}',
        b'{"list_folder": {"accounts": "not-a-list"}}',
        b'{"list_folder": {"accounts": [""]}}',
        b"\xff\xfe\xfd",
    ],
)
async def test_post_webhook_rejects_invalid_json_or_schema(
    http_client: httpx.AsyncClient,
    test_settings: SyncSettings,
    sync_store: SyncStore,
    raw_body: bytes,
) -> None:
    sig = sign_dropbox_body(raw_body, test_settings.dropbox_app_secret)
    response = await http_client.post(
        "/webhooks/dropbox",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Dropbox-Signature": sig,
        },
    )
    assert response.status_code == 400
    assert sync_store.list_jobs() == []


async def test_healthz_endpoint(http_client: httpx.AsyncClient) -> None:
    response = await http_client.get("/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["baseline_initialized"] is False
    assert data["pending_jobs"] == 0
    assert data["degraded_reasons"] == []
    assert data["webhook_jobs"] == {
        "pending": 0,
        "processing": 0,
        "completed": 0,
        "failed": 0,
        "dead_letter": 0,
    }
    assert data["github_outbox"] == {
        "pending": 0,
        "dispatched": 0,
        "dead_letter": 0,
        "oldest_pending_age_seconds": None,
        "stuck_pending": 0,
        "stuck_threshold_seconds": 300.0,
    }
    assert data["integrity_incidents"] == {
        "total": 0,
        "unacknowledged": 0,
        "recent": 0,
        "recent_window_seconds": 86400.0,
        "latest_at": None,
        "latest_kind": None,
        "latest_severity": None,
    }


async def test_healthz_returns_503_when_degraded_and_sanitizes_incident_paths(
    http_client: httpx.AsyncClient,
    sync_store: SyncStore,
) -> None:
    from datetime import datetime, timedelta, timezone

    from dropbox_sync.models import IntegrityIncident

    job, _ = sync_store.enqueue_webhook_job("deliv-fail", ["dbid:1"], "sha-fail")
    sync_store.fail_job(job.id, "Baseline not initialized")

    secret_path = "/documents/progress updates/2026-12-12-sensitive-name.md"
    incident = IntegrityIncident(
        incident_type="historical_modified",
        severity="critical",
        path_lower=secret_path,
        file_id="id:secret-1",
        expected_rev="rev-1",
        observed_rev="rev-2",
        details=f"Modified {secret_path}",
        alert_payload_json=f'{{"path":"{secret_path}"}}',
        created_at=datetime.now(timezone.utc) - timedelta(seconds=30),
    )
    sync_store.commit_sync_batch(incidents=[incident])

    response = await http_client.get("/healthz")
    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "degraded"
    assert data["baseline_initialized"] is False
    assert data["pending_jobs"] == 0
    assert set(data["degraded_reasons"]) == {
        "webhook_jobs_failed",
        "integrity_incidents_unacknowledged",
    }
    assert data["webhook_jobs"]["failed"] == 1
    assert data["integrity_incidents"]["total"] == 1
    assert data["integrity_incidents"]["unacknowledged"] == 1
    assert data["integrity_incidents"]["latest_kind"] == "historical_modified"
    assert data["integrity_incidents"]["latest_severity"] == "critical"
    assert secret_path not in response.text


async def test_healthz_returns_503_when_db_ping_fails(
    http_client: httpx.AsyncClient,
    sync_store: SyncStore,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sync_store, "ping", lambda: False)
    response = await http_client.get("/healthz")
    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "detail": "Database unavailable."}
