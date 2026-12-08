# ADR 0003 — Schema 0.2.0: what changed and why

- **Status:** proposed (submitted, not adopted)
- **Date:** 2026-12-08
- **Supersedes:** `schemas/heritage-record.schema.json` v0.1.0 (commit `4898fe3`)
- **Related:** ADR 0001, ADR 0002

## Context

Schema 0.1.0 was a well-formed envelope that described no corpus. An audit of it found defects that matter more than style:

1. `$id` pointed at `blob/main/...` — a mutable branch. Schema identity must be immutable.
2. The charter's independence principle was not expressed, so `"status": "verified"` was legal with no reviewer.
3. `creator` was one string, so mixed human/AI authorship — the project's central case — could not be written down.
4. A record could carry no content at all: a "skill" with no skill in it was valid.
5. `sha256` accepted uppercase, which breaks deduplication by digest.
6. `source_refs` were URI-checked; `artifacts[].location` was not.
7. `format: date-time` was annotation-only under Draft 2020-12 defaults.
8. `superseded` did not require a successor.

## Decisions

| Change | Reason |
|---|---|
| Immutable `$id` under a versioned path | Identity must not move when the branch moves |
| `contributors[]` replaces `provenance.creator` | Mixed authorship, several reviewers, per-role metadata |
| `content` object with `oneOf` inline/path/artifact_ref | A record must carry its substance somewhere resolvable |
| `claims[]` required for `knowledge-claim` | The charter's observation/interpretation/hypothesis split, made checkable |
| `usage` required for `skill`, `method`, `protocol` | A procedure nobody can apply is not preserved knowledge |
| `reproduction.expected_result` required for `evaluation` | An evaluation without an expected result is not reproducible |
| `status_reason` for `failed`, `withdrawn`, `superseded` | Prohibits silent deletion |
| Reviewer/independence invariant (ADR 0002) | The status field must mean something |
| Lowercase-only `sha256` | Unambiguous deduplication and diffing |
| Semver `version`, stricter `id` pattern | Machine-comparable values |
| `review.scope` required for `reviewed`/`verified` | Bounds the meaning of verification |

## Not adopted, deliberately

- **No `license` enumeration.** SPDX identifiers are the right eventual answer, but an incomplete enum rejects legitimate licences. Currently: free string plus optional `license_url`.
- **No embedded signature block.** Signing belongs to Git, Sigstore or a reviewer service, not to the record.
- **No `parent_model` / lineage graph field.** Tempting for the "continuity" story; deferred until a real lineage exists to describe.
- **No multilingual fields.** Duplicate records differing only in `language` are simpler than a translation graph, and the corpus is tiny.

## Known open problems

- **Content duplication.** Inline content inside a JSON record is diffable but unpleasant to edit; `path` is pleasant but splits the record across files. Both are allowed; practice will decide.
- **No vocabulary for the `usage.steps` granularity.** One step per sentence or per phase? Unspecified.
- **Artifact availability is unverifiable offline.** The validator checks shape, not reachability.
- **The `id` namespace convention is unspecified.** `cc.` currently means "project record". It should be an ADR before the corpus grows.

## Compatibility

No compatibility layer is provided. Schema 0.1.0 had no live corpus, so the only 0.1.0 file (`schemas/examples/skill-record.example.json`) is converted in place and its digest is recorded in `schemas/SCHEMA-INDEX.json`.
