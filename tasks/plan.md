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

## Change Plan: End-to-End Improvement Release

### Overview

Implement the approved improvement roadmap as a compatibility-preserving release: remove beginner activation friction, make completion claims evidence-based, provide Codex context continuity, make installation/upgrades safer, and mature the public repository for contributors.

### Design Principles

1. Keep one primary lifecycle and make supporting capabilities explicit.
2. Preserve existing route names, artifact filenames, and schema version compatibility where possible.
3. Treat drafts and completed artifacts differently: drafts may be incomplete, completed stages require meaningful evidence.
4. Prefer dependency-free, deterministic tooling so the workflow remains portable in Codex App and CLI environments.
5. Make model behavior capability-aware without coupling the workflow to unstable model names.
6. Make every new command read-only unless its mutation is explicit and previewable.

### Ordered Slices

1. **Activation foundation:** add `START-HERE.md`, worked Guided example, `doctor`, clearer CLI help/errors, and a beginner onboarding prompt.
2. **Trust gates:** add strict content validation, per-stage completion gates, manifest/frontmatter consistency checks, transition history, and safe path handling.
3. **Codex continuity:** add `prompt`, `resume`, `--json` output, and capability profiles for beginner, fast, balanced, deep-review, and no-tools operation.
4. **Distribution lifecycle:** add workflow version metadata, schema migration support, `version`, `diff`, and `update` with preflight/backup behavior.
5. **Open-source maturity:** add examples, roadmap, compatibility guide, code of conduct, issue forms/templates, release metadata, expanded tests, documentation checks, and a tagged release.
6. **Final audit:** run local and remote checks, review the diff on correctness/readability/security/performance, and verify the public release.

### Acceptance Criteria

- A beginner can follow `START-HERE.md` and create a Guided workflow without knowing project internals.
- `validate` remains backward-compatible; `validate --strict` catches unresolved placeholders and empty required sections.
- `complete` refuses strict-gated stages until meaningful evidence exists, while preserving draft editing.
- Manifest transitions are recorded and status/frontmatter cannot silently diverge.
- `prompt` and `resume` produce a focused context packet in human-readable and JSON forms.
- `doctor` reports actionable environment and repository problems without changing files.
- Installer update/diff operations have conflict preflight and backup/rollback guidance.
- CI covers behavior, compile checks, documentation/path safety, and security patterns.
- Public docs explain supported Python versions, Codex App usage, CLI usage, capabilities, compatibility, and contribution paths.
- The public repository remains clean, the release tag points to a passing commit, and no credentials or local paths are published.

### Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Strict validation blocks existing drafts | Medium | Keep `validate` structural and make strict checks explicit; only completion uses strict gates. |
| Schema changes break initialized projects | High | Add a small migration path and preserve unknown config keys. |
| Installer update overwrites team-owned files | High | Preflight, preview, explicit force, timestamped backups, and never modify `AGENTS.md` automatically. |
| Capability profiles become model-specific | Medium | Use behavioral profiles, not model names; allow project override. |
| Documentation claims drift from implementation | Medium | Add command smoke tests and CI documentation checks. |

## Change Plan: Guided Beginner Route

### Overview

Add a Guided route for users who want a two-way conversation and beginner-friendly coaching from the initial idea through final review. Existing Quick, Standard, and Formal routes remain unchanged.

### Design Decisions

1. Name the new route `guided` and expose it through the same CLI and project-local skill.
2. Add a dedicated `clarify` artifact to persist one-question-at-a-time decisions, answers, plain-language explanations, and readiness confirmation.
3. Use the route `brief → clarify → research → PRD → plan → tasks → build → review → converge`.
4. Keep the dialogue contract in the skill: ask one high-impact question per turn, explain terms, show the next change before editing, and pause for user confirmation at every handoff.
5. Keep risk approval gates unchanged; beginner mode reduces cognitive load but never reduces safety.

### Ordered Slices

1. Route contract: update route/stage constants, templates, CLI next-stage guidance, and structural tests.
2. Beginner guidance: update skill, AGENTS routing, README, workflow guide, matrix, constitution, and config documentation.
3. Decision record: add ADR-002 and update task tracking.

### Acceptance Criteria

- `codex-vibe.py new ... --route guided` creates and validates the guided bundle.
- The guided manifest includes a `clarify` stage and ends at `converge`.
- The Guided `clarify` stage cannot be completed until readiness and user confirmation are explicitly recorded.
- Existing Quick, Standard, and Formal bundles validate unchanged.
- The skill explicitly enforces one-question-at-a-time dialogue, plain-language explanations, confirmation gates, and user acceptance testing.
- All tests and Python compilation checks pass.

## Change Plan: International Repository Language Policy

### Overview

The repository is intended for an international GitHub audience. Keep Codex conversation in the user's preferred language, but make repository-facing artifacts English-first so contributors and external reviewers can understand them without translation.

### Design Decisions

1. Set `repository_artifacts` to English and `conversation` to the user's language in project configuration.
2. Keep code identifiers, file paths, commands, API fields, errors, and source quotations unchanged.
3. In Guided mode, ask and explain questions in the user's language, then record the normalized decision in English in the repository artifact.
4. Add a portable language policy document and an ADR; do not translate existing code identifiers or source evidence.

### Acceptance Criteria

- Fresh initialization records the English-first language policy.
- The local skill explains the distinction between conversation language and repository artifact language.
- The portable installer copies the language policy guide.
- Existing route and Guided tests remain green.

## Change Plan: Public GitHub Release

### Overview

Publish the Codex App-native Skill-first Workflow Kit as a public repository named `codex-vibe-workflow`, while preserving the local project history and making the repository safe for international contributors.

### Release Scope

1. Sanitize local filesystem references from public docs.
2. Add permissive open-source metadata, contributor guidance, security policy, changelog, and CI checks.
3. Document clone/install usage from GitHub.
4. Run tests, compile checks, and a public-content scan before creating the public remote.
5. Create the public GitHub repository and push the current main branch.

### Assumption

Use the repository name `zainalanwar/codex-vibe-workflow` and an MIT license as the initial public-release default. The license can be changed in a later reviewed commit if the owner chooses another policy.

### Acceptance Criteria

- No absolute local path or credential appears in the public tree.
- README explains GitHub clone/install and Codex App skill usage.
- LICENSE, CONTRIBUTING, SECURITY, CHANGELOG, and CI are present.
- All tests and compile checks pass.
- The public GitHub repository is reachable at its canonical URL and the pushed default branch matches the local release commit.
