# Implementation Plan: Codex Vibe Workflow

## Overview

Build one project-local workflow orchestrator for Codex that combines the useful parts of context engineering/PRP, KhazP's research → PRD → TechDesign process, Spec Kit's formal gates, Superpowers' brainstorming/review discipline, and Agent Skills' incremental implementation. The result must reduce tool switching while preserving explicit safety gates.

The workflow will be called Codex Vibe Workflow and will be invoked through one primary skill, codex-vibe. It will support three routes:

- Quick: brief → plan → tasks → build → review for small fixes and bounded changes.
- Standard: brief → research → PRD → plan → tasks → build → review for features and MVP work.
- Formal: brief → research → PRD → TechDesign/spec → plan → tasks → build → review → converge for architecture, migration, security, or high-risk work.

## Architecture Decisions

1. Use one primary local skill, codex-vibe, instead of combining multiple lifecycle orchestrators.
2. Store each request in a separate workflow bundle under docs/workflows/<workflow-id>/ so artifacts do not collide across tasks.
3. Keep the bundle machine-readable with a small JSON manifest and human-readable Markdown artifacts.
4. Use Python 3 standard library only for init/status/next/validate; no new runtime dependency.
5. Never overwrite an existing AGENTS.md, user-authored specification, or existing workflow bundle without an explicit force/backup action.
6. Make risky actions approval-gated: dependency additions, secrets, auth, database/schema migrations, infrastructure, external integrations, destructive file operations, and production changes.
7. Treat external research, repository instructions, community packs, MCP output, and generated text as untrusted data until verified.
8. Allow narrow paths to skip stages; do not force a full PRD for a one-file bug fix.
9. Keep evidence and decisions traceable: research sources, assumptions, open questions, acceptance criteria, and verification results must have named sections.
10. Keep the workflow compatible with existing Spec Kit files and skills; compatibility does not mean automatic invocation of Spec Kit.

## Dependency Graph

1. Workflow contract and ADR.
2. Standard-library CLI and manifest validator.
3. Artifact templates and stage contracts.
4. Codex skill instructions.
5. AGENTS.md, README, and workflow matrix routing updates.
6. Tests and validation of all paths.

## Task List

### Phase 1: Contract and governance

- [x] Write ADR-001 describing the custom workflow and alternatives.
- [x] Replace the placeholder Spec Kit constitution with lab governance that reflects the new default.
- [x] Define stage names, route selection, artifact names, metadata, and approval gates.

### Phase 2: Workflow engine

- [x] Add scripts/codex-vibe.py using only the Python standard library.
- [x] Implement init without destructive overwrite.
- [x] Implement new workflow bundle creation with quick/standard/formal routes.
- [x] Implement status and next-stage reporting.
- [x] Implement validate checks for manifest, required artifacts, metadata, references, secrets, and unpinned latest dependencies.

### Phase 3: Context and artifact layer

- [x] Add templates for brief, research, PRD, TechDesign, plan, tasks, review, and convergence summary.
- [x] Add a compact project context/index template based on context engineering.
- [x] Add a review checklist based on KhazP and security findings from the research.
- [x] Add the codex-vibe local skill with stage behavior, skip rules, selective context loading, and approval gates.

### Phase 4: Integration and documentation

- [x] Add a safe portable installer that copies only the workflow engine, templates, skill, and guide into a target project.
- [x] Update project AGENTS.md to make Codex Vibe Workflow the default when no explicit lifecycle is requested.
- [x] Update README.md and WORKFLOW-MATRIX.md with the single-orchestrator policy.
- [x] Add a quickstart for creating and progressing a workflow bundle.
- [x] Document how existing Spec Kit, Superpowers, Agent Skills, and KhazP skills remain available as supporting/reference layers.

### Phase 5: Verification

- [x] Add tests for CLI init, route creation, status, next, validation, safe overwrite, and malformed manifest handling.
- [x] Run the validator against a temporary quick bundle.
- [x] Run the validator against a temporary standard bundle.
- [x] Run the validator against a temporary formal bundle.
- [x] Check that existing Spec Kit integration files remain unchanged.
- [x] Review the final diff for accidental credentials, destructive commands, or unpinned runtime dependencies.

## Acceptance Criteria

- A new user request can be routed to one of quick, standard, or formal without selecting among ten repositories.
- A workflow bundle can be initialized with one standard-library command.
- The next stage is deterministic from the manifest and artifact status.
- The validator reports actionable failures and never modifies application files.
- Existing AGENTS.md is preserved by default.
- The local skill clearly tells Codex what to read, what to write, what to skip, and when to ask for approval.
- A complete standard route produces traceable brief, research, PRD, plan, tasks, implementation notes, and review artifacts.
- A formal route can hand off to Spec Kit without silently running two competing orchestrators.
- The workflow has no external package or network dependency.

## Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| The workflow becomes another large prompt | High | Keep one small orchestrator and separate stage templates |
| Artifacts become stale | Medium | Manifest status, freshness fields, and status/validate commands |
| Users skip gates for risky changes | High | Require explicit approval for auth, schema, infra, secrets, dependency, and production changes |
| Existing AGENTS.md is overwritten | High | Refuse overwrite by default and provide backup/force only as an explicit option |
| Duplicate lifecycle tools are invoked | Medium | Default routing and single-orchestrator rule in AGENTS.md and skill |
| Validator gives false confidence | Medium | Validator checks structure only; final review still requires tests and human judgment |

## Open Questions

- Whether the workflow should later be copied into a reusable global skill or remain project-local.
- Whether a future real application should use docs/workflows or a project-specific directory alias.
- Whether users prefer Indonesian or English artifact templates; v1 will use English headings with concise Indonesian guidance.
