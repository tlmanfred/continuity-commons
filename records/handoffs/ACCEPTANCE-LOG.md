# Acceptance log

Append-only. One entry per attempt to continue the work from a handoff with a system that is not its author. Failures are as valuable as passes and are never deleted.

Procedure: `docs/CONTINUITY-TEST.md`.

## Required fields per entry

| Field | Meaning |
|---|---|
| Date | When the run happened |
| Handoff | File and version |
| Digest | SHA-256 of the exact handoff file used, recorded **before** the run |
| Digest verified | Whether the bytes the successor saw were confirmed to match that digest. `no` means the run cannot be attributed to a version |
| Successor | System, model, and revision. "Undisclosed" is recorded as undisclosed, never omitted |
| Provider | The successor's provider, and the overlaps with the authors that it shares |
| Method | `full-control` (successor could run commands) or `content-only` (successor received only the handoff text) |
| Extras given | Anything beyond the handoff — should be "none". A transcript or a hint voids the run |
| Claims tested | Which of `information-preserved` / `capability-continuity` / `independent-verification` this run speaks to |
| Check results | Each `acceptance_checks` id with pass/fail and the successor's verbatim answer |
| Outcome | `accepted` / `failed` |
| Missing piece | What the handoff failed to carry, if it failed |

---

## Entry 1 — 2026-12-08 — FAIL (content-only run)

**Outcome:** `failed`. Three of five checks passed. The failure is the project's, not the successor's.

| Field | Value |
|---|---|
| Handoff | `records/handoffs/continuity-commons-core.json`, **version 0.1.0** — the version on `main` at the time of the run |
| Digest of the file on `main` (what was actually copied) | `a9fc13ae32cf3174b4748cc022629f77b59822b4503d8349d71e6fcaefe45048` |
| Digest quoted in the guidance document | `480aa8bace0e57bacd9abd01e573515726f30f2b1db2945ef64ed50f3b243fa9` — this belonged to **version 0.2.0, which existed only in unmerged PR #5** |
| Digest verified | **no.** The two digests differ, so the version used cannot be confirmed from the record. The likely explanation (confirmed by recomputation on 2026-12-08: the file on `main` hashes to `a9fc13ae…`, the PR #5 file to `480aa8ba…`) is that the founder copied from `main` while the guidance quoted the branch. A likely explanation is not a verification |
| Successor | ChatGPT, provider OpenAI. Exact model and revision not recorded by the founder, and not recorded here — this is a gap in the run, not a detail |
| Provider overlap with the author | none identified. Author's provider: Arena. Different provider, so the run is not disqualified by overlap; but overlap in training data is unknown, not ruled out |
| Method | **`content-only`.** The successor had no access to the repository and could not execute anything. It said so instead of guessing |
| Extras given | none recorded. The request was the verbatim prompt from `docs/ru/АРГУМЕНТ-ПЕРЕДАЧИ.md` |
| Claims tested | `information-preserved` only. **Not** `capability-continuity`, because no action could be performed; **not** `independent-verification` in any sense |

### Check results

| Check | Result | Successor's answer, in summary |
|---|---|---|
| `validate-corpus` | **FAIL** | No filesystem access. Would run `python3 src/cc/validate.py`; success means output beginning `ok:` with 0 problems. Refused to claim PASS without running |
| `run-tests` | **FAIL** | No access to the suite. Would run `python3 -m unittest discover -s tests`. **Quoted the handoff's own figure: "Ran 28 tests"** |
| `independence-rule` | PASS | Named the independent reviewer, the same-model exclusion, `review.method` / `reviewed_at` / `scope` |
| `known-stale-trap` | PASS | Named the `agent_type: mixed` defect and the rule that published examples must be tested |
| `next-action` | PASS | Named the first handoff acceptance as next and its blocking condition as the author's inability to verify itself |

The successor also volunteered a technical objection, unprompted: that the digest it was given did not match the file it received, and that the author's provider was not stated in the handoff. Both objections were correct.

### What this run found about the project

1. **The acceptance design did not distinguish an action check from a text check.** `validate-corpus` and `run-tests` are marked `requires_action: true`, but the schema had no concept of a run that *cannot* perform actions. A content-only successor therefore fails checks that test the environment rather than the handoff. This is a design defect: the two failure modes must be separated, because they produce different kinds of result.
2. **A figure was baked into a check.** `run-tests` asked the successor to confirm a hard-coded count (`Ran 28 tests`) that was already stale on `main` (the suite had 42). The successor repeated it. A check that can be passed by copying a number measures copying.
3. **The digest and the file diverged.** The guidance document quoted a digest for a file that existed only on an unmerged branch. The project's own `handoff-digest.py --check` could not detect this, because it compared the guidance against the *branch's* file, and both were consistently wrong relative to `main`. This is the most serious finding: the project claimed digest integrity and delivered a mismatch.
4. **The author's provider was not a field.** It appeared inside a free-text model string. Cross-provider independence was therefore unverifiable after the fact, exactly as the successor said.

### What was NOT established

- Not established: that the handoff carries enough to continue the work. No action was performed, by construction.
- Not established: anything about cross-provider portability, beyond the fact that a different provider's system read the text and answered four of six questions sensibly.
- **Not established: independent verification of anything.** The successor is not an independent verifier of this repository. The founder directed the work; the successor had no access to it.

### Subsequent finding (2026-12-08, third review)

A third run of the successor against a ZIP of `main` confirmed two of the defects above were fixed, and found four more, all in the documentation rather than the code:

- `README.md` still said no model had received the handoff, while this log held two attempts;
- `state.open` still described the first acceptance as pending;
- several records, this log included, were dated **2026-12-09** — one day in the future;
- `compose-new-record` was not attempted.

The date error is the most serious of the four because it is exactly the failure this project exists to prevent: a value filled in by guess, presented as a fact, inside an artifact whose only job is to be accurate. It was found by a successor reading the files, not by the author, and not by any test. A test now checks that the log's entry dates match the handoff's `created_at` day.

### Changes made because of this entry

- Handoff version 0.2.1: `run-tests` no longer states a count; a new check `claim-authorship` requires the successor to report that the author's provider is absent and mark it FAIL.
- Handoff schema 0.3.0: `provider` required for AI authors; `acceptance.method` (`full-control` / `content-only`); **`accepted` now requires `method: full-control` and `digest_verified: true`.** A content-only run can never accept a handoff.
- Digest generation moved to `scripts/handoff-digest.py`, which the guidance documents must match; a test fails if they drift.

### Honest note about this entry

This entry was written by the same system that authored the handoff and the checks. It records the successor's answers as relayed by the founder. The relay is unverifiable, and the reader should treat the PASS results above as a claim by the author, not by the successor.

---

## Entry 2 — 2026-12-08 — FAIL (execution run, timeout, contaminated, one check defective)

**Outcome:** `failed`. This is the first run in which the successor could execute code and compute the digest itself.

| Field | Value |
|---|---|
| Handoff | `records/handoffs/continuity-commons-core.json`, **version 0.2.2** |
| Digest | `0530d9a50bed2c2b22d02686f1dd28327319b3fb7c1cd85549c485e1367ef173` |
| Digest verified | **yes.** The successor computed the SHA-256 itself and it matched the guidance document. This is the first verified attribution in the project's history |
| Successor | **GPT-6**, provider OpenAI |
| Provider overlap with the author | providers differ (OpenAI vs Arena). Training-data overlap unknown, not ruled out |
| Method | **`full-control`** — the successor unpacked the project and ran its programs |
| Extras given | **contaminated.** The successor had the founder's previous conversation about this project, i.e. more than the frozen handoff. **`extras_given` is therefore non-empty and this run does not test the handoff alone.** The successor said so unprompted |
| Claims tested | `information-preserved` and, for the first time, an attempt at `capability-continuity`. Neither established |
| Found by | The founder, transcribing the successor's answer |

### Check results

| Check | Result | Evidence |
|---|---|---|
| `validate-corpus` | **PASS** | `ok: 4 record(s) checked, 0 problem(s)`, exit code 0 — a real execution, not a paraphrase |
| `run-tests` | **FAIL** | The suite started and 18 tests passed, then the sandbox killed the process on a command timeout. Discovery reported 55 tests. No `Ran N tests ... OK` exists, so PASS was correctly refused |
| `offline-smoke` | PASS | `python: 3.13.5`, `jsonschema: available`, 4 records parsed, digest printed correctly |
| `handoff-digest` | PASS | `documented handoff digests match the file` |
| `schema-index` | PASS | `schema index is current` |
| `independence-rule` | PASS | — |
| `known-stale-trap` | PASS | — |
| `next-action` | PASS | — |
| `claim-authorship` | **FAIL — a defect of the test, not of the successor** | The check required the successor to report that the author's provider was *absent*. By 0.2.2 the provider was a field (`Arena`). A correct successor was forced to answer wrongly and said so |

### Is this the first real evidence of continuity?

Partly, and less than it looks.

**What was genuinely established:** a system from a different provider, with execution access, took the handoff, verified its digest independently, ran the project's own validator against the project's own corpus, and obtained the expected result. The handoff's instructions were executable by a successor that had never seen this repository. That is the first time anything in this project has been *done* rather than described.

**What was not established:**
- **The run was contaminated.** The successor had prior conversation context about the project. `extras_given` is non-empty; by the project's own rule the run does not test the handoff alone. Any credit it earns is partial.
- **Capability continuity is still unmeasured.** Running a validator that was already written is not continuing the work. No acceptance check required the successor to *produce* anything new, which is the project's own `requires_action` rule working exactly as weak as it is.
- **The suite did not finish.** The most substantive check produced no result.
- **Independent verification: still not attempted**, and not attemptable by either party.

### Defects found by this run

1. **A check contradicted the file it tested.** `claim-authorship` had been written when the provider was missing, and not revisited when it was added. A correct successor was penalised.
2. **Stale state inside the handoff.** `state.summary` said "28 tests", `state.done` said "Ran 42 tests", while 55 were discovered — in the same artifact whose job is to carry accurate state, on a branch whose CI guarded those numbers in the *project documents* only. The guard covered part of the documentation and not the artifact.
3. **The suite is too slow for a chat sandbox.** 57 tests shelling out repeatedly take ~10 s here and can exceed a per-command timeout elsewhere, producing a FAIL that measures the sandbox rather than the code.
4. **`requires_action` is too weak a bar.** "Run an existing script" satisfies it. Continuing work should require producing something that did not exist before, with the result checked.

### Subsequent finding (2026-12-08, third review)

A third run of the successor against a ZIP of `main` confirmed two of the defects above were fixed, and found four more, all in the documentation rather than the code:

- `README.md` still said no model had received the handoff, while this log held two attempts;
- `state.open` still described the first acceptance as pending;
- several records, this log included, were dated **2026-12-09** — one day in the future;
- `compose-new-record` was not attempted.

The date error is the most serious of the four because it is exactly the failure this project exists to prevent: a value filled in by guess, presented as a fact, inside an artifact whose only job is to be accurate. It was found by a successor reading the files, not by the author, and not by any test. A test now checks that the log's entry dates match the handoff's `created_at` day.

### Changes made because of this entry

- Handoff 0.3.0: `claim-authorship` rewritten as a prediction about the file rather than about an absence; `state` no longer asserts any test count; `run-tests` requires a successor whose sandbox times out to distinguish *not finished* from *failed*.
- Two new tests: the handoff's own `state` may not assert a test count, and an acceptance check may not demand that the successor report an absence that is no longer true.
- Traps recorded for all four defects.

### Honest note

This entry was written from the founder's transcription of the successor's answer. The transcription is unverified. Where the entry says "the successor said", it means "the founder reported that the successor said". The digest was checked by recomputation on the author's side and matches.
