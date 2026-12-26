# Shared Engineering Context

## Load when relevant

| Context family | Use for |
|---|---|
| Product/domain | Actors, workflows, business invariants and acceptance criteria |
| Architecture | Component boundaries, dependency direction, data ownership and system constraints |
| Security | Threats, trust boundaries, identity, authorization, secrets, data classification and controls |
| Data/API | Schema ownership, migrations, API/event contracts and compatibility |
| Operations | Timeouts, retries, idempotency, observability, recovery and deployment |
| Delivery | Build/test policy, CI, supply-chain controls, release and rollback |

Each adopting project should replace these routing labels with links to the actual canonical documents it has. Do not create empty policy documents only to satisfy the template.

## Evidence discipline

Use repository source, executable tests, build output, CI runs, provider documentation and owner decisions as appropriate. Record path, revision, command, environment and observation. Separate observed facts from assumptions and target-state design.

## Scope discipline

Prefer a working, bounded change over speculative infrastructure. Add service boundaries, queues, schemas, automation or agent tooling only when an identified requirement justifies them. Preserve domain ownership and compatibility contracts.

## Security discipline

Treat untrusted input, identity, authorization, secret handling, data boundaries, dependency/build/release paths and operational access as security surfaces. Record threat/control applicability explicitly. Never place secrets in run reports or CI logs.
