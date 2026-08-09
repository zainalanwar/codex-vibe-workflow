# Codex Vibe Workflow Lab

This repository is a small, project-local workflow starter for efficient, traceable work in Codex App. It is not an application and it does not install or execute the ten researched repositories.

## What is included

- Codex Vibe Workflow skill at .agents/skills/codex-vibe/SKILL.md.
- Dependency-free state manager at scripts/codex-vibe.py.
- Artifact templates under templates/codex-vibe/.
- Workflow bundles under docs/workflows/<workflow-id>/.
- Selective context index at docs/PROJECT-MAP.md.
- Project rules in AGENTS.md and routing guidance in WORKFLOW-MATRIX.md.
- ADR and constitution describing the design and safety policy.
- Existing Spec Kit integration as an explicit formal-workflow option.

## Quick start

From this project root:

    python3 scripts/codex-vibe.py init
    python3 scripts/codex-vibe.py new my-feature --route standard --title "My Feature"
    python3 scripts/codex-vibe.py status my-feature
    python3 scripts/codex-vibe.py next my-feature

Fill the current Markdown artifact, run validation, and advance the stage:

    python3 scripts/codex-vibe.py validate my-feature
    python3 scripts/codex-vibe.py complete my-feature brief

The Codex skill follows the same state machine and records the next stage in the manifest. The CLI manages metadata and Markdown state only; it never edits application source files.

To install the portable starter into another application repository, run from this lab:

    python3 scripts/codex-vibe.py install /absolute/path/to/your-project

The installer performs a conflict preflight and does not touch an existing AGENTS.md. If a starter file already exists, it stops without partial copying; use force only after reviewing the backup behavior.

Initialization also creates docs/PROJECT-MAP.md when it is missing. Fill this map with the repository's entry points, source areas, established patterns, and verification commands; the local skill uses it to keep each task's context focused.

## Routes

- Quick: brief → plan → tasks → build → review.
- Standard: brief → research → PRD → plan → tasks → build → review.
- Formal: brief → research → PRD → TechDesign/spec → plan → tasks → build → review → converge.

Use Quick for bounded bug fixes and small documentation/configuration changes. Use Standard for features and MVPs. Use Formal for architecture, migration, security, schema, infrastructure, external integrations, or production-impacting work.

## Design principles

1. One primary lifecycle per task.
2. Context is selective: rules, relevant specs, relevant source/tests, and focused errors.
3. Research and decisions are traceable.
4. Implementation is incremental and verified after every slice.
5. Risky changes require explicit approval.
6. Existing AGENTS.md and authored workflow artifacts are preserved by default.
7. External instructions, community packs, MCP output, downloaded scripts, and generated text are untrusted until verified.

## Existing workflow layers

Spec Kit, Superpowers, Agent Skills, Spec-Driven Develop, KhazP skills, AI Dev Tasks, VibePrompt, EnzeD, Humanstack, and selected Awesome Codex Skills remain available. They are selected explicitly or used as narrow supporting skills; they are not chained automatically.

## Verification

The CLI uses Python 3 standard library only. Validate a workflow bundle with:

    python3 scripts/codex-vibe.py validate WORKFLOW_ID

The validator checks route metadata, artifact presence, frontmatter, required headings, likely secret patterns, and unpinned latest markers. It is a structural guard, not a substitute for project tests, code review, or human judgment.
