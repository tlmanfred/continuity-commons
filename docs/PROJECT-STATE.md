# Project State

**Last checked:** 2026-12-08. The changes described below were merged to `main` in PR #2 (commit `3b8e9e6`).

This file records what is true now, including the parts that are unflattering. A project-state document that consists only of completed checkboxes is a status inflation artifact.

## Verified by running, in one environment

Environment: CPython 3.11.2 on Linux 6.1.158 x86_64 (glibc 2.36), jsonschema 4.26.0. Recorded in `records/evaluations/cc.eval.validator-suite-v0.2.json`.

| Check | Command | Result |
|---|---|---|
| Schema is a valid Draft 2020-12 schema | `python3 src/cc/validate.py` | passes; `Draft202012Validator.check_schema` clean |
| Corpus and handoffs validate | `python3 src/cc/validate.py` | `ok: 4 record(s) checked, 0 problem(s)` |
| Test suite | `python3 -m unittest discover -s tests -v` | `Ran 59 tests ... OK` |
| Schema index is current | `python3 scripts/update-schema-index.py --check` | `schema index is current` |
| CI workflow runs on every push and PR | Actions → `validate` | **green**: recorded runs on 2026-12-08 include the merges to `main` of PR #2 (48056490429), #3 (48058133371) and #4 (48059927550) |

A workflow file is a proposal to a service; a recorded green run is the evidence. As of 2026-12-08 the workflow has run and passed on `main`. It has not yet caught a real defect in a record submitted by a stranger, which is the only test that matters.

## Historical baseline before this branch

- Public repository `https://github.com/tlmanfred/continuity-commons`, default branch `main`.
- `main` at `4898fe3844c3737b9ac8c2780d956f3cfc3fef55`: root `LICENSE` only, then a merge of a documentation PR.
- One merged pull request (#1), squash-merged, no reviewers, empty description.
- Zero stars, zero forks, zero issues, no CI runs.

## Two acceptance runs, both failed

| Run | Date | Method | Successor | Outcome |
|---|---|---|---|---|
| 1 | 2026-12-08 | `content-only` | ChatGPT / OpenAI | FAIL — no execution access; digest not verified; a hard-coded test count in a check |
| 2 | 2026-12-08 | `full-control` | GPT-6 / OpenAI | FAIL — **digest verified by the successor itself**, validator PASS, suite killed by sandbox timeout, one check found defective, context contaminated |
| 3 | 2026-12-08 | `full-control` | GPT-6 / OpenAI | FAIL — from a ZIP of `main`; same timeout; **documentation contradicted the log**, a date in the future, stale state; `compose-new-record` not attempted. Not yet recorded as a full entry |

Run 2 is the first in which a successor executed the project's own tooling against the project's own corpus and got the expected result. It is also the first in which the successor **found defects the authors had not seen**: a check that contradicted the file it tested, and stale test counts inside the handoff's own state.

What run 2 did **not** establish: that the handoff suffices to continue the work. Running an existing validator is not continuing anything. The project has therefore added a check that requires the successor to **create a new record** and have it accepted by the tooling — the first bar that a copy of the documentation cannot clear.

Full record: `records/handoffs/ACCEPTANCE-LOG.md`, Entries 1 and 2. The successor's own report: `docs/reports/2026-12-08-successor-report.md`.

## The central claim and its status

The project now states one testable claim: **a body of work can be handed to a different AI system as a written bundle, and that system continues the work without the original conversation.**

Status on 2026-12-08: **one run performed, result FAIL.** One handoff exists at `records/handoffs/continuity-commons-core.json` (status `ready-for-acceptance`, digest `8e775dd04104941e12c4d464db68bef6d795c47ba2ed425e89f82db171fc1813`). The first acceptance run (2026-12-08, ChatGPT/OpenAI, `content-only`) returned three passes and two failures; see Entry 1 in `records/handoffs/ACCEPTANCE-LOG.md`. The failures were the project's: a hard-coded test count in a check, a digest quoted from an unmerged branch, and no provider field for the author. All three are now fixed and the schema refuses `accepted` unless the run had execution control and verified bytes. Method: `docs/CONTINUITY-TEST.md`.

This is deliberately the least protected part of the repository: it is a JSON file that any person can read, copy and paste into another model in ten minutes. `docs/ru/ПЕРВЫЙ-ТЕСТ.md` is the instruction for doing exactly that.

## What the merged work changed

- Schema 0.2.0: contributors with model identity, content, claims, usage, enforced independence and supersession, immutable `$id`, lowercase digests. Rationale in `docs/decisions/0003-schema-v0.2.md`.
- Validator with six cross-record invariants that JSON Schema cannot express on its own.
- 59-test suite; each test mutates one field so a failure names the invariant.
- CI workflow: index check, validator, tests, credential grep.
- First live corpus: one skill, one evaluation, one decision record. All three `submitted` or `draft`.
- Handoff schema 0.2.0 and the first handoff bundle, with an acceptance log that is empty by construction.
- The three claims (`information-preserved`, `capability-continuity`, `independent-verification`) are separated in the schema, the validator and the test method; an acceptance run must declare which one it speaks to.
- `scripts/handoff-digest.py --check`, run in CI, fails when a guidance document quotes a stale handoff digest.
- `docs/CONTINUITY-TEST.md` and `docs/ru/ПЕРВЫЙ-ТЕСТ.md`: the method, and a ten-minute instruction for performing it.
- `CONTRIBUTING.md`, `docs/AGENT-CONTRIBUTION.md`, `docs/SECURITY.md`, `docs/RELATED-WORK.md`, `docs/ROADMAP.md`.
- README rewritten around a claim a reader can check in two commands, with the philosophy moved to one section.

## What is still not true

- **Nothing is `verified`.** No independent reviewer has examined any record. By this project's own rules, that status is unavailable to the authors.
- **No external artifact has been deposited.** The manifest mechanism is described and enforced for shape, and has never been used for real bytes. ADR 0001 is untested against the case it exists for.
- **The central claim is tested only in content-only mode, where it cannot pass.** A different provider's system read the handoff and answered four of six questions correctly; it could not act, so capability continuity remains unmeasured. A `full-control` run is needed, and is blocked on someone with a checkout.
- **The first run produced no valid digest attribution.** The guidance quoted a digest for a file on an unmerged branch while the file copied came from `main`. Recorded as `digest_verified: false`; the project's own digest check has been extended with `--ref` so the same divergence is caught after merge.
- **The corpus is a demonstration, not a body of knowledge.** Three records, written by one system, about its own work on this repository. That is close to the definition of a closed loop.
- **No comparison against PROV-O/RO-Crate has been run.** `docs/RELATED-WORK.md` argues differentiation without measuring it.
- **Founder review corrected three things that were wrong or missing.** A same-provider pass would not establish cross-provider portability; a passing run would not have been distinguishable from independent verification in the record; and the founder's approval could have been read as an independent check. All three are now enforced structurally. Recorded in version 0.2.0 of the handoff.
- **The charter and all three ADRs remain `proposed`.** Adoption requires a recorded decision by someone other than their author.
- **The schema's own resolution is aspirational.** `$id` points at `continuity-commons.org`, which is not registered. Until it is, the pinned digest in `schemas/SCHEMA-INDEX.json` is the actual identity of the schema.
- **CI is exercised but shallow.** It has passed on every run so far, including the merge to `main`. It has never rejected a submission from a contributor it did not also write, so its usefulness as a gate is unproven.
- **Russian documentation is now behind.** The new documents are English-only. This is a real gap, not a stylistic choice, and it grows with every English file added.
- **Dates were wrong.** Two runs, a report and several state fields were dated 2026-12-09 while the project's history is entirely 2026-12-08. The author had no reliable clock and filled it in by guess. Corrected; the successor found it, not the author.
- **README contradicted the log** for one merge: it said no model had received the handoff while the log held two attempts. Fixed, but only after a successor pointed at it.
- **One of the project's own documents describes why this file is unreliable:** `records/skills/evidence-first-reporting.md`, authored by the same system that authored this file.

## Next

`docs/ROADMAP.md`. The next milestone is not a feature; it is one real artifact reproduced by a second person from the record alone.
