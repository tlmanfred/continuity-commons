# Roadmap

**Status:** proposed. Dates are absent on purpose: this project has no full-time contributors, and a date nobody can meet is a false status claim.

The ordering principle: **prove the format against one real artifact before adding features.** Everything below is subordinate to that.

## Now — the first result

- [ ] **First handoff acceptance.** Freeze `records/handoffs/continuity-commons-core.json`, give it to a different model with no transcript and no hints, run the five acceptance checks, record the outcome in `ACCEPTANCE-LOG.md`. Instruction in plain Russian: `docs/ru/ПЕРВЫЙ-ТЕСТ.md`. This is the project's first real result, pass or fail.
- [ ] **Second acceptance, different provider.** The first may pass for reasons unrelated to the handoff; a second successor on a different stack is the cheapest control.
- [ ] **Describe a real conversation.** Produce a handoff from an actual body of work with ChatGPT (the founder's own), not from this repository's session, and accept it the same way.

## Done — the repository checks itself

- [x] Validator for the schema and cross-record invariants (`src/cc/validate.py`).
- [x] 42-test suite covering structural, epistemic, provenance and handoff invariants.
- [x] CI workflow running index check, validator, tests, credential grep.
- [x] Schema 0.2.0 with enforced independence and supersession invariants.
- [x] First live records: one skill, one evaluation, one decision.
- [x] Handoff schema 0.1.0, first handoff bundle, acceptance log and the continuity test method.
- [x] 42 tests, including the ones that forbid an unfilled acceptance log from being filled without a real run.
- [x] Agent-contribution policy, security policy, related-work analysis.

## Next — the test the project cannot skip

- [ ] **One real artifact end to end.** Take something genuinely produced with an AI system, deposit it, describe it here, and have a second person attempt reproduction from the record alone. This is the first real result the project will have.
- [ ] **Comparison against a standard.** Describe that same artifact with RO-Crate + PROV-O and write down what this format loses and gains. Publish both. The answer may be "use RO-Crate", and the document must be able to say so.
- [ ] **First external contribution.** Any contribution from anyone who is not the maintainer, including a criticism that lands as an issue.
- [ ] **Adoption decision.** The charter, ADRs 0001–0003, and the format itself move from `proposed` to `adopted`, with a recorded decision and at least one reviewer who is not the author.

## Later — only if the above holds

- [ ] SPDX licence identifiers and validation.
- [ ] PROV-O export; SWHID for code artifacts.
- [ ] A `cc` CLI (`cc new`, `cc check`, `cc export prov-o`) — only when hand-editing JSON becomes the actual bottleneck.
- [ ] Corpus index generated from records, with a search view.
- [ ] First release with a DOI and an independent mirror.
- [ ] Multilingual records: translation as a link, not a duplication.

## Explicitly not planned

- A web application, accounts, or a database.
- Hosting model weights.
- Fine-tuning, training, or inference infrastructure.
- A token, a blockchain, or a reward mechanism for contributions.
- Claiming or measuring AI continuity, identity, or consciousness. The project preserves artifacts; it makes no claim about the inner life of the system that produced them.

## How to judge whether this is working

Three signals, in order of credibility:

1. Someone reproduces an artifact from a record without asking the author a question.
2. Someone contributes a record for something they made for their own reasons.
3. Someone cites the format in a context this project does not control.

Vanity metrics — stars, forks, number of records — are excluded deliberately. A corpus of fifty stubs is a worse outcome than a corpus of three records somebody actually used.
