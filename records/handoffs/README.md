# Handoffs

A **handoff** is the smallest bundle of text that lets a *different* system continue a body of work without access to the original conversation.

This directory is the centre of the project. Everything else — the record schema, the validator, the review rules — exists to make handoffs trustworthy.

- Schema: `schemas/session-handoff.schema.json` (0.1.0)
- Test method: `docs/CONTINUITY-TEST.md`
- Example: `continuity-commons-core.json`
- Acceptance log (append-only): `ACCEPTANCE-LOG.md`

## Files here

| File | What it is |
|---|---|
| `continuity-commons-core.json` | The handoff for this repository's own work. Status `ready-for-acceptance`: written, checked structurally, **never accepted by a different model** |
| `ACCEPTANCE-LOG.md` | Every acceptance attempt, including failed ones. Empty until someone actually tries |

## The one rule

`status: "accepted"` requires a recorded run by a system that is not one of the authors, at a recorded date, with the check results. The validator rejects the field combination that would let this be faked silently; it cannot detect a lie. That is what the log is for.
