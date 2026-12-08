#!/usr/bin/env python3
"""Tests for the heritage-record validator.

The tests drive the validator as a subprocess, exactly as CI does, and assert on
the machine-readable report. Each test starts from a record that must pass and
mutates one thing, so a failure names the invariant that broke.
"""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / "src" / "cc" / "validate.py"

BASE_RECORD = {
    "schema_version": "0.2.0",
    "id": "test.sample-skill",
    "kind": "skill",
    "title": "Sample skill",
    "summary": "A record used by the test suite. It is structurally complete and makes no claim to be useful.",
    "version": "0.1.0",
    "created_at": "2026-12-08T00:00:00Z",
    "contributors": [
        {"role": "author", "agent_type": "human", "name": "Test Author"}
    ],
    "rights": {"license": "CC-BY-4.0", "redistribution": "allowed"},
    "status": "submitted",
    "content": {"format": "markdown", "inline": "# Sample\n\nBody text."},
    "usage": {
        "when_to_use": "When a test needs a structurally valid record.",
        "steps": ["Copy the record.", "Change one field."],
    },
    "artifacts": [],
    "limitations": ["Test fixture only."],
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


class ValidatorTestCase(unittest.TestCase):
    def assert_record(self, record: dict, expect_ok: bool) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            code, payload = run_validator(Path(tmp))
        if expect_ok:
            self.assertEqual(code, 0, payload)
            self.assertTrue(payload["ok"], payload)
        else:
            self.assertEqual(code, 1, payload)
            self.assertFalse(payload["ok"], payload)
        return payload

    def codes(self, payload: dict) -> set[str]:
        return {p["code"] for p in payload["problems"]}

    def count_code(self, payload: dict, code: str) -> int:
        return sum(1 for p in payload["problems"] if p["code"] == code)


class StructuralTests(ValidatorTestCase):
    def test_base_record_is_valid(self):
        self.assert_record(copy.deepcopy(BASE_RECORD), True)

    def test_missing_required_field_fails(self):
        record = copy.deepcopy(BASE_RECORD)
        del record["contributors"]
        payload = self.assert_record(record, False)
        self.assertIn("schema", self.codes(payload))

    def test_unknown_field_fails(self):
        record = copy.deepcopy(BASE_RECORD)
        record["secret_field"] = 1
        self.assert_record(record, False)

    def test_wrong_schema_version_fails(self):
        record = copy.deepcopy(BASE_RECORD)
        record["schema_version"] = "0.1.0"
        self.assert_record(record, False)

    def test_uppercase_sha256_fails(self):
        record = copy.deepcopy(BASE_RECORD)
        record["artifacts"] = [{
            "role": "weights",
            "location": "https://example.org/a.bin",
            "media_type": "application/octet-stream",
            "sha256": "A" * 64,
        }]
        self.assert_record(record, False)

    def test_non_semver_version_fails(self):
        record = copy.deepcopy(BASE_RECORD)
        record["version"] = "v1"
        self.assert_record(record, False)


class EpistemicInvariantTests(ValidatorTestCase):
    def verified_record(self) -> dict:
        record = copy.deepcopy(BASE_RECORD)
        record["status"] = "verified"
        record["review"] = {
            "method": "Re-ran the steps on a clean checkout.",
            "reviewed_at": "2026-12-08T01:00:00Z",
            "scope": "The listed steps produced the listed output in Python 3.11.",
        }
        record["contributors"].append({
            "role": "reviewer",
            "agent_type": "human",
            "name": "Independent Reviewer",
            "independent_of_authors": True,
            "reviewed_at": "2026-12-08T01:00:00Z",
            "review_method": "Manual re-execution.",
        })
        return record

    def test_verified_with_independent_review_is_valid(self):
        self.assert_record(self.verified_record(), True)

    def test_verified_without_review_block_fails(self):
        record = self.verified_record()
        del record["review"]
        self.assert_record(record, False)

    def test_verified_without_independent_reviewer_fails(self):
        record = self.verified_record()
        record["contributors"][1]["independent_of_authors"] = False
        self.assert_record(record, False)

    def test_verified_without_reviewer_at_all_fails(self):
        record = self.verified_record()
        record["contributors"] = record["contributors"][:1]
        self.assert_record(record, False)

    def test_verified_without_content_fails(self):
        record = self.verified_record()
        del record["content"]
        self.assert_record(record, False)

    def test_superseded_requires_successor_and_reason(self):
        record = copy.deepcopy(BASE_RECORD)
        record["status"] = "superseded"
        self.assert_record(record, False)

    def test_failed_requires_reason(self):
        record = copy.deepcopy(BASE_RECORD)
        record["status"] = "failed"
        self.assert_record(record, False)

    def test_failed_with_reason_is_valid(self):
        record = copy.deepcopy(BASE_RECORD)
        record["status"] = "failed"
        record["status_reason"] = "Replication attempt produced a different result."
        self.assert_record(record, True)

    def test_knowledge_claim_requires_claims(self):
        record = copy.deepcopy(BASE_RECORD)
        record["kind"] = "knowledge-claim"
        del record["usage"]
        self.assert_record(record, False)

    def test_skill_requires_usage(self):
        record = copy.deepcopy(BASE_RECORD)
        del record["usage"]
        self.assert_record(record, False)

    def test_evaluation_requires_expected_result(self):
        record = copy.deepcopy(BASE_RECORD)
        record["kind"] = "evaluation"
        del record["usage"]
        record["reproduction"] = {"instructions": "Run it."}
        self.assert_record(record, False)


class AgentProvenanceTests(ValidatorTestCase):
    def test_ai_contributor_requires_model_identity(self):
        record = copy.deepcopy(BASE_RECORD)
        record["contributors"].append({"role": "author", "agent_type": "ai-system", "name": "Assistant"})
        self.assert_record(record, False)

    def test_ai_contributor_with_model_and_revision_is_valid(self):
        record = copy.deepcopy(BASE_RECORD)
        record["contributors"].append({
            "role": "producer",
            "agent_type": "ai-system",
            "name": "Assistant",
            "model": "some-model",
            "model_revision": "2026-11-01",
        })
        self.assert_record(record, True)

    def test_reviewer_requires_review_metadata(self):
        record = copy.deepcopy(BASE_RECORD)
        record["contributors"].append({"role": "reviewer", "agent_type": "human", "name": "R"})
        self.assert_record(record, False)


class RepositoryInvariantTests(ValidatorTestCase):
    def write_corpus(self, tmp: Path, records: dict[str, dict]) -> int:
        for name, record in records.items():
            path = tmp / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(record), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(VALIDATOR), "--json", str(tmp)],
            capture_output=True,
            text=True,
            cwd=REPO_ROOT,
        )
        return result.returncode, json.loads(result.stdout)

    def test_duplicate_ids_are_rejected(self):
        a = copy.deepcopy(BASE_RECORD)
        b = copy.deepcopy(BASE_RECORD)
        with tempfile.TemporaryDirectory() as tmp:
            code, payload = self.write_corpus(Path(tmp), {"a.json": a, "b.json": b})
        self.assertEqual(code, 1)
        self.assertEqual(self.count_code(payload, "duplicate-id"), 1)

    def test_unresolved_supersession_is_rejected(self):
        record = copy.deepcopy(BASE_RECORD)
        record["status"] = "superseded"
        record["status_reason"] = "Replaced."
        record["relationships"] = {"superseded_by": ["test.does-not-exist"]}
        with tempfile.TemporaryDirectory() as tmp:
            code, payload = self.write_corpus(Path(tmp), {"a.json": record})
        self.assertEqual(code, 1)
        self.assertIn("unresolved-relationship", self.codes(payload))

    def test_missing_content_path_is_rejected(self):
        record = copy.deepcopy(BASE_RECORD)
        record["content"] = {"format": "markdown", "path": "records/skills/does-not-exist.md"}
        with tempfile.TemporaryDirectory() as tmp:
            code, payload = self.write_corpus(Path(tmp), {"a.json": record})
        self.assertEqual(code, 1)
        self.assertIn("content-path", self.codes(payload))

    def test_content_path_traversal_is_rejected(self):
        record = copy.deepcopy(BASE_RECORD)
        record["content"] = {"format": "markdown", "path": "../../etc/passwd"}
        with tempfile.TemporaryDirectory() as tmp:
            code, payload = self.write_corpus(Path(tmp), {"a.json": record})
        self.assertEqual(code, 1)
        self.assertIn("content-path", self.codes(payload))

    def test_dangling_artifact_ref_is_rejected(self):
        record = copy.deepcopy(BASE_RECORD)
        record["content"] = {"format": "external", "artifact_ref": "body"}
        with tempfile.TemporaryDirectory() as tmp:
            code, payload = self.write_corpus(Path(tmp), {"a.json": record})
        self.assertEqual(code, 1)
        self.assertIn("artifact-ref", self.codes(payload))


class DocumentationConsistencyTests(unittest.TestCase):
    """Documents describing the project must not contradict what the project reports.

    A handoff document asserted 'Ran 28 tests' while the suite had 53: a stale
    figure inside the artifact whose job was to carry accurate state. These checks
    make that class of drift fail CI rather than wait to be noticed.
    """

    def test_project_state_quotes_the_actual_test_count(self):
        # Counted with the loader rather than by running the suite: running it
        # from inside itself would recurse without bound.
        loader = subprocess.run(
            [sys.executable, "-c",
             "import unittest;"
             "s=unittest.defaultTestLoader.discover('tests');"
             "print(s.countTestCases())"],
            capture_output=True, text=True, cwd=REPO_ROOT,
        )
        self.assertEqual(loader.returncode, 0, loader.stderr)
        actual = loader.stdout.strip()

        for rel in ("docs/PROJECT-STATE.md", "docs/ru/PROJECT-STATE.md"):
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            quoted = set(re.findall(r"Ran (\d+) tests", text))
            self.assertEqual(quoted, {actual}, f"{rel} quotes {quoted or 'nothing'}, suite reports {actual}")

    def test_handoff_state_does_not_assert_stale_test_counts(self):
        """The guard must cover the handoff, not only the project documents.

        The second acceptance run found 'state' saying 28 tests and 'done' saying
        42 while 55 existed, on a branch whose CI claimed to check exactly this.
        """
        record = json.loads((REPO_ROOT / "records" / "handoffs" / "continuity-commons-core.json").read_text(encoding="utf-8"))
        for field_name, value in record.get("state", {}).items():
            if field_name in {"done", "open", "blocked", "summary"}:
                text = json.dumps(value)
                stale = re.search(r"\b(?:Ran\s+)?(\d{2,3})\s+(?:tests?|тест\w*)\b", text)
                self.assertIsNone(
                    stale,
                    f"handoff state.{field_name} asserts a test count ({stale.group(0) if stale else ''}); "
                    f"state must describe the rule, not a number that drifts",
                )

    def test_acceptance_checks_match_the_current_handoff(self):
        """A check whose correct answer changed between versions forces a correct successor to fail."""
        record = json.loads((REPO_ROOT / "records" / "handoffs" / "continuity-commons-core.json").read_text(encoding="utf-8"))
        authors = [c for c in record["contributors"] if c.get("role") == "author"]
        providers = {a.get("provider") for a in authors}
        self.assertTrue(all(providers), "this test assumes AI authors state a provider")
        for check in record["acceptance_checks"]:
            text = json.dumps(check).lower()
            if "provider is not stated" in text or "not stated in the handoff" in text:
                self.fail(
                    f"check '{check['id']}' demands the successor report that the author's provider is absent, "
                    f"but providers are present ({sorted(p for p in providers if p)})"
                )

    def test_no_document_hardcodes_a_test_count_into_a_check(self):
        """Acceptance checks must require a figure to be obtained, not restated."""
        record = json.loads((REPO_ROOT / "records" / "handoffs" / "continuity-commons-core.json").read_text(encoding="utf-8"))
        for check in record["acceptance_checks"]:
            text = json.dumps(check)
            self.assertIsNone(
                re.search(r"\bRan \d+ tests?\b", text),
                f"check '{check['id']}' hard-codes a test count; it would go stale",
            )


class SchemaConsistencyTests(unittest.TestCase):
    """The two schemas must not require and forbid the same fact.

    Found on 2026-12-08 while executing compose-new-record: `provider` was
    mandatory for contributors in the handoff schema and rejected by the
    heritage schema, so every correct AI-authored record failed validation.
    """

    def test_provider_is_not_required_by_one_schema_and_forbidden_by_the_other(self):
        heritage = json.loads((REPO_ROOT / "schemas" / "heritage-record.schema.json").read_text(encoding="utf-8"))
        handoff = json.loads((REPO_ROOT / "schemas" / "session-handoff.schema.json").read_text(encoding="utf-8"))
        heritage_props = heritage["properties"]["contributors"]["items"].get("properties", {})
        handoff_props = handoff["properties"]["contributors"]["items"].get("properties", {})
        for field in ("provider",):
            self.assertFalse(
                field in handoff_props and field not in heritage_props,
                f"'{field}' is accepted by the handoff schema but forbidden by the heritage schema",
            )


class LiveCorpusTests(unittest.TestCase):
    def test_repository_corpus_is_valid(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR)],
            capture_output=True,
            text=True,
            cwd=REPO_ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("0 record(s) checked", result.stdout, "the corpus must not be empty")

    def test_published_example_validates(self):
        """The example shipped in schemas/ must satisfy the schema it illustrates."""
        import jsonschema

        schema = json.loads((REPO_ROOT / "schemas" / "heritage-record.schema.json").read_text(encoding="utf-8"))
        example = json.loads((REPO_ROOT / "schemas" / "examples" / "skill-record.example.json").read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER)
        errors = sorted(validator.iter_errors(example), key=lambda e: list(e.absolute_path))
        self.assertEqual(errors, [], [e.message for e in errors])

    def test_schema_index_matches_files(self):
        """A published schema whose bytes moved without the index is a silent identity break."""
        result = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "update-schema-index.py"), "--check"],
            capture_output=True,
            text=True,
            cwd=REPO_ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
