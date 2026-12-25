# ICM operating model

## Purpose

ICM is a lightweight control system for turning approved project intent into verified, reviewable delivery. It standardizes the questions a team must answer and the evidence required to claim completion. It does not dictate implementation architecture.

## Five control levels

### L0 — Intent and accountability
Establish why the project exists and who is accountable. Record outcomes, target users, constraints, stakeholders, assumptions, success measures, and decision authority.

### L1 — Product and requirements
Turn intent into observable user and system requirements. Define workflows, scope boundaries, functional requirements, quality attributes, acceptance criteria, and traceability from requirements to tests.

### L2 — Architecture and design
Define system context, component responsibilities, data ownership, interfaces, trust boundaries, threat assumptions, deployment model, and operational characteristics. Record material choices as ADRs.

### L3 — Delivery and implementation
Deliver bounded phases through reviewed changes. Keep APIs, events, and schemas compatible and versioned. Run automated checks and maintain implementation and operational evidence.

### L4 — Assurance and closure
Verify the candidate revision, conduct independent review, resolve findings, record residual risks, and make an explicit release/closure decision.

The levels are cross-cutting, not sequential phases. A project may revisit an earlier level when evidence changes; material changes must be recorded and their downstream impact assessed.

## Phase model

A phase is the smallest independently closable delivery unit that produces a meaningful outcome. Each phase needs one measurable objective, an accountable owner, explicit in-scope and out-of-scope work, deliverables, acceptance criteria, dependencies, assumptions, risks, a verification plan, and a closure decision.

Avoid phases that are merely calendar labels. Avoid phases so large that verification cannot be tied to one identifiable candidate revision.

## Decision hierarchy

When sources conflict, use this order:
1. Applicable law, regulation, and binding organizational policy.
2. Owner-approved project charter and requirements baseline.
3. Accepted ADRs and approved security decisions.
4. Active phase plan and acceptance criteria.
5. Implementation details.

A lower-level artifact cannot silently override a higher-level decision. Record a change and assess its impact.

## Minimum operating loop

1. Define intent and boundaries.
2. Baseline testable requirements.
3. Record architecture and security decisions.
4. Plan one bounded phase.
5. Implement through reviewed changes.
6. Verify the candidate revision.
7. Obtain independent review.
8. Remediate and re-verify.
9. Release and close the phase.

Use the validator to reject missing artifacts or invalid state, not to replace engineering judgement.
