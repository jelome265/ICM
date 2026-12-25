# Security policy

Do not publish exploitable vulnerabilities, credentials, private keys, or sensitive configuration in public issues.

Use GitHub private vulnerability reporting when enabled. Otherwise contact the repository owner through a private channel with the affected revision, reproduction conditions, impact, and suggested mitigation. Do not include live credentials or personal data.

## Framework security boundary

The ICM workflow uses pull_request and read-only repository permissions. It does not access deployment secrets or privileged write tokens. Do not change it to pull_request_target or execute fork-controlled code in a privileged workflow.

The validator checks repository content; it is not a sandbox and does not make an untrusted repository safe to execute. Treat workflow, validator, policy, and agent-instruction changes as security-sensitive.
