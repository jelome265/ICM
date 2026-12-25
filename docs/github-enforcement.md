# GitHub Enforcement Profile

## Required repository controls

Configure these in the adopting repository's default-branch ruleset/protection policy:

- Require pull requests before merge.
- Require at least one approving review by a reviewer with write access; require approval of the most recent reviewable push and dismiss stale approvals.
- Require the successful `ICM template validation` job check.
- Require any project-specific build, test, security and deployment checks relevant to the changed code.
- Require branches to be up to date before merge where the repository can support the resulting merge discipline.
- Allow merge commits and disable squash/rebase merging so the exact commit IDs recorded by ICM remain reachable after integration.
- Block force pushes and default-branch deletion.
- Include administrators; use no bypass actors by default.
- Add `CODEOWNERS` for high-risk paths where code ownership is meaningful.

Merge strategy is configured under repository Settings → General → Pull Requests; branch enforcement belongs in the default-branch ruleset/protection policy. Squash and rebase merge create replacement commit IDs and invalidate the run revision chain, so this template requires merge commits. Ruleset configuration is a repository-owner action. A workflow cannot protect a branch when the ruleset is absent or bypassable. Verify the configured rules after creation and after any policy change.

## Candidate workflow trust boundary

The included workflow runs on `pull_request` with read-only repository permissions. It validates the candidate revision and runs the ICM unit tests. It is useful CI, but it is not a privileged trust anchor: the pull request can change its own workflow and validator inputs.

Never add a `pull_request_target` workflow that checks out and executes pull-request-controlled scripts, tests, dependencies or build commands with a write-capable token or secrets. Treat fork and pull-request content as untrusted input.

## Trusted integration is an optional profile

Some projects need a trusted gate that executes validator code from the protected default branch and examines candidate files only as data, then publishes a check against the exact PR head SHA. This requires a carefully designed trusted event, explicit permissions, authenticated actor/review checks, candidate/base revision checks and a repository-specific branch ruleset.

Do not copy an unreviewed privileged workflow from another repository. A trusted integration implementation from another repository is a project-specific example, not a portable default; privileged event policies may also require repository-owner authorization. Start with native required reviews and the included read-only candidate workflow. Add a trusted integration profile only when the assurance requirement justifies the extra machinery and you can test its event trust boundary end to end.

## What CI does not prove

- A green workflow does not prove requirements are complete or implementation semantics are correct.
- An audit report does not prove independent identity unless authenticated separately.
- A local manifest cannot prove the actor who edited it.
- A required check does not protect a branch unless the ruleset actually requires it and has no unintended bypass.
- This template does not configure deployments or secrets.
