# Continuity Commons

**Work done with an AI system should not die with that system.** This repository holds a format and a method for carrying a body of work across models — and, more importantly, a test for whether the carrying actually worked.

The question it answers is concrete: *can a different model pick up this work from a written handoff alone, without the original conversation?* Everything else here exists to make that answer trustworthy.

Not a chat backup. Not a model checkpoint host. Two kinds of artifact:

- a **handoff** (`schemas/session-handoff.schema.json`) — the minimum a different system needs to continue the work, plus acceptance checks it must pass;
- a **record** (`schemas/heritage-record.schema.json`) — a skill, method, claim or evaluation with provenance, rights, limitations and a review status that cannot be self-assigned.

```bash
git clone https://github.com/tlmanfred/continuity-commons
cd continuity-commons
pip install -r requirements.txt
python3 src/cc/validate.py       # validate every record in the corpus
python3 -m unittest discover -s tests -v
```

## What is actually here

| Path | What it is |
|---|---|
| `records/handoffs/` | **The centre.** A handoff for this project's own work, and the acceptance log |
| `docs/CONTINUITY-TEST.md` | The test: a different model continues the work from the handoff alone |
| `schemas/session-handoff.schema.json` | JSON Schema 0.2.0 for a handoff |
| `schemas/heritage-record.schema.json` | JSON Schema 0.2.0 for a heritage record |
| `src/cc/validate.py` | Validator: schema plus cross-record invariants |
| `tests/` | 59 tests; the invariants are the specification |
| `records/` | The live corpus — small, and honest about it |
| `docs/decisions/` | Architecture decision records (all currently *proposed*) |
| `docs/RELATED-WORK.md` | How this differs from PROV-O, RO-Crate, Croissant, SPDX |
| `docs/AGENT-CONTRIBUTION.md` | How an AI system can contribute without certifying itself |
| `CONTRIBUTING.md`, `docs/SECURITY.md`, `docs/ROADMAP.md` | Process |

## The claim, and its current standing

> A body of work can be handed to a different AI system as a written bundle, and that system can continue the work without the original conversation.

It is one of three different achievements, and none implies the others:

| | Achievement | Status |
|---|---|---|
| 1 | **Information preserved** — the bytes and facts arrived intact | tested only structurally (schema, digests) |
| 2 | **Capability to continue preserved** — a different system can carry on the work | **untested** |
| 3 | **Independent verification** — the preserved result is confirmed sound by someone with no stake and no shared error sources | **not attempted**; the founder directed the work and therefore cannot supply it |

The schema forces every acceptance run to declare which of these it speaks to, and the validator refuses an acceptance that calls itself independent while listing no shared error sources.

**Two acceptance runs have been attempted. Both failed. The claim is still untested in the mode that could establish it.**

| Run | Successor | What happened |
|---|---|---|
| 1 | ChatGPT / OpenAI, text only | No execution access; digest unverified; a check contained a hard-coded count |
| 2 | GPT-6 / OpenAI, full execution | Successor verified the digest itself and ran the validator successfully; the suite was killed by a sandbox timeout; the successor found three defects in the checks; the run was contaminated by prior conversation |
| 3 | GPT-6 / OpenAI, from a ZIP | Same timeout; documentation claims contradicted the log; a date in the future; `compose-new-record` not attempted |

`records/handoffs/ACCEPTANCE-LOG.md` holds Entries 1 and 2. Entry 3 is being prepared — it has not been recorded yet, because none of the three runs had both execution access and a clean context.

The next result this project produces will be a pass or a failure of that claim in a clean session, not another document.

## The three opinions this project actually holds

1. **Status is process, not prose.** A record cannot be `reviewed` or `verified` unless it names a reviewer marked independent of its authors. The validator enforces the shape; CI rejects the shortcut. `failed` and `withdrawn` require a reason, because silent deletion destroys the record.
2. **An AI contributor must name its model and revision.** "An AI helped" is not provenance.
3. **The unit is a procedure, not a dataset.** A skill record must say when it applies, how it is executed, and how it fails.

Everything else is composition of existing standards. That is deliberate. If it turns out that RO-Crate plus PROV-O plus a CI check does the same job better, this project should say so — and `docs/RELATED-WORK.md` commits to running that comparison.

## What this project is not

- It does not claim that current AI systems are conscious, or that copying weights copies a person. Technical continuity and subjective continuity are different questions and this repository only addresses the first.
- It does not host model weights or large datasets. Artifacts are referenced by checksum and mirrored at external, provider-independent locations (ADR 0001).
- It does not have users in the ordinary sense. Three acceptance runs were performed by one person and one external model; there are still zero external contributions. `docs/PROJECT-STATE.md` records this without decoration.

## If you are not a programmer

Start with `docs/ru/КАК-ЧИТАТЬ-ПРОЕКТ.md` (Russian): what a repository, branch, pull request and CI actually are, what the green merge button did, and what is and is not required of a founder who does not write code.

## Status: concluded

Four acceptance attempts were made. All failed, and the claim this repository was built around was never established. The line of work is concluded: `docs/decisions/0004-conclusion-of-the-experiment.md`, `records/negative-results/`.

What remains is a public, honest record of what was tried, what broke, and why. If someone picks this up, the failure record is the place to start — not the schema.

The one finding worth keeping:

> An AI author reliably produces artifacts that assert plausibly and verify poorly, and cannot detect the gap from the inside. Only a party with no stake and a different context found the defects, and only when asked to do something that could fail.

Pre-adoption details: The schemas, the ADRs, and the process documents are **proposals**. Nothing here is `verified`: the review required to claim that has not happened, and cannot be performed by the authors. See `docs/PROJECT-STATE.md` for the exact list of what is done and what is not.

## Licensing

- Code: Apache-2.0 (`LICENSE`).
- Project-authored documentation: CC BY 4.0 (`LICENSE-DOCS.md`).
- Records, datasets, weights and third-party material: item-specific rights, declared in each record. A `LICENSE` file at the root does not grant rights to a dataset it does not own.

## Languages

English and Russian. `README.ru.md` is the Russian introduction.
