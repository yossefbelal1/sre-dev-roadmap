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
    "Not Started",
    "In Progress",
    "Studied",
    "Quiz Completed",
    "Reviewed",
    "Completed",
    "Needs Review",
    "Blocked",
)
ALLOWED_CATEGORIES = (
    "module",
    "section",
    "extension_section",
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
ALLOWED_SOURCES = ("baseline-seed", "workflow_dispatch", "local-verified-script", "gate-derivation-engine")
SECTION_SATISFIED_STATUSES = frozenset({"Reviewed", "Completed"})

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
        "completion_manifest",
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
        "applicable",
        "status",
        "study_stages",
        "evidence_urls",
        "governance_note",
        "completion_date",
        "notes",
        "last_updated",
    }
    opt_item_keys = {"subtopic_coverage", "assessment_metadata"}

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise ProgressValidationError(f"items[{idx}] must be an object.")
        keys = set(item.keys())
        missing_item = req_item_keys - keys
        extra_item = keys - (req_item_keys | opt_item_keys)
        if missing_item or extra_item:
            raise ProgressValidationError(f"items[{idx}] keys mismatch: {sorted(keys)}")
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
        if not isinstance(item["applicable"], bool):
            raise ProgressValidationError(f"{item_id}: applicable must be boolean.")
        if item["status"] not in ALLOWED_STATUSES:
            raise ProgressValidationError(f"{item_id}: invalid status {item['status']!r}")
        if not isinstance(item["title"], str) or len(item["title"].strip()) < 3:
            raise ProgressValidationError(f"{item_id}: title must be at least 3 chars.")
        if not isinstance(item["notes"], str) or not item["notes"].strip():
            raise ProgressValidationError(f"{item_id}: notes must be non-empty.")
        if not isinstance(item["last_updated"], str) or not DATE_PATTERN.match(item["last_updated"]):
            raise ProgressValidationError(f"{item_id}: invalid last_updated date.")

        stages = item["study_stages"]
        if item["category"] in {"section", "extension_section"}:
            if not isinstance(stages, dict) or set(stages.keys()) != {"studied", "quiz_completed", "reviewed"}:
                raise ProgressValidationError(f"{item_id}: section items require study_stages object.")
            if not all(isinstance(stages[k], bool) for k in ("studied", "quiz_completed", "reviewed")):
                raise ProgressValidationError(f"{item_id}: study_stages values must be booleans.")
        elif stages is not None:
            raise ProgressValidationError(f"{item_id}: study_stages must be null for non-section category.")

        gov = item["governance_note"]
        if gov is not None:
            if not isinstance(gov, dict) or set(gov.keys()) != {"status", "note"}:
                raise ProgressValidationError(f"{item_id}: governance_note must contain status and note.")
            if gov["status"] not in ALLOWED_STATUSES or not isinstance(gov["note"], str) or not gov["note"].strip():
                raise ProgressValidationError(f"{item_id}: invalid governance_note values.")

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

        sub_cov = item.get("subtopic_coverage")
        if sub_cov is not None:
            if not isinstance(sub_cov, dict) or set(sub_cov.keys()) != {"checked", "total"}:
                raise ProgressValidationError(
                    f"{item_id}: subtopic_coverage must contain integer keys checked and total."
                )
            checked, total = sub_cov["checked"], sub_cov["total"]
            if (
                not isinstance(checked, int)
                or isinstance(checked, bool)
                or not isinstance(total, int)
                or isinstance(total, bool)
                or total <= 0
                or checked < 0
                or checked > total
            ):
                raise ProgressValidationError(
                    f"{item_id}: invalid subtopic_coverage bounds {sub_cov!r}."
                )

        assess_meta = item.get("assessment_metadata")
        if assess_meta is not None:
            req_meta_keys = {
                "section_id",
                "question_count",
                "topic_coverage",
                "score",
                "critical_gaps",
                "remediation_status",
                "assessment_date",
            }
            if not isinstance(assess_meta, dict) or set(assess_meta.keys()) != req_meta_keys:
                raise ProgressValidationError(
                    f"{item_id}: assessment_metadata must contain {sorted(req_meta_keys)}."
                )
            if not isinstance(assess_meta["section_id"], str) or not assess_meta["section_id"].strip():
                raise ProgressValidationError(f"{item_id}: assessment_metadata.section_id must be non-empty.")
            q_count = assess_meta["question_count"]
            if not isinstance(q_count, int) or isinstance(q_count, bool) or q_count <= 0:
                raise ProgressValidationError(f"{item_id}: assessment_metadata.question_count must be positive int.")
            tc = assess_meta["topic_coverage"]
            if isinstance(tc, dict):
                if (
                    set(tc.keys()) != {"covered", "total"}
                    or not isinstance(tc["covered"], int)
                    or isinstance(tc["covered"], bool)
                    or not isinstance(tc["total"], int)
                    or isinstance(tc["total"], bool)
                    or tc["total"] <= 0
                    or tc["covered"] < 0
                    or tc["covered"] > tc["total"]
                ):
                    raise ProgressValidationError(f"{item_id}: invalid assessment_metadata.topic_coverage {tc!r}.")
            elif not isinstance(tc, (int, float)) or isinstance(tc, bool) or not (0 <= tc <= 100):
                raise ProgressValidationError(f"{item_id}: invalid assessment_metadata.topic_coverage {tc!r}.")
            score = assess_meta["score"]
            if not isinstance(score, (int, float)) or isinstance(score, bool) or not (0 <= score <= 100):
                raise ProgressValidationError(f"{item_id}: assessment_metadata.score must be between 0 and 100.")
            gaps = assess_meta["critical_gaps"]
            if not isinstance(gaps, list) or not all(isinstance(g, str) for g in gaps):
                raise ProgressValidationError(f"{item_id}: assessment_metadata.critical_gaps must be a string list.")
            if not isinstance(assess_meta["remediation_status"], str) or not assess_meta["remediation_status"].strip():
                raise ProgressValidationError(f"{item_id}: assessment_metadata.remediation_status must be non-empty.")
            if not isinstance(assess_meta["assessment_date"], str) or not DATE_PATTERN.match(assess_meta["assessment_date"]):
                raise ProgressValidationError(f"{item_id}: invalid assessment_metadata.assessment_date.")
            if item["status"] == "Reviewed":
                if score < 90 or len(gaps) > 0:
                    raise ProgressValidationError(
                        f"{item_id}: Reviewed status requires assessment_metadata.score >= 90 and zero critical_gaps."
                    )

        if item["status"] == "Completed" and comp_date is None:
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
    manifest = data["completion_manifest"]
    if not isinstance(manifest, dict) or not isinstance(manifest.get("modules"), dict):
        raise ProgressValidationError("completion_manifest.modules must be an object.")
    validate_module_completion_gates(items_by_id, manifest)


def _iter_module_component_ids(spec: dict[str, Any]) -> list[str]:
    """Return Track A closure IDs only; Track B extension sections/labs never block it."""
    ids: list[str] = []
    for key in ("official_sections", "official_practical_labs"):
        vals = spec.get(key, [])
        if isinstance(vals, list):
            ids.extend(str(v) for v in vals)
    for key in ("module_quiz", "module_interview", "hivebox_phase"):
        val = spec.get(key)
        if isinstance(val, str) and val:
            ids.append(val)
    return ids


def _is_component_satisfied(item: dict[str, Any]) -> bool:
    if not item.get("applicable", True):
        return True
    if item["category"] in {"section", "extension_section"}:
        return item["status"] in SECTION_SATISFIED_STATUSES
    return item["status"] == "Completed"


def validate_module_completion_gates(
    items_by_id: dict[str, dict[str, Any]],
    manifest: dict[str, Any],
    target_module_id: str | None = None,
) -> None:
    """Enforce that a Module can be Completed only after its manifest workflow completes."""
    modules_spec = manifest.get("modules", {})
    for mod_id, spec in modules_spec.items():
        if target_module_id is not None and mod_id != target_module_id:
            continue
        if not isinstance(spec, dict):
            raise ProgressValidationError(f"Invalid manifest spec for {mod_id}.")
        expected_keys = {
            "official_sections",
            "extension_sections",
            "official_practical_labs",
            "extension_labs",
            "module_quiz",
            "module_interview",
            "hivebox_phase",
        }
        if set(spec) != expected_keys:
            raise ProgressValidationError(
                f"Manifest spec for {mod_id} must contain exactly {sorted(expected_keys)}."
            )
        mod_item = items_by_id.get(mod_id)
        if mod_item is None:
            raise ProgressValidationError(f"Manifest references unknown module {mod_id!r}.")

        # Validate both tracks' references, but only Track A IDs participate in module closure.
        for key in ("official_sections", "extension_sections", "official_practical_labs", "extension_labs"):
            values = spec[key]
            if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
                raise ProgressValidationError(f"Manifest {mod_id}.{key} must be a list of item IDs.")
            for cid in values:
                if cid not in items_by_id:
                    raise ProgressValidationError(f"Manifest for {mod_id} references unknown item {cid!r}.")
        for key in ("module_quiz", "module_interview", "hivebox_phase"):
            value = spec[key]
            if value is not None and (not isinstance(value, str) or value not in items_by_id):
                raise ProgressValidationError(f"Manifest for {mod_id} references unknown {key} {value!r}.")

        component_ids = _iter_module_component_ids(spec)
        if not component_ids:
            raise ProgressValidationError(f"Manifest defines zero Track A components for {mod_id}.")

        if mod_item.get("status") != "Completed":
            continue

        incomplete = [
            cid for cid in component_ids if not _is_component_satisfied(items_by_id[cid])
        ]
        if incomplete:
            raise ProgressValidationError(
                f"Cannot mark {mod_id} Completed until applicable learning workflow passes: {', '.join(incomplete)}."
            )


def _derive_module_status(component_items: list[dict[str, Any]]) -> str:
    applicable = [it for it in component_items if it.get("applicable", True)]
    if not applicable:
        return "Not Started"
    if all(_is_component_satisfied(it) for it in applicable):
        return "Completed"
    statuses = {str(it["status"]) for it in applicable}
    if "Blocked" in statuses:
        return "Blocked"
    if statuses & {"In Progress", "Studied", "Quiz Completed"}:
        return "In Progress"
    if any(_is_component_satisfied(it) for it in applicable) and "Not Started" in statuses:
        return "In Progress"
    if "Needs Review" in statuses:
        return "Needs Review"
    return "Not Started"


def derive_module_statuses(
    updated: dict[str, Any],
    *,
    ts_now: datetime,
    run_id: str | None,
) -> None:
    """Derive Module 1-7 status exclusively from their manifest learning workflow."""
    items_by_id = {str(it["id"]): it for it in updated["items"]}
    modules_spec = updated["completion_manifest"]["modules"]
    iso_ts = ts_now.strftime("%Y-%m-%dT%H:%M:%SZ")
    ymd = ts_now.strftime("%Y-%m-%d")

    for mod_id, spec in modules_spec.items():
        mod_item = items_by_id[mod_id]
        comp_items = [items_by_id[cid] for cid in _iter_module_component_ids(spec)]
        derived = _derive_module_status(comp_items)
        if mod_item["status"] == derived:
            continue

        prev_status = mod_item["status"]
        mod_item["status"] = derived
        mod_item["last_updated"] = ymd
        mod_item["completion_date"] = ymd if derived == "Completed" else None
        next_seq = len(updated["history"]) + 1
        updated["history"].append(
            {
                "entry_id": f"hist-{ts_now.strftime('%Y%m%dT%H%M%SZ')}-{next_seq:03d}",
                "timestamp": iso_ts,
                "item_id": mod_id,
                "previous_status": prev_status,
                "new_status": derived,
                "evidence_url": None,
                "notes": (
                    f"Derived from {mod_id} learning workflow components "
                    f"({sum(1 for it in comp_items if _is_component_satisfied(it))}/{len(comp_items)} satisfied)."
                ),
                "source": "gate-derivation-engine",
                "actor": "gate-derivation-engine",
                "workflow_run_id": run_id.strip() if run_id else None,
            }
        )


def validate_transition(previous_status: str, new_status: str) -> None:
    if new_status not in ALLOWED_STATUSES:
        raise ProgressValidationError(f"Unsupported status: {new_status!r}")
    if previous_status == "Blocked" and new_status == "Completed":
        raise ProgressValidationError(
            "Invalid transition Blocked -> Completed: resolve blocker via In Progress or Needs Review first."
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
    if not target.get("applicable", True):
        raise ProgressValidationError(f"Cannot update Not Applicable item {clean_id!r}.")
    if target["category"] == "module" and clean_status == "Completed":
        raise ProgressValidationError(
            f"Cannot mark {clean_id} Completed directly; complete its applicable learning workflow items instead."
        )

    prev_status = target["status"]
    validate_transition(prev_status, clean_status)

    if clean_evidence:
        validate_https_url(clean_evidence)

    if clean_status == "Completed" and not confirm_completed:
        raise ProgressValidationError(
            "Marking any item Completed requires explicit confirmation."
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
    if target["study_stages"] is not None:
        stages = dict(target["study_stages"])
        if clean_status == "Not Started":
            stages = {"studied": False, "quiz_completed": False, "reviewed": False}
        elif clean_status == "In Progress":
            stages = {"studied": False, "quiz_completed": False, "reviewed": False}
        elif clean_status == "Studied":
            stages = {"studied": True, "quiz_completed": False, "reviewed": False}
        elif clean_status == "Quiz Completed":
            stages = {"studied": True, "quiz_completed": True, "reviewed": False}
        elif clean_status in {"Reviewed", "Completed"}:
            stages = {"studied": True, "quiz_completed": True, "reviewed": True}
        elif clean_status == "Needs Review":
            stages["reviewed"] = False
        target["study_stages"] = stages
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

    derive_module_statuses(updated, ts_now=ts_now, run_id=run_id)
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
