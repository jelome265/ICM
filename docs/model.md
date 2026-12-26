# ICM Model and Architecture

## Purpose

ICM is an evidence-based control model for engineering work. It connects authority, project context, work instructions, implementation records and verification evidence so that a team can answer four questions reliably:

1. What is authorized and why?
2. What exactly is changing, and what must not change?
3. What evidence shows that the implementation is correct?
4. Who reviewed and accepted the result, and what remains unresolved?

ICM is a framework name in this repository. Do not invent an expanded form for the acronym; a formal expansion, if desired, is an owner decision.

## The L0–L4 information model

| Layer | Name | Owns | Must not become |
|---|---|---|---|
| L0 | Authority | Project constitution, owner decisions, governing policies, canonical authority hierarchy | A dumping ground for day-to-day run notes |
| L1 | Project context | Product purpose, scope, domain, architecture, security, data, operations and current priorities | A second copy of lower-level implementation details |
| L2 | Workspace context | Domain/workstream routing, ownership boundaries, relevant sources and escalation paths | A parallel source of truth for project facts |
| L3 | Stage instructions and references | One stage's job, inputs, process, quality checks and output contract | A repository-wide policy or hidden extra stage |
| L4 | Run evidence and handoffs | Run brief, research, investigation, plan, implementation, audit, remediation, verification and delivery records | Long-lived project authority |

The flow is downward for context selection and upward for evidence: authority constrains project context; project context routes a workspace; a workspace selects a stage; a stage produces a run artifact. A run artifact may inform a later project decision, but it does not silently override L0–L2.

## Authority ordering

An adopting project must name its canonical sources and precedence. A practical default is:

1. applicable law, regulation, signed obligations and platform/provider contracts;
2. explicit project-owner decisions and approved product requirements;
3. canonical security, domain, architecture, data and API contracts;
4. accepted ADRs and approved phase/change contracts;
5. current implementation and executable tests as evidence of actual behavior;
6. ICM run reports as evidence of a particular change.

This is a routing model, not a claim that a lower item can override a higher one. When authoritative sources conflict, stop, record the conflict and obtain an owner decision. Do not silently reconcile it by editing whichever document is inconvenient.

## Workspace boundaries

A project may have one engineering workspace initially. Add product, security, operations, compliance, commercial or other workspaces only when they have distinct ownership, context or review needs. Keep workspace routers short. Each workspace should identify its owner, canonical context, valid inputs, active workflow and exit/handoff destinations.

## One home per fact

Every durable fact should have one canonical home. Other documents link to it or summarize it with an explicit source. Indexes and maps are navigation aids, not independent authorities. Mark documents as current, draft, historical, superseded or compatibility-only where confusion is possible.

## Project-specific extension

ICM core defines the lifecycle, evidence contract, run manifest and default governance. An adopting project may add stricter controls. It must not weaken the default independent audit, candidate integrity or verification semantics without a documented owner-approved policy change.
