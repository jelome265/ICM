# ICM — Implementation Control Model

A reusable, evidence-driven project control framework. Use this repository as a GitHub template when starting a software or systems project. ICM standardizes project intent, scope, architecture decisions, delivery phases, verification, review, and closure without forcing a language or architecture.

## Start a project

1. On GitHub, choose **Use this template → Create a new repository**.
2. Edit **.icm/project.toml** and **.icm/phases/phase-00.toml** for the new project.
3. Complete the starter documents under **docs/project/** and **docs/architecture/**.
4. Read **docs/ICM/OPERATING_MODEL.md**, **LIFECYCLE.md**, **GOVERNANCE.md**, and **EVIDENCE.md**.
5. Run the checks locally:

   ~~~sh
   python3 -m unittest discover -s tests -v
   python3 scripts/icm.py validate
   ~~~

6. Configure the repository ruleset and real CODEOWNERS entries as described in **docs/ICM/GOVERNANCE.md**.

The initial project and phase are deliberately marked planned/not started. A passing template validation means the control files are structurally valid; it does not mean the project has passed discovery, implementation, verification, or release.

## Control model: L0–L4

| Level | Responsibility | Minimum output |
|---|---|---|
| L0 — Intent | Purpose, accountable owner, business outcome, constraints | Charter and measurable outcomes |
| L1 — Product | Users, workflows, scope, functional and non-functional requirements | Requirements baseline and acceptance criteria |
| L2 — Architecture | Boundaries, data ownership, trust boundaries, interfaces, quality attributes, ADRs | Architecture baseline and accepted decisions |
| L3 — Delivery | Phases, implementation, change control, CI, operational readiness | Working increments and implementation evidence |
| L4 — Assurance | Verification, independent review, remediation, release, closure | Revision-bound evidence and explicit decision |

These are cross-cutting control levels, not five sequential project phases.

## Lifecycle: Stages 00–09

| Stage | Gate | Exit condition |
|---|---|---|
| 00 | Authority and charter | Owner, purpose, outcome, constraints, decision authority recorded |
| 01 | Problem and product definition | Users, problem, workflows, scope and non-goals explicit |
| 02 | Requirements baseline | Stable, testable, prioritized requirements accepted |
| 03 | Architecture and decisions | Boundaries, data ownership, trust model, interfaces and material ADRs reviewed |
| 04 | Phase readiness | Bounded scope, deliverables, risks and acceptance criteria approved |
| 05 | Implementation | Accepted scope implemented and ready for verification |
| 06 | Implementation verification | Required checks pass and evidence matches candidate revision |
| 07 | Independent audit and review | Non-author reviewer records scope and findings against candidate revision |
| 08 | Remediation and re-verification | Findings fixed and re-verified, or expressly accepted as exceptions |
| 09 | Release and phase closure | Acceptance, release/rollback, residual risks and owner decision recorded |

A stage is **not_started**, **in_progress**, **blocked**, **complete**, or **accepted_with_exceptions**. Exception acceptance is not the same as verification or completion. Later stages cannot pass an open earlier stage.

## Phases

A phase is a bounded, independently closable increment with one measurable objective, an owner, explicit scope and non-goals, deliverables, acceptance criteria, dependencies, risks, and verification plan. The starter phase lives in **.icm/phases/phase-00.toml**, with a human-readable plan in **docs/phases/phase-00-plan.md**.

## Revision-bound evidence

Implementation, verification, audit, and remediation records live in **.icm/evidence/**. They must identify the same full 40-character candidate commit SHA.

Avoid a self-referencing commit hash:
1. Commit implementation, tests, and project docs as the candidate revision.
2. Add phase/evidence metadata in a later commit.
3. Set each evidence record and the phase file to the implementation commit SHA.
4. Validate that the candidate is an ancestor of the current head and that later commits changed only allowed metadata paths.

Any later implementation-affecting change invalidates the evidence. Create a new candidate and repeat verification and review. The default metadata allowlist is **.icm/**.

## GitHub enforcement

The included workflow provides the **ICM Governance / validate** check. It cannot configure repository settings or prove a human reviewer's identity. Each project must configure a ruleset requiring pull requests, this status check, at least one non-author approval, CODEOWNERS review for governance-sensitive files, stale-review dismissal, conversation resolution, and no force pushes. Keep this workflow on **pull_request**; it intentionally does not use **pull_request_target**.

See **docs/ICM/GOVERNANCE.md**. The template owner must enable GitHub's **Template repository** setting once in this source repository before using the one-click creation flow.

## Commands

~~~sh
python3 -m unittest discover -s tests -v
python3 scripts/icm.py validate
python3 scripts/icm.py validate --base BASE_SHA --head HEAD_SHA
python3 scripts/icm.py validate --report .icm/out/validation.json
~~~

The validator uses Python 3.11+ standard library only. It is language-agnostic: target projects can use Rust, Java, TypeScript, or another stack.

## Repository layout

~~~text
.icm/       Machine-readable project, phase, policy and evidence state
docs/       Operating model, project baselines, architecture, phases and templates
scripts/    ICM validator
tests/      Validator tests
.github/    GitHub Actions, PR template, issue templates and CODEOWNERS
AGENTS.md   Canonical coding-agent instructions
CLAUDE.md   Claude entry point that points to AGENTS.md
~~~

Tailor the project-specific artifacts and quality gates. Keep core lifecycle and evidence rules stable. Do not mark a stage complete merely because a file exists, CI passed, or an agent says the work is done.
