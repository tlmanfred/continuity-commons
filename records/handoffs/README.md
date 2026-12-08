# Handoffs

A **handoff** is the smallest bundle of text that lets a *different* system continue a body of work without access to the original conversation.

This directory is the centre of the project. Everything else — the record schema, the validator, the review rules — exists to make handoffs trustworthy.

- Schema: `schemas/session-handoff.schema.json` (0.2.0)
- Test method: `docs/CONTINUITY-TEST.md`
- Example: `continuity-commons-core.json`
- Acceptance log (append-only): `ACCEPTANCE-LOG.md`

## Files here

| File | What it is |
|---|---|
| `continuity-commons-core.json` | The handoff for this repository's own work. Status `ready-for-acceptance`: written, checked structurally, **never accepted by a different model** |
| `ACCEPTANCE-LOG.md` | Every acceptance attempt, including failed ones. Empty until someone actually tries |

## The one rule

`status: "accepted"` or `"failed"` requires an `acceptance` block: the date, the digest of the exact file used, the successor's provider and model, what it shares with the authors, and per-check results. `extras_given` must be empty — anything beyond the frozen handoff voids the run as a test.

The validator rejects an acceptance by an author, an independence claim that lists no known shared error sources, and a same-provider run that does not disclose the overlap. It cannot detect a lie; that is what the log is for.

`accepted` also requires `claims_tested` to include `capability-continuity`. A run that merely restates the handoff is not an acceptance.
