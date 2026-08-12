# Codex Vibe Workflow

Codex Vibe Workflow is the lab's default way to move from an idea to verified implementation. It synthesizes:

- Context hierarchy and selective context loading from context engineering.
- Research → PRD → TechDesign → build from KhazP's workflow.
- Formal specification and traceability from Spec Kit.
- Brainstorming, TDD, review, and finishing discipline from Superpowers.
- Planning, incremental implementation, security, and quality gates from Agent Skills.
- A two-way Guided route with beginner coaching and persistent clarification decisions.

It deliberately does not import their unrelated runtime, MCP, marketplace, binary, or sandbox dependencies.

## State model

Each request is a bundle:

    docs/workflows/<workflow-id>/
      manifest.json
      01-brief.md
      02-clarify.md
      02-research.md
      03-prd.md
      04-tech-design.md
      05-spec.md
      06-plan.md
      07-tasks.md
      08-build.md
      09-review.md
      10-converge.md

Only the stages required by the selected route are created. The manifest records the current stage and each artifact status. A new session can resume with status and next instead of reconstructing decisions from conversation history.

The numeric prefixes identify artifact families, not a global filename sequence; the Guided route keeps `02-clarify.md` and `02-research.md` as distinct stage files.

The initializer also creates `docs/PROJECT-MAP.md`. Keep that map concise: it points Codex to the project's rules, relevant source areas, established patterns, and verification commands so each task loads a focused context set instead of the entire repository.

Repository language policy is documented in `docs/LANGUAGE-POLICY.md`: conversation follows the user's preference, while repository-facing artifacts default to English for international collaboration.

Start with [START-HERE.md](../START-HERE.md) if this is your first project. The `doctor` command checks the local installation, while `prompt` and `resume` create a focused handoff for a new Codex session.

Capability profiles are behavioral contracts rather than model names. Choose `beginner-coach`, `fast-iteration`, `balanced-builder`, `deep-review`, or `no-tools` according to the interaction and verification depth you need. See [CAPABILITIES.md](CAPABILITIES.md).

## Portable installation

From the lab root, install the engine, templates, local skill, and guide into an application repository:

    python3 scripts/codex-vibe.py install /absolute/path/to/project

The installer preflights every destination before copying. Unchanged files are idempotent; modified workflow-owned files require explicit force. Existing authored files, especially AGENTS.md and workflow bundles, are never overwritten by default.

Preview and update an existing installation explicitly:

    python3 scripts/codex-vibe.py diff /absolute/path/to/project
    python3 scripts/codex-vibe.py update /absolute/path/to/project --force

Replaced files receive timestamped backups. Symlinked destinations are rejected so an update cannot escape the target directory.

Use `uninstall` only when the starter itself should be removed. It previews first and, with `--force`, moves matching or modified starter files into `.codex-vibe/removed/<timestamp>/`; it does not delete authored workflow bundles or `AGENTS.md`. Use `agents-snippet` to generate routing text for manual review.

## Stage economics

### Quick route

Use when the change is bounded and low risk. It removes research and PRD overhead while retaining a brief, explicit plan, task checklist, build evidence, and review.

### Guided route

Use when the user is new to coding, wants tutoring, or prefers a two-way conversation. Guided adds a `clarify` stage and a final `converge` stage:

    brief → clarify → research → PRD → plan → tasks → build → review → converge

The conversation contract is:

- Ask one high-impact question at a time.
- Explain why the question matters in the user's language.
- Record the question, answer, decision, and beginner glossary term in `02-clarify.md`.
- Reflect the answer and wait for confirmation before the next decision.
- Show intended file changes and verification steps before editing.
- After every build increment, explain the check result and request user acceptance of the behavior.
- Complete convergence only after the user confirms the outcome or accepts a clear follow-up.

Guided reduces cognitive load, not safety. The same approval gates apply to secrets, authentication, schema/migrations, infrastructure, dependencies, external integrations, destructive actions, and production changes.

For an Indonesian-speaking beginner, Guided explanations can remain in Indonesian while `02-clarify.md` stores the normalized decision in English. This keeps the user comfortable and the public artifact accessible to international contributors.

### Standard route

Use for normal feature/MVP work. Research is required only for questions that can change the direction; the PRD defines user value and acceptance criteria; implementation starts only after a plan/tasks handoff.

### Formal route

Use for high-risk or architecture-changing work. TechDesign or an explicit Spec Kit handoff records interfaces, data flow, failure modes, security, observability, rollback, and alternatives. Convergence closes findings before merge/release.

## Efficiency rules

- Do not ask the agent to read the entire repository. Load the relevant rule file, spec section, source/tests, and one established pattern.
- In Guided mode, ask one decision question per turn and store the answer in the active bundle.
- Do not write a PRD for a one-line fix; use Quick.
- Do not start implementation while requirements or high-risk decisions remain ambiguous.
- Do not create more than one competing plan for the same task.
- Keep normal tasks small enough for one focused session and roughly five files or fewer.
- Record decisions once in the bundle and link to them; do not repeat the same context in every prompt.
- Keep `docs/PROJECT-MAP.md` current when paths, ownership, or verification commands change.
- Run the focused check after each increment instead of waiting until the end.
- Use `python3 scripts/codex-vibe.py prompt WORKFLOW_ID` to generate a bounded Codex context packet instead of pasting the entire repository.
- Use `python3 scripts/codex-vibe.py validate WORKFLOW_ID --strict` before completing a stage; strict validation rejects unresolved template prompts and empty evidence sections.
- Use `python3 scripts/codex-vibe.py status WORKFLOW_ID --json` or `resume WORKFLOW_ID --json` when another tool needs deterministic state.

## Safety gates

Approval is required before secrets, auth, schema/migrations, infrastructure, dependencies, external integrations, destructive operations, production changes, merge, release, or public communication. A sandbox, redaction proxy, MCP, or agent permission mode does not remove this requirement.
