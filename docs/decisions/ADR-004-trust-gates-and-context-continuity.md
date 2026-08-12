# ADR-004: Evidence-Gated Completion and Context Continuity

## Status

Accepted

## Date

2026-08-12

## Context

The original workflow validated headings and metadata, but a stage could still be marked complete while its sections contained untouched instructional prompts. A new Codex session also had to reconstruct the active context from chat history.

## Decision

Keep structural validation available for drafts, but make `complete` apply a strict content gate to the current stage. Strict validation rejects unresolved tokens, empty evidence sections, missing sources where research is required, and missing decisions or acceptance checks where the stage contract requires them.

Add `prompt` and `resume` commands that emit a bounded context packet containing the route, capability profile, current stage, files to read, operating contract, and next action. Add transition history to each manifest so state changes are auditable.

## Alternatives considered

### Require every artifact to be complete immediately

Rejected. Beginners need to draft and save incomplete work while exploring an idea.

### Keep completion as a manual convention

Rejected. A convention without a guard allows an empty artifact to be reported as finished.

### Include the entire repository in every context packet

Rejected. It increases noise and context cost, and conflicts with selective context loading.

## Consequences

- Draft workflows remain easy to create and edit.
- Completion errors are more actionable because they identify the missing evidence.
- New sessions can resume without replaying the full conversation.
- Existing schema v1 manifests are normalized without dropping authored keys; the next state-changing operation persists the upgrade.
- The strict gate is intentionally structural/evidence-oriented, not a replacement for project-specific tests or human acceptance.
