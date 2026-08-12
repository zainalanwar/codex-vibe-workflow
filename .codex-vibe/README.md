# Codex Vibe Workflow State

This directory stores workflow configuration only. Request artifacts live under docs/workflows/<workflow-id>/.

The default route is standard. For a user who wants two-way beginner guidance, use the guided route; it asks one question at a time, records confirmed decisions, and waits for confirmation before implementation.

The default capability profile is `balanced-builder`. Use `beginner-coach` for tutoring, `fast-iteration` for small low-risk changes, `deep-review` for high-impact work, and `no-tools` when execution must remain manual. See docs/CAPABILITIES.md.

Repository artifacts default to English for international collaboration, while Codex conversation follows the user's language preference. See docs/LANGUAGE-POLICY.md for the rules.

The initializer never overwrites AGENTS.md or existing workflow bundles unless an explicit backup/force action is requested.

Use `python3 scripts/codex-vibe.py doctor` to check the installation. Use `resume` and `prompt` to continue a workflow in a new Codex session without reconstructing context from chat history. Use `validate --strict` before completing a stage; it requires meaningful evidence rather than untouched template prompts.
