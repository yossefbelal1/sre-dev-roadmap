"""Structured JSON logging with active secret and markdown-body scrubbing."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from typing import Any

REDACTED = "[REDACTED]"

_SENSITIVE_FIELD_NAMES = frozenset(
    {
        "authorization",
        "x-dropbox-signature",
        "x_dropbox_signature",
        "dropbox_app_key",
        "dropbox_app_secret",
        "dropbox_refresh_token",
        "dropbox_access_token",
        "dropbox_rebaseline_secret",
        "refresh_token",
        "access_token",
        "app_secret",
        "rebaseline_secret",
        "github_token",
        "telegram_bot_token",
        "bot_token",
        "telegram_token",
        "bearer",
        "token",
        "secret",
        "password",
        "body",
        "markdown_body",
        "raw_markdown",
        "raw_body",
        "file_content",
        "content",
        "text_body",
        "private_body",
    }
)

_SCRUB_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-+/=]{6,}"), f"Bearer {REDACTED}"),
    (
        re.compile(r"(?i)(authorization\s*[:=]\s*['\"]?)([^'\"\s,;]+(?:\s+[^'\"\s,;]+)?)"),
        rf"\1{REDACTED}",
    ),
    (
        re.compile(r"(?i)(x-dropbox-signature\s*[:=]\s*['\"]?)([A-Fa-f0-9]{16,}|[^'\"\s,;]+)"),
        rf"\1{REDACTED}",
    ),
    (
        re.compile(
            r"(?i)((?:dropbox_app_key|dropbox_app_secret|dropbox_refresh_token|"
            r"dropbox_access_token|dropbox_rebaseline_secret|github_token|"
            r"app_secret|refresh_token|access_token|rebaseline_secret|client_secret)"
            r"\s*[:=]\s*['\"]?)([^'\"\s,;]+)"
        ),
        rf"\1{REDACTED}",
    ),
    (re.compile(r"\bsl\.[A-Za-z0-9._\-]{12,}"), REDACTED),
    (re.compile(r"\b\d{6,}:[A-Za-z0-9_-]{20,}\b"), REDACTED),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}"), REDACTED),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"), REDACTED),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), REDACTED),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), REDACTED),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"), REDACTED),
    (
        re.compile(
            r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----.*?-----END [^-]+-----", re.S
        ),
        REDACTED,
    ),
)

_STANDARD_LOG_ATTRS = frozenset(
    {
        "name",
        "msg",
        "args",
        "levelname",
        "levelno",
        "pathname",
        "filename",
        "module",
        "exc_info",
        "exc_text",
        "stack_info",
        "lineno",
        "funcName",
        "created",
        "msecs",
        "relativeCreated",
        "thread",
        "threadName",
        "processName",
        "process",
        "message",
        "taskName",
    }
)


def scrub_text(text: str, extra_secrets: Iterable[str] = ()) -> str:
    """Scrub tokens, signatures, headers, and explicit secrets from a string."""
    cleaned = text
    for secret in extra_secrets:
        if secret and len(secret) >= 4:
            cleaned = cleaned.replace(secret, REDACTED)
    for pattern, replacement in _SCRUB_PATTERNS:
        cleaned = pattern.sub(replacement, cleaned)
    return cleaned


def sanitize_log_value(
    value: Any,
    extra_secrets: Iterable[str] = (),
    *,
    key_hint: str | None = None,
) -> Any:
    """Recursively sanitize structured log values and redact sensitive keys."""
    if key_hint is not None:
        normalized_key = key_hint.strip().lower().replace("-", "_")
        if normalized_key in _SENSITIVE_FIELD_NAMES:
            return REDACTED

    if isinstance(value, str):
        return scrub_text(value, extra_secrets=extra_secrets)
    if isinstance(value, bytes):
        return REDACTED
    if isinstance(value, Mapping):
        return {
            str(k): sanitize_log_value(v, extra_secrets=extra_secrets, key_hint=str(k))
            for k, v in value.items()
        }
    if isinstance(value, list | tuple):
        return [sanitize_log_value(item, extra_secrets=extra_secrets) for item in value]
    if isinstance(value, int | float | bool) or value is None:
        return value
    return scrub_text(str(value), extra_secrets=extra_secrets)


class JsonLogFormatter(logging.Formatter):
    """JSON log formatter that strips secrets, auth headers, and markdown bodies."""

    def __init__(self, extra_secrets: Iterable[str] = ()) -> None:
        super().__init__()
        self._extra_secrets: tuple[str, ...] = tuple(s for s in extra_secrets if s)

    def set_secrets(self, secrets: Iterable[str]) -> None:
        """Update registered secret literals to scrub from emitted logs."""
        self._extra_secrets = tuple(s for s in secrets if s)

    def format(self, record: logging.LogRecord) -> str:
        ts = datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat()
        payload: dict[str, Any] = {
            "timestamp": ts,
            "level": record.levelname,
            "logger": record.name,
            "message": scrub_text(record.getMessage(), extra_secrets=self._extra_secrets),
        }

        extras: dict[str, Any] = {}
        for key, value in record.__dict__.items():
            if key in _STANDARD_LOG_ATTRS or key.startswith("_"):
                continue
            extras[key] = sanitize_log_value(
                value,
                extra_secrets=self._extra_secrets,
                key_hint=key,
            )

        if extras:
            payload["context"] = extras

        if record.exc_info:
            exc_text = self.formatException(record.exc_info)
            payload["exception"] = scrub_text(exc_text, extra_secrets=self._extra_secrets)

        return json.dumps(payload, ensure_ascii=True, separators=(",", ":"))


def configure_logging(
    level: str = "INFO",
    secrets: Iterable[str] = (),
    logger_name: str = "dropbox_sync",
) -> logging.Logger:
    """Configure a logger with the scrubbing JsonLogFormatter."""
    logger = logging.getLogger(logger_name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    formatter = JsonLogFormatter(extra_secrets=secrets)

    if not logger.handlers:
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
    else:
        for existing_handler in logger.handlers:
            existing_handler.setFormatter(formatter)

    logger.propagate = False
    return logger
