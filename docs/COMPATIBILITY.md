# Compatibility

## Runtime

- Python 3.9, 3.11, and 3.12 are tested in GitHub Actions.
- The CLI uses the Python standard library only.
- A Git repository is recommended for backups and review but is not required for local artifact creation.

## Codex App

Open the repository as a workspace and use `.agents/skills/codex-vibe/SKILL.md`. The skill is the primary orchestrator; the CLI is the deterministic state and validation helper.

## Other workflows

Spec Kit, Superpowers, Agent Skills, Spec-Driven Develop, and other workflow packs can be used as explicit supporting capabilities. Do not run multiple lifecycle orchestrators automatically for one task. See [WORKFLOW-MATRIX.md](../WORKFLOW-MATRIX.md).

## Artifact compatibility

- Existing route names and stage filenames remain stable.
- Schema version 1 manifests and configs are migrated in memory and upgraded on the next state-changing command.
- `init` creates a timestamped backup before writing a migrated `.codex-vibe/config.json`.
- `validate` performs structural checks; `validate --strict` also checks meaningful content.

## Known limits

- The CLI does not execute application source code or deployment commands.
- It cannot verify a manual result that has not been recorded as evidence.
- `doctor` checks the local workflow installation; it does not audit an application's full dependency tree.
