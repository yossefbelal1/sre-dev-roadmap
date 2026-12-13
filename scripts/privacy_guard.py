#!/usr/bin/env python3
"""Repository and public progress privacy & secret scanner.

Prevents committing private Master Profile files, tokens, local filesystem
paths, or private personal/financial/health/family disclosures into public
repository files or static/data/progress.json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".docusaurus",
    "build",
    "__pycache__",
    ".venv",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
}

ALLOWED_CODE_REL_PATHS = {
    "services/dropbox-sync/src/dropbox_sync/master_profile.py",
    "services/dropbox-sync/tests/test_master_profile.py",
}

FORBIDDEN_FILENAME_PATTERNS = [
    re.compile(r"master[-_ ]profile", re.IGNORECASE),
    re.compile(r"^\.env(?:\..+)?$", re.IGNORECASE),
    re.compile(r"\.(?:pem|key|p12|pfx)$", re.IGNORECASE),
    re.compile(r"^id_(?:rsa|ed25519|ecdsa)$", re.IGNORECASE),
]

ALLOWED_ENV_FILENAMES = {".env.example", ".env.template"}

SECRET_PATTERNS = [
    ("GitHub classic PAT", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("GitHub fine-grained PAT", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("GitHub OAuth/App token", re.compile(r"gh[ousr]_[A-Za-z0-9]{20,}")),
    ("OpenAI/API sk- token", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

PROGRESS_FORBIDDEN_PATTERNS = [
    ("Master Profile reference", re.compile(r"master[-_ ]profile|youssef[-_ ]kamel[-_ ]devops", re.IGNORECASE)),
    ("Windows user/workspace path", re.compile(r"[A-Za-z]:\\\\?(?:Users|Dev Courses)\\\\?", re.IGNORECASE)),
    ("macOS user home path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("Email address", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    (
        "Private personal/financial/health/family keyword",
        re.compile(
            r"\b(?:salary|income|bank account|iban|passport|national id|medical|diagnosis|medication|family emergency|marital)\b",
            re.IGNORECASE,
        ),
    ),
]


def iter_repo_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file():
            yield path


def check_forbidden_filenames(root: Path) -> list[str]:
    violations: list[str] = []
    for path in iter_repo_files(root):
        rel = path.relative_to(root).as_posix()
        if rel in ALLOWED_CODE_REL_PATHS:
            continue
        name = path.name
        if name in ALLOWED_ENV_FILENAMES:
            continue
        for pat in FORBIDDEN_FILENAME_PATTERNS:
            if pat.search(name):
                violations.append(f"Forbidden file present in repository: {path.relative_to(root)}")
    return violations


def check_secrets_in_files(root: Path) -> list[str]:
    violations: list[str] = []
    scan_ext = {".json", ".md", ".mdx", ".ts", ".tsx", ".js", ".jsx", ".yml", ".yaml", ".py", ".css", ".txt"}
    for path in iter_repo_files(root):
        if path.suffix.lower() not in scan_ext and path.name not in {".gitignore", ".env.example"}:
            continue
        if path.name == "privacy_guard.py" or path.name == "test_progress_scripts.py":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:
            violations.append(f"Unreadable file {path.relative_to(root)}: {exc}")
            continue
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                violations.append(f"{label} detected in {path.relative_to(root)}")
    return violations


def check_progress_payload(payload_text: str, origin: str = "static/data/progress.json") -> list[str]:
    violations: list[str] = []
    for label, pat in SECRET_PATTERNS + PROGRESS_FORBIDDEN_PATTERNS:
        if pat.search(payload_text):
            violations.append(f"Privacy violation ({label}) in {origin}")

    try:
        data = json.loads(payload_text)
    except json.JSONDecodeError as exc:
        return [f"Invalid JSON in {origin}: {exc}"]

    privacy_policy = data.get("privacy_policy", {})
    if privacy_policy.get("sanitized_public_only") is not True:
        violations.append(f"{origin}: privacy_policy.sanitized_public_only must be true")
    if privacy_policy.get("authoritative_private_source") != "private_offline_record_excluded":
        violations.append(f"{origin}: privacy_policy.authoritative_private_source mismatch")
    return violations


def check_progress_file(path: Path) -> list[str]:
    if not path.is_file():
        return [f"Missing progress data file: {path}"]
    return check_progress_payload(path.read_text(encoding="utf-8"), origin=str(path))


def run_all_checks(root: Path, progress_path: Path) -> list[str]:
    violations: list[str] = []
    violations.extend(check_forbidden_filenames(root))
    violations.extend(check_secrets_in_files(root))
    violations.extend(check_progress_file(progress_path))
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify repo & progress.json privacy boundaries.")
    parser.add_argument(
        "--root",
        type=Path,
        default=REPO_ROOT,
        help="Repository root directory.",
    )
    parser.add_argument(
        "--progress-file",
        type=Path,
        default=None,
        help="Override path to progress.json.",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    progress_file = (args.progress_file or (root / "static" / "data" / "progress.json")).resolve()

    violations = run_all_checks(root, progress_file)
    if violations:
        for item in violations:
            print(f"[PRIVACY ERROR] {item}", file=sys.stderr)
        return 1

    print(f"[PRIVACY OK] Scanned {root} and {progress_file.name}: 0 privacy or secret violations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
