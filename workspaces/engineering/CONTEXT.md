# Engineering Workspace

**Purpose:** Route bounded engineering work through the ICM lifecycle.

## Authority and context

- Repository authority: root `CLAUDE.md`.
- Project facts and canonical sources: root `CONTEXT.md` and project-owned `docs/`.
- Shared engineering routing: `shared/CONTEXT.md`.
- Lifecycle: `docs/lifecycle.md`.
- Enforcement: `docs/governance.md` and `.icm/config.toml`.

## Start or continue a run

- New change: begin at `stages/01-select/CONTEXT.md`.
- Existing change: run `python3 scripts/icm.py status --run-id <run-id>` and open the exact current stage context and artifact.
- Validate recorded state: `python3 scripts/icm.py validate --run-id <run-id>`.

## Pipeline

`01-select → 02-research → 03-investigate → 04-plan → 05-implement → 06-audit → 07-remediate → 08-verify → 09-deliver`

Do not bypass a stage. A stage can explicitly conclude that an activity is unnecessary; it must still record the decision and rationale.

## Handoff rule

Every stage owns one report under `.icm/runs/<run-id>/stages/`. The report and run manifest must be committed before a transition is recorded. The next stage consumes the exact report path and the current candidate revision.

## Do not load

Do not load every stage instruction or every project document at once. Open the active stage, the exact handoff artifacts it names and the relevant canonical references only.
