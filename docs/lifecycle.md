# ICM Lifecycle

## Normal progression

`01-select → 02-research → 03-investigate → 04-plan → 05-implement → 06-audit → 07-remediate → 08-verify → 09-deliver`

Each stage has one job and produces one named artifact. The next stage consumes that artifact. Do not skip stages; a stage may explicitly conclude that no external research, extra investigation or remediation is required.

| Stage | Required decision/output | Completion condition |
|---|---|---|
| 01 Select | Request type, objective, scope, exclusions, risk, security applicability, success criteria and open decisions | Owner-approved bounded brief |
| 02 Research | External questions, dated authoritative sources, findings, or an explicit no-research rationale | Material external claims are supported or research is explicitly unnecessary |
| 03 Investigate | Current implementation/system state, ownership, invariants, boundaries and failure modes | Findings are grounded in repository/system evidence |
| 04 Plan | Smallest complete design, requirements traceability, affected contracts, controls, tests, rollout and definition of done | Plan is reviewed before implementation |
| 05 Implement | Change summary, deviations, dependencies, exact commands and results, candidate revision | Implementation is complete and the candidate is committed |
| 06 Audit | Independent semantic review, requirement/evidence matrix, findings and residual risk | Auditor is a different human from implementation contributors; outcome is recorded |
| 07 Remediate | Each finding's disposition, correction evidence and whether implementation changed | No finding is silently dropped; change/no-change decision is explicit |
| 08 Verify | Required gates against the latest candidate, exact commands/results and unexecuted checks | Pass or fail is evidence-based; fail returns to Stage 07 |
| 09 Deliver | Delivered scope, requirement status, residual risk, real approvals and integration handoff | Verification passed and delivery record is complete |

## Controlled loops

- Stage 07 with `implementation_changed: yes` establishes a new candidate revision and returns to Stage 06. Re-audit before verification.
- Stage 07 with `implementation_changed: no` preserves the candidate and proceeds to Stage 08.
- Stage 08 with `result: fail` returns to Stage 07.
- Stage 08 with `result: pass` proceeds to Stage 09.
- Stage 09 sets `ready_for_integration`. It does not approve, merge, release or deploy.

## Run, phase and release

A **run** is one bounded engineering change with one nine-stage lifecycle. A **phase** is a planned product/technical increment that may contain multiple runs and has its own scope, dependencies, milestones and definition of done. A **release** is a separately governed act that packages and authorizes a set of verified changes. Do not conflate these units.

## Risk-scaled evidence

The lifecycle remains stable; the depth of evidence scales with risk. A documentation-only change may have concise research and investigation reports. A security, data, identity, money movement, migration or production-infrastructure change needs explicit threat/control mapping, adversarial tests, rollback/recovery analysis and independent review. When applicability is uncertain, treat security as relevant until investigation shows otherwise.

## Candidate revision rule

Stage 05 records the candidate commit. After that point, only the current run's evidence/manifest files may change without establishing a new candidate. Any source, test, configuration or build change during remediation establishes a new candidate and requires another Stage 06 audit. Verification must target the latest candidate, not a stale earlier SHA.
