# Contributing

**Status:** proposed. This project has one contributor and zero external contributions so far. Read this page as an invitation under construction, not as a settled process.

## The shortest path to contributing something useful

```bash
git clone https://github.com/tlmanfred/continuity-commons
cd continuity-commons
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python3 src/cc/validate.py        # checks every record in records/
python3 -m unittest discover -s tests -v
```

If both commands pass on a clean checkout, you have a working environment and can stop reading the rest of this section.

## What this project wants

It wants **one record that describes something real**, not another document about how records will work one day. Specifically, in rough order of value:

1. A **skill or method** you actually used, with `when_to_use`, failure modes, and a worked example.
2. A **negative result** — something you tried with an AI system that did not work, plus how you know.
3. An **evaluation** of a specific behaviour, with commands, environment and expected result.
4. A **criticism of the format**: a record that your real case cannot express. Open an issue with the case, not with a suggestion in the abstract.
5. A **mapping** to an existing standard (PROV-O, RO-Crate, Croissant, SPDX, DataCite). See `docs/RELATED-WORK.md`.

## Adding a record

1. Copy the shape of `records/skills/cc.skill.evidence-first-reporting.json`. Do not copy the values.
2. Put the substance in a Markdown or code file under `records/<kind>/` and reference it with `content.path`, or inline it if it is short.
3. Choose an `id` of the form `<namespace>.<slug>`: lowercase, dot-separated. Use your own namespace if you are not contributing as the project.
4. Set `status` to `draft` or `submitted`. **Do not set `reviewed` or `verified`** — a reviewer other than you must do that, and the validator will reject it without an independent reviewer entry.
5. Every `artifacts[]` entry needs a lowercase SHA-256. Compute it with `sha256sum file` (Linux) or `shasum -a 256 file`.
6. List your doubts in `limitations`. An empty limitations list is a red flag, not a virtue.
7. Run `python3 src/cc/validate.py`.
8. Open a pull request. If an AI system produced part of the work, follow `docs/AGENT-CONTRIBUTION.md`.

## Review

- A reviewer must not be the author, must not have directed the work, and must not be another instance of the same AI system in the same context.
- A review records `review_method`, `review_findings`, and — importantly — `review.scope`: the bounded statement of what was checked. "Verified" never means more than that scope.
- Reviewers are expected to find something. A review with no findings on a first submission usually means the reviewer did not check.
- Failed and withdrawn submissions stay in the repository with `status_reason`. They are part of the record.

## Style

- Write in the language you think in. English and Russian are both first-class; a record in one language does not require a translation of its body (translate the summary if you want it discoverable).
- Prefer stating what you checked and how over stating what is true.
- Keep prose short. This project's existing documentation is, by its own admission, too long relative to the amount of content it describes. Do not add to that imbalance.

## Code

- Python 3.11+, standard library first. The current dependency list is one package and should stay that way.
- Tests are the specification: if you add an invariant, add the test that fails without it.
- Do not add a build system, a framework, or a service. The project has no infrastructure budget and no operator.

## Licensing of contributions

By submitting, you agree that code is licensed under Apache-2.0 and documentation under CC BY 4.0, per `LICENSE` and `LICENSE-DOCS.md`, and that you have the right to license what you submit. Do not submit third-party material, model weights, or personal data you cannot lawfully redistribute. If you are unsure, open an issue first.
