# ICM — Reusable Engineering Governance Template

ICM is a reusable, evidence-based way to move engineering work from a request to an integration-ready handoff. It gives every adopting project the same lifecycle, stage contracts, artifact formats, decision records and mechanical validation—without forcing the same product architecture or technology stack onto every repository.

**This repository is a template, not a product application.** Use GitHub's **Use this template** action to create a project repository, then complete the adoption steps below.

## What you get

- A nine-stage lifecycle: Select → Research → Investigate → Plan → Implement → Audit → Remediate → Verify → Deliver.
- A workspace structure that separates project authority, shared context, stage instructions and run-specific evidence.
- Markdown templates for every stage, plus project and phase records.
- A small Python 3.11+ CLI with no third-party dependencies for run initialization, controlled transitions, revision-bound artifact digests, status and validation.
- GitHub Actions checks for the template contract and validator tests.
- Explicit human-review, security-applicability, remediation and delivery rules.

## Start with an adopting project

1. Select **Use this template** on GitHub and create the new project repository.
2. Read [`docs/adoption.md`](docs/adoption.md) and change `.icm/config.toml`: set `template.mode = false`, the project slug/name and the real default branch.
3. Replace the example project context in `CONTEXT.md` and `workspaces/engineering/shared/CONTEXT.md`. Add only the domain workspaces the project actually needs.
4. Review `CLAUDE.md`, `AGENTS.md`, `docs/governance.md` and the security policy. Keep one canonical authority; do not duplicate rules across agent files.
5. Configure GitHub branch protection/rulesets as described in [`docs/github-enforcement.md`](docs/github-enforcement.md).
6. Commit the adopted baseline. Then create the first run.

## Start an ICM run

Requirements: Git and Python 3.11 or newer.

```bash
python3 scripts/icm.py init \
  --run-id inventory-ledger-fix \
  --title "Correct inventory ledger balance handling" \
  --change-type bugfix \
  --risk high \
  --security-relevant yes \
  --actor-login your-login \
  --actor-kind human
```

The command creates `.icm/runs/<run-id>/run.json` and the Stage 01 report. Edit the report, replace every placeholder with evidence or a reasoned disposition, and commit it. Then record the stage transition:

```bash
python3 scripts/icm.py complete \
  --run-id inventory-ledger-fix \
  --actor-login agent-handle \
  --actor-kind agent
```

The CLI records a SHA-256 digest and Git revision for the committed report, updates the run manifest, and creates the next stage report. Commit those generated changes before moving to the next stage. When completing Stage 05, identify every additional human or agent who materially changed the implementation with a repeated `--implementation-contributor LOGIN` option; the Stage 05 actor is included automatically. Repeat this option during Stage 07 when remediation adds other implementation contributors. Stage 06 rejects any declared implementation contributor as auditor. Stage-specific decisions are explicit:

```bash
# Stage 06 — independent human auditor; must differ from implementation actors
python3 scripts/icm.py complete --run-id inventory-ledger-fix \
  --actor-login independent-reviewer --actor-kind human --audit-outcome findings

# Stage 07 — after documenting each finding disposition
python3 scripts/icm.py complete --run-id inventory-ledger-fix \
  --actor-login implementer --actor-kind agent --implementation-changed yes

# Stage 08 — only pass when the recorded evidence supports the result
python3 scripts/icm.py complete --run-id inventory-ledger-fix \
  --actor-login verifier --actor-kind human --result pass
```

`--implementation-changed yes` routes back to Stage 06 for re-audit. A failed Stage 08 routes to Stage 07. Stage 09 marks the run `ready_for_integration`; it never approves or merges a pull request.

Inspect and validate:

```bash
python3 scripts/icm.py status --run-id inventory-ledger-fix
python3 scripts/icm.py validate
```

## Lifecycle at a glance

| Stage | One job | Handoff |
|---|---|---|
| 01 Select | Bound the request, scope, risk and success conditions | Approved brief |
| 02 Research | Resolve external facts and record when research is unnecessary | Dated evidence or no-research rationale |
| 03 Investigate | Establish the actual current state and affected boundaries | Findings grounded in the repository/system |
| 04 Plan | Define the smallest complete change and its tests | Reviewable implementation contract |
| 05 Implement | Make the approved change and record what actually ran | Candidate revision and implementation report |
| 06 Audit | Independently challenge correctness, security and plan conformance | Findings and audit outcome |
| 07 Remediate | Disposition findings and correct defects | Fix evidence or explicit no-change decision |
| 08 Verify | Re-run required gates against the latest candidate | Pass/fail evidence and limitations |
| 09 Deliver | Summarize completion, residual risk and integration handoff | Integration-ready delivery record |

## Important limitations

- The CLI checks workflow structure, recorded actor declarations, committed report bytes, SHA-256 digests, stage order and candidate-revision drift. **A declared actor login is not authenticated identity.**
- Local validation is not proof of independent human identity, approval, deployment success or branch protection.
- GitHub Actions checks are quality gates. Repository owners must configure and verify branch rulesets; workflows cannot protect an unprotected default branch.
- The default CI workflow validates the candidate revision and is not a trusted privileged integration gate. Do not add `pull_request_target` or execute candidate-controlled code with write permissions. See [`docs/github-enforcement.md`](docs/github-enforcement.md) before adding a trusted integration design.
- ICM does not mandate microservices, a language, a database, a cloud provider, a documentation platform or a fixed number of project workspaces.

## Design principles

**Evidence before status.** A file's existence or a green CI run does not prove semantic correctness.

**One authority per fact.** Indexes route to canonical sources; they do not silently become duplicate authorities.

**Smallest complete change.** Scope and tests are bounded to the actual requirement.

**Human accountability stays human.** CI can validate evidence and branch policy; it cannot manufacture approval.

**No silent candidate drift.** Once Stage 05 establishes a candidate SHA, later changes outside that run's evidence directory invalidate the candidate. Code changes during remediation establish a new candidate and require a fresh audit.

See [`docs/model.md`](docs/model.md), [`docs/lifecycle.md`](docs/lifecycle.md), [`docs/governance.md`](docs/governance.md) and [`docs/adoption.md`](docs/adoption.md).
