# 07 — Remediate: Findings Disposition

## Finding disposition

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


| Finding ID | Severity | Disposition | Evidence / reason | Owner |
|---|---|---|---|---|

Every finding must be fixed, explicitly accepted by the authorized owner, or remain a blocker. Do not silently remove or downgrade findings.

## Corrections made

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


Describe code, tests, configuration or documentation changes and link the exact commits. If no correction was needed, explain why.

## Implementation change decision

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


State whether the implementation changed. `yes` creates a new candidate revision and routes back to Stage 06 for re-audit. `no` preserves the existing candidate and routes to Stage 08. The value must match the CLI transition below.

```text
implementation_changed: yes|no
```

## Regression evidence

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


Record tests/scans run for each correction and their actual results. Unrun checks remain visible.

## Remaining risk

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


List unresolved findings, approved exceptions, compensating controls, owners and expiry/review dates.
