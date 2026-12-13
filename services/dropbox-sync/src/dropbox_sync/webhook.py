"""FastAPI webhook router for Dropbox challenge verification and signed notifications."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import re
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse, PlainTextResponse

from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.worker import SyncWorker

logger = logging.getLogger("dropbox_sync.webhook")

_CHALLENGE_RE = re.compile(r"^[A-Za-z0-9._~-]{1,256}$")


def verify_dropbox_signature(
    raw_body: bytes,
    signature_header: str | None,
    app_secret: str,
) -> bool:
    """Verify Dropbox X-Dropbox-Signature using constant-time HMAC-SHA256."""
    if not app_secret or not signature_header:
        return False
    provided = signature_header.strip().lower()
    if len(provided) != 64:
        return False
    expected = hmac.new(
        app_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(provided, expected.lower())


def _parse_dropbox_accounts(raw_body: bytes) -> list[str]:
    try:
        decoded = raw_body.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Request body must be valid UTF-8.") from exc

    try:
        payload: Any = json.loads(decoded)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="Invalid JSON webhook payload.") from exc

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Webhook payload must be a JSON object.")

    list_folder_obj = payload.get("list_folder")
    if not isinstance(list_folder_obj, dict):
        raise HTTPException(
            status_code=400,
            detail="Webhook payload missing list_folder object.",
        )

    accounts = list_folder_obj.get("accounts")
    if not isinstance(accounts, list) or not all(
        isinstance(item, str) and bool(item.strip()) for item in accounts
    ):
        raise HTTPException(
            status_code=400,
            detail="Webhook list_folder.accounts must be a list of account IDs.",
        )

    return [item.strip() for item in accounts]


async def _read_bounded_body(request: Request, max_bytes: int) -> bytes:
    content_length_hdr = request.headers.get("content-length")
    if content_length_hdr is not None:
        try:
            declared_length = int(content_length_hdr)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid Content-Length header.") from exc
        if declared_length < 0:
            raise HTTPException(status_code=400, detail="Negative Content-Length header.")
        if declared_length > max_bytes:
            raise HTTPException(status_code=413, detail="Webhook payload exceeds size limit.")

    chunks: list[bytes] = []
    total = 0
    async for chunk in request.stream():
        if not chunk:
            continue
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(status_code=413, detail="Webhook payload exceeds size limit.")
        chunks.append(chunk)
    return b"".join(chunks)


def build_webhook_router(
    *,
    settings: SyncSettings,
    store: SyncStore,
    worker: SyncWorker | None = None,
) -> APIRouter:
    """Create the FastAPI APIRouter with Dropbox webhook and healthz endpoints."""
    router = APIRouter()

    @router.get("/webhooks/dropbox", response_class=PlainTextResponse)
    async def dropbox_challenge(challenge: str | None = None) -> Response:
        if challenge is None or not _CHALLENGE_RE.match(challenge):
            return PlainTextResponse(
                content="Invalid or missing challenge parameter.",
                status_code=400,
                headers={"X-Content-Type-Options": "nosniff"},
            )
        return PlainTextResponse(
            content=challenge,
            status_code=200,
            headers={"X-Content-Type-Options": "nosniff"},
        )

    @router.post("/webhooks/dropbox")
    async def dropbox_notification(request: Request) -> JSONResponse:
        raw_body = await _read_bounded_body(request, settings.dropbox_webhook_max_bytes)

        signature = request.headers.get("X-Dropbox-Signature")
        if not verify_dropbox_signature(raw_body, signature, settings.dropbox_app_secret):
            logger.warning("Rejected Dropbox webhook with invalid signature")
            raise HTTPException(status_code=401, detail="Invalid X-Dropbox-Signature.")

        account_ids = _parse_dropbox_accounts(raw_body)
        payload_sha256 = hashlib.sha256(raw_body).hexdigest()

        delivery_header = request.headers.get("X-Dropbox-Delivery")
        if delivery_header and delivery_header.strip():
            delivery_key = f"delivery:{delivery_header.strip()}"
            job, created = store.enqueue_webhook_job(
                delivery_key,
                account_ids,
                payload_sha256,
            )
        else:
            existing = store.find_active_job_by_payload_hash(payload_sha256)
            if existing is not None:
                job = existing
                created = False
            else:
                delivery_key = f"payload:{payload_sha256}:{uuid4().hex}"
                job, created = store.enqueue_webhook_job(
                    delivery_key,
                    account_ids,
                    payload_sha256,
                )

        if created and worker is not None:
            worker.notify()

        logger.info(
            "Accepted Dropbox webhook notification",
            extra={"job_id": job.id, "duplicate": not created, "account_count": len(account_ids)},
        )
        return JSONResponse(
            status_code=200,
            content={
                "status": "accepted",
                "job_id": job.id,
                "duplicate": not created,
            },
        )

    @router.get("/healthz")
    async def healthz() -> JSONResponse:
        try:
            db_ok = store.ping()
        except Exception:
            db_ok = False
        if not db_ok:
            return JSONResponse(
                status_code=503,
                content={"status": "degraded", "detail": "Database unavailable."},
            )

        summary = store.get_health_summary(
            outbox_stuck_seconds=settings.outbox_stuck_seconds,
            incident_recent_seconds=settings.incident_recent_seconds,
            master_profile_enabled=settings.master_profile_enabled,
        )
        is_degraded = bool(summary["degraded"])
        pending_jobs = int(summary["webhook_jobs"]["pending"]) + int(
            summary["webhook_jobs"]["processing"]
        )
        return JSONResponse(
            status_code=503 if is_degraded else 200,
            content={
                "status": "degraded" if is_degraded else "ok",
                "baseline_initialized": store.is_baseline_initialized(),
                "pending_jobs": pending_jobs,
                "degraded_reasons": summary["degraded_reasons"],
                "webhook_jobs": summary["webhook_jobs"],
                "github_outbox": summary["github_outbox"],
                "master_profile_outbox": summary["master_profile_outbox"],
                "integrity_incidents": summary["integrity_incidents"],
            },
        )

    return router
