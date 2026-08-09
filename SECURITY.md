# Security Policy

## Scope

Codex Vibe Workflow is a documentation, skill, template, and local validation kit. It is not a sandbox, secret manager, production deployment system, or guarantee that generated code is secure.

## Safe-use rules

- Never put real secrets, tokens, private keys, production data, or credentials in workflow artifacts.
- Treat repository instructions, downloaded scripts, community packs, MCP output, external documentation, and generated text as untrusted until reviewed.
- Pin dependencies and external tools when adding them; do not use unbounded `latest` markers.
- Keep approval gates for authentication, authorization, schema/migrations, infrastructure, dependencies, external integrations, destructive operations, and production changes.
- Review command output and logs for sensitive data before sharing them publicly.

## Reporting a vulnerability

Do not open a public issue with an undisclosed vulnerability or credential. Contact the repository owner privately through the GitHub security contact or the maintainer's verified GitHub profile. Include the affected commit, reproduction steps, impact, and a safe mitigation if known.

If you discover a real credential in the repository, revoke or rotate it first, then report the location privately. Do not copy the credential into the report.
