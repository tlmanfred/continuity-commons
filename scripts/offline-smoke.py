#!/usr/bin/env python3
"""Offline smoke check: no third-party packages, no network.

Why this exists: a successor that receives a copy of this repository in a bare
chat sandbox often has Python but not `jsonschema`, and no network to install it.
Without this script such a run produces "ImportError" and nothing else, which
measures the environment rather than the handoff.

This is a SUBSET of the real validation. It checks what the standard library can
check. It does not replace `src/cc/validate.py` and must never be reported as if
it did.

Exit codes: 0 all checks passed, 1 problems found, 2 usage error.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    problems: list[str] = []
    checked = 0

    print(f"python: {platform.python_version()} ({platform.python_implementation()})")
    try:
        import jsonschema  # noqa: F401
        print("jsonschema: available")
    except ImportError:
        print("jsonschema: NOT available -> schema validation cannot run here")

    records = sorted((REPO_ROOT / "records").rglob("*.json"))
    ids: dict[str, Path] = {}
    for path in records:
        rel = path.relative_to(REPO_ROOT)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            problems.append(f"{rel}: invalid JSON: {exc}")
            continue
        checked += 1
        record_id = data.get("id")
        if isinstance(record_id, str):
            if record_id in ids:
                problems.append(f"{rel}: duplicate id '{record_id}' (also in {ids[record_id].relative_to(REPO_ROOT)})")
            else:
                ids[record_id] = path
        content = data.get("content")
        if isinstance(content, dict) and isinstance(content.get("path"), str):
            target = REPO_ROOT / content["path"]
            if not target.is_file():
                problems.append(f"{rel}: content.path '{content['path']}' does not exist")
        if data.get("status") in {"reviewed", "verified"}:
            reviewers = [
                c for c in data.get("contributors", [])
                if isinstance(c, dict) and c.get("role") in {"reviewer", "approver"} and c.get("independent_of_authors")
            ]
            if not reviewers:
                problems.append(f"{rel}: status '{data['status']}' without an independent reviewer")

    handoff = REPO_ROOT / "records" / "handoffs" / "continuity-commons-core.json"
    digest = hashlib.sha256(handoff.read_bytes()).hexdigest() if handoff.is_file() else ""
    print(f"handoff digest: {digest or 'MISSING'}")

    log = REPO_ROOT / "records" / "handoffs" / "ACCEPTANCE-LOG.md"
    if log.is_file():
        entries = sum(1 for line in log.read_text(encoding="utf-8").splitlines() if line.startswith("## Entry "))
        print(f"acceptance log entries: {entries}")

    print(f"records parsed: {checked}")
    for problem in problems:
        print(f"PROBLEM {problem}")
    print("offline smoke: " + ("ok (subset — NOT schema validation)" if not problems else "FAILED"))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
