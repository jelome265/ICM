# Project setup

Use this checklist once after creating a repository from the ICM template.

## Identity and authority
- [ ] Set project ID, name, owner, repository, default branch, and active phase in .icm/project.toml.
- [ ] Confirm who can approve requirements, ADRs, phase transitions, releases, and exceptions.
- [ ] Complete docs/project/charter.md with measurable outcomes.

## Baselines
- [ ] Define the problem, users, workflows, scope, and non-goals.
- [ ] Baseline testable requirements with stable IDs and acceptance criteria.
- [ ] Record architecture context, data ownership, interfaces, trust boundaries, and material ADRs.
- [ ] Tailor the first phase plan and acceptance criteria.
- [ ] Remove example placeholders from any artifact that will be marked complete.

## Enforcement
- [ ] Replace .github/CODEOWNERS comments with actual owner/team entries.
- [ ] Protect the default branch with a ruleset.
- [ ] Require ICM Governance / validate and one non-author approval.
- [ ] Require CODEOWNERS review for ICM enforcement paths.
- [ ] Dismiss stale approvals, require conversation resolution, block force pushes.
- [ ] Test CI on same-repository and fork pull requests.

## Verify
~~~sh
python3 -m unittest discover -s tests -v
python3 scripts/icm.py validate
~~~

Setup is complete when identity is real, baselines are accepted, CI passes, and GitHub review controls are enabled. This does not close delivery stages.
