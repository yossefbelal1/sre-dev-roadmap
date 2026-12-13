"""Strict Markdown frontmatter validator for Documents/Progress Updates/."""

from __future__ import annotations

import ipaddress
import re
from collections.abc import Hashable
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Any, cast
from urllib.parse import urlparse

import yaml

from dropbox_sync.config import DEFAULT_FOLDER_PREFIX, normalize_folder_prefix
from dropbox_sync.models import SanitizedProgressEvent

ALLOWED_STATUSES = frozenset(
    {
        "Not Started",
        "In Progress",
        "Studied",
        "Quiz Completed",
        "Reviewed",
        "Completed",
        "Needs Review",
        "Blocked",
    }
)
REQUIRED_FIELDS = frozenset({"item_id", "status", "updated_at", "summary"})
OPTIONAL_FIELDS = frozenset({"evidence_url", "confirm_completed"})
ALLOWED_FIELDS = REQUIRED_FIELDS | OPTIONAL_FIELDS

_ITEM_ID_RE = re.compile(r"^[a-z0-9-]+$")
_ISO_DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
_ISO_DATETIME_RE = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})$"
)

_SUMMARY_FORBIDDEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("GitHub classic PAT", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("GitHub fine-grained PAT", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("GitHub OAuth/App token", re.compile(r"gh[ousr]_[A-Za-z0-9]{20,}")),
    ("OpenAI/API sk- token", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("Dropbox token", re.compile(r"\bsl\.[A-Za-z0-9._\-]{12,}")),
    ("Bearer token", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-+/=]{8,}")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("JWT token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("Email address", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    (
        "Phone number",
        re.compile(r"(?:\+[0-9]{1,3}[\s-]?)?\(?[0-9]{3}\)?[-.\s][0-9]{3}[-.\s][0-9]{4}"),
    ),
    (
        "Local user path",
        re.compile(
            r"(?:[A-Za-z]:\\\\?(?:Users|Dev Courses)\\\\?|"
            r"/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/)"
        ),
    ),
    (
        "Private personal/financial/health/secret keyword",
        re.compile(
            r"\b(?:salary|income|bank account|iban|passport|national id|ssn|"
            r"medical|diagnosis|medication|family emergency|marital|"
            r"master[-_ ]profile|password|api_key|secret_key|access_token)\b",
            re.IGNORECASE,
        ),
    ),
)


class MarkdownValidationError(ValueError):
    """Raised when a Dropbox markdown path or frontmatter violates strict rules."""

    def __init__(self, message: str, *, error_code: str = "validation_error") -> None:
        super().__init__(message)
        self.error_code = error_code


class StrictYamlLoader(yaml.SafeLoader):
    """PyYAML SafeLoader subclass that rejects duplicate YAML mapping keys."""


def _construct_mapping_no_duplicates(
    loader: StrictYamlLoader,
    node: yaml.MappingNode,
    deep: bool = False,
) -> dict[Any, Any]:
    any_loader = cast(Any, loader)
    any_loader.flatten_mapping(node)
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = any_loader.construct_object(key_node, deep=deep)
        if not isinstance(key, Hashable):
            raise MarkdownValidationError(
                "YAML mapping keys must be hashable.",
                error_code="invalid_yaml_key",
            )
        if key in mapping:
            raise MarkdownValidationError(
                f"Duplicate YAML key detected: {key!r}",
                error_code="duplicate_yaml_key",
            )
        mapping[key] = any_loader.construct_object(value_node, deep=deep)
    return mapping


StrictYamlLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_mapping_no_duplicates,
)


@dataclass(frozen=True)
class ValidatedFrontmatter:
    """Validated frontmatter fields with markdown body completely discarded."""

    item_id: str
    status: str
    updated_at: str
    summary: str
    evidence_url: str | None
    confirm_completed: bool
    normalized_path_lower: str


def normalize_and_validate_markdown_path(
    path: str,
    *,
    allowed_prefix: str = DEFAULT_FOLDER_PREFIX,
) -> str:
    """Validate and normalize a Dropbox markdown path under the approved prefix.

    Returns canonical lowercase Dropbox path (starting with '/').
    """
    if not isinstance(path, str) or not path.strip():
        raise MarkdownValidationError(
            "File path must be a non-empty string.", error_code="invalid_path"
        )
    if "\x00" in path:
        raise MarkdownValidationError(
            "File path must not contain null bytes.", error_code="invalid_path"
        )
    if "\\" in path:
        raise MarkdownValidationError(
            "File path must use forward slashes only.", error_code="invalid_path"
        )
    if any(ord(ch) < 32 for ch in path):
        raise MarkdownValidationError(
            "File path contains control characters.", error_code="invalid_path"
        )

    raw_segments = path.lstrip("/").split("/")
    if any(seg in {"", ".", ".."} for seg in raw_segments):
        raise MarkdownValidationError(
            "File path contains empty or traversal segments.",
            error_code="path_traversal",
        )

    canonical_rel = "/".join(raw_segments)
    normalized_prefix = normalize_folder_prefix(allowed_prefix)
    if not canonical_rel.lower().startswith(normalized_prefix.lower()):
        raise MarkdownValidationError(
            f"Path is outside approved prefix {normalized_prefix!r}.",
            error_code="outside_approved_prefix",
        )

    filename = raw_segments[-1]
    if not filename.lower().endswith(".md") or len(filename) <= 3:
        raise MarkdownValidationError(
            "Only non-empty .md markdown files are allowed.",
            error_code="invalid_extension",
        )

    return "/" + canonical_rel.lower()


def validate_public_https_url(url: str) -> str:
    """Validate an optional public HTTPS evidence URL."""
    if not isinstance(url, str) or not url.strip():
        raise MarkdownValidationError(
            "evidence_url must be a non-empty string.", error_code="invalid_url"
        )
    if any(ch.isspace() for ch in url):
        raise MarkdownValidationError(
            "evidence_url must not contain whitespace.", error_code="invalid_url"
        )
    parsed = urlparse(url)
    if parsed.scheme.lower() != "https" or not parsed.netloc or not parsed.hostname:
        raise MarkdownValidationError(
            "evidence_url must be a valid public https:// URL.",
            error_code="invalid_url",
        )

    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost", "localhost.localdomain"} or host.endswith(
        (".local", ".internal", ".localhost")
    ):
        raise MarkdownValidationError(
            "evidence_url must not target localhost or internal hostnames.",
            error_code="invalid_url",
        )

    try:
        ip_obj = ipaddress.ip_address(host)
    except ValueError:
        if "." not in host:
            raise MarkdownValidationError(
                "evidence_url hostname must be a public domain.",
                error_code="invalid_url",
            ) from None
    else:
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            raise MarkdownValidationError(
                "evidence_url must not target private or loopback IP addresses.",
                error_code="invalid_url",
            )

    return url


def _validate_updated_at(value: Any) -> str:
    """Strictly validate ISO-8601 date or timestamp without bool/int coercion."""
    if isinstance(value, bool | int | float) or value is None:
        raise MarkdownValidationError(
            "updated_at must be a strict ISO-8601 date/timestamp, not bool or number.",
            error_code="invalid_updated_at",
        )

    if isinstance(value, datetime):
        if value.tzinfo is None:
            raise MarkdownValidationError(
                "updated_at datetime must include an explicit timezone offset or Z.",
                error_code="invalid_updated_at",
            )
        return value.astimezone(timezone.utc).isoformat()

    if isinstance(value, date):
        return value.isoformat()

    if not isinstance(value, str):
        raise MarkdownValidationError(
            "updated_at must be an ISO-8601 string.",
            error_code="invalid_updated_at",
        )

    candidate = value.strip()
    if _ISO_DATE_RE.match(candidate):
        try:
            parsed_date = date.fromisoformat(candidate)
        except ValueError as exc:
            raise MarkdownValidationError(
                "updated_at is not a valid calendar date.",
                error_code="invalid_updated_at",
            ) from exc
        return parsed_date.isoformat()

    if _ISO_DATETIME_RE.match(candidate):
        normalized = candidate.replace("Z", "+00:00")
        try:
            parsed_dt = datetime.fromisoformat(normalized)
        except ValueError as exc:
            raise MarkdownValidationError(
                "updated_at is not a valid ISO-8601 timestamp.",
                error_code="invalid_updated_at",
            ) from exc
        if parsed_dt.tzinfo is None:
            raise MarkdownValidationError(
                "updated_at timestamp must include timezone.",
                error_code="invalid_updated_at",
            )
        return parsed_dt.astimezone(timezone.utc).isoformat()

    raise MarkdownValidationError(
        "updated_at must match YYYY-MM-DD or full ISO-8601 UTC/offset timestamp.",
        error_code="invalid_updated_at",
    )


def _validate_summary(value: Any) -> str:
    if not isinstance(value, str):
        raise MarkdownValidationError("summary must be a string.", error_code="invalid_summary")
    cleaned = value.strip()
    if len(cleaned) < 3 or len(cleaned) > 1000:
        raise MarkdownValidationError(
            "summary must be between 3 and 1000 characters.",
            error_code="invalid_summary",
        )
    for label, pattern in _SUMMARY_FORBIDDEN_PATTERNS:
        if pattern.search(cleaned):
            raise MarkdownValidationError(
                f"summary rejected by privacy/secret filter ({label}).",
                error_code="sensitive_summary",
            )
    return cleaned


def _extract_frontmatter_yaml(markdown_text: str) -> str:
    lines = markdown_text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise MarkdownValidationError(
            "Markdown file must begin with YAML frontmatter '---'.",
            error_code="missing_frontmatter",
        )
    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise MarkdownValidationError(
            "Markdown frontmatter is missing closing '---'.",
            error_code="unclosed_frontmatter",
        )
    return "\n".join(lines[1:end_idx])


def validate_progress_markdown(
    path: str,
    raw_bytes: bytes,
    *,
    allowed_prefix: str = DEFAULT_FOLDER_PREFIX,
    max_bytes: int = 65536,
) -> ValidatedFrontmatter:
    """Validate path, byte limit, strict YAML frontmatter, and discard body completely."""
    normalized_path_lower = normalize_and_validate_markdown_path(
        path,
        allowed_prefix=allowed_prefix,
    )

    if not isinstance(raw_bytes, bytes | bytearray):
        raise MarkdownValidationError("raw_bytes must be bytes.", error_code="invalid_payload")
    if len(raw_bytes) > max_bytes:
        raise MarkdownValidationError(
            f"Markdown payload exceeds max_bytes ({len(raw_bytes)} > {max_bytes}).",
            error_code="payload_too_large",
        )

    try:
        decoded = bytes(raw_bytes).decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise MarkdownValidationError(
            "Markdown file must be valid UTF-8.",
            error_code="invalid_utf8",
        ) from exc

    frontmatter_yaml = _extract_frontmatter_yaml(decoded)
    # Discard full markdown text immediately so body is never retained or logged.
    del decoded

    try:
        parsed = yaml.load(frontmatter_yaml, Loader=StrictYamlLoader)
    except MarkdownValidationError:
        raise
    except yaml.YAMLError as exc:
        raise MarkdownValidationError(
            "Invalid YAML frontmatter syntax.",
            error_code="invalid_yaml",
        ) from exc

    if not isinstance(parsed, dict):
        raise MarkdownValidationError(
            "YAML frontmatter must be a key-value mapping.",
            error_code="invalid_frontmatter_type",
        )

    keys = set(parsed.keys())
    if not all(isinstance(k, str) for k in keys):
        raise MarkdownValidationError(
            "All frontmatter keys must be strings.",
            error_code="invalid_frontmatter_key",
        )

    unknown = sorted(keys - ALLOWED_FIELDS)
    if unknown:
        raise MarkdownValidationError(
            f"Unknown frontmatter fields rejected: {unknown}",
            error_code="unknown_fields",
        )

    missing = sorted(REQUIRED_FIELDS - keys)
    if missing:
        raise MarkdownValidationError(
            f"Missing required frontmatter fields: {missing}",
            error_code="missing_fields",
        )

    raw_item_id = parsed["item_id"]
    if not isinstance(raw_item_id, str) or not _ITEM_ID_RE.match(raw_item_id):
        raise MarkdownValidationError(
            "item_id must match ^[a-z0-9-]+$.",
            error_code="invalid_item_id",
        )

    raw_status = parsed["status"]
    if not isinstance(raw_status, str) or raw_status not in ALLOWED_STATUSES:
        raise MarkdownValidationError(
            f"status must be one of {sorted(ALLOWED_STATUSES)}.",
            error_code="invalid_status",
        )

    updated_at = _validate_updated_at(parsed["updated_at"])
    summary = _validate_summary(parsed["summary"])

    raw_evidence = parsed.get("evidence_url")
    evidence_url: str | None = None
    if raw_evidence is not None:
        if isinstance(raw_evidence, str) and raw_evidence.strip() == "":
            evidence_url = None
        else:
            evidence_url = validate_public_https_url(raw_evidence)

    has_confirm_key = "confirm_completed" in parsed
    raw_confirm = parsed.get("confirm_completed")
    if has_confirm_key:
        if not isinstance(raw_confirm, bool):
            raise MarkdownValidationError(
                "confirm_completed must be an explicit YAML boolean (true or false).",
                error_code="invalid_confirm_completed",
            )
        if raw_status == "Completed" and raw_confirm is False:
            raise MarkdownValidationError(
                "Completed record cannot explicitly set confirm_completed: false.",
                error_code="missing_confirm_completed",
            )
        confirm_completed = raw_confirm
    else:
        confirm_completed = raw_status == "Completed"

    return ValidatedFrontmatter(
        item_id=raw_item_id,
        status=raw_status,
        updated_at=updated_at,
        summary=summary,
        evidence_url=evidence_url,
        confirm_completed=confirm_completed,
        normalized_path_lower=normalized_path_lower,
    )


def build_sanitized_progress_event(
    validated: ValidatedFrontmatter,
    *,
    source_path: str,
    file_id: str | None = None,
    rev: str | None = None,
    content_hash: str | None = None,
    recorded_at: datetime | None = None,
) -> SanitizedProgressEvent:
    """Create a body-free SanitizedProgressEvent from validated frontmatter."""
    return SanitizedProgressEvent(
        item_id=validated.item_id,
        status=validated.status,
        updated_at=validated.updated_at,
        summary=validated.summary,
        evidence_url=validated.evidence_url,
        confirm_completed=validated.confirm_completed,
        source_path=source_path,
        file_id=file_id,
        rev=rev,
        content_hash=content_hash,
        recorded_at=recorded_at or datetime.now(timezone.utc),
    )
