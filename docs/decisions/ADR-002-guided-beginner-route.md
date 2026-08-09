# ADR-002: Add a Guided Two-Way Beginner Route

## Status

Accepted

## Date

2026-08-09

## Context

The original Codex Vibe Workflow has Quick, Standard, and Formal routes. Those routes are efficient for users who can already express a software requirement and understand an engineering handoff. A user with no coding background may still need a different interaction style: one question at a time, explanations of unfamiliar terms, confirmation of decisions, and repeated help through the final review.

The workflow must support that user without creating a separate lifecycle or weakening the existing safety gates. Conversation history alone is not reliable enough to preserve decisions across sessions, so the route needs a persistent clarification artifact.

## Decision

Add a `guided` route as the beginner and two-way conversation route:

    brief → clarify → research → PRD → plan → tasks → build → review → converge

The `clarify` artifact records:

- one high-impact question at a time;
- why the question matters in plain language;
- the user's answer and the resulting decision;
- a beginner glossary;
- readiness and confirmation before the next handoff.

The `codex-vibe` skill must use the user's language, explain terms when they first matter, show proposed file changes before editing, run and explain checks after each increment, and wait for user acceptance before final convergence.

## Alternatives Considered

### Add a separate beginner workflow

Rejected. A second lifecycle would recreate the duplication and context switching that the single-orchestrator design was intended to remove.

### Ask all clarification questions in one form

Rejected. A large questionnaire increases cognitive load for a beginner and makes it harder to discover which answer actually changes the design.

### Skip technical artifacts for beginners

Rejected. Beginners still need traceable requirements, decisions, tasks, tests, and review; the route explains those artifacts instead of removing them.

### Make Guided the universal default

Rejected for now. Existing users may prefer the faster Standard route. The skill detects an explicit beginner or tutoring request, while configuration exposes `beginner_route: guided` for easy activation.

## Consequences

### Positive

- A beginner can work through an idea using ordinary language.
- Clarifications survive context compaction and session changes.
- The user remains the authority on product behavior and acceptance.
- Safety and verification gates remain identical to the other routes.

### Negative

- Guided work takes more conversational turns than Standard.
- The clarification artifact requires maintenance as answers change.
- The skill must balance helpful explanations with context limits.

## Operational Rules

- Ask one high-impact question per turn; do not ask low-value questions just to fill the artifact.
- Do not begin implementation before scope and plan confirmation.
- Ask explicit approval for secrets, auth, schema/migrations, dependencies, infrastructure, external integrations, destructive operations, and production changes.
- Do not mark the workflow converged until the user confirms the outcome or accepts a documented follow-up.
