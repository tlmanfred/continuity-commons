#!/usr/bin/env python3
"""Tests for the session handoff schema and its cross-record invariants."""

from __future__ import annotations

import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / "src" / "cc" / "validate.py"
LIVE_HANDOFF = REPO_ROOT / "records" / "handoffs" / "continuity-commons-core.json"

BASE_HANDOFF = {
    "schema_version": "0.1.0",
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
    "contributors": [
        {"role": "author", "agent_type": "ai-system", "name": "Fixture Author", "model": "fixture-model", "model_revision": "1"}
    ],
    "limitations": ["Fixture only."],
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

    def test_accepted_requires_successor(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        payload = self.check(record, False)
        self.assertIn("unaccepted", self.codes(payload))

    def test_author_cannot_accept_own_handoff(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["contributors"].append({
            "role": "successor", "agent_type": "ai-system", "name": "Fixture Author",
            "model": "fixture-model", "model_revision": "1",
        })
        payload = self.check(record, False)
        self.assertIn("self-acceptance", self.codes(payload))

    def test_different_successor_is_accepted(self):
        record = copy.deepcopy(BASE_HANDOFF)
        record["status"] = "accepted"
        record["contributors"].append({
            "role": "successor", "agent_type": "ai-system", "name": "Other System",
            "model": "other-model", "model_revision": "2",
        })
        self.check(record, True)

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

    def test_acceptance_log_is_empty_until_a_real_run_exists(self):
        log = (REPO_ROOT / "records" / "handoffs" / "ACCEPTANCE-LOG.md").read_text(encoding="utf-8")
        self.assertIn("*(none)*", log, "an acceptance entry exists; it must correspond to a real recorded run")


if __name__ == "__main__":
    unittest.main(verbosity=2)
