#!/usr/bin/env python3
"""Schema validator and atomic progress ledger updater for SRE Dev Roadmap.

Uses Python standard library only so it runs identically in GitHub Actions and
local environments without extra pip dependencies.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import privacy_guard  # noqa: E402

REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_PROGRESS_PATH = REPO_ROOT / "static" / "data" / "progress.json"

ALLOWED_STATUSES = (
    "Completed",
    "In Progress",
    "Not Started",
    "Needs Review",
    "Blocked",
)
ALLOWED_CATEGORIES = (
    "module",
    "section",
    "quiz",
    "interview",
    "hivebox",
    "supporting",
    "capstone",
    "gate",
    "topic",
    "lab",
)
ALLOWED_TRACKS = (
    "Track A: Original Roadmap",
    "Track B: SRE Dev Extension",
    "Track B: Required SRE Dev Practice",
    "Career Evidence Gate",
    "Standalone Capstone",
)
ALLOWED_SCOPES = ("learning", "practical_implementation", "operational_experience")
ALLOWED_SOURCES = ("baseline-seed", "workflow_dispatch", "local-verified-script")

ID_PATTERN = re.compile(r"^[a-z0-9-]+$")
DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
ENTRY_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]+$")
SEMVER_PATTERN = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


class ProgressValidationError(ValueError):
    """Raised when progress.json schema or governance rules are violated."""


def validate_https_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ProgressValidationError(f"Evidence URL must be a valid https:// URI: {url!r}")
    if any(ch.isspace() for ch in url):
        raise ProgressValidationError(f"Evidence URL must not contain whitespace: {url!r}")
    host = parsed.hostname or ""
    if host in {"localhost", "127.0.0.1", "0.0.0.0"}:
        raise ProgressValidationError(f"Evidence URL cannot point to localhost/loopback: {url!r}")


def validate_document(data: Any) -> None:
    if not isinstance(data, dict):
        raise ProgressValidationError("Top-level progress document must be a JSON object.")

    required_top = {
        "schema_version",
        "project",
        "last_updated",
        "privacy_policy",
        "experience_summary",
        "items",
        "history",
    }
    missing = required_top - set(data.keys())
    extra = set(data.keys()) - required_top
    if missing:
        raise ProgressValidationError(f"Missing top-level keys: {sorted(missing)}")
    if extra:
        raise ProgressValidationError(f"Unexpected top-level keys: {sorted(extra)}")

    if not isinstance(data["schema_version"], str) or not SEMVER_PATTERN.match(data["schema_version"]):
        raise ProgressValidationError("schema_version must follow semver X.Y.Z.")
    if data["project"] != "sre-dev-roadmap":
        raise ProgressValidationError("project must equal 'sre-dev-roadmap'.")
    if not isinstance(data["last_updated"], str) or not DATE_PATTERN.match(data["last_updated"]):
        raise ProgressValidationError("last_updated must match YYYY-MM-DD.")

    exp = data["experience_summary"]
    if not isinstance(exp, dict):
        raise ProgressValidationError("experience_summary must be an object.")
    years = exp.get("operational_experience_years")
    if not isinstance(years, (int, float)) or isinstance(years, bool) or years < 0:
        raise ProgressValidationError("operational_experience_years must be a non-negative number.")

    items = data["items"]
    if not isinstance(items, list) or len(items) == 0:
        raise ProgressValidationError("items must be a non-empty list.")

    seen_ids: set[str] = set()
    req_item_keys = {
        "id",
        "category",
        "title",
        "track",
        "experience_scope",
        "status",
        "evidence_urls",
        "completion_date",
        "notes",
        "last_updated",
    }

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise ProgressValidationError(f"items[{idx}] must be an object.")
        if set(item.keys()) != req_item_keys:
            raise ProgressValidationError(f"items[{idx}] keys mismatch: {sorted(item.keys())}")
        item_id = item["id"]
        if not isinstance(item_id, str) or not ID_PATTERN.match(item_id):
            raise ProgressValidationError(f"Invalid item id: {item_id!r}")
        if item_id in seen_ids:
            raise ProgressValidationError(f"Duplicate item id: {item_id!r}")
        seen_ids.add(item_id)

        if item["category"] not in ALLOWED_CATEGORIES:
            raise ProgressValidationError(f"{item_id}: invalid category {item['category']!r}")
        if item["track"] not in ALLOWED_TRACKS:
            raise ProgressValidationError(f"{item_id}: invalid track {item['track']!r}")
        if item["experience_scope"] not in ALLOWED_SCOPES:
            raise ProgressValidationError(f"{item_id}: invalid experience_scope {item['experience_scope']!r}")
        if item["status"] not in ALLOWED_STATUSES:
            raise ProgressValidationError(f"{item_id}: invalid status {item['status']!r}")
        if not isinstance(item["title"], str) or len(item["title"].strip()) < 3:
            raise ProgressValidationError(f"{item_id}: title must be at least 3 chars.")
        if not isinstance(item["notes"], str) or not item["notes"].strip():
            raise ProgressValidationError(f"{item_id}: notes must be non-empty.")
        if not isinstance(item["last_updated"], str) or not DATE_PATTERN.match(item["last_updated"]):
            raise ProgressValidationError(f"{item_id}: invalid last_updated date.")

        ev = item["evidence_urls"]
        if not isinstance(ev, list) or len(ev) != len(set(ev)):
            raise ProgressValidationError(f"{item_id}: evidence_urls must be a deduplicated list.")
        for url in ev:
            if not isinstance(url, str):
                raise ProgressValidationError(f"{item_id}: evidence URL must be a string.")
            validate_https_url(url)

        comp_date = item["completion_date"]
        if comp_date is not None and (not isinstance(comp_date, str) or not DATE_PATTERN.match(comp_date)):
            raise ProgressValidationError(f"{item_id}: completion_date must be YYYY-MM-DD or null.")

        if item["status"] == "Completed":
            if len(ev) < 1:
                raise ProgressValidationError(f"{item_id}: Completed status requires >= 1 evidence URL.")
            if comp_date is None:
                raise ProgressValidationError(f"{item_id}: Completed status requires completion_date.")

    history = data["history"]
    if not isinstance(history, list) or len(history) == 0:
        raise ProgressValidationError("history must be a non-empty list.")

    seen_entry_ids: set[str] = set()
    req_hist_keys = {
        "entry_id",
        "timestamp",
        "item_id",
        "previous_status",
        "new_status",
        "evidence_url",
        "notes",
        "source",
        "actor",
        "workflow_run_id",
    }

    for idx, entry in enumerate(history):
        if not isinstance(entry, dict):
            raise ProgressValidationError(f"history[{idx}] must be an object.")
        if set(entry.keys()) != req_hist_keys:
            raise ProgressValidationError(f"history[{idx}] keys mismatch.")
        eid = entry["entry_id"]
        if not isinstance(eid, str) or not ENTRY_ID_PATTERN.match(eid):
            raise ProgressValidationError(f"history[{idx}]: invalid entry_id {eid!r}")
        if eid in seen_entry_ids:
            raise ProgressValidationError(f"Duplicate history entry_id: {eid!r}")
        seen_entry_ids.add(eid)
        if entry["item_id"] not in seen_ids:
            raise ProgressValidationError(f"history[{idx}]: unknown item_id {entry['item_id']!r}")
        if entry["previous_status"] is not None and entry["previous_status"] not in ALLOWED_STATUSES:
            raise ProgressValidationError(f"history[{idx}]: invalid previous_status.")
        if entry["new_status"] not in ALLOWED_STATUSES:
            raise ProgressValidationError(f"history[{idx}]: invalid new_status.")
        if entry["source"] not in ALLOWED_SOURCES:
            raise ProgressValidationError(f"history[{idx}]: invalid source.")
        if entry["evidence_url"] is not None:
            validate_https_url(entry["evidence_url"])
        if not isinstance(entry["notes"], str) or not entry["notes"].strip():
            raise ProgressValidationError(f"history[{idx}]: notes must be non-empty.")

    privacy_errors = privacy_guard.check_progress_payload(json.dumps(data), origin="progress_document")
    if privacy_errors:
        raise ProgressValidationError("; ".join(privacy_errors))

    items_by_id = {str(it["id"]): it for it in items}
    validate_module_completion_gates(items_by_id)


def validate_module_completion_gates(items_by_id: dict[str, dict[str, Any]], target_module_id: str | None = None) -> None:
    """Enforce that a Module can be Completed only after Sections, Quiz, Interview, and HiveBox gates pass."""
    for mod_num in range(1, 8):
        mod_id = f"module-0{mod_num}"
        if target_module_id is not None and mod_id != target_module_id:
            continue
        mod_item = items_by_id.get(mod_id)
        if mod_item is None or mod_item.get("status") != "Completed":
            continue

        missing_gates: list[str] = []
        sec_prefix = f"sec-{mod_num}-"
        mod_sections = [
            it
            for iid, it in items_by_id.items()
            if iid.startswith(sec_prefix) and it.get("category") == "section"
        ]
        if not mod_sections:
            missing_gates.append(f"no official sections defined for {mod_id}")
        else:
            incomplete_secs = [
                str(s["id"]) for s in sorted(mod_sections, key=lambda x: str(x["id"])) if s.get("status") != "Completed"
            ]
            if incomplete_secs:
                missing_gates.append(f"incomplete sections ({', '.join(incomplete_secs)})")

        if mod_num <= 6:
            quiz_item = items_by_id.get(f"quiz-m{mod_num}")
            if quiz_item is None or quiz_item.get("status") != "Completed":
                missing_gates.append(f"quiz-m{mod_num} not Completed")

        interview_item = items_by_id.get(f"interview-m{mod_num}")
        if interview_item is None or interview_item.get("status") != "Completed":
            missing_gates.append(f"interview-m{mod_num} not Completed")

        hivebox_item = items_by_id.get(f"hivebox-phase-{mod_num}")
        if hivebox_item is None or hivebox_item.get("status") != "Completed":
            missing_gates.append(f"hivebox-phase-{mod_num} not Completed")

        if mod_num == 7:
            capstone_item = items_by_id.get("capstone-module-7")
            if capstone_item is not None and capstone_item.get("status") != "Completed":
                missing_gates.append("capstone-module-7 not Completed")

        if missing_gates:
            raise ProgressValidationError(
                f"Cannot mark {mod_id} Completed until required gates are Completed: {'; '.join(missing_gates)}."
            )


def validate_transition(previous_status: str, new_status: str) -> None:
    if new_status not in ALLOWED_STATUSES:
        raise ProgressValidationError(f"Unsupported status: {new_status!r}")
    if previous_status == "Not Started" and new_status == "Completed":
        raise ProgressValidationError(
            "Invalid transition Not Started -> Completed: item must pass through In Progress or Needs Review first."
        )
    if previous_status == "Blocked" and new_status == "Completed":
        raise ProgressValidationError(
            "Invalid transition Blocked -> Completed: move through In Progress or Needs Review before marking Completed."
        )


def apply_update(
    data: dict[str, Any],
    *,
    item_id: str,
    status: str,
    evidence_url: str,
    notes: str,
    confirm_completed: bool,
    actor: str,
    run_id: str | None,
    source: str,
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    updated = copy.deepcopy(data)
    validate_document(updated)

    clean_id = item_id.strip()
    clean_status = status.strip()
    clean_evidence = evidence_url.strip()
    clean_notes = notes.strip()
    clean_actor = actor.strip() or "workflow"

    if not clean_notes:
        raise ProgressValidationError("Update notes are required and cannot be empty.")

    target = next((it for it in updated["items"] if it["id"] == clean_id), None)
    if target is None:
        raise ProgressValidationError(f"Unknown item_id {clean_id!r}.")

    prev_status = target["status"]
    validate_transition(prev_status, clean_status)

    if clean_evidence:
        validate_https_url(clean_evidence)

    if clean_status == "Completed":
        if not confirm_completed:
            raise ProgressValidationError(
                "Marking any item Completed requires explicit confirm_completed=true."
            )
        has_evidence = bool(clean_evidence) or len(target["evidence_urls"]) > 0
        if not has_evidence or not clean_evidence:
            raise ProgressValidationError(
                "Marking any item Completed requires a valid https:// evidence_url."
            )

    # Duplicate / no-op guard
    evidence_already_present = (not clean_evidence) or (clean_evidence in target["evidence_urls"])
    if prev_status == clean_status and evidence_already_present and target["notes"].strip() == clean_notes:
        raise ProgressValidationError(
            f"Duplicate no-op update rejected for {clean_id}: status, evidence, and notes are unchanged."
        )

    latest_hist = updated["history"][-1]
    if (
        latest_hist["item_id"] == clean_id
        and latest_hist["new_status"] == clean_status
        and (latest_hist["evidence_url"] or "") == clean_evidence
        and latest_hist["notes"].strip() == clean_notes
    ):
        raise ProgressValidationError(
            f"Duplicate history entry rejected for {clean_id}."
        )

    ts_now = now_utc or datetime.now(timezone.utc)
    iso_ts = ts_now.strftime("%Y-%m-%dT%H:%M:%SZ")
    ymd = ts_now.strftime("%Y-%m-%d")

    target["status"] = clean_status
    target["notes"] = clean_notes
    target["last_updated"] = ymd
    if clean_evidence and clean_evidence not in target["evidence_urls"]:
        target["evidence_urls"].append(clean_evidence)

    if clean_status == "Completed":
        target["completion_date"] = ymd
    elif prev_status == "Completed":
        target["completion_date"] = None

    next_seq = len(updated["history"]) + 1
    entry_id = f"hist-{ts_now.strftime('%Y%m%dT%H%M%SZ')}-{next_seq:03d}"

    updated["history"].append(
        {
            "entry_id": entry_id,
            "timestamp": iso_ts,
            "item_id": clean_id,
            "previous_status": prev_status,
            "new_status": clean_status,
            "evidence_url": clean_evidence or None,
            "notes": clean_notes,
            "source": source,
            "actor": clean_actor,
            "workflow_run_id": run_id.strip() if run_id else None,
        }
    )
    updated["last_updated"] = ymd

    validate_document(updated)
    return updated


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate or update static/data/progress.json safely.")
    parser.add_argument("--file", type=Path, default=DEFAULT_PROGRESS_PATH, help="Path to progress.json")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--validate-only", action="store_true", help="Validate progress.json without changes")
    mode.add_argument("--update", action="store_true", help="Apply validated status/evidence update")

    parser.add_argument("--item-id", default="", help="Target item id")
    parser.add_argument("--status", default="", help="Target status")
    parser.add_argument("--evidence-url", default="", help="HTTPS evidence URL")
    parser.add_argument("--notes", default="", help="Sanitized audit note")
    parser.add_argument(
        "--confirm-completed",
        default="false",
        choices=["true", "false", "True", "False"],
        help="Explicit confirmation required for Completed status",
    )
    parser.add_argument("--actor", default="local-cli", help="Sanitized actor username")
    parser.add_argument("--run-id", default="", help="GitHub Actions workflow run ID")
    parser.add_argument("--source", default="workflow_dispatch", choices=list(ALLOWED_SOURCES))
    parser.add_argument(
        "--dry-run",
        default="false",
        choices=["true", "false", "True", "False"],
        help="Validate transition and privacy in memory without modifying progress.json",
    )

    args = parser.parse_args()
    progress_path = args.file.resolve()

    try:
        raw_data = json.loads(progress_path.read_text(encoding="utf-8"))
        if args.validate_only:
            validate_document(raw_data)
            print(
                f"[PROGRESS VALID] {progress_path.name}: {len(raw_data['items'])} items, "
                f"{len(raw_data['history'])} history entries."
            )
            return 0

        confirm_flag = args.confirm_completed.lower() == "true"
        dry_run_flag = args.dry_run.lower() == "true"
        new_data = apply_update(
            raw_data,
            item_id=args.item_id,
            status=args.status,
            evidence_url=args.evidence_url,
            notes=args.notes,
            confirm_completed=confirm_flag,
            actor=args.actor,
            run_id=args.run_id or None,
            source=args.source,
        )
        if dry_run_flag:
            print(
                f"[PROGRESS DRY-RUN OK] {args.item_id} -> {args.status} validated "
                f"(simulated history entries: {len(new_data['history'])}, file untouched)"
            )
            return 0
        progress_path.write_text(json.dumps(new_data, indent=2) + "\n", encoding="utf-8")
        print(
            f"[PROGRESS UPDATED] {args.item_id} -> {args.status} "
            f"(history entries: {len(new_data['history'])})"
        )
        return 0
    except (OSError, json.JSONDecodeError, ProgressValidationError) as exc:
        print(f"[PROGRESS ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
