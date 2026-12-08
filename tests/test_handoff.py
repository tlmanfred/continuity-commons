#!/usr/bin/env python3
"""Tests for the session handoff schema and its cross-record invariants."""

from __future__ import annotations

import copy
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / "src" / "cc" / "validate.py"
LIVE_HANDOFF = REPO_ROOT / "records" / "handoffs" / "continuity-commons-core.json"

BASE_HANDOFF = {
    "schema_version": "0.3.0",
    "id": "test.sample-handoff",
    "title": "Sample handoff",
    "version": "0.1.0",
    "created_at": "2026-12-08T00:00:00Z",
    "purpose": "A test fixture that exists so that the handoff invariants can be exercised without inventing a real body of work.",
    "state": {
        "summary": "Fixture.",
        "done": ["The fixture exists and validates."],
        "open": ["Nothing."],
        "blocked": [],
    },
    "working_agreements": [
        {"statement": "Do not claim a result that was not run.", "rationale": "Obvious."}
    ],
    "traps": [
        {"description": "Assuming a fixture is a handoff.", "avoid": "Check the status field."}
    ],
    "acceptance_checks": [
        {"id": "run-validator", "question": "Run the validator.", "pass_condition": "Exit code 0.", "requires_action": True},
        {"id": "state", "question": "What is the state?", "pass_condition": "Names the fixture."},
    ],
    "claims_tested": ["capability-continuity"],
    "contributors": [
        {"role": "author", "agent_type": "ai-system", "name": "Fixture Author", "model": "fixture-model",
         "model_revision": "1", "provider": "fixture-provider"}
    ],
    "limitations": ["Fixture only."],
}


def acceptance(successor_name: str, provider: str, model: str = "other-model") -> dict:
    return {
        "date": "2026-12-09T00:00:00Z",
        "handoff_digest": "a" * 64,
        "successor": {
            "agent_type": "ai-system",
            "name": successor_name,
            "model": model,
            "model_revision": "2",
            "provider": provider,
            "independence": {
                "independent_of_authors": True,
                "shares_error_sources": [
                    "none known: different provider; training data overlap with the author is unknown, not ruled out",
                ],
            },
        },
        "method": "full-control",
        "digest_verified": True,
        "extras_given": [],
        "results": [{"check_id": "run-validator", "outcome": "pass"}],
    }


def run_validator(target: Path) -> tuple[int, dict]:
    result = subprocess.run(
        [sys.executable, str(VALIDATOR), "--json", str(target)],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    payload = json.loads(result.stdout) if result.stdout.strip() else {}
    return result.returncode, payload


class HandoffTests(unittest.TestCase):
    def check(self, record: dict, expect_ok: bool) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            # Handoffs are recognised by path, so the fixture must live under
            # records/handoffs inside a temporary corpus.
            target = Path(tmp) / "records" / "handoffs" / "h.json"
            target.parent.mkdir(parents=True)
            target.write_text(json.dumps(record), encoding="utf-8")
            code, payload = run_validator(Path(tmp) / "records")
        if expect_ok:
            self.assertEqual(code, 0, payload)
        else:
            self.assertEqual(code, 1, payload)
        return payload

    def codes(self, payload: dict) -> set[str]:
        return {p["code"] for p in payload["problems"]}

    def test_base_handoff_is_valid(self):
        self.check(copy.deepcopy(BASE_HANDOFF), True)

    def test_handoff_without_traps_fails(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["traps"] = []
        self.check(record, False)

    def test_handoff_without_acceptance_checks_fails(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["acceptance_checks"] = []
        self.check(record, False)

    def test_single_check_is_not_enough(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["acceptance_checks"] = record["acceptance_checks"][:1]
        self.check(record, False)

    def test_purely_textual_checks_are_rejected(self):
        """A handoff that can be passed by paraphrasing itself measures nothing."""
        record = copy.deepcopy(BASE_HANDOFF)
        for check in record["acceptance_checks"]:
            check["requires_action"] = False
        payload = self.check(record, False)
        self.assertIn("weak-acceptance", self.codes(payload))

    def test_failed_requires_reason(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "failed"
        self.check(record, False)

    def test_accepted_requires_an_acceptance_block(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        payload = self.check(record, False)
        self.assertIn("schema", self.codes(payload))

    def test_author_cannot_accept_own_handoff(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["acceptance"] = acceptance("Fixture Author", "othervendor", model="fixture-model")
        payload = self.check(record, False)
        self.assertIn("self-acceptance", self.codes(payload))

    def test_different_successor_is_accepted(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["acceptance"] = acceptance("Other System", "othervendor")
        self.check(record, True)

    def test_contaminated_run_is_rejected(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["acceptance"] = acceptance("Other System", "othervendor")
        record["acceptance"]["extras_given"] = ["the original transcript"]
        payload = self.check(record, False)
        self.assertIn("contaminated-run", self.codes(payload))

    def test_unqualified_independence_claim_is_rejected(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["acceptance"] = acceptance("Other System", "othervendor")
        record["acceptance"]["successor"]["independence"]["shares_error_sources"] = []
        payload = self.check(record, False)
        self.assertIn("unqualified-independence", self.codes(payload))

    def test_same_provider_overlap_must_be_disclosed(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["contributors"][0]["name"] = "Arena Agent"
        record["status"] = "accepted"
        record["acceptance"] = acceptance("Sibling System", "arena", model="sibling-model")
        record["acceptance"]["successor"]["independence"]["shares_error_sources"] = ["same scaffolding"]
        payload = self.check(record, False)
        self.assertIn("undisclosed-provider-overlap", self.codes(payload))

    def test_disclosed_same_provider_overlap_is_allowed_but_recorded(self):
        """A same-provider run is a weak experiment, not a forbidden one."""
        record = copy.deepcopy(BASE_HANDOFF)
        record["contributors"][0]["name"] = "Arena Agent"
        record["status"] = "accepted"
        record["acceptance"] = acceptance("Sibling System", "arena", model="sibling-model")
        record["acceptance"]["successor"]["independence"]["shares_error_sources"] = [
            "served by arena, the same provider as the author; scaffolding possibly shared",
        ]
        self.check(record, True)

    def test_acceptance_must_declare_capability_continuity(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["claims_tested"] = ["information-preserved"]
        record["acceptance"] = acceptance("Other System", "othervendor")
        payload = self.check(record, False)
        self.assertIn("schema", self.codes(payload))

    def test_content_only_run_cannot_accept(self):
        """A successor that could not execute anything has not demonstrated capability."""
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["acceptance"] = acceptance("Other System", "othervendor")
        record["acceptance"]["method"] = "content-only"
        payload = self.check(record, False)
        self.assertIn("schema", self.codes(payload))

    def test_unverified_digest_cannot_accept(self):
        """A run whose bytes were not confirmed cannot be attributed to a version."""
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["acceptance"] = acceptance("Other System", "othervendor")
        record["acceptance"]["digest_verified"] = False
        payload = self.check(record, False)
        self.assertIn("schema", self.codes(payload))

    def test_ai_author_must_name_provider(self):
        record = copy.deepcopy(BASE_HANDOFF)
        del record["contributors"][0]["provider"]
        self.check(record, False)

    def test_failed_run_also_requires_acceptance_block(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "failed"
        record["status_reason"] = "The successor could not find the validator."
        payload = self.check(record, False)
        self.assertIn("schema", self.codes(payload))

    def test_ai_contributor_must_name_model(self):
        record = copy.deepcopy(BASE_HANDOFF)
        del record["contributors"][0]["model"]
        self.check(record, False)

    def test_unresolved_skill_reference_fails(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["skills_to_load"] = [{"record_id": "cc.skill.does-not-exist", "why": "test"}]
        payload = self.check(record, False)
        self.assertIn("unresolved-skill", self.codes(payload))


class LiveHandoffTests(unittest.TestCase):
    def test_core_handoff_is_structurally_ready(self):
        code, payload = run_validator(REPO_ROOT / "records")
        self.assertEqual(code, 0, payload)

    def test_core_handoff_is_not_falsely_accepted(self):
        record = json.loads(LIVE_HANDOFF.read_text(encoding="utf-8"))
        self.assertIn(
            record["status"],
            {"draft", "ready-for-acceptance"},
            "the core handoff has not been accepted by a different model; claiming otherwise is fabrication",
        )

    def test_documented_digests_match_the_handoff(self):
        """A guidance document quoting a stale digest is how a run gets misattributed."""
        result = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "handoff-digest.py"), "--check"],
            capture_output=True, text=True, cwd=REPO_ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_acceptance_log_entries_are_backed_by_recorded_runs(self):
        """The log may only grow through real runs; every entry must carry the fields
        that a fabrication would find awkward to invent."""
        log = (REPO_ROOT / "records" / "handoffs" / "ACCEPTANCE-LOG.md").read_text(encoding="utf-8")
        entries = [line for line in log.splitlines() if line.startswith("## Entry ")]
        for required in ("| Digest", "| Successor", "| Provider", "| Method", "| Outcome"):
            self.assertIn(required, log, f"the log must have a '{required}' column")
        for line in entries:
            self.assertRegex(line, r"^## Entry \d+ — \d{4}-\d{2}-\d{2} —", f"malformed entry heading: {line}")

    def test_core_handoff_requires_producing_something_new(self):
        """Running an existing script is not continuing the work. At least one check
        must require the successor to produce content that did not exist before."""
        record = json.loads(LIVE_HANDOFF.read_text(encoding="utf-8"))
        checks = record["acceptance_checks"]
        generative = [
            c for c in checks
            if c.get("requires_action") and re.search(r"create|compose|produce|write|add one", json.dumps(c), re.I)
        ]
        self.assertTrue(
            generative,
            "no acceptance check requires the successor to produce something new; "
            "re-running existing tooling cannot establish capability continuity",
        )

    def test_log_dates_are_not_in_the_future(self):
        """A guessed date presented as a fact is the failure this project exists to prevent."""
        import datetime as dt

        today = dt.datetime.now(dt.timezone.utc).date()
        log = (REPO_ROOT / "records" / "handoffs" / "ACCEPTANCE-LOG.md").read_text(encoding="utf-8")
        dates = re.findall(r"^## Entry \d+ — (\d{4}-\d{2}-\d{2}) —", log, re.M)
        self.assertTrue(dates, "the log must contain at least one dated entry heading")
        for value in dates:
            entry_date = dt.date.fromisoformat(value)
            self.assertLessEqual(
                entry_date, today,
                f"acceptance entry dated {value} is in the future; run dates must be observed, not guessed",
            )

    def test_core_handoff_declares_provider_of_author(self):
        record = json.loads(LIVE_HANDOFF.read_text(encoding="utf-8"))
        authors = [c for c in record["contributors"] if c.get("role") == "author"]
        for author in authors:
            self.assertIn("provider", author, "an AI author must name its provider, or cross-provider checks are impossible")


if __name__ == "__main__":
    unittest.main(verbosity=2)
