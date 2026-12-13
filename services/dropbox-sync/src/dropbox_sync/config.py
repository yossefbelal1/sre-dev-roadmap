"""Runtime configuration for the dropbox-sync service."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from dropbox_sync.master_profile import INTENDED_MASTER_PROFILE_PATH, validate_master_profile_path

DEFAULT_FOLDER_PREFIX = "Documents/Progress Updates/"
DEFAULT_DB_PATH = "./data/dropbox_sync.sqlite3"
DEFAULT_WEBHOOK_MAX_BYTES = 65536
DEFAULT_WORKER_POLL_SECONDS = 5.0
DEFAULT_MAX_MARKDOWN_BYTES = 65536
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_GITHUB_REPOSITORY = "yossefbelal1/sre-dev-roadmap"
DEFAULT_GITHUB_WORKFLOW_ID = "update-progress.yml"
DEFAULT_GITHUB_WORKFLOW_REF = "main"
DEFAULT_GITHUB_API_BASE = "https://api.github.com"
DEFAULT_OUTBOX_STUCK_SECONDS = 300.0
DEFAULT_WATCHDOG_COOLDOWN_SECONDS = 900.0
DEFAULT_INCIDENT_RECENT_SECONDS = 86400.0

_VALID_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})


def normalize_folder_prefix(prefix: str) -> str:
    """Normalize and validate the approved Dropbox folder prefix."""
    if "\x00" in prefix:
        raise ValueError("DROPBOX_FOLDER_PREFIX must not contain null bytes.")
    cleaned = prefix.replace("\\", "/").strip().lstrip("/")
    if not cleaned:
        raise ValueError("DROPBOX_FOLDER_PREFIX must not be empty.")
    segments = [seg for seg in cleaned.split("/") if seg]
    if any(seg in {".", ".."} for seg in segments):
        raise ValueError("DROPBOX_FOLDER_PREFIX must not contain traversal segments.")
    return "/".join(segments) + "/"


def _parse_positive_int(raw: str, name: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer.") from exc
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return value


def _parse_positive_float(raw: str, name: str) -> float:
    try:
        value = float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number.") from exc
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return value


def _parse_non_negative_float(raw: str, name: str) -> float:
    try:
        value = float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number.") from exc
    if value < 0:
        raise ValueError(f"{name} must be greater than or equal to zero.")
    return value


def _parse_bool(raw: str, name: str, *, default: bool = False) -> bool:
    normalized = raw.strip().lower()
    if not normalized:
        return default
    if normalized in {"true", "1", "yes", "on"}:
        return True
    if normalized in {"false", "0", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean ('true' or 'false').")


@dataclass(frozen=True)
class SyncSettings:
    """Validated settings loaded from environment variables."""

    dropbox_app_key: str = ""
    dropbox_app_secret: str = ""
    dropbox_refresh_token: str = ""
    dropbox_access_token: str = ""
    dropbox_folder_prefix: str = DEFAULT_FOLDER_PREFIX
    dropbox_db_path: str = DEFAULT_DB_PATH
    dropbox_webhook_max_bytes: int = DEFAULT_WEBHOOK_MAX_BYTES
    dropbox_worker_poll_seconds: float = DEFAULT_WORKER_POLL_SECONDS
    dropbox_rebaseline_secret: str = ""
    max_markdown_bytes: int = DEFAULT_MAX_MARKDOWN_BYTES
    log_level: str = DEFAULT_LOG_LEVEL
    github_token: str = ""
    github_repository: str = DEFAULT_GITHUB_REPOSITORY
    github_workflow_id: str = DEFAULT_GITHUB_WORKFLOW_ID
    github_workflow_ref: str = DEFAULT_GITHUB_WORKFLOW_REF
    github_api_base: str = DEFAULT_GITHUB_API_BASE
    outbox_stuck_seconds: float = DEFAULT_OUTBOX_STUCK_SECONDS
    watchdog_cooldown_seconds: float = DEFAULT_WATCHDOG_COOLDOWN_SECONDS
    incident_recent_seconds: float = DEFAULT_INCIDENT_RECENT_SECONDS
    watchdog_telegram_enabled: bool = False
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    dropbox_master_profile_path: str = ""
    expected_master_profile_path: str = INTENDED_MASTER_PROFILE_PATH

    def __post_init__(self) -> None:
        normalized_prefix = normalize_folder_prefix(self.dropbox_folder_prefix)
        object.__setattr__(self, "dropbox_folder_prefix", normalized_prefix)
        if self.dropbox_webhook_max_bytes <= 0:
            raise ValueError("dropbox_webhook_max_bytes must be positive.")
        if self.dropbox_worker_poll_seconds <= 0:
            raise ValueError("dropbox_worker_poll_seconds must be positive.")
        if self.max_markdown_bytes <= 0:
            raise ValueError("max_markdown_bytes must be positive.")
        if self.outbox_stuck_seconds <= 0:
            raise ValueError("outbox_stuck_seconds must be positive.")
        if self.watchdog_cooldown_seconds < 0:
            raise ValueError("watchdog_cooldown_seconds must be non-negative.")
        if self.incident_recent_seconds <= 0:
            raise ValueError("incident_recent_seconds must be positive.")
        level = self.log_level.upper().strip()
        if level not in _VALID_LOG_LEVELS:
            raise ValueError(f"Unsupported LOG_LEVEL: {self.log_level!r}")
        object.__setattr__(self, "log_level", level)
        if self.dropbox_refresh_token and (not self.dropbox_app_key or not self.dropbox_app_secret):
            raise ValueError(
                "DROPBOX_REFRESH_TOKEN requires both DROPBOX_APP_KEY and DROPBOX_APP_SECRET."
            )
        if self.dropbox_master_profile_path.strip():
            canonical_mp_path = validate_master_profile_path(
                self.dropbox_master_profile_path,
                expected_path=self.expected_master_profile_path,
            )
            object.__setattr__(self, "dropbox_master_profile_path", canonical_mp_path)

    @property
    def dropbox_api_folder_path(self) -> str:
        """Return folder path formatted for Dropbox API v2 (/prefix without trailing slash)."""
        trimmed = self.dropbox_folder_prefix.strip("/")
        return f"/{trimmed}" if trimmed else ""

    @property
    def db_path(self) -> Path | str:
        """Return Path for SQLite file or ':memory:' sentinel."""
        if self.dropbox_db_path == ":memory:":
            return ":memory:"
        return Path(self.dropbox_db_path)

    @property
    def dropbox_oauth_refresh_enabled(self) -> bool:
        """Return whether OAuth2 refresh-token renewal is configured."""
        return bool(
            self.dropbox_app_key.strip()
            and self.dropbox_app_secret.strip()
            and self.dropbox_refresh_token.strip()
        )

    @property
    def github_dispatch_enabled(self) -> bool:
        """Return whether outbound GitHub workflow_dispatch forwarding is configured."""
        return bool(self.github_token.strip() and self.github_repository.strip())

    @property
    def master_profile_enabled(self) -> bool:
        """Return whether append-only Master Profile sync is configured."""
        return bool(self.dropbox_master_profile_path.strip())

    @property
    def watchdog_telegram_configured(self) -> bool:
        """Return whether watchdog Telegram alerting is explicitly enabled and configured."""
        return bool(
            self.watchdog_telegram_enabled
            and self.telegram_bot_token.strip()
            and self.telegram_chat_id.strip()
        )

    def configured_secrets(self) -> tuple[str, ...]:
        """Return non-empty secret strings for log scrubbing."""
        return tuple(
            secret
            for secret in (
                self.dropbox_app_secret,
                self.dropbox_refresh_token,
                self.dropbox_access_token,
                self.dropbox_rebaseline_secret,
                self.github_token,
                self.telegram_bot_token,
            )
            if secret
        )

    @classmethod
    def from_env(
        cls,
        env: Mapping[str, str] | None = None,
        *,
        require_secrets: bool = False,
    ) -> SyncSettings:
        """Load and validate settings from environment variables."""
        source = os.environ if env is None else env

        app_key = source.get("DROPBOX_APP_KEY", "").strip()
        app_secret = source.get("DROPBOX_APP_SECRET", "").strip()
        refresh_token = source.get("DROPBOX_REFRESH_TOKEN", "").strip()
        access_token = source.get("DROPBOX_ACCESS_TOKEN", "").strip()
        rebaseline_secret = source.get("DROPBOX_REBASELINE_SECRET", "").strip()

        if require_secrets:
            if not app_secret:
                raise ValueError("DROPBOX_APP_SECRET is required.")
            if not access_token and not (app_key and refresh_token):
                raise ValueError(
                    "Either DROPBOX_ACCESS_TOKEN or "
                    "(DROPBOX_APP_KEY and DROPBOX_REFRESH_TOKEN) is required."
                )

        folder_prefix = normalize_folder_prefix(
            source.get("DROPBOX_FOLDER_PREFIX", DEFAULT_FOLDER_PREFIX)
        )
        db_path = source.get("DROPBOX_DB_PATH", DEFAULT_DB_PATH).strip() or DEFAULT_DB_PATH
        webhook_max_bytes = _parse_positive_int(
            source.get("DROPBOX_WEBHOOK_MAX_BYTES", str(DEFAULT_WEBHOOK_MAX_BYTES)),
            "DROPBOX_WEBHOOK_MAX_BYTES",
        )
        worker_poll_seconds = _parse_positive_float(
            source.get("DROPBOX_WORKER_POLL_SECONDS", str(DEFAULT_WORKER_POLL_SECONDS)),
            "DROPBOX_WORKER_POLL_SECONDS",
        )
        max_markdown_bytes = _parse_positive_int(
            source.get("MAX_MARKDOWN_BYTES", str(DEFAULT_MAX_MARKDOWN_BYTES)),
            "MAX_MARKDOWN_BYTES",
        )
        log_level = source.get("LOG_LEVEL", DEFAULT_LOG_LEVEL).strip().upper()
        github_token = source.get("GITHUB_TOKEN", "").strip()
        github_repository = (
            source.get("GITHUB_REPOSITORY", DEFAULT_GITHUB_REPOSITORY).strip()
            or DEFAULT_GITHUB_REPOSITORY
        )
        github_workflow_id = (
            source.get("GITHUB_WORKFLOW_ID", DEFAULT_GITHUB_WORKFLOW_ID).strip()
            or DEFAULT_GITHUB_WORKFLOW_ID
        )
        github_workflow_ref = (
            source.get("GITHUB_WORKFLOW_REF", DEFAULT_GITHUB_WORKFLOW_REF).strip()
            or DEFAULT_GITHUB_WORKFLOW_REF
        )
        github_api_base = (
            source.get("GITHUB_API_BASE", DEFAULT_GITHUB_API_BASE).strip().rstrip("/")
            or DEFAULT_GITHUB_API_BASE
        )
        outbox_stuck_seconds = _parse_positive_float(
            source.get("DROPBOX_SYNC_OUTBOX_STUCK_SECONDS", str(DEFAULT_OUTBOX_STUCK_SECONDS)),
            "DROPBOX_SYNC_OUTBOX_STUCK_SECONDS",
        )
        watchdog_cooldown_seconds = _parse_non_negative_float(
            source.get(
                "DROPBOX_SYNC_WATCHDOG_COOLDOWN_SECONDS",
                str(DEFAULT_WATCHDOG_COOLDOWN_SECONDS),
            ),
            "DROPBOX_SYNC_WATCHDOG_COOLDOWN_SECONDS",
        )
        incident_recent_seconds = _parse_positive_float(
            source.get(
                "DROPBOX_SYNC_INCIDENT_RECENT_SECONDS",
                str(DEFAULT_INCIDENT_RECENT_SECONDS),
            ),
            "DROPBOX_SYNC_INCIDENT_RECENT_SECONDS",
        )
        watchdog_telegram_enabled = _parse_bool(
            source.get("DROPBOX_SYNC_WATCHDOG_TELEGRAM_ENABLED", "false"),
            "DROPBOX_SYNC_WATCHDOG_TELEGRAM_ENABLED",
            default=False,
        )
        telegram_bot_token = source.get("TELEGRAM_BOT_TOKEN", "").strip()
        telegram_chat_id = source.get("TELEGRAM_CHAT_ID", "").strip()
        master_profile_path = source.get("DROPBOX_MASTER_PROFILE_PATH", "").strip()

        return cls(
            dropbox_app_key=app_key,
            dropbox_app_secret=app_secret,
            dropbox_refresh_token=refresh_token,
            dropbox_access_token=access_token,
            dropbox_folder_prefix=folder_prefix,
            dropbox_db_path=db_path,
            dropbox_webhook_max_bytes=webhook_max_bytes,
            dropbox_worker_poll_seconds=worker_poll_seconds,
            dropbox_rebaseline_secret=rebaseline_secret,
            max_markdown_bytes=max_markdown_bytes,
            log_level=log_level,
            github_token=github_token,
            github_repository=github_repository,
            github_workflow_id=github_workflow_id,
            github_workflow_ref=github_workflow_ref,
            github_api_base=github_api_base,
            outbox_stuck_seconds=outbox_stuck_seconds,
            watchdog_cooldown_seconds=watchdog_cooldown_seconds,
            incident_recent_seconds=incident_recent_seconds,
            watchdog_telegram_enabled=watchdog_telegram_enabled,
            telegram_bot_token=telegram_bot_token,
            telegram_chat_id=telegram_chat_id,
            dropbox_master_profile_path=master_profile_path,
        )
