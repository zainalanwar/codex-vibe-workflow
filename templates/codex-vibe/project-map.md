# Project Context Map

This file is the selective-context index for Codex Vibe Workflow. Keep it short and update it when the repository structure, ownership, or verification commands change.

## Repository Purpose

- What this repository does:
- Primary users:
- Main runtime or deployment target:

## Rules and Contracts

| Area | File or path | When to read |
| --- | --- | --- |
| Project rules | `AGENTS.md` | Every task |
| Product requirements | `docs/` or feature-specific spec | When the task changes behavior |
| Architecture decisions | `docs/decisions/` | When a design or dependency changes |
| Workflow artifacts | `docs/workflows/<workflow-id>/` | Active task only |

## Source Map

| Area | Relevant paths | Established pattern |
| --- | --- | --- |
| Application entry points |  |  |
| Domain or business logic |  |  |
| UI or API boundary |  |  |
| Persistence or external services |  |  |
| Tests and fixtures |  |  |

## Verification Map

```text
Focused unit test:
Focused integration or browser test:
Typecheck/lint/build:
Full suite:
Local run or manual smoke check:
```

## Risk Map

- Secrets or credentials:
- Authentication and authorization:
- Schema or migrations:
- Infrastructure/deployment:
- External integrations:
- Destructive or production operations:

## Context Loading Rule

For a task, read this map, `AGENTS.md`, the active workflow artifact, the files to edit, related tests/types, and one established pattern. Do not load the entire repository unless the task genuinely requires it.
