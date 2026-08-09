# ADR-003: Use English-First Repository Artifacts with User-Language Conversation

## Status

Accepted

## Date

2026-08-09

## Context

The workflow is intended for repositories that may be published on GitHub and reviewed by an international audience. The primary user may still be more comfortable communicating with Codex in Bahasa Indonesia. A single-language policy would either make the repository harder for external contributors to read or force the user to reason about product decisions in a less comfortable language.

The workflow also contains canonical headings, source paths, commands, API fields, error output, and code identifiers that must remain stable for validators and tooling. Translating those values would create ambiguity or break execution.

## Decision

Use English as the default language for repository-facing artifacts:

- brief, clarify decisions, research summaries, PRD, TechDesign/spec, plan, tasks, build, review, converge, and new project documentation are written in concise English;
- canonical structural headings remain English, with optional bilingual text after the English prefix;
- code identifiers, file paths, commands, API fields, environment variables, errors, URLs, and quotations are preserved;
- the Codex conversation follows the user's language preference;
- Guided mode asks and explains in the user's language, then records the normalized decision in English and explains that decision back before confirmation;
- product UI copy follows the product's target audience and localization policy, not this workflow policy automatically.

## Alternatives Considered

### Indonesian-only artifacts

Rejected for an international public repository. It would make review, contribution, issue triage, and maintenance harder for people who do not speak Indonesian.

### English-only conversation and artifacts

Rejected for Guided mode. It would add unnecessary cognitive load for a beginner who can make better product decisions in Bahasa Indonesia.

### Translate every technical value

Rejected. Translating paths, commands, identifiers, API fields, errors, or source quotes can break tooling and obscure the exact evidence needed to reproduce a result.

### Maintain two complete copies of every artifact

Rejected for the default. Duplicated documents drift. Use English as the canonical repository artifact and provide Indonesian explanations in the conversation; add a localized document only when the product or team explicitly needs it.

## Consequences

### Positive

- International contributors can read the canonical project record.
- The primary user can reason and approve in Bahasa Indonesia.
- Tooling, validators, and commands retain stable English identifiers.
- There is one canonical artifact rather than two drifting translations.

### Negative

- Guided mode must normalize Indonesian answers into concise English decisions.
- Some nuance may need the original wording to be preserved alongside the English decision.
- Existing historical documents are not automatically translated.

## Operational Rules

- Follow an explicit application-level documentation or localization policy when it exists.
- Label any preserved original-language wording clearly.
- Keep source evidence in its original language and summarize its implication in English.
- Do not rewrite historical artifacts as part of unrelated feature work.
