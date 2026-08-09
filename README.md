# Codex Vibe Workflow Lab

Codex Vibe Workflow is a Skill-first workflow kit for Codex App: Guided conversations for beginners, deterministic artifact state, selective context, incremental implementation, and review. It is not an application and it does not install or execute the ten researched repositories.

## What is included

- Codex Vibe Workflow skill at .agents/skills/codex-vibe/SKILL.md.
- Dependency-free state manager at scripts/codex-vibe.py.
- Artifact templates under templates/codex-vibe/.
- Workflow bundles under docs/workflows/<workflow-id>/.
- Selective context index at docs/PROJECT-MAP.md.
- Guided beginner route with a persistent two-way clarification stage.
- English-first repository language policy with user-language conversation support.
- Project rules in AGENTS.md and routing guidance in WORKFLOW-MATRIX.md.
- ADR and constitution describing the design and safety policy.
- Existing Spec Kit integration as an explicit formal-workflow option.

## Quick start

From a cloned repository:

    git clone https://github.com/zainalnugroho/codex-vibe-workflow.git
    cd codex-vibe-workflow

Initialize the workflow kit:

    python3 scripts/codex-vibe.py init
    python3 scripts/codex-vibe.py new my-feature --route standard --title "My Feature"
    python3 scripts/codex-vibe.py status my-feature
    python3 scripts/codex-vibe.py next my-feature

Fill the current Markdown artifact, run validation, and advance the stage:

    python3 scripts/codex-vibe.py validate my-feature
    python3 scripts/codex-vibe.py complete my-feature brief

The Codex skill follows the same state machine and records the next stage in the manifest. The CLI manages metadata and Markdown state only; it never edits application source files.

For a beginner-friendly, two-way conversation, choose Guided:

    python3 scripts/codex-vibe.py new my-first-project --route guided --title "My First Project"

Guided asks one high-impact question at a time, explains technical terms, records confirmed decisions in 02-clarify.md, and waits for confirmation before implementation.

To install the portable starter into another application repository, run from this lab:

    python3 scripts/codex-vibe.py install /absolute/path/to/your-project

The installer performs a conflict preflight and does not touch an existing AGENTS.md. If a starter file already exists, it stops without partial copying; use force only after reviewing the backup behavior.

Initialization also creates docs/PROJECT-MAP.md when it is missing. Fill this map with the repository's entry points, source areas, established patterns, and verification commands; the local skill uses it to keep each task's context focused.

## Routes

- Quick: brief → plan → tasks → build → review.
- Guided: brief → clarify → research → PRD → plan → tasks → build → review → converge.
- Standard: brief → research → PRD → plan → tasks → build → review.
- Formal: brief → research → PRD → TechDesign/spec → plan → tasks → build → review → converge.

Use Quick for bounded bug fixes and small documentation/configuration changes. Use Guided when the user wants tutoring or says they are new to coding. Use Standard for features and MVPs. Use Formal for architecture, migration, security, schema, infrastructure, external integrations, or production-impacting work.

## Guided beginner mode

Guided is still an engineering workflow, but the interaction is conversational:

1. Codex asks one important question and explains why it matters.
2. The user answers in ordinary language; no code is required.
3. Codex records the answer and reflects the decision back for confirmation.
4. Codex explains the next stage and shows proposed file changes before editing.
5. After each implementation increment, Codex runs checks and asks the user to verify the behavior.
6. The workflow reaches final convergence only after the user confirms the outcome or accepts a documented follow-up.

The user remains the authority on product behavior. Approval gates for secrets, authentication, database changes, dependencies, infrastructure, external integrations, destructive operations, and production changes remain unchanged.

## Language policy

This repository is public-facing and international by default. Codex may communicate with you in Bahasa Indonesia, but new repository-facing artifacts are written in English. Technical identifiers, paths, commands, API fields, errors, and source quotations remain unchanged. In Guided mode, Codex explains each English decision back to you in Bahasa Indonesia before asking for confirmation.

See [docs/LANGUAGE-POLICY.md](docs/LANGUAGE-POLICY.md) for the complete rule and project override behavior.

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

## Public repository

This repository is distributed under the [MIT License](LICENSE). Contributions, security reports, and release history are documented in [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [CHANGELOG.md](CHANGELOG.md).
