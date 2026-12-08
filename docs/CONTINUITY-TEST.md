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

## Procedure

1. **Author the handoff** from the live context. Do not write it after the context is gone: that is archaeology, and it produces a plausible narrative rather than the real state.
2. **Validate structurally.** `python3 src/cc/validate.py records/handoffs`.
3. **Freeze the version.** Record the file digest in the acceptance log before the run, so the successor cannot have been given extra help quietly.
4. **Hand it to a different system.** A different model, a later version of the same model, or a human who was not in the original conversation. Not the author, not another instance of the author, not the author with the old conversation pasted back in.
5. **Give it nothing else.** No transcript, no follow-up hints, no correction mid-run. If it asks a question the handoff should have answered, that is a finding, not a failure of the successor.
6. **Run the acceptance checks.** Record each result verbatim.
7. **Record the outcome** in `records/handoffs/ACCEPTANCE-LOG.md`: which checks passed, which failed, what the successor got wrong, and what the missing piece was.
8. **Revise the handoff** and increment the version. A failed acceptance is the most useful thing this project can produce; it is never deleted.

## Pass criteria

The handoff is `accepted` only if:

- every `acceptance_checks` entry passes, **including at least one `requires_action: true`** check;
- the successor did not need a question answered by the author;
- the acceptance log contains the digest of the exact file that was used.

Anything less is `ready-for-acceptance` or `failed`, never `accepted`.

## What this measures, and what it does not

**Measures:** whether a body of working context is portable enough to be resumed by a different system from text alone.

**Does not measure:** whether the successor is the "same" system, whether anything like identity or experience carried over, or whether the original was better. Those are different questions, and the project's charter explicitly declines to answer them.

**A known confound:** a successor that shares training data, provider, or scaffolding with the author may pass more easily for reasons unrelated to the handoff. This is why contributors must record `model` and `model_revision`, and why the acceptance log records the successor's identity.

## Honest status

This procedure has never been run. The first handoff in this repository is `ready-for-acceptance` and sits there until a different model is given it. Until then, the project's central claim is untested, and `docs/PROJECT-STATE.md` says so.
