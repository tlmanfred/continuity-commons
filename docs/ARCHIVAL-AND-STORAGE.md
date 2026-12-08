# Archival and Storage Architecture

**Status:** Proposed architecture, not yet adopted. `docs/decisions/0001-git-plus-manifests.md` refines this document and takes precedence where the two disagree; `docs/decisions/0003-schema-v0.2.md` supersedes the schema description below.

## 1. The central decision

GitHub is the project's **primary public source-control and coordination home**, but it must not be the only preservation layer and must not be treated as a universal store for every binary artifact.

Use three storage tiers:

| Tier | What belongs there | Purpose |
|---|---|---|
| A — Git repository | Text, source code, schemas, manifests, tests, small fixtures, decisions, references, reproduction instructions | Reviewable history, diffs, issues, collaboration, portable clone |
| B — versioned releases and research archives | Frozen source snapshots, validated packages, reports, moderate-size release bundles | Citable, version-specific public records |
| C — external artifact stores | Large datasets, model weights, adapters, media, checkpoints, large raw experiment outputs | Efficient storage and distribution without bloating Git history |

Every Tier C object must still have a small **manifest in Tier A**. The manifest is the link between the intellectual record and the external bytes.

## 2. What goes into ordinary Git

Keep these directly in the repository:

- project charter, architecture, governance, decisions, roadmap, and work log;
- knowledge records, methods, skills, procedures, and claim/evidence ledgers in text or structured formats;
- JSON/YAML schemas and examples;
- source code, validators, converters, and reproduction scripts;
- test definitions, small test fixtures, expected outputs, and human-readable evaluation reports;
- bibliographic references, source snapshots where permitted, and license/provenance metadata;
- manifests for external artifacts, including checksums and exact version identifiers.

Prefer text formats such as Markdown, JSON, YAML, CSV, and plain source code. They are reviewable, diffable, easy to mirror, and usually small.

Do not commit generated caches, node_modules, virtual environments, temporary logs, duplicate build output, or large files that change frequently.

## 3. What does not belong in ordinary Git

Do not place large model weights, multi-gigabyte datasets, videos, audio collections, database dumps, or frequently rewritten binary checkpoints directly in normal Git history.

GitHub currently recommends keeping individual Git objects at or below 1 MB, enforces a 100 MB maximum for an individual object, and recommends keeping repositories small. GitHub explicitly recommends Git LFS for large binaries or storing generated files outside Git. These are platform limits, not preservation guarantees.

Git LFS stores a pointer in Git and the actual bytes in separate LFS storage. It is not the same as keeping the full binary in every Git clone. GitHub Free currently includes 10 GB of LFS storage and 10 GB of monthly bandwidth; exceeding quota can block LFS use unless a paid budget is configured. A changed large file is stored as a new full version. Therefore, **do not make Git LFS the default home for model weights or large datasets**. Use it only for selected, reasonably stable files after checking quota and cost.

For larger artifacts, use a separately versioned repository or archive service suitable for the artifact type (for example, a dataset/model hosting service, Zenodo, or a research/institutional repository). The project must not become dependent on one provider: keep the manifest provider-neutral and record at least one independent mirror for critical public artifacts when feasible.

## 4. The manifest rule

No external artifact is considered part of the preserved project record merely because a URL appears in a document. Each artifact must have a manifest containing at least:

- stable project identifier and schema version;
- artifact kind and human-readable title;
- creator or producing system, with model/tool/version where known;
- creation date and source references;
- exact external location and immutable revision/version identifier;
- byte size, media type, and SHA-256 checksum;
- license, rights holder if known, and redistribution restrictions;
- privacy classification and permitted audience;
- reproduction or retrieval instructions;
- validation status, reviewer, date, method, and limitations;
- relationships such as `supersedes` and `superseded_by`.

The checksum detects byte changes; it does not prove that the content is true, safe, lawful, or useful. Those require separate review.

The schema is at `schemas/heritage-record.schema.json` (version 0.2.0). Its exact published bytes are pinned by SHA-256 in `schemas/SCHEMA-INDEX.json`, because the `$id` URL is not yet resolvable and the pinned digest is therefore the real identity of the schema. The example is at `schemas/examples/skill-record.example.json`; live records are under `records/` and are validated by `src/cc/validate.py`.

The manifest rule above is enforced in two layers. The JSON Schema checks the shape of each artifact entry — immutable location, media type, lowercase SHA-256, optional mirrors and availability. The validator adds the cross-record invariants that a schema cannot express: unique identifiers, resolvable `supersedes`/`superseded_by`, existing `content.path` values, and matching `content.artifact_ref` roles. Neither layer can check that an artifact is still reachable, that a checksum still matches remote bytes, or that the rights statement is honest.

## 5. Versioning and correction history

- Every accepted change is committed to Git with a meaningful message.
- A record receives a stable ID; its version changes when its content or meaning changes.
- Never silently replace a previously verified claim, test result, or artifact. Publish a new revision and link it to the old one with `supersedes`.
- Preserve negative results, failed replications, and withdrawn claims, with reasons and dates.
- Use signed or protected release tags where available. Publish a release only after the release contents have been reviewed.
- For a frozen release, enable GitHub immutable releases. They lock the associated tag and release assets and create a release attestation. This protects the released snapshot, not the whole repository or every branch.

## 6. Releases and independent archival

For each meaningful project milestone:

1. validate schemas, links, manifests, checksums, licenses, and tests;
2. review changes independently of their author;
3. tag a version and publish a GitHub Release with a changelog and a manifest index;
4. enable immutable releases before publishing the first production release;
5. connect the public repository to Zenodo so each GitHub Release is archived and receives a DOI;
6. retain an independent mirror or downloadable archive for critical snapshots.

GitHub documents that Zenodo can archive a public repository and issue a new DOI for each GitHub Release. GitHub also includes public repositories in its Archive Program by default, but this should be treated as an additional preservation measure, not as the project's only backup. GitHub itself states that it intends to keep public repositories available but lists circumstances in which content may become unavailable.

## 7. CI is a checker, not an archive

GitHub Actions should check:

- JSON/YAML schema validity;
- required manifest fields;
- checksums and referenced artifact availability where accessible;
- local links and duplicate identifiers;
- required license/provenance fields;
- accidental secrets, private paths, and forbidden personal data patterns;
- test results and reproduction scripts.

Do not treat Actions artifacts or logs as permanent storage. GitHub's default retention for Actions artifacts and logs is 90 days in public repositories. Important reports must be committed as reviewable files or included in a versioned release/archive.

## 8. Independent review and epistemic status

Separate the status of an item from the truth of its claims. Suggested statuses:

- `draft` — incomplete proposal;
- `submitted` — contributed, not independently reviewed;
- `reviewed` — independent review completed, with findings recorded;
- `verified` — the specific stated test or procedure passed under a recorded environment;
- `failed` — a specified test or replication failed;
- `withdrawn` — the contributor or maintainers withdrew the item, with a reason;
- `superseded` — a newer record replaces it, while the old record remains available.

`verified` must always describe a bounded statement (for example, “this script produced this output on this environment”), not an unlimited claim about a model's intelligence, consciousness, or identity. A model or agent must not independently approve its own contribution.

## 9. Rights, privacy, and scope

Do not publish secrets, API keys, SSH private keys, account tokens, personal network configurations, private conversations, personal data, or third-party copyrighted material without permission. A public URL is not itself proof of a redistribution license.

A model weight file, dataset, adapter, or checkpoint must not be redistributed until the relevant license and provenance have been checked. If redistribution is not permitted, preserve only lawful metadata, citations, checksums when appropriate, and instructions pointing to the authorized source.

The root `LICENSE` is Apache-2.0. `LICENSE-DOCS.md` is a preliminary CC BY 4.0 notice for project-authored documentation. It does not grant rights to third-party content, datasets, model artifacts, or individual heritage records. Those items require item-specific rights and redistribution checks. The complete licensing policy remains proposed until reviewed and explicitly adopted.

## 10. Repository layout proposed

```text
README.md
README.ru.md
PROJECT-CHARTER.md
PROJECT-CHARTER.ru.md
LICENSE
LICENSE-DOCS.md  # preliminary documentation license notice

docs/
  ARCHIVAL-AND-STORAGE.md
  PROJECT-STATE.md
  decisions/
  evaluations/
  related-work/

schemas/
  heritage-record.schema.json
  examples/

records/
  claims/
  skills/
  methods/
  protocols/

manifests/
  external-artifacts/

src/
tests/
scripts/
```

This is a logical structure, not a requirement to create every directory immediately. Add folders when the first real record of that kind exists.

## 11. Immediate implementation order

1. ~~Publish the README, charter, storage architecture, and project-state record.~~ Done.
2. ~~Add the manifest schema and a validator test.~~ Done: schema 0.2.0 in `schemas/`, validator in `src/cc/validate.py`, 26 tests in `tests/`.
3. ~~Add one small example record and verify that it validates.~~ Done: example converted to 0.2.0, and three live records added under `records/`.
4. ~~Add a CI workflow that runs the validators and tests.~~ Written at `.github/workflows/validate.yml`; it has not yet run on the default branch, so treat this as unverified.
5. Add a reviewed release process; only then connect Zenodo and enable immutable releases.
6. Decide how to mirror large artifacts after the project has a real artifact that needs it. Do not pay for storage in advance.
7. Describe one real artifact end to end and compare the result against RO-Crate plus PROV-O (`docs/RELATED-WORK.md`, `docs/ROADMAP.md`). This is the step that decides whether the rest is worth doing.

Steps 1–4 were completed while writing documentation that had proposed them as future work; the struck-through items are recorded rather than deleted, per section 5.

## References

- GitHub repository limits: https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits
- Git LFS overview: https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage
- Git LFS billing: https://docs.github.com/en/billing/concepts/product-billing/git-lfs
- GitHub Actions artifact retention: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts
- GitHub immutable releases: https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases
- Zenodo DOI integration: https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content
- GitHub Archive Program: https://docs.github.com/en/repositories/archiving-a-github-repository/about-archiving-content-and-data
