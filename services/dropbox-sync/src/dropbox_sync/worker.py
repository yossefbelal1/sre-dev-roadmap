"""Single asynchronous background worker for sequential Dropbox cursor sync."""

from __future__ import annotations

import asyncio
import contextlib
import logging

from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import (
    DropboxClient,
    DropboxError,
    DropboxInvalidCursorError,
    DropboxTransientError,
)
from dropbox_sync.github_dispatcher import (
    GitHubDispatcher,
    GitHubDispatchError,
    GitHubPermanentDispatchError,
    GitHubTransientDispatchError,
)
from dropbox_sync.integrity import (
    BaselineNotInitializedError,
    ProcessEntriesResult,
    process_entries,
)
from dropbox_sync.logging_utils import scrub_text
from dropbox_sync.master_profile import (
    MasterProfileError,
    MasterProfilePathError,
    MasterProfileWriter,
)
from dropbox_sync.models import DropboxEntry, WebhookJob

logger = logging.getLogger("dropbox_sync.worker")


class SyncWorker:
    """Sequential single-worker processor for Dropbox webhook sync jobs."""

    def __init__(
        self,
        *,
        settings: SyncSettings,
        store: SyncStore,
        client: DropboxClient,
        dispatcher: GitHubDispatcher | None = None,
        master_profile_writer: MasterProfileWriter | None = None,
        base_backoff_seconds: float = 2.0,
        max_backoff_seconds: float = 60.0,
        max_attempts: int = 5,
    ) -> None:
        self._settings = settings
        self._store = store
        self._client = client
        self._dispatcher = dispatcher
        self._master_profile_writer = master_profile_writer
        self._base_backoff_seconds = base_backoff_seconds
        self._max_backoff_seconds = max_backoff_seconds
        self._max_attempts = max_attempts
        self._lock = asyncio.Lock()
        self._wake_event = asyncio.Event()
        self._stop_event = asyncio.Event()
        self._task: asyncio.Task[None] | None = None

    def notify(self) -> None:
        """Wake the background worker loop immediately when a job is enqueued."""
        self._wake_event.set()

    def recover_interrupted_jobs(self) -> int:
        """Recover jobs left in 'processing' state after an unexpected restart."""
        recovered = self._store.recover_stale_jobs()
        if recovered:
            logger.info("Recovered interrupted webhook jobs", extra={"recovered_count": recovered})
        return recovered

    async def start(self) -> None:
        """Recover interrupted jobs and launch the background polling/event loop."""
        if self._task is not None and not self._task.done():
            return
        self._stop_event.clear()
        self.recover_interrupted_jobs()
        self._task = asyncio.create_task(self.run_forever(), name="dropbox-sync-worker")

    async def stop(self) -> None:
        """Signal the background worker to stop and await clean shutdown."""
        self._stop_event.set()
        self._wake_event.set()
        if self._task is not None:
            try:
                await self._task
            finally:
                self._task = None

    async def run_forever(self) -> None:
        """Drain ready jobs and wait for either wake_event or poll interval."""
        while not self._stop_event.is_set():
            try:
                while not self._stop_event.is_set():
                    processed = await self.run_once()
                    if not processed:
                        break
            except Exception:
                logger.exception("Unexpected error in SyncWorker loop")

            if not self._stop_event.is_set() and self._dispatcher is not None:
                try:
                    await self.dispatch_outbox_once()
                except Exception:
                    logger.exception("Unexpected error draining GitHub outbox")

            if not self._stop_event.is_set() and self._master_profile_writer is not None:
                try:
                    await self.dispatch_master_profile_once()
                except Exception:
                    logger.exception("Unexpected error draining Master Profile outbox")

            if self._stop_event.is_set():
                break

            self._wake_event.clear()
            if (
                self._store.count_pending_jobs() > 0
                or (self._dispatcher is not None and self._store.list_due_outbox_items(limit=1))
                or (
                    self._master_profile_writer is not None
                    and self._store.list_due_master_profile_outbox_items(limit=1)
                )
            ):
                await asyncio.sleep(0.05)
                continue

            with contextlib.suppress(asyncio.TimeoutError):
                await asyncio.wait_for(
                    self._wake_event.wait(),
                    timeout=self._settings.dropbox_worker_poll_seconds,
                )

    async def run_once(self) -> bool:
        """Claim and execute at most one pending job under the sequential lock.

        Returns True if a job was claimed and processed (or rescheduled), False if idle.
        """
        async with self._lock:
            job = self._store.claim_next_pending_job()
            if job is None:
                return False

            await self._execute_job(job)
            if self._dispatcher is not None:
                await self._drain_due_outbox()
            if self._master_profile_writer is not None:
                await self._drain_due_master_profile_outbox()
            return True

    async def dispatch_outbox_once(self) -> int:
        """Drain due pending GitHub outbox rows sequentially under the worker lock."""
        if self._dispatcher is None:
            return 0
        async with self._lock:
            return await self._drain_due_outbox()

    async def dispatch_master_profile_once(self) -> int:
        """Drain due pending Master Profile outbox rows sequentially under the worker lock."""
        if self._master_profile_writer is None:
            return 0
        async with self._lock:
            return await self._drain_due_master_profile_outbox()

    async def _drain_due_master_profile_outbox(self) -> int:
        if self._master_profile_writer is None:
            return 0
        written_count = 0
        due_items = self._store.list_due_master_profile_outbox_items()
        for item in due_items:
            if self._stop_event.is_set():
                break
            event = item.to_sanitized_event()
            try:
                result = await self._master_profile_writer.append_progress_event(event)
            except MasterProfilePathError as exc:
                updated = self._store.schedule_master_profile_outbox_retry(
                    item.id,
                    scrub_text(str(exc), self._settings.configured_secrets()),
                    delay_seconds=0.0,
                    max_attempts=self._max_attempts,
                    dead_letter_immediately=True,
                )
                logger.error(
                    "Master Profile update rejected due to invalid target path; dead-lettered",
                    extra={
                        "master_profile_outbox_id": item.id,
                        "item_id": item.item_id,
                        "write_state": updated.write_state,
                    },
                )
            except (MasterProfileError, DropboxError) as exc:
                if isinstance(exc, DropboxTransientError) and exc.retry_after is not None:
                    delay = min(self._max_backoff_seconds, max(0.1, exc.retry_after))
                else:
                    delay = min(
                        self._max_backoff_seconds,
                        self._base_backoff_seconds * (2 ** min(item.attempts, 6)),
                    )
                updated = self._store.schedule_master_profile_outbox_retry(
                    item.id,
                    scrub_text(str(exc), self._settings.configured_secrets()),
                    delay_seconds=delay,
                    max_attempts=self._max_attempts,
                )
                logger.warning(
                    "Scheduled Master Profile outbox retry after error",
                    extra={
                        "master_profile_outbox_id": item.id,
                        "item_id": item.item_id,
                        "attempts": updated.attempts,
                        "write_state": updated.write_state,
                        "delay_seconds": delay,
                    },
                )
            else:
                self._store.mark_master_profile_outbox_written(
                    item.id,
                    write_state=result.status,
                    written_rev=result.new_rev,
                    written_content_hash=result.content_hash,
                )
                written_count += 1
                logger.info(
                    "Synchronized progress event to Master Profile",
                    extra={
                        "master_profile_outbox_id": item.id,
                        "item_id": item.item_id,
                        "status": item.status,
                        "write_state": result.status,
                        "new_rev": result.new_rev,
                    },
                )
        return written_count

    async def _drain_due_outbox(self) -> int:
        if self._dispatcher is None:
            return 0
        dispatched_count = 0
        due_items = self._store.list_due_outbox_items()
        for item in due_items:
            if self._stop_event.is_set():
                break
            try:
                await self._dispatcher.dispatch_progress_update(item)
            except GitHubPermanentDispatchError as exc:
                updated = self._store.schedule_outbox_retry(
                    item.id,
                    scrub_text(str(exc), self._settings.configured_secrets()),
                    delay_seconds=0.0,
                    max_attempts=self._max_attempts,
                    dead_letter_immediately=True,
                )
                logger.error(
                    "GitHub outbox dispatch permanently rejected; dead-lettered",
                    extra={
                        "outbox_id": item.id,
                        "item_id": item.item_id,
                        "dispatch_state": updated.dispatch_state,
                    },
                )
            except GitHubTransientDispatchError as exc:
                delay = (
                    min(self._max_backoff_seconds, max(0.1, exc.retry_after))
                    if exc.retry_after is not None
                    else min(
                        self._max_backoff_seconds,
                        self._base_backoff_seconds * (2 ** min(item.attempts, 6)),
                    )
                )
                updated = self._store.schedule_outbox_retry(
                    item.id,
                    scrub_text(str(exc), self._settings.configured_secrets()),
                    delay_seconds=delay,
                    max_attempts=self._max_attempts,
                )
                logger.warning(
                    "Scheduled GitHub outbox retry after transient error",
                    extra={
                        "outbox_id": item.id,
                        "item_id": item.item_id,
                        "attempts": updated.attempts,
                        "dispatch_state": updated.dispatch_state,
                    },
                )
            except GitHubDispatchError as exc:
                delay = min(
                    self._max_backoff_seconds,
                    self._base_backoff_seconds * (2 ** min(item.attempts, 6)),
                )
                updated = self._store.schedule_outbox_retry(
                    item.id,
                    scrub_text(str(exc), self._settings.configured_secrets()),
                    delay_seconds=delay,
                    max_attempts=self._max_attempts,
                )
                logger.warning(
                    "Scheduled GitHub outbox retry",
                    extra={
                        "outbox_id": item.id,
                        "item_id": item.item_id,
                        "attempts": updated.attempts,
                        "dispatch_state": updated.dispatch_state,
                    },
                )
            else:
                self._store.mark_outbox_dispatched(item.id)
                dispatched_count += 1
                logger.info(
                    "Dispatched progress update to GitHub Actions",
                    extra={
                        "outbox_id": item.id,
                        "item_id": item.item_id,
                        "status": item.status,
                    },
                )
        return dispatched_count

    async def _execute_job(self, job: WebhookJob) -> None:
        try:
            await self._sync_with_cursor(job)
        except BaselineNotInitializedError as exc:
            safe_reason = scrub_text(str(exc), self._settings.configured_secrets())
            self._store.fail_job(job.id, safe_reason)
            logger.error(
                "Sync job failed closed: baseline is not initialized",
                extra={"job_id": job.id},
            )
        except DropboxInvalidCursorError as exc:
            logger.warning(
                "Dropbox cursor invalid/reset; recovering safely against existing baseline",
                extra={"job_id": job.id, "error": scrub_text(str(exc))},
            )
            try:
                await self._recover_invalid_cursor(job)
            except DropboxTransientError as retry_exc:
                self._schedule_retry(job, retry_exc)
            except DropboxError as fatal_exc:
                self._schedule_retry(job, fatal_exc)
        except DropboxTransientError as exc:
            self._schedule_retry(job, exc)
        except DropboxError as exc:
            self._schedule_retry(job, exc)

    def _schedule_retry(self, job: WebhookJob, exc: DropboxError) -> None:
        if isinstance(exc, DropboxTransientError) and exc.retry_after is not None:
            delay = min(self._max_backoff_seconds, max(0.1, exc.retry_after))
        else:
            delay = min(
                self._max_backoff_seconds,
                self._base_backoff_seconds * (2 ** min(job.attempts, 6)),
            )

        updated = self._store.schedule_job_retry(
            job.id,
            scrub_text(str(exc), self._settings.configured_secrets()),
            delay_seconds=delay,
            max_attempts=self._max_attempts,
        )
        logger.warning(
            "Scheduled webhook job retry",
            extra={
                "job_id": job.id,
                "attempts": updated.attempts,
                "status": updated.status,
                "delay_seconds": delay,
            },
        )

    async def _sync_with_cursor(self, job: WebhookJob) -> ProcessEntriesResult:
        if not self._store.is_baseline_initialized():
            raise BaselineNotInitializedError(
                "Baseline must be initialized before processing sync jobs."
            )
        cursor = self._store.get_cursor()
        if cursor is None:
            return await self._recover_invalid_cursor(job)
        page = await self._client.list_folder_continue(cursor)

        last_result = await process_entries(
            page.entries,
            self._store,
            self._client,
            folder_prefix=self._settings.dropbox_folder_prefix,
            max_markdown_bytes=self._settings.max_markdown_bytes,
            new_cursor=page.cursor,
            job_id=job.id,
            complete_job=not page.has_more,
        )

        while page.has_more:
            page = await self._client.list_folder_continue(page.cursor)
            last_result = await process_entries(
                page.entries,
                self._store,
                self._client,
                folder_prefix=self._settings.dropbox_folder_prefix,
                max_markdown_bytes=self._settings.max_markdown_bytes,
                new_cursor=page.cursor,
                job_id=job.id,
                complete_job=not page.has_more,
            )

        return last_result

    async def _recover_invalid_cursor(self, job: WebhookJob) -> ProcessEntriesResult:
        """Re-list folder from scratch and reconcile against baseline without erasing history."""
        if not self._store.is_baseline_initialized():
            raise BaselineNotInitializedError(
                "Baseline must be initialized before cursor recovery."
            )
        page = await self._client.list_folder(
            self._settings.dropbox_api_folder_path,
            recursive=True,
            include_deleted=True,
        )
        all_entries: list[DropboxEntry] = list(page.entries)
        fresh_cursor = page.cursor

        while page.has_more:
            page = await self._client.list_folder_continue(page.cursor)
            all_entries.extend(page.entries)
            fresh_cursor = page.cursor

        return await process_entries(
            all_entries,
            self._store,
            self._client,
            folder_prefix=self._settings.dropbox_folder_prefix,
            max_markdown_bytes=self._settings.max_markdown_bytes,
            new_cursor=fresh_cursor,
            job_id=job.id,
            complete_job=True,
            detect_missing_from_full_listing=True,
        )
