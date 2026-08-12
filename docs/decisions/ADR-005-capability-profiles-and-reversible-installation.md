# ADR-005: Behavioral Profiles and Reversible Workflow Distribution

## Status

Accepted

## Date

2026-08-12

## Context

Users work with different model strengths, tool availability, and experience levels. Binding route behavior to unstable model names would make the workflow brittle. Installing or updating the starter also needs to respect authored project rules and make recovery possible.

## Decision

Represent interaction behavior with capability profiles: `beginner-coach`, `fast-iteration`, `balanced-builder`, `deep-review`, and `no-tools`. Profiles are selected independently from Quick, Guided, Standard, and Formal routes and can be set per project or per workflow.

Make installer changes explicit and previewable. `diff` is read-only, `update --force` replaces only workflow-owned files after review and creates timestamped backups, and `uninstall --force` moves starter files to a timestamped recovery folder rather than deleting them. Symlinked targets and destinations are rejected.

## Alternatives considered

### Map every model name to a hard-coded route

Rejected. Model names and capabilities change, and route risk should be determined by the task.

### Overwrite all starter files on every update

Rejected. Team-authored changes and local rules must not be silently lost.

### Delete files during uninstall

Rejected. A reversible move preserves recovery and makes a destructive operation inspectable.

## Consequences

- The same workflow can be used with different GPT models or manual tool availability.
- Beginners receive a stronger explanation and confirmation contract without a separate lifecycle.
- Installation is safer for existing repositories but requires an explicit force flag for modified files.
- Recovery folders can accumulate and should be reviewed by repository owners as part of normal maintenance.
