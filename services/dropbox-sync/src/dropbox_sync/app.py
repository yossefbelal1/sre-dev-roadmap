"""FastAPI application factory and lifespan wiring for dropbox-sync."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.dropbox_client import DropboxClient, DropboxReadWriteClient, HttpxDropboxClient
from dropbox_sync.github_dispatcher import GitHubDispatcher, HttpxGitHubDispatcher
from dropbox_sync.logging_utils import configure_logging
from dropbox_sync.master_profile import MasterProfileWriter
from dropbox_sync.webhook import build_webhook_router
from dropbox_sync.worker import SyncWorker


def create_app(
    settings: SyncSettings | None = None,
    *,
    store: SyncStore | None = None,
    client: DropboxClient | None = None,
    dispatcher: GitHubDispatcher | None = None,
    master_profile_writer: MasterProfileWriter | None = None,
    worker: SyncWorker | None = None,
    start_worker: bool = True,
) -> FastAPI:
    """Construct the FastAPI application for the Dropbox sync service."""
    resolved_settings = settings or SyncSettings.from_env()
    configure_logging(
        level=resolved_settings.log_level,
        secrets=resolved_settings.configured_secrets(),
    )

    owns_store = store is None
    resolved_store = store or SyncStore(
        resolved_settings.db_path,
        folder_prefix=resolved_settings.dropbox_folder_prefix,
    )

    owns_client = client is None
    resolved_client: DropboxClient = client or HttpxDropboxClient(
        resolved_settings.dropbox_access_token,
        app_key=resolved_settings.dropbox_app_key,
        app_secret=resolved_settings.dropbox_app_secret,
        refresh_token=resolved_settings.dropbox_refresh_token,
    )

    owns_dispatcher = dispatcher is None and resolved_settings.github_dispatch_enabled
    resolved_dispatcher: GitHubDispatcher | None = dispatcher
    if resolved_dispatcher is None and resolved_settings.github_dispatch_enabled:
        resolved_dispatcher = HttpxGitHubDispatcher(
            token=resolved_settings.github_token,
            repository=resolved_settings.github_repository,
            workflow_id=resolved_settings.github_workflow_id,
            ref=resolved_settings.github_workflow_ref,
            api_base=resolved_settings.github_api_base,
        )

    resolved_writer: MasterProfileWriter | None = master_profile_writer
    if resolved_writer is None and resolved_settings.master_profile_enabled:
        if not isinstance(resolved_client, DropboxReadWriteClient):
            raise TypeError(
                "Configured Dropbox client must implement DropboxReadWriteClient "
                "when DROPBOX_MASTER_PROFILE_PATH is set."
            )
        resolved_writer = MasterProfileWriter(
            resolved_client,
            profile_path=resolved_settings.dropbox_master_profile_path,
            expected_profile_path=resolved_settings.expected_master_profile_path,
        )

    resolved_worker = worker or SyncWorker(
        settings=resolved_settings,
        store=resolved_store,
        client=resolved_client,
        dispatcher=resolved_dispatcher,
        master_profile_writer=resolved_writer,
    )

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        if start_worker:
            await resolved_worker.start()
        try:
            yield
        finally:
            if start_worker:
                await resolved_worker.stop()
            if owns_dispatcher and isinstance(resolved_dispatcher, HttpxGitHubDispatcher):
                await resolved_dispatcher.aclose()
            if owns_client and isinstance(resolved_client, HttpxDropboxClient):
                await resolved_client.aclose()
            if owns_store:
                resolved_store.close()

    application = FastAPI(
        title="dropbox-sync",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.state.settings = resolved_settings
    application.state.store = resolved_store
    application.state.dropbox_client = resolved_client
    application.state.github_dispatcher = resolved_dispatcher
    application.state.master_profile_writer = resolved_writer
    application.state.worker = resolved_worker

    application.include_router(
        build_webhook_router(
            settings=resolved_settings,
            store=resolved_store,
            worker=resolved_worker,
        )
    )
    return application


_default_app: FastAPI | None = None


def __getattr__(name: str) -> FastAPI:
    """Lazily instantiate default FastAPI app when accessed as dropbox_sync.app:app."""
    global _default_app
    if name == "app":
        if _default_app is None:
            _default_app = create_app()
        return _default_app
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
