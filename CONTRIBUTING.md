# Contributing

Read README.md, AGENTS.md, and docs/ICM/ before changing the framework.

- Explain the problem and intended outcome in an issue or pull request.
- Keep changes scoped; avoid dependencies without a clear need.
- Update documentation and tests when changing validator behaviour or control rules.
- Never weaken a gate merely to make validation pass.
- Pin GitHub Actions to full immutable commit SHAs and record the release version.
- Run python3 -m unittest discover -s tests -v and python3 scripts/icm.py validate.
- Explain tests that could not be run.

Framework changes require independent review. Authors must not approve their own pull requests. Repository automation must not merge PRs.
