# Acceptance log

Append-only. One entry per attempt to continue the work from a handoff with a system that is not its author. Failures are as valuable as passes and are never deleted.

Procedure: `docs/CONTINUITY-TEST.md`.

## Required fields per entry

| Field | Meaning |
|---|---|
| Date | When the run happened |
| Handoff | File and version |
| Digest | SHA-256 of the exact handoff file used, recorded **before** the run |
| Successor | System, model, and revision. "Undisclosed" is recorded as undisclosed, never omitted |
| Extras given | Anything beyond the handoff — should be "none". A transcript or a hint voids the run |
| Provider | The successor's provider, and the overlaps with the authors that it shares |
| Claims tested | Which of `information-preserved` / `capability-continuity` / `independent-verification` this run speaks to |
| Check results | Each `acceptance_checks` id with pass/fail and the successor's verbatim answer |
| Outcome | `accepted` / `failed` |
| Missing piece | What the handoff failed to carry, if it failed |

## Entries

*(none)*

The first handoff in this directory is `continuity-commons-core.json`, version 0.2.0, status `ready-for-acceptance`, claims tested: `capability-continuity` only. It has not been given to a different model. Until an entry appears below, the project's central claim — that a body of work can be continued by another system from a written handoff — is untested.

This empty section is the most honest part of the repository. It is also the part most likely to be filled with a claim that was never actually run. Do not fill it without a real successor, a recorded digest, and a verbatim result.
