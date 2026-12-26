# Contributing

1. Read `CLAUDE.md` and `docs/model.md` before changing ICM behavior.
2. Open a bounded ICM run for material changes. Documentation-only corrections may use the smallest reasonable evidence, but do not bypass the lifecycle for changes to validator, policy or trust boundaries.
3. Keep the core dependency-free and language-agnostic. Do not add an abstraction or workflow without a demonstrated use case.
4. Add regression tests for validator behavior and failure conditions.
5. Run `python scripts/icm.py template-check`, `python -m unittest discover -s tests -v` and `python scripts/icm.py validate`.
6. Update the model/lifecycle/adoption documents when behavior or compatibility changes.
7. Request independent human review. Contributors must not approve their own implementation.

Pull requests are reviewed and merged by an authorized repository owner. Contributors must not merge their own pull requests unless the owner explicitly authorizes it.
