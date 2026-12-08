#!/usr/bin/env python3
"""Continuity Commons record validator.

Checks every heritage record in the repository against the JSON Schema and
against the cross-record invariants that a JSON Schema cannot express on its own
(unique identifiers, resolvable relationships, existing content paths, matching
artifact references).

Exit codes:
    0  all checks passed
    1  validation failures
    2  usage or environment error

Usage:
    python3 src/cc/validate.py                 # validate the repository
    python3 src/cc/validate.py --json          # machine-readable report
    python3 src/cc/validate.py records/skills  # validate a subtree
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / "schemas" / "heritage-record.schema.json"
RECORDS_DIR = REPO_ROOT / "records"

# Directories that contain example or fixture records and must not be treated
# as part of the live corpus.
SKIP_DIRS = {"fixtures", "examples", "node_modules", ".git", "__pycache__"}


@dataclass
class Problem:
    path: str
    code: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {"path": self.path, "code": self.code, "message": self.message}


@dataclass
class Report:
    checked: int = 0
    problems: list[Problem] = field(default_factory=list)

    def add(self, path: str | Path, code: str, message: str) -> None:
        self.problems.append(Problem(str(path), code, message))

    @property
    def ok(self) -> bool:
        return not self.problems


def display_path(path: str | Path) -> str:
    """Show a path relative to the repository when possible, else as given."""
    try:
        return str(Path(path).resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def load_schema() -> dict[str, Any]:
    try:
        import jsonschema  # noqa: F401
    except ImportError:
        print(
            "error: the 'jsonschema' package is required.\n"
            "       pip install -r requirements.txt",
            file=sys.stderr,
        )
        raise SystemExit(2)

    with SCHEMA_PATH.open(encoding="utf-8") as handle:
        schema = json.load(handle)
    try:
        import jsonschema

        jsonschema.Draft202012Validator.check_schema(schema)
    except Exception as exc:  # noqa: BLE001 - surface any schema defect verbatim
        print(f"error: schema is not a valid Draft 2020-12 schema: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    return schema


def discover_records(targets: Iterable[Path]) -> list[Path]:
    found: list[Path] = []
    for target in targets:
        target = target.resolve()
        if target.is_file():
            found.append(target)
            continue
        for path in sorted(target.rglob("*.json")):
            parts = path.relative_to(target).parts
            if any(part in SKIP_DIRS for part in parts):
                continue
            found.append(path)
    return found


def validate_against_schema(record: dict[str, Any], path: Path, schema: dict[str, Any], report: Report) -> None:
    import jsonschema

    validator = jsonschema.Draft202012Validator(
        schema,
        format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER,
    )
    for error in sorted(validator.iter_errors(record), key=lambda e: list(e.absolute_path)):
        location = "/".join(str(part) for part in error.absolute_path) or "<root>"
        report.add(path, "schema", f"{location}: {error.message}")


def validate_repository_invariants(records: dict[Path, dict[str, Any]], report: Report) -> None:
    ids: dict[str, Path] = {}
    for path, record in records.items():
        record_id = record.get("id")
        if not isinstance(record_id, str):
            continue
        if record_id in ids:
            report.add(
                path,
                "duplicate-id",
                f"id '{record_id}' is already used by {display_path(ids[record_id])}",
            )
        else:
            ids[record_id] = path

    for path, record in records.items():
        validate_content(record, path, report)
        validate_artifact_ref(record, path, report)
        validate_relationships(record, path, ids, report)


def validate_content(record: dict[str, Any], path: Path, report: Report) -> None:
    content = record.get("content")
    if not isinstance(content, dict):
        return
    rel = content.get("path")
    if not isinstance(rel, str):
        return
    if rel.startswith("/") or ".." in Path(rel).parts:
        report.add(path, "content-path", f"content.path '{rel}' must be repository-relative without traversal")
        return
    if not (REPO_ROOT / rel).is_file():
        report.add(path, "content-path", f"content.path '{rel}' does not exist in the repository")


def validate_artifact_ref(record: dict[str, Any], path: Path, report: Report) -> None:
    content = record.get("content")
    if not isinstance(content, dict):
        return
    ref = content.get("artifact_ref")
    if not isinstance(ref, str):
        return
    roles = {a.get("role") for a in record.get("artifacts", []) if isinstance(a, dict)}
    if ref not in roles:
        report.add(
            path,
            "artifact-ref",
            f"content.artifact_ref '{ref}' does not match any artifacts[].role ({sorted(r for r in roles if r)})",
        )


def validate_relationships(
    record: dict[str, Any],
    path: Path,
    ids: dict[str, Path],
    report: Report,
) -> None:
    relationships = record.get("relationships")
    if not isinstance(relationships, dict):
        return
    for key in ("supersedes", "superseded_by", "derived_from", "related"):
        for target in relationships.get(key, []) or []:
            if not isinstance(target, str):
                continue
            if target not in ids:
                report.add(path, "unresolved-relationship", f"relationships.{key} -> '{target}' is not a record in this repository")


def run(targets: list[Path]) -> Report:
    schema = load_schema()
    report = Report()
    paths = discover_records(targets)
    records: dict[Path, dict[str, Any]] = {}

    for path in paths:
        try:
            with path.open(encoding="utf-8") as handle:
                record = json.load(handle)
        except json.JSONDecodeError as exc:
            report.add(path, "invalid-json", str(exc))
            continue
        if not isinstance(record, dict):
            report.add(path, "invalid-json", "top-level value must be an object")
            continue
        report.checked += 1
        validate_against_schema(record, path, schema, report)
        records[path] = record

    validate_repository_invariants(records, report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Continuity Commons heritage records.")
    parser.add_argument("targets", nargs="*", type=Path, help="files or directories to check")
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    args = parser.parse_args(argv)

    targets = args.targets or [RECORDS_DIR]
    missing = [t for t in targets if not t.exists()]
    if missing:
        print(f"error: no such path: {', '.join(str(m) for m in missing)}", file=sys.stderr)
        return 2

    try:
        report = run(targets)
    except Exception as exc:  # noqa: BLE001 - never emit partial machine output
        print(f"error: validation aborted: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps({
            "checked": report.checked,
            "ok": report.ok,
            "problems": [p.as_dict() for p in report.problems],
        }, indent=2, ensure_ascii=False))
    else:
        for problem in report.problems:
            print(f"{display_path(problem.path)}: [{problem.code}] {problem.message}")
        status = "ok" if report.ok else "FAILED"
        print(f"{status}: {report.checked} record(s) checked, {len(report.problems)} problem(s)")

    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
