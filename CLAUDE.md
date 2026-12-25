# ICM Repository Authority

This file is the canonical engineering authority for the ICM template repository and is intended to remain the canonical engineering authority when the template is adopted.

## Before work

1. Read this file, root `CONTEXT.md`, and `README.md`.
2. Read `docs/model.md`, `docs/lifecycle.md` and the relevant governance/adoption guidance.
3. For ICM workflow work, read `workspaces/engineering/CONTEXT.md`, then only the active stage's `CONTEXT.md` and its named references.
4. Inspect the actual repository tree and current Git state before editing. Treat project documents as authoritative only within their stated scope.

## Non-negotiable rules

- Do not invent requirements, project facts, evidence, approvals, test results or security controls.
- Separate facts, assumptions, decisions, risks and unresolved questions.
- Keep the ICM core language- and framework-agnostic. Project-specific toolchains belong in project configuration and CI profiles.
- Prefer the smallest complete change. Do not create a subsystem, workflow, workspace or abstraction without a demonstrated need.
- A stage is not complete because a file exists or CI passes. Its report must contain the required evidence and disposition.
- A code change after audit requires re-audit before verification. A failed verification returns to remediation.
- Independent audit must be performed by a human who did not implement the candidate. Declared actor metadata is attribution, not authentication.
- Do not claim that a validator proves human identity, that a GitHub workflow protects an unprotected branch, or that a run is integration-approved.
- Never merge a pull request or weaken repository rules without explicit owner authorization.
- Never bypass a failing check by deleting, weakening or skipping its control. Fix the underlying defect or record an explicit, authorized exception with owner, rationale, scope and expiry/review date.

## Validation

Use Python 3.11+ and Git:

```bash
python3 scripts/icm.py template-check
python3 -m unittest discover -s tests -v
python3 scripts/icm.py validate
```

Keep `AGENTS.md` as a short pointer to this file. Avoid maintaining competing copies of these rules.
