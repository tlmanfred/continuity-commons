# Security and privacy policy

**Status:** proposed. Written 2026-12-08. There is no security team; there is one maintainer and a CI grep.

## The threat model is unusual

This repository stores *text about* AI systems. The dangerous things are therefore not just code vulnerabilities:

1. **Leaked secrets in records.** A "skill" record that shows how to use an internal API, with a real token in the example.
2. **Personal data in provenance.** Real names, emails, private conversation excerpts used as `source_refs`.
3. **Proprietary material.** Model weights, closed system prompts, or licensed datasets referenced or embedded without rights.
4. **Poisoned provenance.** A contributor asserting a reviewer, a licence, or a checksum that is false. The format cannot detect this; it can only make the assertion explicit and auditable.
5. **Dependency compromise.** The validator has exactly one dependency. That is a deliberate reduction of attack surface, not an accident.
6. **Malicious artifact references.** `artifacts[].location` is a URI in a JSON file. The validator does not dereference it. A future script that does must treat fetched content as untrusted, and must never execute it.

## What to do with a finding

- **A secret committed:** revoke the credential first, then open a private report. Rewriting Git history does not un-leak a secret; assume it is already copied.
- **Personal data:** open an issue describing the location without repeating the data. Removal is by making a new commit that supersedes the record, plus a note in `status_reason`, not by silently editing history.
- **A false provenance claim:** that is the project's core failure mode. Report it with the evidence. The record moves to `withdrawn` or is superseded with a reason — it is not deleted.
- **A validator or workflow vulnerability:** report privately to the maintainer listed in the repository's GitHub profile; do not open a public issue with a working exploit.

No bounty programme exists. No response-time guarantee can honestly be made by a project with one maintainer; a best-effort acknowledgement within two weeks is the current realistic commitment.

## What CI checks, and what it does not

`.github/workflows/validate.yml` runs one grep for common credential patterns, the validator, and the tests.

It does **not** perform secret scanning, dependency auditing, licence compliance checking, or personal-data detection. Those are separate tools, and claiming otherwise in a policy document would be exactly the kind of unearned assurance this project is meant to avoid. If CI is green, it means the schema and the tests agree with the corpus. Nothing more.

## Data minimisation

- Do not publish `visibility: "private"` records in this public repository. A private record belongs in a private fork or is not published at all.
- `visibility: "restricted"` means: the metadata is public, the artifact is `availability: "on-request"` or `"restricted"`. Do not put a restricted artifact's location behind a URL that merely requires a login you own.
- A public URL is not a redistribution licence. This has been stated elsewhere in the repository and is repeated here because it is the most common rights error in archival projects.

## Retention

Git history is not erased for convenience. Corrections supersede; they do not overwrite. The only exceptions are leaked credentials and personal data, where removal takes precedence over record integrity and the removal itself is documented in a decision record.
