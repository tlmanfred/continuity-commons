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

### Changes made because of this entry

- Handoff version 0.2.1: `run-tests` no longer states a count; a new check `claim-authorship` requires the successor to report that the author's provider is absent and mark it FAIL.
- Handoff schema 0.3.0: `provider` required for AI authors; `acceptance.method` (`full-control` / `content-only`); **`accepted` now requires `method: full-control` and `digest_verified: true`.** A content-only run can never accept a handoff.
- Digest generation moved to `scripts/handoff-digest.py`, which the guidance documents must match; a test fails if they drift.

### Honest note about this entry

This entry was written by the same system that authored the handoff and the checks. It records the successor's answers as relayed by the founder. The relay is unverifiable, and the reader should treat the PASS results above as a claim by the author, not by the successor.
