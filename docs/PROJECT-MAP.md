# Project Context Map

This file is the selective-context index for Codex Vibe Workflow. Keep it short and update it when the repository structure, ownership, or verification commands change.

## Repository Purpose

- What this repository does:
- A Skill-first Codex App workflow kit with a dependency-free state manager, templates, and safety-oriented handoffs.
- Primary users: Codex App users, beginners, workflow contributors, and maintainers of public application repositories.
- Main runtime or deployment target: Local Codex App workspace or Python 3.9+ CLI; GitHub Actions verifies the repository.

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
| Workflow entry points | `.agents/skills/codex-vibe/SKILL.md`, `START-HERE.md` | Skill is the primary orchestrator; Guided is the beginner default. |
| State manager | `scripts/codex-vibe.py` | Standard-library-only CLI; explicit mutations and JSON inspection output. |
| Artifact contract | `templates/codex-vibe/`, `docs/CODEX-VIBE-WORKFLOW.md` | English-first headings with user-language conversation support. |
| Safety and decisions | `AGENTS.md`, `docs/decisions/`, `SECURITY.md` | Approval gates, strict completion, selective context, and reversible distribution. |
| Tests and fixtures | `tests/test_codex_vibe.py`, `examples/` | Behavior tests use temporary projects and never touch authored files. |

## Verification Map

```text
Focused unit test: `python3 -m unittest tests.test_codex_vibe.CodexVibeCliTests.test_prompt_resume_json_and_transition_history -v`
Focused integration or browser test: Not applicable to the dependency-free CLI.
Typecheck/lint/build: `python3 -m py_compile scripts/codex-vibe.py` and `git diff --check`
Full suite: `python3 -m unittest discover -s tests -v`
Local run or manual smoke check: `python3 scripts/codex-vibe.py doctor`, `version`, `profiles`, and `agents-snippet`
```

## Risk Map

- Secrets or credentials: Never place them in artifacts; validator scans common token/private-key patterns.
- Authentication and authorization: Approval-gated when an application task introduces them; the CLI itself has no auth system.
- Schema or migrations: Config/manifest schema v1→v2 migration with timestamped config backup.
- Infrastructure/deployment: Out of scope for the core workflow; never claimed automatically.
- External integrations: Explicit supporting handoff only; no automatic multi-lifecycle chaining.
- Destructive or production operations: Approval-gated; uninstall moves files to recovery instead of deleting them.

## Context Loading Rule

For a task, read this map, `AGENTS.md`, the active workflow artifact, the files to edit, related tests/types, and one established pattern. Do not load the entire repository unless the task genuinely requires it.
