# The continuity test

**Status:** proposed method, never yet performed. Written 2026-12-08.

This document describes the only test that decides whether this project has anything real.

## The problem it addresses

Every long conversation with an AI model ends. What survives is either nothing, or a summary that the next model reads as background noise. The knowledge that made the work possible — the conventions, the traps already hit, the reason a decision was made that way — rarely survives, and nobody notices until the next model confidently repeats a mistake the previous one had already fixed.

Preserving a chat transcript does not solve this. A transcript is too long to load, full of dead ends, and it does not tell a successor what is *decided* versus what was *discussed*.

## What a handoff must contain

A bundle that satisfies `schemas/session-handoff.schema.json`:

| Field | Why it is there |
|---|---|
| `purpose` | What the work is for, in actionable terms |
| `state{done,open,blocked}` | Where things stand, each `done` item checkable by a successor |
| `working_agreements` | Conventions that survive disagreement, because they encode earlier decisions |
| `traps` | What already went wrong. The most valuable and least recorded part |
| `decisions` | What was chosen, and whether it can be reversed |
| `skills_to_load` | Heritage records to read first |
| `acceptance_checks` | How the successor proves it picked up the context |
| `limitations` | What the handoff itself does not carry |

The field that makes this a *test* rather than a *summary* is `acceptance_checks`. A handoff whose checks can all be passed by paraphrasing the handoff has measured nothing.

## Two kinds of run, and what each can establish

| Method | What the successor gets | What a result can establish |
|---|---|---|
| `full-control` | The handoff, plus a working copy of the repository or another way to execute | Whether the work can actually be continued. **The only method that can produce `accepted`** |
| `content-only` | The handoff text only, no files, no execution | Whether the handoff is understandable and self-coherent. Action checks are expected to fail; this is a finding about the design a content-only test cannot separate from a finding about the handoff |

The first run of 2026-12-08 was `content-only` and returned FAIL on both action checks. That is a correct result for that method, and it is why the schema now refuses `accepted` unless `method` is `full-control` and `digest_verified` is true.

## Procedure

1. **Author the handoff** from the live context. Do not write it after the context is gone: that is archaeology, and it produces a plausible narrative rather than the real state.
2. **Validate structurally.** `python3 src/cc/validate.py records/handoffs`.
3. **Freeze the version.** Record the file digest in the acceptance log before the run, so the successor cannot have been given extra help quietly.
4. **Hand it to a different system.** A different model, a later version of the same model, or a human who was not in the original conversation. Not the author, not another instance of the author, not the author with the old conversation pasted back in.
5. **Give it nothing else.** No transcript, no follow-up hints, no correction mid-run. If it asks a question the handoff should have answered, that is a finding, not a failure of the successor.
6. **Run the acceptance checks.** Record each result verbatim.
7. **Record the outcome** in `records/handoffs/ACCEPTANCE-LOG.md`: which checks passed, which failed, what the successor got wrong, and what the missing piece was.
8. **Revise the handoff** and increment the version. A failed acceptance is the most useful thing this project can produce; it is never deleted.

## Three claims that are not the same claim

Every acceptance run must declare which of these it tests, because a passing run establishes one and is silent about the others:

| Claim | What it means | How it is tested |
|---|---|---|
| `information-preserved` | The bytes and facts reached the successor intact | Compare the successor's restatement against the source; check the digest |
| `capability-continuity` | The successor can *continue the work*, not merely restate it | At least one `requires_action` check passes |
| `independent-verification` | The preserved result is confirmed sound by someone with no stake and no shared error sources | Requires a person or system that did not direct the work and does not share its provider, base family or scaffolding |

A handoff declares its `claims_tested`. The schema refuses an `accepted` status that does not declare `capability-continuity`, and the validator rejects an acceptance run that calls itself independent without recording what the successor shares with the authors.

The founder of this project directed the work. **He may approve organisational and design decisions; he may not supply `independent-verification` of its outputs**, because he is part of the error source. That distinction is not a demotion — it is the only reason his approvals mean anything.

## Pass criteria

The handoff is `accepted` only if:

- every `acceptance_checks` entry passes, **including at least one `requires_action: true`** check;
- the successor did not need a question answered by the author;
- the acceptance log contains the digest of the exact file that was used;
- the `acceptance` block records the successor's provider and known shared error sources, and `extras_given` is empty.

**Bare-sandbox requirement.** A successor frequently has `python3` but not `jsonschema` and no network. `scripts/offline-smoke.py` runs on the standard library alone and checks what can be checked without it: JSON parses, ids are unique, `content.path` exists, no record claims `reviewed` without an independent reviewer, and the handoff digest is computed. Its result **must be reported as a subset**, never as schema validation. `src/cc/validate.py` remains the real check.

**Cross-provider requirement.** The first run should use a model from a *different provider* than the author. A same-provider run is permitted and is recorded as a weak experiment, but the validator flags it when the overlap is not disclosed, and a pass on the author's own provider does **not** establish cross-provider portability.

Anything less is `ready-for-acceptance` or `failed`, never `accepted`.

## What this measures, and what it does not

**Measures:** whether a body of working context is portable enough to be resumed by a different system from text alone.

**Does not measure:** whether the successor is the "same" system, whether anything like identity or experience carried over, or whether the original was better. Those are different questions, and the project's charter explicitly declines to answer them.

**A known confound:** a successor that shares training data, provider, or scaffolding with the author may pass more easily for reasons unrelated to the handoff. Since 0.2.0 the acceptance block records the successor's `provider` and a `shares_error_sources` list, and the validator rejects an independence claim that lists no known overlaps at all — because "none known" must be written down as such rather than left blank.

**A second confound:** the materials in the handoff may themselves be self-produced. `acceptance.materials_source` records whether they came from the authors' own work or from independent sources. Independence of the successor and independence of the *material* are different properties, and both can fail.

## Honest status

Run once, on 2026-12-08, in content-only mode. Result: **failed** — no action could be performed, the digest quoted in this document did not match the file on `main`, and the author's provider was not a field. Entry 1 in `records/handoffs/ACCEPTANCE-LOG.md` records it in full, along with the four defects it exposed and the changes made.

What the run did establish: a system from a different provider could read the handoff and answer four of six questions correctly, and independently objected to the two problems the authors had not noticed. That is worth something, and it is not acceptance.

Previously: The first handoff in this repository is `ready-for-acceptance` and sits there until a different model is given it. Until then, the project's central claim is untested, and `docs/PROJECT-STATE.md` says so.
