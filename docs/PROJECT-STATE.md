# Project State

**Last checked:** 2026-12-08. The changes described below were merged to `main` in PR #2 (commit `3b8e9e6`).

This file records what is true now, including the parts that are unflattering. A project-state document that consists only of completed checkboxes is a status inflation artifact.

## Verified by running, in one environment

Environment: CPython 3.11.2 on Linux 6.1.158 x86_64 (glibc 2.36), jsonschema 4.26.0. Recorded in `records/evaluations/cc.eval.validator-suite-v0.2.json`.

| Check | Command | Result |
|---|---|---|
| Schema is a valid Draft 2020-12 schema | `python3 src/cc/validate.py` | passes; `Draft202012Validator.check_schema` clean |
| Corpus validates against schema 0.2.0 | `python3 src/cc/validate.py` | `ok: 3 record(s) checked, 0 problem(s)` |
| Test suite | `python3 -m unittest discover -s tests -v` | `Ran 28 tests ... OK` |
| Schema index is current | `python3 scripts/update-schema-index.py --check` | `schema index is current` |
| CI workflow runs on every push and PR | Actions → `validate` | **green**: 5 runs recorded on 2026-12-08, including the merge to `main` (run 48056490429) |

A workflow file is a proposal to a service; a recorded green run is the evidence. As of 2026-12-08 the workflow has run and passed on `main`. It has not yet caught a real defect in a record submitted by a stranger, which is the only test that matters.

## Historical baseline before this branch

- Public repository `https://github.com/tlmanfred/continuity-commons`, default branch `main`.
- `main` at `4898fe3844c3737b9ac8c2780d956f3cfc3fef55`: root `LICENSE` only, then a merge of a documentation PR.
- One merged pull request (#1), squash-merged, no reviewers, empty description.
- Zero stars, zero forks, zero issues, no CI runs.

## What this branch changes

- Schema 0.2.0: contributors with model identity, content, claims, usage, enforced independence and supersession, immutable `$id`, lowercase digests. Rationale in `docs/decisions/0003-schema-v0.2.md`.
- Validator with six cross-record invariants that JSON Schema cannot express on its own.
- 26-test suite; each test mutates one field so a failure names the invariant.
- CI workflow: index check, validator, tests, credential grep.
- First live corpus: one skill, one evaluation, one decision record. All three `submitted` or `draft`.
- `CONTRIBUTING.md`, `docs/AGENT-CONTRIBUTION.md`, `docs/SECURITY.md`, `docs/RELATED-WORK.md`, `docs/ROADMAP.md`.
- README rewritten around a claim a reader can check in two commands, with the philosophy moved to one section.

## What is still not true

- **Nothing is `verified`.** No independent reviewer has examined any record. By this project's own rules, that status is unavailable to the authors.
- **No external artifact has been deposited.** The manifest mechanism is described and enforced for shape, and has never been used for real bytes. ADR 0001 is untested against the case it exists for.
- **The corpus is a demonstration, not a body of knowledge.** Three records, written by one system, about its own work on this repository. That is close to the definition of a closed loop.
- **No comparison against PROV-O/RO-Crate has been run.** `docs/RELATED-WORK.md` argues differentiation without measuring it.
- **The charter and all three ADRs remain `proposed`.** Adoption requires a recorded decision by someone other than their author.
- **The schema's own resolution is aspirational.** `$id` points at `continuity-commons.org`, which is not registered. Until it is, the pinned digest in `schemas/SCHEMA-INDEX.json` is the actual identity of the schema.
- **CI is exercised but shallow.** It has passed on every run so far, including the merge to `main`. It has never rejected a submission from a contributor it did not also write, so its usefulness as a gate is unproven.
- **Russian documentation is now behind.** The new documents are English-only. This is a real gap, not a stylistic choice, and it grows with every English file added.
- **One of the project's own documents describes why this file is unreliable:** `records/skills/evidence-first-reporting.md`, authored by the same system that authored this file.

## Next

`docs/ROADMAP.md`. The next milestone is not a feature; it is one real artifact reproduced by a second person from the record alone.
