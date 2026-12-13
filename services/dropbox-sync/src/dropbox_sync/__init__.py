"""Dropbox progress synchronization and tamper-detection package."""

from __future__ import annotations

from dropbox_sync.config import SyncSettings
from dropbox_sync.db import SyncStore
from dropbox_sync.integrity import BaselineNotInitializedError, UnauthorizedRebaselineError
from dropbox_sync.models import (
    DropboxEntry,
    DropboxListFolderResult,
    IntegrityIncident,
    MasterProfileOutboxItem,
    ProcessingEvent,
    SanitizedProgressEvent,
    TrackedFile,
    WatchdogAlertState,
    WebhookJob,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "BaselineNotInitializedError",
    "DropboxEntry",
    "DropboxListFolderResult",
    "IntegrityIncident",
    "MasterProfileOutboxItem",
    "ProcessingEvent",
    "SanitizedProgressEvent",
    "SyncSettings",
    "SyncStore",
    "TrackedFile",
    "UnauthorizedRebaselineError",
    "WatchdogAlertState",
    "WebhookJob",
]
