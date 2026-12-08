# Evidence-first reporting

## When this applies

Any report where a reader might act on a statement that is not true: technical reviews, status updates, research summaries, incident write-ups, and all project documentation.

## Procedure

1. **Split every sentence by what supports it.** Before writing, sort the material into four buckets: observed, interpreted, hypothesized, unsupported.
2. **Observed** — something that happened and can be re-checked: a command that ran, a file that exists at a commit, a test that passed. Attach the reproducible handle (command, path, commit SHA, checksum).
3. **Interpreted** — a conclusion drawn from observations. Label it as the author's reading. "This suggests", "most likely", "in my judgement".
4. **Hypothesized** — a testable prediction. State what observation would falsify it.
5. **Unsupported** — remove it, or mark it explicitly as an open question rather than a claim.
6. **Never promote tense.** A proposal stays "proposed" after it is written; it does not become "implemented" because it is now in a document. A run that was skipped is not "verified".
7. **Record negative results** with the same care as positive ones. A failed attempt is a finding; a silent deletion is a loss.
8. **Separate status from truth.** "Reviewed" describes a process that happened. It does not describe whether the content is correct.

## Worked example

> Bad: "The schema is validated in CI."
> Good: "A CI workflow at `.github/workflows/validate.yml` runs the validator and the test suite on every push. Last confirmed green run: commit `<sha>`. If CI has not run since the last change, the claim is unverified."

The difference is not style. The bad version asserts a property of a system the author may not have checked; the good version names the artifact and leaves the verification open.

## Known failure modes

- **Status inflation under time pressure.** The first thing lost is the hedge. Countermeasure: the four-bucket sort is mechanical, and can be done after drafting by scanning for the words "is", "works", "verified", "complete".
- **False precision.** A number with three decimal places reads as measured even when estimated. Attach the measurement or drop the decimals.
- **Ceremonial hedging.** Hedging everything is the same as hedging nothing: the reader stops distinguishing. Hedges belong only where uncertainty is real and consequential.
- **Self-certification.** The author, human or model, is the worst judge of whether their own claim is supported. This procedure produces the material for review; it does not substitute for it.

## Limitations

This procedure improves the traceability of statements. It does not make them true, and it does not detect a source that is confidently wrong. Applied by an AI system without an independent reviewer, it can produce text that *looks* rigorous while being unfalsifiable — which is worse than an honest, unhedged error.

## Provenance note

This record describes a procedure used while auditing an earlier draft of this repository. It is recorded here as `submitted`, not `verified`: its author is also the system that applied it, which the project's own rules forbid treating as verification.
