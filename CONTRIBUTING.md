# Contributing to Codex Vibe Workflow

Thank you for helping improve this Codex App workflow kit.

## Before you start

- Read [README.md](README.md), [AGENTS.md](AGENTS.md), and [docs/CODEX-VIBE-WORKFLOW.md](docs/CODEX-VIBE-WORKFLOW.md).
- Use one primary lifecycle for a change; do not chain multiple competing orchestrators.
- Keep repository-facing artifacts English-first. Conversation and explanations may follow the user's language.
- Do not commit secrets, private keys, personal filesystem paths, generated credentials, or proprietary project data.

## Development loop

1. Create a focused branch.
2. Update the relevant plan, task list, ADR, template, or test before broad implementation.
3. Keep changes small and reversible.
4. Run the checks below before opening a pull request.

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile scripts/codex-vibe.py
git diff --check
python3 scripts/codex-vibe.py version
python3 scripts/codex-vibe.py doctor
```

For workflow artifacts, also run `validate WORKFLOW_ID --strict` before completing a stage. Use `prompt` and `resume` to verify that a fresh Codex session can recover the intended context.

## Pull requests

Explain what changed, why it changed, how it was verified, and whether the change affects route selection, artifact contracts, safety gates, or public language policy. Include an ADR for a significant workflow or policy decision.

Please do not include real application credentials or data in examples, fixtures, screenshots, or workflow artifacts.
