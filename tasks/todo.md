# Codex Vibe Workflow Task List

## Phase 1 — Contract and governance

- [x] ADR-001 records the decision, alternatives, constraints, and consequences.
- [x] Constitution contains concrete workflow principles and governance.
- [x] Stage contract defines route, artifact, status, dependency, and approval behavior.

## Phase 2 — Workflow engine

- [x] codex-vibe.py init creates a safe project skeleton.
- [x] codex-vibe.py new creates a unique workflow bundle.
- [x] codex-vibe.py status prints current stage and artifact completeness.
- [x] codex-vibe.py next prints the next action without changing files.
- [x] codex-vibe.py validate catches malformed metadata and unsafe dependency markers.
- [x] Existing files are never overwritten without explicit force/backup handling.

## Phase 3 — Context and artifact layer

- [x] All stage templates have required headings and handoff context.
- [x] Project map template is selective rather than a codebase brain dump.
- [x] Review checklist includes secrets, dependencies, auth, migrations, input validation, tests, and observability.
- [x] codex-vibe skill describes quick, standard, and formal behavior.

## Phase 4 — Integration

- [x] Safe installer copies the starter kit to a target project after conflict preflight.
- [x] AGENTS.md routes unspecified requests to Codex Vibe Workflow.
- [x] README explains the single-orchestrator policy and quickstart.
- [x] WORKFLOW-MATRIX.md distinguishes primary workflow from supporting skills.
- [x] Spec Kit remains available only when formal specification is selected.

## Phase 5 — Verification

- [x] CLI unit tests pass.
- [x] Quick route validation passes.
- [x] Standard route validation passes.
- [x] Formal route validation passes.
- [x] Existing Spec Kit manifests and skills are unchanged.
- [x] Final diff contains no credentials, broad destructive commands, or unpinned dependencies.

## Phase 6 — Guided beginner route

- [x] Add the guided route and clarify stage to the CLI contract.
- [x] Add the two-way clarification artifact and template.
- [x] Add beginner coaching rules to the skill and project routing docs.
- [x] Record the route decision in ADR-002.
- [x] Test guided creation, validation, and clarify-stage advancement.
- [x] Re-run the complete test suite and compile checks.

## Phase 7 — International repository language policy

- [x] Add English-first artifact policy with user-language conversation support.
- [x] Add language policy to fresh initialization and the portable installer.
- [x] Document the decision in ADR-003 and project guidance.
- [x] Test configuration and installer propagation.
- [x] Re-run the complete test suite and compile checks.

## Phase 8 — Public GitHub release

- [x] Sanitize local paths and public-content references.
- [x] Add license, contribution, security, changelog, and CI metadata.
- [x] Document clone/install usage from GitHub.
- [x] Run release checks and scan for credentials/local paths.
- [x] Create the public repository and push the release branch.

## Phase 9 — End-to-end improvement release

### Activation foundation

- [x] Add `START-HERE.md` with Codex App, CLI, and install paths.
- [x] Add a complete beginner Guided example and copy-ready opening prompt.
- [x] Add `doctor` command and actionable command help/error messages.

### Trust gates and state integrity

- [x] Add strict content validation and meaningful per-stage completion gates.
- [x] Validate manifest/frontmatter consistency and preserve transition history.
- [x] Harden installer path handling, symlink behavior, and timestamped backups.

### Codex continuity

- [x] Add `prompt` and `resume` commands with human-readable and JSON output.
- [x] Add capability profiles and project-level overrides.
- [x] Add tests for context packet completeness and deterministic output.

### Distribution lifecycle

- [x] Add workflow version metadata and schema migration support.
- [x] Add `version`, `diff`, and safe `update` commands.
- [x] Add reversible `uninstall` and read-only `agents-snippet` helpers.
- [x] Document upgrade, rollback, and AGENTS.md integration behavior.

### Open-source maturity

- [x] Add roadmap, compatibility guide, code of conduct, issue templates, and release metadata.
- [x] Expand CI with documentation and public-content checks.
- [x] Create a tagged release after all checks pass.
