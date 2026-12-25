# Security Policy

## Reporting a vulnerability

Do not disclose credentials, secrets, private run reports or exploitable details in public issues. Contact the repository owner through GitHub's private vulnerability reporting mechanism when enabled, or use the private contact route configured by the project owner.

## Scope

Report vulnerabilities in the ICM validator, template workflows, permission model, path handling, evidence integrity checks or documented adoption guidance.

## Security limitations

The local ICM CLI validates recorded consistency and revision boundaries. It does not provide cryptographic identity, signed attestations, secret storage, branch protection or authenticated approval. Adopting projects must configure their own repository and operational security controls.
