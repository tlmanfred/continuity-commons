# ADR 0001 — Git is the record index, not the artifact store

- **Status:** proposed (submitted, not adopted)
- **Date:** 2026-12-08
- **Supersedes:** the "proposed architecture" section of `docs/ARCHIVAL-AND-STORAGE.md` where the two disagree
- **Related:** ADR 0003

## Context

The repository needs to answer one question for every preserved item: *where is it, which exact bytes are meant, and under what rights may it be used?* Model weights, datasets and checkpoints are too large for Git; a URL in prose is not an answer, because it can be re-pointed, taken down, or silently replaced.

Two failure modes are common in projects like this one:

1. Over-engineering storage before any artifact exists — paying for infrastructure for content nobody has deposited.
2. Assuming a hosting service is an archive — treating a URL as preservation.

## Decision

**Git holds the index and the intellectual content; it holds artifacts only when they are small, text, or diffable.**

- A record's text, schemas, code, tests, decisions and small fixtures live in this repository.
- Every byte outside the repository is described by an entry in `artifacts[]` inside a heritage record: immutable location, media type, SHA-256 (lowercase hex), optional size, optional independent mirrors.
- An external artifact without a checksum is not part of the preserved corpus. It may be cited as a reference, not deposited.
- No storage provider is required by the format. Any provider that can serve immutable bytes and a stable identifier is sufficient, so the manifest survives a provider's disappearance.
- Git LFS is permitted for a narrow case only: a stable binary that must be versioned alongside its record, under one megabyte-scale budget and not as a default for weights.
- Large-artifact hosting is deferred until the first real artifact demands it. Until then the mechanism is documented and untested against reality.

## Consequences

- **Good:** the corpus is cloneable as text; every external dependency is enumerable and checkable; mirrors are first-class.
- **Good:** the format does not embed a vendor.
- **Bad:** checksums do not prove availability. A mirrored, hashed artifact whose host is gone is still gone, and the validator cannot know this without network access. Mirror rot detection is an unsolved problem in this design.
- **Bad:** someone must maintain the manifests by hand or write tooling. Tooling does not exist yet in this repository.
- **Risk:** the manifest can be more elaborate than the artifacts it points at, producing documents that look rigorous about content that does not exist.

## Alternatives rejected

- **Git LFS as default for weights.** Storage and bandwidth quotas are the wrong failure mode for an archival project; a quota block is a silent outage of retrieval.
- **A bespoke content-addressed store.** Correct in spirit, but there is no artifact yet, no funding, and no operator. Building it now spends effort on the part that is not uncertain.
- **IPFS or other peer networks as the guarantee.** Plausible as a mirror layer once content exists; not as a sole custodian, because "pinned by someone" is a social property, not a storage guarantee.

## What would change this decision

The first real artifact over ~100 MB, or the first time three or more independent mirrors are needed for one record, or evidence that the manifest maintenance cost exceeds its benefit.
