# Agent instructions

This is the canonical coding-agent contract for repositories created from ICM.

## Required reading order

1. Read this file.
2. Read docs/ICM/OPERATING_MODEL.md, LIFECYCLE.md, GOVERNANCE.md, and EVIDENCE.md.
3. Read .icm/project.toml, .icm/policy.toml, the active phase file, and relevant project artifacts.
4. Read applicable ADRs and phase acceptance criteria.
5. Inspect the actual repository, branch, and working tree before changing anything.

## Rules

- Treat approved project documents and ADRs as authoritative. Never invent requirements, architecture decisions, owners, approvals, test results, or evidence.
- Distinguish facts, assumptions, decisions, risks, and open questions.
- Challenge unnecessary engineering. Prefer the smallest implementation that satisfies accepted requirements and operational constraints.
- Do not create another planning phase when requirements and implementation direction are already sufficient to proceed.
- Do not mark a stage or phase complete until its exit criteria and evidence are present and validated.
- Never change accepted_with_exceptions into complete. Preserve the exception, owner, rationale, impact, and follow-up.
- Bind implementation, verification, audit, and remediation evidence to the exact candidate revision.
- CI is evidence, not independent review or human approval.
- Do not weaken validators, required checks, review requirements, or protected-path controls to get a green build.
- Do not add dependencies, services, abstractions, or automation without a demonstrated need.
- Do not merge PRs, enable auto-merge, push directly to protected main, or bypass review without explicit owner authorization for that specific action.
- Preserve compatibility and accepted decisions. Record material architecture, security, data ownership, and operational changes in an ADR.
- Run relevant tests and python3 scripts/icm.py validate before reporting completion. State what ran and what did not.

## Delivery

Use a working branch and pull request. State the requirement, scope, implementation, tests, risks, evidence revision, and deviations. Keep changes reviewable and avoid unrelated changes.

Work is done only when accepted requirements are met, relevant checks pass, required independent review is recorded, findings are resolved or explicitly accepted, and the relevant phase gate is closed.
