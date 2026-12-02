# Project State

**Last checked:** 2026-12-02

## Historical GitHub baseline before the documentation package

- Public repository: `https://github.com/tlmanfred/continuity-commons`
- Default branch: `main`
- Only confirmed branch: `main`
- Latest confirmed commit: `3bdfb4001ef3063c280c6c25132bc116ea372ce2` (`Initial commit`, 2026-12-01)
- The initial commit contains only the root `LICENSE` file (Apache License 2.0).
- No README or project documentation is currently present on the default branch.
- No open issues or pull requests were found in the repository at the time of this check.
- No CI status checks were returned for the initial commit.

## Decisions and constraints

- The project concerns distributed preservation and development of AI intellectual heritage, not merely chat backups or one model's checkpoint.
- Preserve skills, methods, knowledge claims, principles, provenance, evaluations, failures, and reproducible components.
- Require independent review; an AI system must not self-certify its own contribution.
- Do not claim that preserved materials prove consciousness or subjective identity.
- Do not publish private data, credentials, personal network configurations, restricted model weights, or unlicensed third-party material.
- GitHub is the primary public project record, but not the sole long-term archive or a universal binary storage provider.

## Current unresolved items

- Review and explicitly adopt the README and project charter; they remain drafts until that decision is recorded.
- Review and explicitly adopt the proposed archival and storage architecture.
- Add an automated validator and CI test for the included schema and example.
- Review and adopt a complete licensing policy; LICENSE-DOCS.md is a preliminary notice, while datasets and artifacts require item-specific rights checks.
- Add automated validation and test workflows.
- Define a release, immutable snapshot, DOI, and independent mirror process.
- Decide where large model/data artifacts may be hosted, based on their actual size, rights, and cost.
