# Evidence and revision binding

## Evidence records

| Record | Purpose | Minimum content |
|---|---|---|
| Implementation | What changed and who implemented it | Author, scope summary, changed components, candidate SHA |
| Verification | What ran and what happened | Candidate SHA, commands, results, failed checks |
| Audit | What an independent reviewer examined | Reviewer, independence, scope, candidate SHA, findings |
| Remediation | How findings were resolved or accepted | Candidate SHA, verified finding IDs, remaining open findings |

Machine-readable records live in .icm/evidence/. Human-readable reports can be attached under docs/evidence/ and linked from pull requests.

## Candidate SHA contract

The candidate SHA is the full 40-character Git commit SHA of the implementation revision under review. It is not a branch name, tag, short SHA, PR number, or "latest".

Avoid a self-referencing hash: commit implementation, tests, and project artifacts first. Then add/update phase and evidence metadata in a later commit. All active records must reference the implementation commit.

The validator checks that the candidate exists, is an ancestor of the candidate head, all active evidence records match it, and later commits changed only allowlisted metadata paths. The default allowlist is .icm/**.

## Invalidation

Any implementation-affecting change after candidate_sha invalidates verification and audit evidence. This includes code, tests, dependency manifests, build/deploy configuration, infrastructure, and other files that can affect behaviour. Create a new candidate and repeat verification and review.

Do not only change the SHA field to make stale evidence pass.

## Evidence quality

- Record actual commands, tool versions, and results.
- Identify tested scope and exclusions.
- Record failed, skipped, and flaky checks.
- Link audit findings to requirements, code, tests, or risks.
- Record remediation verification, not just a claim that a finding was fixed.
- Distinguish automated test results from manual review.
- Record gaps as exceptions with owners and review dates.

A passing test suite proves only the behaviour covered by that suite.

## Human approval

An audit record is an evidence summary, not a replacement for the GitHub review object. Require approval from a non-author and dismiss stale reviews when commits change. A new candidate requires new verification and review.
