# ICM governance and GitHub enforcement

## Authority

Every project names one accountable owner. The owner approves scope, material architecture changes, phase authorization, and accepted exceptions. Delegation is allowed, but its limits must be recorded.

Implementation authors do not approve their own work. Automation provides repeatable evidence; it does not provide independent judgement or human approval.

## Required repository controls

Configure these settings in each repository created from the template:
1. Protect the default branch with a GitHub ruleset.
2. Require pull requests for all changes to the default branch.
3. Require the status check named ICM Governance / validate.
4. Require at least one approval from a user other than the PR author.
5. Require CODEOWNERS review for governance-sensitive paths.
6. Dismiss stale approvals when new commits are pushed.
7. Require conversation resolution before merge.
8. Block force pushes and branch deletion on the protected branch.
9. Restrict bypass to a documented emergency role/process.
10. Do not use auto-merge as a substitute for review.

GitHub repository rules are external settings. A workflow file cannot protect itself from being changed by a pull request.

## Protect the enforcement boundary

Protect these paths with CODEOWNERS and mandatory review:
- .github/workflows/**
- .github/CODEOWNERS
- .icm/**
- scripts/**
- tests/**
- AGENTS.md
- CLAUDE.md

Replace the example CODEOWNERS entries with actual users or teams before relying on them. Verify reviewers have repository write access and that GitHub recognizes the CODEOWNERS file.

## Workflow security model

The included workflow uses pull_request, push, and manual dispatch; read-only repository permissions; no deployment secrets; and actions pinned to immutable commit SHAs. It checks out the PR head for validation and intentionally does not use pull_request_target.

Do not add secrets or write permissions to this workflow. If privileged integration is ever needed, isolate it in a separate workflow with a narrowly scoped trigger and a reviewed trust-boundary design. Never execute PR-controlled code inside a privileged pull_request_target workflow.

## Why CI alone is not enough

A PR can modify its own workflow, validator, or policy files. A passing check is not trustworthy if its author can weaken the check in the same change without independent review. Repository rulesets and CODEOWNERS provide the external enforcement boundary.

The validator can check that an audit record declares an independent reviewer. GitHub's required-review rule enforces an authenticated non-author approval. A text field is not proof of a person's identity.

## Emergency changes

Record the authorizing owner, incident/reason, affected revision, temporary control reduction, compensating checks, expiry, and follow-up review. Restore normal enforcement immediately. An emergency is not a reason to erase evidence or retroactively claim normal approval occurred.
