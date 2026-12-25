# 07-remediate — Remediate

**One job:** Disposition every finding and decide whether code changed.

## Inputs

- The run's committed `run.json` and the `next_artifact` path it names.
- The exact previous-stage handoff(s) recorded in the run directory.
- Root `CLAUDE.md`, `workspaces/engineering/shared/CONTEXT.md` and only relevant canonical project references.
- Stage template: `templates/stages/07-remediate.md`.

## Process

1. Confirm the run is at `07-remediate` with `python3 scripts/icm.py status --run-id <run-id>`.
2. Read the exact inputs and project authority needed for this stage. Do not infer missing requirements or facts.
3. Complete the stage report, replacing every instruction with an evidence-backed statement or an explicit reasoned disposition.
4. Record the actual artifact path, exact candidate revision, unresolved questions and human decision where applicable.
5. Commit the report before running `icm complete`.

## Output

Finding disposition and change/no-change decision. The CLI records the digest and revision in `.icm/runs/<run-id>/run.json`.

## Handoff

Next: **06-audit or 08-verify**. Stage 07 may route back to Stage 06 when implementation changed; Stage 08 failure routes to Stage 07. Stage 09 never merges or releases.

## Human check

A human must review the quality and authority of this stage's output. For Stage 06, the auditor must be a human independent of implementation contributors.

## Do not load

Do not load unrelated stage contracts, every project document or unrelated workspaces. Load only the named handoffs and directly relevant references.
