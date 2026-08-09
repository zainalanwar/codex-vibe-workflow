# Repository Language Policy

This repository is intended for an international GitHub audience. Codex may converse with the user in any preferred language, but repository-facing workflow artifacts are English-first unless the project explicitly declares another convention.

## Defaults

| Surface | Default | Rule |
|---|---|---|
| Codex conversation | User preference | Explain and ask questions in the user's language. |
| Workflow artifacts | English | Write briefs, clarification decisions, research summaries, PRDs, plans, tasks, build logs, reviews, and convergence notes in English. |
| Structural headings | Canonical English | Keep validator-recognized headings; bilingual headings may append a translation after the English prefix. |
| Code identifiers | Preserve | Do not translate file paths, functions, classes, variables, API fields, routes, or environment variables. |
| Commands and errors | Preserve + explain | Keep the exact command or error, then explain it in the user's language. |
| Source links and quotations | Original | Keep URLs and short quotations in their source language; summarize the implication in English. |
| Product UI copy | Product decision | Choose the language based on the application's target users, not the workflow language alone. |

## Guided route

The Guided route separates conversation language from artifact language:

1. Ask one question and explain why it matters in the user's language.
2. Reflect the answer back for confirmation.
3. Record the normalized decision in concise English in `02-clarify.md`.
4. Preserve the original user wording only when it carries important nuance; label it clearly.
5. Explain the English artifact back to the user in their preferred language before requesting the next confirmation.

This lets a non-English-speaking user make informed decisions while keeping the repository readable for international contributors.

## Project overrides

An application's existing documentation or localization policy takes precedence when it is explicit and intentional. Record that override in `AGENTS.md` or the active workflow bundle. Do not rewrite historical documents automatically; migrate them in a separate, reviewed task if needed.
