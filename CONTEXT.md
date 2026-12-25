# Repository Context and Routing

This repository contains the reusable ICM engineering governance template.

## Authority

- Engineering authority: `CLAUDE.md`.
- Agent entry: `AGENTS.md` routes to `CLAUDE.md`.
- Template structure and quick start: `README.md`.
- ICM model and lifecycle: `docs/model.md` and `docs/lifecycle.md`.
- Adoption-specific work: `docs/adoption.md`.
- GitHub enforcement: `docs/github-enforcement.md`.

## Work routing

| Task | Start here |
|---|---|
| Adopt ICM in a new project | `docs/adoption.md` |
| Change the ICM model/layers | `docs/model.md` |
| Change stage order or handoffs | `docs/lifecycle.md` |
| Change governance or evidence policy | `docs/governance.md` |
| Change the run validator | `scripts/icm.py` and `tests/` |
| Work on one project change | `workspaces/engineering/CONTEXT.md` |

## Boundary

This repository defines the reusable method and its default engineering profile. It does not define any adopting project's product, architecture, business rules, risk acceptance or technology choices. Those belong in that project's canonical documents.
