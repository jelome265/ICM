# Adopt ICM Into a New Repository

## 1. Create the repository

Use GitHub's **Use this template** action. Keep the new repository's default branch protected before accepting external contributions. Enable merge commits and disable squash/rebase merging to preserve ICM commit evidence. This repository is a template source; it does not assume the adopting project's stack.

## 2. Make the template an active project framework

Edit `.icm/config.toml`:

```toml
[template]
mode = false

[project]
slug = "your-real-project-slug"
name = "Your Real Project"

[repository]
default_branch = "main"
```

Core lifecycle invariants are enforced by the validator and are not optional configuration switches. Change them only through an explicit, reviewed ICM specification revision. The validator requires Python 3.11+ and Git; it has no third-party Python dependencies.

## 3. Establish project authority

Replace the example statements in root `CONTEXT.md`, `CLAUDE.md` and `workspaces/engineering/shared/CONTEXT.md` with project-specific routing. Identify canonical documents for:

- project purpose, users, goals, scope and non-goals;
- product requirements and acceptance criteria;
- domain/system architecture, data ownership and API/event contracts;
- security architecture, threat model, control register and exception process;
- operational requirements, observability, backup/recovery and deployment;
- phase/release roadmap and current implementation status.

Do not create every document on this list merely to satisfy a template. Create what the project needs, record what is not applicable and assign an owner to every canonical source.

## 4. Select workspace boundaries

Start with `workspaces/engineering`. Add another workspace only when it has a distinct domain or accountability boundary. A workspace router should name its scope, owner, context sources, workflow entry and handoff destinations. Avoid duplicating the same architecture or policy across workspaces.

## 5. Establish a baseline

Review all default rules, stage templates and workflow permissions. Run:

```bash
python3 scripts/icm.py template-check
python3 -m unittest discover -s tests -v
python3 scripts/icm.py validate
```

Commit the adopted baseline. Then open a small documentation-only ICM run to exercise initialization, stage transitions and CI before using it for production changes.

## 6. Configure the repository controls

Apply the branch rules in `github-enforcement.md`. Require pull requests, independent review and successful candidate validation. Include administrators and remove bypass actors unless the project owner has explicitly approved a documented exception.

GitHub settings are not created by copying the repository template. The repository owner must configure and verify them in the new repository.

## 7. First run

```bash
python3 scripts/icm.py init \
  --run-id first-adoption-baseline \
  --title "Establish the ICM adoption baseline" \
  --change-type documentation \
  --risk low \
  --security-relevant no \
  --actor-login your-login \
  --actor-kind human
```

Follow `README.md` to complete each stage. Do not label the adoption complete until the project's context, owners, default branch, GitHub controls and first validated run are in place.

## Updating ICM later

Treat changes to the ICM core as governed changes: describe the compatibility impact, test the validator, update documentation and note the template version. Existing adopting projects do not automatically receive upstream changes; upgrade them through a reviewed change and rerun their ICM checks.
