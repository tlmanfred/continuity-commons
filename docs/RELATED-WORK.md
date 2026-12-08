# Related work, and why this project is not a duplicate

**Status:** submitted for review. Written 2026-12-08.

An earlier version of this repository's documentation cited only seven GitHub help pages. For a project whose subject is provenance, that was a disqualifying gap: it implied the format had been invented in a vacuum. This document exists so that a reader can decide whether Continuity Commons adds anything, and so that future contributors do not rebuild what already exists.

A rule for reading this page: descriptions below are summaries drawn from the standards' public documentation as understood in December 2026. Version numbers and the exact scope of each standard should be re-checked before citing this page in turn. Where the summary is uncertain it is marked as such.

## The landscape

| Standard / project | What it actually solves | Where it stops |
|---|---|---|
| **W3C PROV-O** (2013) | A general vocabulary for `Entity` / `Activity` / `Agent` and the relations between them. The reference model for provenance graphs. | Abstract by design. It says how to *describe* derivation, not what a preserved AI artifact must record, and nothing about epistemic status or review. |
| **RO-Crate** | Packaging research objects (data, code, docs) as a schema.org-annotated directory, with provenance and licensing conventions. Widely used in life sciences. | Packages a body of research material. Does not model the "is this claim reviewed, by whom, independently" question, and assumes a depositor institution. |
| **Croissant** (MLCommons) | A metadata format for ML datasets and, by extension, models: resources, fields, splits, responsible-AI annotations. | Dataset-centric. Says little about skills, methods, or negative results, and nothing about who may call a result verified. |
| **SPDX** (ISO/IEC 5962) | Machine-readable licence and component inventory, including AI model profile work. | Answers "under what terms", not "on what evidence". Complementary, not competing. |
| **DataCite / DOI** | Persistent identifiers and citation metadata for research outputs. | Identifier and citation layer. It does not describe corpus structure and is not a substitute for one. |
| **SWHID / Software Heritage** (ISO/IEC 5153-1) | Content-addressed identifiers for source code artifacts, plus a public archive. | Perfect for pinning code. Silent on claims, evaluations, review status. |
| **FAIR principles** (2016) | Findable, Accessible, Interoperable, Reusable — an evaluative rubric. | Principles, not a format. Useful as a checklist against this project. |
| **BagIt** (RFC 8493) | A trivial, robust directory-and-manifest format for transfer and fixity. | Transport and integrity only. No semantics. |
| **Git + signed tags + immutability** | History, reviewable diffs, integrity of a tree. | No statement about what a file means, who reviewed the claim inside it, or whether its external bytes still exist. |

## The honest comparison

If you strip the rhetoric, Continuity Commons is: **a small JSON envelope that binds a piece of AI-produced knowledge to its contributors (including model identity), its rights, its exact bytes, and a review status that cannot be self-assigned — stored in Git next to the content, with external artifacts referenced by checksum.**

Three claims of differentiation, each falsifiable:

1. **Status is process-evaluated, not free text.** PROV-O, RO-Crate and Croissant all let you annotate a quality or review property; none makes "verified" *structurally impossible* without an independent reviewer. This is a design choice with a cost (a small corpus stays `submitted`), and it is the one thing here that is genuinely opinionated.
2. **Model identity is a required provenance field, not a note.** The AI contributor must name model and revision. Most metadata formats treat the producing system as a free-text `creator`.
3. **The unit is a *skill or method*, not a dataset or a paper.** Croissant models datasets, RO-Crate models research objects, PROV-O models anything. Recording an executable procedure with `when_to_use`, failure modes, and an expected result is a different object class.

Everything else in this repository is composition of existing ideas. That is intentional: the value is in the binding, not in inventing vocabulary. If a reader concludes that the binding is achievable with RO-Crate profiles plus SPDX plus a CI check, that is a legitimate and useful criticism, and the answer is to prove it by doing it here and publishing the profile — not to argue.

## What we should adopt rather than invent

Ordered by expected payoff, all currently unimplemented:

- **SPDX licence identifiers** for `rights.license`, with `LicenseRef-` for custom terms.
- **SWHID or a bare commit SHA** for `artifacts[].immutable_revision` when the artifact is source code in a public repository.
- **PROV-O export** of `contributors[]` and `relationships`, so the corpus can be consumed by provenance tooling instead of only by this validator.
- **RO-Crate profile** so that a whole corpus can be shipped as one crate.
- **DataCite metadata** for release-level DOIs.

Each of these is a mapping, not a rewrite. None is implemented, and pretending otherwise would be exactly the failure this project claims to prevent.

## Sources to consult

- W3C PROV-O recommendation: `https://www.w3.org/TR/prov-o/`
- RO-Crate specification: `https://www.researchobject.org/ro-crate/`
- Croissant specification: `https://mlcommons.org/croissant/`
- SPDX specifications: `https://spdx.dev/`
- DataCite metadata schema: `https://schema.datacite.org/`
- Software Heritage identifiers: `https://docs.softwareheritage.org/`
- FAIR principles: `https://www.go-fair.org/fair-principles/`
- BagIt RFC 8493: `https://www.rfc-editor.org/rfc/rfc8493`

## Limitations

Nobody has yet taken a real artifact produced with an AI system, described it with this format *and* with RO-Crate plus PROV-O, and compared the results. Until that comparison exists, the differentiation claims above are arguments, not findings. Running that comparison is the fastest way to find out whether this project should exist, and it is listed in the roadmap for that reason.
