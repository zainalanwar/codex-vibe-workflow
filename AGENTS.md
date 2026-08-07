# Codex Workflow Routing

This folder is a workflow laboratory, not an application. Before making changes, ask which workflow the user wants when the request does not name one.

## Routing rules

1. Select exactly one primary lifecycle orchestrator for a task:
   - Spec Kit for formal specification artifacts.
   - Superpowers for interactive brainstorming, planning, TDD, review, and branch completion.
   - Agent Skills for the `spec → plan → build → test → review → ship` lifecycle.
   - Spec-Driven Develop for architecture-first migrations, rewrites, and large refactors.
   - Liatrio or Juanklagos SDD when the user explicitly requests that SDD variant.
   - KhazP, AI Dev Tasks, VibePrompt, or EnzeD when the user explicitly names that prompt/template workflow.

2. Use Awesome Codex Skills only as focused supporting skills, such as `create-plan`, `codebase-migrate`, `pr-review-ci-fix`, or `webapp-testing`.

3. Do not combine multiple lifecycle gates in a single task. If one workflow is selected, treat the others as reference material unless the user explicitly asks for a comparison.

4. Do not run source-repository scripts, install dependencies, or copy a project template into this lab without an explicit request. The lab is for workflow validation only.

5. Keep generated experiments under `experiments/` and do not modify sibling repositories.

