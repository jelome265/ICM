# 08 — Verify: Verification Report

## Candidate revision

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


Record the exact candidate SHA being verified and confirm it is the latest audited revision.

## Required gates

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


| Requirement/control | Command or gate | Expected result | Actual result | Evidence |
|---|---|---|---|---|

## Commands and results

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


Record exact commands, versions, environment, exit status and relevant output. Link CI run IDs and artifacts. Distinguish local and CI execution.

## Unavailable or unexecuted checks

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


List every required check not run, unavailable environment, flaky test, known coverage gap and reason. Never convert unavailable evidence into a pass.

## Verification outcome

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


Choose `pass` or `fail`. Explain how the evidence satisfies (or fails) the definition of done. A failure routes back to Stage 07. The value must match the CLI transition below.

```text
result: pass|fail
```

## Residual risk and approval

<!-- TODO: Replace this marker with evidence or an explicit reasoned disposition. -->


Record remaining risk and whether a human owner accepts it. An exception is not a passing verification result unless the governing policy explicitly permits that disposition.
