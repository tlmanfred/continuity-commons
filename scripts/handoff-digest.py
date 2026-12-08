#!/usr/bin/env python3
"""Print the SHA-256 of a handoff, to be recorded before an acceptance run.

The point is that the digest is taken from the file that is about to be handed
over, not from a document that may have drifted.

Usage:
    python3 scripts/handoff-digest.py records/handoffs/continuity-commons-core.json
    python3 scripts/handoff-digest.py --check      # every documented digest matches
    python3 scripts/handoff-digest.py --check --ref origin/main
                                                   # ...and the handoff on that ref is
                                                   # the one the documents describe
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT = REPO_ROOT / "records" / "handoffs" / "continuity-commons-core.json"
# Documents that quote the current handoff digest and must not drift from it.
DOCS = [
    "docs/PROJECT-STATE.md",
    "docs/ru/АРГУМЕНТ-ПЕРЕДАЧИ.md",
    "docs/ru/ЗАДАНИЕ-ДЛЯ-CHATGPT.md",
]
PATTERN = re.compile(r"\b[0-9a-f]{64}\b")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("handoff", nargs="?", type=Path, default=DEFAULT)
    parser.add_argument("--check", action="store_true", help="verify documented digests instead of printing")
    parser.add_argument(
        "--ref",
        help="also compare against the file at this git ref, e.g. origin/main. "
             "This is the check that would have caught the 2026-12-08 mismatch: "
             "the guidance matched a branch file while the copier read a different ref.",
    )
    args = parser.parse_args(argv)

    if not args.handoff.is_file():
        print(f"error: no such handoff: {args.handoff}", file=sys.stderr)
        return 2
    actual = digest(args.handoff)

    if not args.check:
        print(actual)
        return 0

    problems = 0
    for rel in DOCS:
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        found = set(PATTERN.findall(path.read_text(encoding="utf-8")))
        for value in found:
            if value != actual:
                print(
                    f"{rel}: [stale-digest] quotes {value[:12]}… but the handoff is {actual[:12]}…\n"
                    f"  re-run the acceptance procedure or update the document deliberately",
                    file=sys.stderr,
                )
                problems += 1
    if args.ref:
        try:
            blob = subprocess.run(
                ["git", "show", f"{args.ref}:{args.handoff.relative_to(REPO_ROOT)}"],
                capture_output=True, check=True, cwd=REPO_ROOT,
            ).stdout
        except subprocess.CalledProcessError:
            print(f"error: cannot read the handoff at ref '{args.ref}'", file=sys.stderr)
            return 2
        ref_digest = hashlib.sha256(blob).hexdigest()
        if ref_digest != actual:
            print(
                f"[ref-mismatch] '{args.ref}' holds {ref_digest[:12]}… while the working tree holds {actual[:12]}…\n"
                f"  a person copying the file from '{args.ref}' would hand over different bytes "
                f"than the documents describe",
                file=sys.stderr,
            )
            problems += 1

    if problems:
        return 1
    print("documented handoff digests match the file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
