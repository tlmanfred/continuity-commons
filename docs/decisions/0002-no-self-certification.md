# ADR 0002 — A producing agent cannot certify its own record

- **Status:** proposed (submitted, not adopted)
- **Date:** 2026-12-08
- **Related:** ADR 0003
- **Implemented by:** the schema invariant on `status` in `schemas/heritage-record.schema.json`, and the tests in `tests/test_validate.py::EpistemicInvariantTests`

## Context

The project's premise is that AI-produced material is worth preserving. The project's risk is the same premise: an AI system is fluent, confident, and can produce a plausible record of its own work without any external check. Nothing in prose prevents a model from writing `"status": "verified"`. If the format permits that, the format's central honesty guarantee is decorative.

The reference point is scientific publishing, not software versioning: a claim is not "verified" because its author says so, and peer review is a process record, not a quality rating.

## Decision

**Status is a record of process, and certain statuses require evidence that the process happened.**

- `draft`, `submitted` — no evidence required beyond a contributor.
- `reviewed`, `verified` — require a `review` block *and* at least one contributor with `role` in (`reviewer`, `approver`) and `independent_of_authors: true`.
- `failed`, `withdrawn` — require a `status_reason`. Deleting a failed record is not an alternative; the record moves to a terminal status with a reason.
- `superseded` — requires a `status_reason` and a `relationships.superseded_by` list that resolves to records present in the corpus.
- An AI contributor must name `model` and `model_revision`. "An AI helped" is not provenance.
- `verified` describes a bounded statement (`review.scope`), never an unbounded quality claim.

`independent_of_authors` is a self-declared boolean. The format cannot prove independence — a person can lie, and two agents sharing a context window are not independent even if they carry different names. The field makes the claim explicit and auditable; it does not make it true.

## Consequences

- **Good:** a model cannot mark its own work verified and pass CI.
- **Good:** failed and withdrawn work stays in the corpus by construction.
- **Good:** "independent" becomes a question a reviewer can be asked, rather than an assumption.
- **Bad:** the first real corpus will be almost entirely `submitted`, which is honest but unimpressive. Expect pressure to invent reviewers.
- **Bad:** the invariant is enforced by CI on this repository only. A record exported and edited elsewhere loses the check.
- **Known gap:** the boolean is not identity-backed. Cryptographic review attestations (signed commits, Sigstore, or a review service) are the eventual answer and are out of scope here.

## Alternatives rejected

- **Free-text status.** Uncheckable, and diverges between authors immediately.
- **Status derived from commit history.** Tempting, but a Git merge is not a review, and this project's own first contribution arrived as a squash-merged PR with no reviewer.
- **Trusting a badge or a service.** Adds a dependency for a property that is fundamentally social.

## What would change this decision

A working attestation scheme that binds a review to a reviewer identity and a content hash, cheap enough that a volunteer will use it.
