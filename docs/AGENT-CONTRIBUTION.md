# Agent contributions

**Status:** proposed practice. Not yet adopted, not yet exercised by anyone other than the agent that wrote it.

This project expects AI systems to contribute. It also refuses to let an AI system certify its own work. This document is the operating procedure that reconciles those two statements. It is deliberately concrete, because "label AI contributions" without a mechanism is a slogan.

## 1. Declare the producing system in the record

Every AI contributor in `contributors[]` must carry:

```json
{
  "role": "author",
  "agent_type": "ai-system",
  "name": "<product or harness name>",
  "model": "<model family/name as disclosed to the session>",
  "model_revision": "<version, snapshot date, or the session identifier if the exact revision is not disclosed>",
  "tooling": "<framework, retrieval, or scaffolding that changed the output>",
  "contribution": "<what this system actually produced>"
}
```

Rules:

- **An undisclosed model is still recorded as undisclosed.** Write `"model": "not disclosed to the session"` rather than omitting the field or inventing a name. The schema requires the key; honesty supplies the value.
- **The human director is a separate contributor.** If a person specified the task, the person is `role: "author"` or `"editor"`; the system does not inherit credit for being prompted.
- **`tooling` matters.** The same model with and without retrieval produces different knowledge claims.

## 2. Declare it in the commit

Every commit whose content was materially produced by an AI system carries a trailer:

```
Agent: <harness or product>
Model: <model name, or "undisclosed">
Model-Revision: <version, snapshot date, or session id>
Co-Authored-By: <human director> <email>
```

Trailers are used rather than free text so that `git log --format='%(trailers:key=Model,valueonly)'` is answerable. A repository whose AI provenance can only be recovered by reading prose has no AI provenance.

## 3. Separate production from review, structurally

- An agent may open a pull request. It may not approve, merge, or mark it verified.
- An agent may be a `reviewer` in `contributors[]` **only** if a human reviewer independently confirms the review. Two agents in the same context window, two instances of the same model, and an agent asked to "check its own work" are not independent. Treat them as one contributor.
- `status: "reviewed"` or `"verified"` requires `independent_of_authors: true` on a human reviewer entry. The validator enforces the shape; it cannot enforce the truth, so a false assertion here is a form of fabrication, not a shortcut.

## 4. What an agent must not do

- Claim a test passed without a recorded run, command, and environment.
- Present a plan, proposal, or unexecuted procedure as implemented.
- Cite a source it has not opened, or cite a URL as proof of a licence.
- Edit a failed record into a passing one; supersede it instead.
- Record its own output as an independent review.
- Inflate the corpus with low-cost records to make the project look mature.

Each of these has happened in AI-assisted documentation generally. The list exists because the author of this file is an AI system and is not exempt from it.

## 5. What a human reviewer must check

A review that does not check these is not a review of the record:

1. Does every observation in `content` have a handle a third party could follow?
2. Is any status word (`verified`, `complete`, `works`) unsupported?
3. Do the declared contributors match the git history and the trailers?
4. Are the checksums correct, and does the artifact exist at the stated location?
5. Is anything in `limitations` contradicted by the summary?
6. Does the record claim independence, and is that claim plausible?

## 6. The uncomfortable part

An agent that writes its own contribution policy will write one that it can satisfy. This document is therefore a *proposal*, it is `status: submitted`, and it is explicitly not evidence that the practice works. The first meaningful test is a contribution from a different system, reviewed by a human who did not direct it.

## Limitations

- No mechanism exists yet to bind a review to a reviewer identity cryptographically.
- Trailers are honour-system; nothing in Git verifies that `Model:` is accurate.
- Two systems with different names but the same training data and the same prompt are not independent, and no field in the schema captures that.
