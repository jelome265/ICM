# ICM Governance and Evidence Policy

## Ownership and decisions

Every project adopting ICM must name a project owner and identify who may approve scope, architecture, security exceptions, risk acceptance, release and production changes. Contributors and agents may propose decisions; they do not acquire approval authority by writing a document or passing CI.

## Mandatory controls

- Every material engineering change has a bounded run and a traceable request.
- The approved plan identifies requirements, exclusions, affected ownership boundaries, contracts, risks, tests and a definition of done.
- Implementation reports state what changed and which commands were actually executed.
- Audit examines the actual implementation against the governing requirement and plan. Test coverage and a green build are evidence only for exercised behavior.
- The auditor is a human distinct from implementation contributors. The default CLI checks declared actor logins only; the repository's review rules must establish actual authenticated approval.
- Every finding is dispositioned. Material implementation changes after audit require re-audit.
- Verification records the exact candidate revision, command, environment, result and limitations. `not run`, `unavailable`, `unknown` and `partial` are not `PASS`.
- Delivery reports actual approvals and outstanding risks. It never invents an approval or implies merge/deployment.

## Security applicability

A run is security-relevant when it can affect confidentiality, integrity, availability, identity, authentication, authorization, tenancy, secrets, cryptography, personal data, payment/financial state, trust boundaries, dependency/build/release trust, infrastructure or incident response. An uncertain boundary is security-relevant until investigated.

For security-relevant work, Stage 04 must map each applicable security requirement/control to an implementation, a negative/adversarial test or other evidence, and a release gate. Stage 06 challenges the mapping; Stage 08 verifies it. A checklist without evidence is not proof of a control.

## Exceptions

An exception must identify: the exact requirement/control; scope and affected components; reason; risk and compensating controls; approving owner; date approved; expiry or review date; and remediation owner. An exception is not a pass and must remain visible in delivery status. No indefinite or silent waiver.

## Evidence and provenance

The default CLI verifies committed report bytes against SHA-256 digests in `run.json`, stage order, candidate revision ancestry and post-candidate path changes. The manifest is a consistency ledger, not a digital signature. Actor login and actor kind are declarations; Git author/committer metadata is not proof of a human's identity or approval.

Authenticated GitHub review, protected-branch settings and (where justified) a trusted integration workflow are separate controls. Configure them independently and verify their actual state. Never represent local validation as repository-level enforcement.

## Completion semantics

`ready_for_integration` means the ICM run has completed its lifecycle and passed recorded verification. Integration still requires the repository's required checks, current independent approval and branch rules. Release/deployment approval remains a separate owner action.
