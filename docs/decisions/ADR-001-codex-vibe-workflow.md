# ADR-001: Use a Single Codex Vibe Workflow Orchestrator

## Status

Accepted

## Date

2026-08-09

## Context

This lab contains multiple overlapping vibe-coding workflows: Spec Kit, Superpowers, Agent Skills, Spec-Driven Develop, KhazP's prompt template, AI Dev Tasks, VibePrompt, and SDD variants. The research of ten public repositories showed that these tools solve different problems and that running several lifecycle orchestrators together creates duplicate plans, conflicting rules, repeated gates, and unnecessary context.

The desired experience is efficient work in Codex App:

- Brainstorm without forcing a full formal specification.
- Research only when uncertainty or risk justifies it.
- Produce a traceable PRD/technical design for feature work.
- Plan and implement in small verifiable increments.
- Keep security and review gates explicit.
- Preserve existing AGENTS.md and authored artifacts.
- Reuse the strong ideas from the researched repositories without importing their runtime, destructive sync, unpinned network, or stale product risk.

## Decision

Build a project-local Codex Vibe Workflow with one primary skill named codex-vibe and three routes:

- Quick: brief → plan → build → review.
- Standard: brief → research → PRD → plan → build → review.
- Formal: brief → research → PRD → TechDesign/spec → plan → build → review → converge.

The workflow stores each request as a bundle under docs/workflows/<workflow-id>/ with Markdown artifacts and a small JSON manifest. A Python standard-library CLI provides init, new, status, next, and validate operations. The CLI is a structural aid, not a replacement for tests, code review, or human judgment.

The workflow remains compatible with Spec Kit, Superpowers, Agent Skills, and other installed skills. Compatibility means a selected workflow may use a supporting skill; it does not mean that multiple lifecycle orchestrators run automatically in one task.

## Alternatives Considered

### Install all researched repositories

Rejected. The repositories span catalogs, prompt templates, Claude-specific settings, MCP services, orchestrators, and sandbox runners. Installing all of them increases instruction conflicts, network/package supply-chain exposure, credential surface, and maintenance burden.

### Use Spec Kit for every task

Rejected as the universal default. Spec Kit is appropriate for formal specification and traceability, but a one-file bug fix should not require a complete formal spec lifecycle.

### Use KhazP's workflow unchanged

Rejected as the complete solution. It is the strongest direct fit for Codex, but the lab needs deterministic route skipping, machine-readable status, safe initialization, and project-specific governance.

### Use Vibe Kanban or VibeKit as execution layer

Rejected for the default. Vibe Kanban is sunsetting. VibeKit has a broad sandbox/credential/logging surface, fail-open direct fallback, and stale package signals. Their useful concepts are captured as worktree, review, approval, and isolation guidance rather than installed runtime dependencies.

### Build a large custom framework with external dependencies

Rejected. A large framework would recreate the complexity we are trying to remove. The first version uses Markdown, JSON, Python standard library, and Codex skill instructions only.

## Consequences

### Positive

- One clear entry point for most tasks.
- Less context switching and fewer duplicate lifecycle gates.
- Quick path for small changes and formal path for high-risk work.
- Traceable artifacts survive conversation compaction and future sessions.
- No new package or network dependency.
- Existing Codex skills remain available as focused support.

### Negative

- The workflow engine itself requires maintenance.
- The validator can check structure but cannot prove semantic correctness.
- Users must keep artifact status current.
- The first version intentionally avoids a graphical Kanban/UI layer.

### Operational rules

- Never overwrite AGENTS.md or authored workflow artifacts by default.
- Require explicit approval for secrets, auth, schema/migration, infrastructure, dependency, external integration, destructive, or production changes.
- Treat external research and generated instructions as untrusted until verified.
- Keep context selective: load the relevant spec and source files, not the whole repository.
- Run tests and project-specific quality checks after every meaningful increment.
