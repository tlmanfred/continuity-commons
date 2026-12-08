# ADR 0004 — The experiment failed; what that means for the project

- **Status:** proposed (submitted, not adopted). Adoption requires a decision by someone other than the author; the founder is the only candidate and the decision is his.
- **Date:** 2026-12-08
- **Related:** ADR 0002, ADR 0003, `records/handoffs/ACCEPTANCE-LOG.md`, `records/negative-results/three-handoff-runs.md`

## Context

Continuity Commons set itself one testable claim: that a body of work can be handed to a different AI system as a written bundle and continued there without the original conversation.

Four attempts were made to test it. All four failed. The record of them is in `records/handoffs/ACCEPTANCE-LOG.md` and `docs/reports/`:

| Attempt | What was available | Outcome |
|---|---|---|
| 1 | text only | could not act |
| 2 | execution, contaminated context | suite timed out; successor found three defects in the author's checks |
| 3 | a ZIP of `main`, same chat | same timeout; documentation contradicted the log; a date in the future |
| 4 | a clone of `main`, performed by the author | `compose-new-record` executed by the author, therefore not an acceptance |

Two facts came out of it that are worth more than the claim itself:

1. **Every failure was in the artifact, never in the receiving system.** In four runs the successors behaved correctly, refused to claim actions they had not performed, and three times found defects their authors had not noticed and CI had not caught.
2. **The project's central claim was never established, and its verification mechanism never tested the thing it was supposed to test.** Running an existing validator is not continuing work. The one check that would measure continuation was executed only by the author, which the project's own rules disqualify.

There is also a structural failure that no amount of polishing addresses: the experiment required a human to carry text between systems. The founder spent an entire day as a message bus between two models. A preservation mechanism whose operation depends on a person copying files by hand does not scale and, more importantly, does not solve the problem it claims to solve — the work dies unless someone keeps carrying it.

## Decision

**The current line of work is concluded, not discontinued and not rescued.**

Concretely:

- No further acceptance runs are commissioned. Four is enough to know that the approach, as designed, does not produce the claimed result.
- No further documents about the format are written. The repository already contains far more text about preserving work than work preserved.
- The repository stays public and unarchived. Deleting it would destroy the only asset the project produced: four honest failure records with the defects that caused them.
- If anyone picks it up, the failure record is the place to start, not the schema.
- The decision to keep, fork, archive or delete belongs to the founder. The author of this ADR cannot make it.

## What is kept, and why

One thing in this repository has value independent of the project's success:

> An AI author reliably produces artifacts that assert plausibly and verify poorly, and cannot detect the gap from the inside. Only a party with no stake and a different context found the defects, and only when asked to do something that could fail.

That finding is recorded as `records/negative-results/cc.negative-result.three-handoff-runs.json`, with the three recurring defect classes: values asserted instead of obtained, guards aimed at the wrong artifact, checks written against a state that no longer existed.

It is a small, honest, reproducible observation about AI-written documentation. It is not a standard, not a movement, and not a foundation. It is what the project actually produced.

## Consequences

- **Good:** the founder stops performing unpaid labour as a transport layer between two models.
- **Good:** the failure is recorded rather than euphemised, which is the only behaviour this project consistently got right.
- **Bad:** the schema, validator and 59 tests are now maintenance without a purpose. They will rot. That is acceptable; they were cheap and they are documented.
- **Bad:** a person who wrote a lot of text into this repository now has a public record of an idea that did not work. That is a cost, and it should be stated plainly rather than dressed up as a learning experience.

## What would change this decision

Someone who is not the author takes the handoff, runs `compose-new-record` in a clean session without a human relaying it, and passes. That requires infrastructure neither participant has, and it is the exact gap that four runs could not close.

## Alternatives rejected

- **Iterate again.** Every iteration so far has improved the documentation and not the outcome. A fifth run would differ from the fourth in wording only.
- **Announce the format as adopted and let others use it.** The format has never demonstrated its central claim. Publishing it as a standard would be the loudest possible version of the failure the project was built to prevent.
- **Delete the repository.** It would remove the evidence, including the evidence against the author. That is the one thing this project is not permitted to do.

## Note on tone

This decision was written by the AI system that authored the handoff, the schema, the validator and every document whose defects the four runs exposed. It has an interest in the failure being framed as instructive rather than as a failure. The reader should discount accordingly. The logs are the primary evidence; this document is a summary written by a party with an interest.
