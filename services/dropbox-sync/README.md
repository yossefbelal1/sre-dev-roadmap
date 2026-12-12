# Dropbox Sync Service (Milestone 1)

Standalone, privacy-preserving synchronization service for `Documents/Progress Updates/` Markdown files in Dropbox. Milestone 1 implements verified webhook ingestion, single-worker Dropbox cursor synchronization, strict YAML frontmatter validation, SQLite WAL state persistence, and append-only tamper detection with quarantine and sanitized alerting.

## Architecture Overview

`dropbox-sync` separates fast HTTP webhook ingestion from serialized background synchronization so Dropbox webhook timeouts are never violated and concurrent cursor races cannot occur:

```mermaid
flowchart LR
    DBX["Dropbox Webhook"] -->|"GET challenge / POST signed payload"| WH["FastAPI Router (webhook.py)"]
    WH -->|"413 / 401 / 400 checks, enqueue job, 200 OK"| DB["SQLite WAL Store (db.py)"]
    WH -.->|"asyncio.Event notify"| WK["Single Async SyncWorker (worker.py)"]
    DB -->|"claim pending job under asyncio.Lock"| WK
    WK -->|"list_folder / list_folder/continue / download"| API["Dropbox API Client (dropbox_client.py)"]
    WK -->|"path, size, StrictYamlLoader, PII guard"| VAL["Markdown Validator (validator.py)"]
    WK -->|"append-only baseline & mutation checks"| INT["Integrity Engine (integrity.py)"]
    INT -->|"atomic cursor + events + incidents + quarantine"| DB
    CLI["Admin CLI (cli.py)"] -->|"init-baseline / authorized rebaseline"| INT
```

### Component Responsibilities

| Module | Responsibility |
| --- | --- |
| [`config.py`](src/dropbox_sync/config.py) | Loads `SyncSettings.from_env()` with path normalization, size/poll bounds, and secret tracking. |
| [`logging_utils.py`](src/dropbox_sync/logging_utils.py) | Structured JSON log formatter that scrubs Bearer tokens, signatures, configured secrets, and private content. |
| [`models.py`](src/dropbox_sync/models.py) | Typed immutable/state dataclasses (`DropboxEntry`, `WebhookJob`, `TrackedFile`, `ProcessingEvent`, `IntegrityIncident`, `SanitizedProgressEvent`). Markdown bodies are never modeled or stored. |
| [`db.py`](src/dropbox_sync/db.py) | `SyncStore` managing SQLite WAL persistence, `schema_migrations`, job queueing/recovery, and atomic state commits. |
| [`dropbox_client.py`](src/dropbox_sync/dropbox_client.py) | `DropboxClient` protocol and `HttpxDropboxClient` wrapping `/2/files/list_folder`, `/2/files/list_folder/continue`, and `/2/files/download` with typed transient, invalid-cursor, and auth errors. |
| [`validator.py`](src/dropbox_sync/validator.py) | Path, byte-limit, duplicate-key YAML (`StrictYamlLoader`), schema, ISO-date, HTTPS evidence, and secret/PII validation for `Documents/Progress Updates/*.md`. |
| [`integrity.py`](src/dropbox_sync/integrity.py) | Idempotent baseline initialization, append-only tamper detection, quarantine, sanitized incident alerts, and secret-authorized manual re-baseline. |
| [`worker.py`](src/dropbox_sync/worker.py) | Single background `SyncWorker` (`asyncio.Lock` + `asyncio.Event`) executing cursor syncs, retries with backoff, and invalid-cursor reconciliation. |
| [`webhook.py`](src/dropbox_sync/webhook.py) & [`app.py`](src/dropbox_sync/app.py) | FastAPI application factory exposing `GET /webhooks/dropbox`, `POST /webhooks/dropbox`, and `GET /healthz`. |
| [`cli.py`](src/dropbox_sync/cli.py) | `dropbox-sync` CLI entrypoint for `init-baseline` and explicit `rebaseline`. |

## Why Tamper Detection Is Not Modification Prevention

Dropbox is a user-controlled cloud filesystem. Once a file exists in `Documents/Progress Updates/`, Dropbox does not make historical `.md` files immutable against edits, deletions, renames, or replacements from linked devices or the Dropbox web UI.

Accordingly, Milestone 1 implements **tamper detection, quarantine, and forwarding suppression** rather than claiming server-side modification prevention:

1. **Append-Only Expectation**: Once a file is recorded in `tracked_files`, any later change to its `rev`, `content_hash`, `file_id`, path, or existence is treated as an integrity incident rather than a normal update.
2. **Evidence Preservation**: `integrity_incidents` preserves the expected and observed `rev` and `content_hash` values alongside a sanitized JSON alert payload.
3. **Quarantine & Blocked Forwarding**: Affected records in `tracked_files` are transitioned to `quarantined` (or `deleted` on deletion), forwarding is explicitly blocked (`"forwarding_blocked": true`), and only an operator running the authenticated CLI `rebaseline` flow can re-establish the baseline.

## SQLite WAL Persistence & Schema

`SyncStore` (`src/dropbox_sync/db.py`) opens a single SQLite database (`DROPBOX_DB_PATH`) with `isolation_level=None` and enforces:

- `PRAGMA journal_mode=WAL;` for concurrent read visibility alongside single-writer safety
- `PRAGMA busy_timeout=5000;` to tolerate transient lock contention up to 5 seconds
- `PRAGMA foreign_keys=ON;` to enforce referential integrity (e.g., `processing_events.job_id -> webhook_jobs.id`)
- Explicit `BEGIN IMMEDIATE;` / `COMMIT;` / `ROLLBACK;` transactions guarded by a `threading.RLock()`
- Ordered, persistent schema versioning via `schema_migrations`

### Database Tables (7 Tables)

| Table | Purpose |
| --- | --- |
| `schema_migrations` | Records applied schema migration versions, names, and UTC timestamps. |
| `sync_state` | Singleton row (`id = 1`) storing `folder_prefix`, active Dropbox `cursor`, `baseline_initialized`, and timestamps. |
| `webhook_jobs` | Durable queue for accepted webhooks (`pending`, `processing`, `completed`, `dead_letter`), `delivery_key` deduplication, `attempts`, `next_run_at`, and `locked_at`. |
| `tracked_files` | Baseline registry keyed by `path_lower`, storing `file_id`, `rev`, `content_hash`, `size`, and `status` (`active`, `quarantined`, `deleted`). |
| `processing_events` | Audit log of accepted, rejected, unchanged, or quarantined file events with sanitized metadata (never raw Markdown body). |
| `integrity_incidents` | Tamper incident ledger (`historical_modified`, `historical_deleted`, `historical_renamed`, `unexpected_baseline_mismatch`) with severity (`high` / `critical`), quarantine flag, and `alert_payload_json`. |
| `rebaseline_audit` | Immutable audit trail for explicit CLI `rebaseline` runs (`actor`, `reason`, `previous_cursor`, `new_cursor`, `files_rebaselined`). |

## Webhook Verification & Non-Blocking Queue

Implemented in `src/dropbox_sync/webhook.py` and wired in `src/dropbox_sync/app.py`:

- **`GET /webhooks/dropbox`**: Validates the `challenge` query parameter against `^[A-Za-z0-9._~-]{1,256}$` and echoes it as `text/plain` (`200 OK`) with `X-Content-Type-Options: nosniff`, or returns `400` if missing/invalid.
- **`POST /webhooks/dropbox`**:
  1. Enforces `DROPBOX_WEBHOOK_MAX_BYTES` (checks `Content-Length` and streams chunks; returns `413 Payload Too Large` when exceeded).
  2. Verifies `X-Dropbox-Signature` using constant-time HMAC-SHA256 (`hmac.compare_digest`) keyed with `DROPBOX_APP_SECRET`; returns `401 Unauthorized` on mismatch.
  3. Parses UTF-8 JSON safely and requires `list_folder.accounts` as a non-empty list of strings (`400 Bad Request` on invalid JSON or schema).
  4. Deduplicates by `X-Dropbox-Delivery` (`delivery:<id>`) or active payload SHA-256 hash when no delivery header is present.
  5. Enqueues a `webhook_jobs` row in SQLite, signals `worker.notify()`, and immediately returns `200 OK` without making any outbound Dropbox API calls in the HTTP request path.
- **`GET /healthz`**: Verifies SQLite connectivity (`200 OK` or `503 Service Unavailable`) and reports `baseline_initialized` and `pending_jobs`.
- **No HTTP Rebaseline Endpoint**: There is intentionally no `/rebaseline` HTTP route; baseline resets are restricted to the authenticated CLI.

## Single Async Worker Cursor Loop

`SyncWorker` (`src/dropbox_sync/worker.py`) runs as a single background `asyncio.Task` managed by the FastAPI lifespan context:

1. **Crash Recovery on Startup**: Calls `recover_interrupted_jobs()` to return any stale `processing` jobs back to `pending`.
2. **Sequential Serialization**: `run_once()` acquires `self._lock` (`asyncio.Lock`) before claiming and executing a job, preventing concurrent cursor reads/writes.
3. **Cursor Pagination**:
   - Reads `sync_state.cursor`. If `None`, calls `client.list_folder(folder_path, recursive=True, include_deleted=True)`; otherwise calls `client.list_folder_continue(cursor)`.
   - Loops while `page.has_more` is `True`, calling `list_folder_continue(page.cursor)`.
   - Commits the updated cursor, `tracked_files` updates, `processing_events`, and any `integrity_incidents` atomically per page, marking the job `completed` only when `has_more` is `False`.
4. **Retries & Backoff**: On `DropboxTransientError` (e.g., HTTP `429` with `Retry-After` or `5xx`) or other `DropboxError`, scrubs secrets from the error string and schedules exponential backoff (`base_backoff_seconds * 2^attempts`, capped at `max_backoff_seconds`) up to `max_attempts` (`5`), transitioning exhausted jobs to `dead_letter`.
5. **Invalid Cursor Recovery**: On `DropboxInvalidCursorError`, `_recover_invalid_cursor()` performs a full `list_folder` + `list_folder/continue` scan and reconciles entries against the existing `tracked_files` baseline with `detect_missing_from_full_listing=True` so missing historical files are flagged rather than silently dropped, and existing baseline history is never overwritten.

## Frontmatter Strict Validation

`src/dropbox_sync/validator.py` enforces strict boundaries on every newly downloaded progress update file:

- **Scope & Path Safety**: Only `.md` files strictly under `Documents/Progress Updates/` (configurable via `DROPBOX_FOLDER_PREFIX`) are accepted. Rejects null bytes, `..` traversal segments, non-`.md` files, and paths outside the approved prefix.
- **Byte Limit Before Parse**: Rejects raw files exceeding `MAX_MARKDOWN_BYTES` before decoding or invoking YAML parsing.
- **Duplicate Key Rejection**: Parses YAML frontmatter using `StrictYamlLoader` (a `yaml.SafeLoader` subclass) with a custom mapping constructor that raises `MarkdownValidationError` (`duplicate_yaml_key`) on duplicate keys.
- **Strict Schema & Type Safety**:
  - Allowed fields only: required `item_id` (`^[a-z0-9-]+$`), `status`, `updated_at`, `summary`; optional `evidence_url`. Unknown keys are rejected.
  - `status` must be one of: `Completed`, `In Progress`, `Not Started`, `Needs Review`, `Blocked`.
  - `updated_at` must be a strict ISO-8601 `YYYY-MM-DD` date or timezone-aware timestamp; YAML `bool` or `int` coercion is rejected.
  - `evidence_url` is optional and never required for routine updates; when provided, it must be a public `https://` URL (rejects `http://`, localhost, and private/loopback/link-local/reserved IP literals).
- **Privacy & Body Disposal**: Scans `summary` for tokens, credentials, email addresses, phone numbers, local home/Windows paths, and private personal/financial/health keywords. The Markdown body below the closing `---` delimiter is discarded immediately and is never stored in SQLite or emitted to logs.

## Quarantine & Sanitized Alert Events

When `process_entries()` in `src/dropbox_sync/integrity.py` compares incoming Dropbox entries against `tracked_files`:

- **`historical_modified`** (`critical`): An already-tracked file changes `rev` or `content_hash` (or file metadata indicates modification).
- **`historical_deleted`** (`critical`): A tracked `active` file receives a Dropbox deletion entry or disappears during full-listing reconciliation.
- **`historical_renamed`** (`critical`): A tracked `file_id` reappears at a different `path_lower`, or a deletion pairs with a matching `file_id` move.
- **`unexpected_baseline_mismatch`** (`high`): A new/replaced file collides with a previously `deleted` or `quarantined` path, or exhibits an unexpected metadata mismatch.

Every incident transitions the tracked record to `quarantined` (or `deleted`), blocks downstream forwarding (`"forwarding_blocked": true`), logs a warning without file body content, and writes a sanitized JSON payload to `integrity_incidents.alert_payload_json`.

## Baseline Initialization & Authorized Re-Baseline

1. **Initial Baseline (`init-baseline`)**:
   Idempotently lists all existing files under `DROPBOX_FOLDER_PREFIX`, records their `rev` and `content_hash` in `tracked_files`, and saves the initial `sync_state.cursor` without raising tamper incidents for pre-existing files. Subsequent runs report `already_initialized: true` and leave existing baseline rows untouched.

   ```bash
   dropbox-sync init-baseline
   ```

2. **Authorized Manual Re-Baseline (`rebaseline`)**:
   Requires explicit operator identity (`--actor`), audit justification (`--reason`), and `--secret` verified in constant time against `DROPBOX_REBASELINE_SECRET` (minimum 32 characters). Updates `tracked_files` and `sync_state.cursor` atomically and appends an entry to `rebaseline_audit`.

   ```bash
   dropbox-sync rebaseline \
     --actor "sre-operator" \
     --reason "Approved correction of historical note after incident review" \
     --secret "$DROPBOX_REBASELINE_SECRET"
   ```

## Local Setup & Verification

Run from the repository root (`devopsroadmap-clone/`):

```bash
python3.12 -m venv .venv
source .venv/bin/activate  # On Windows PowerShell: .venv\Scripts\Activate.ps1

python -m pip install -r services/dropbox-sync/requirements.txt
python -m pip install --no-deps -e ./services/dropbox-sync
```

Configure environment variables from [`services/dropbox-sync/.env.example`](.env.example) (keep `.env` untracked):

```bash
cp services/dropbox-sync/.env.example services/dropbox-sync/.env
```

Run the full CI quality and test suite locally:

```bash
python scripts/privacy_guard.py
python scripts/update_progress.py --validate-only
ruff format --check services/dropbox-sync
ruff check services/dropbox-sync
mypy services/dropbox-sync/src
pytest -v services/dropbox-sync/tests
```

Start the FastAPI service locally:

```bash
uvicorn dropbox_sync.app:app --app-dir services/dropbox-sync/src --host 127.0.0.1 --port 8080
```

## Milestone 1 Strict Boundaries

Milestone 1 is strictly scoped to `services/dropbox-sync/` and `.github/workflows/test-dropbox-sync.yml`:

- **Read-only toward Roadmap Data**: Does **not** modify `static/data/progress.json`, `integrations/mcp/`, or `integrations/chatgpt/`.
- **No Existing CI Modifications**: Does **not** alter `.github/workflows/deploy.yml`, `update-progress.yml`, or `test-mcp.yml`.
- **No Deployment / Dispatch / Docker**: Milestone 1 does not trigger GitHub Actions `workflow_dispatch`, build Docker images, or deploy services; downstream progress publishing belongs to a later milestone after Milestone 1 integrity gates are verified.
