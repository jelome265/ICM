# ICM lifecycle and stage gates

## States

A phase uses planned, active, blocked, complete, or accepted_with_exceptions.

A stage uses:
- not_started: work has not begun.
- in_progress: work is underway and exit criteria are not met.
- blocked: progress is stopped by a recorded dependency, decision, or risk.
- complete: all exit criteria and required evidence are satisfied.
- accepted_with_exceptions: the accountable owner has accepted explicit residual gaps. This is not a verification pass.

Complete and accepted_with_exceptions are terminal for that phase. Do not silently reopen a closed stage; create a corrective phase or document an approved exception to the lifecycle.

## Gate sequence

### 00 — Authority and charter
Confirm owner, purpose, outcomes, constraints, stakeholders, and decision authority. Exit when the charter is complete and accepted by the accountable owner.

### 01 — Problem and product definition
Identify users, current pain, desired workflows, alternatives, and scope. Exit when the problem statement and boundaries are accepted.

### 02 — Requirements baseline
Give requirements stable IDs. Make each testable and link it to acceptance evidence. Include relevant security, reliability, performance, privacy, accessibility, and operational requirements. Exit when the owner accepts the baseline.

### 03 — Architecture and decisions
Record context, components, data ownership, interfaces, trust boundaries, threat assumptions, deployment topology, failure handling, and relevant ADRs. Exit when material decisions are reviewed.

### 04 — Phase readiness
Define objective, deliverables, non-goals, dependencies, risks, owner, test strategy, release impact, and exit criteria. Exit when the phase is feasible and authorized.

### 05 — Implementation
Implement only accepted scope. Account for compatibility, migrations, configuration, observability, documentation, and rollback where applicable. Exit when implementation is ready for verification.

### 06 — Implementation verification
Run required automated checks and record commands, outcomes, failures, and candidate SHA. Evidence must match the phase candidate. A green workflow is necessary but not sufficient.

### 07 — Independent audit and review
A person other than the implementation author reviews the candidate and records scope, findings, severity, and recommendation. Review security and governance boundaries when affected.

### 08 — Remediation and re-verification
Resolve findings and re-run affected checks. Record verified finding IDs and remaining findings. If no remediation is needed, record not_required and why. A code change after the candidate invalidates earlier evidence.

### 09 — Release and phase closure
Record release decision, delivered scope, acceptance results, known limitations, operational handover, rollback/recovery considerations, and residual risks. Use accepted_with_exceptions for accepted gaps; never label incomplete work fully verified.

## Invalid transitions

The validator rejects passing a later stage while an earlier stage is open, reopening terminal stages, incomplete artifacts, incorrect current_stage pointers, evidence that does not match its candidate, author self-review, and phase closure with unacknowledged stages or exceptions.

## Phase closure

A phase is complete only when all ten stages are complete. If one or more stages have accepted exceptions, the phase must be accepted_with_exceptions with owner and exception records. Phase closure means the bounded increment is closed; it does not mean the whole product is finished.
