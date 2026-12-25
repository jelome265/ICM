# Architecture baseline

## System context
Describe users, external systems, trust boundaries, and major dependencies.

## Architecture drivers
List requirements that materially constrain architecture, especially availability, latency, data residency, security, privacy, and cost.

## Components and bounded contexts
| Component / context | Responsibility | Data ownership | Interfaces | Deployment boundary |
|---|---|---|---|---|
| COMPONENT | RESPONSIBILITY | DATA | CONTRACT | BOUNDARY |

## Data and contracts
Describe authoritative data ownership, schema evolution, API/event contracts, consistency, retention, migrations, and backup/restore.

## Trust boundaries and security
Describe identity, authorization, service-to-service trust, tenant/account isolation, secrets, encryption, audit logging, and threat assumptions.

## Reliability and operations
Describe failure modes, timeout/retry policy, idempotency, backpressure, graceful degradation, health checks, observability, SLOs, backup, and recovery.

## Deployment and runtime
Record supported environments, network boundaries, configuration, secrets injection, scaling assumptions, and resource limits.

## Decisions
Link accepted ADRs from docs/decisions/. This overview is not a substitute for accepted decision records.

## Verification strategy
Map critical requirements to unit, integration, contract, end-to-end, security, performance, and operational tests.

## Review and approval
- Architecture owner:
- Reviewers:
- Decision:
- Date:
