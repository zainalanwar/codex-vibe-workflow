# Start Here

This guide is for someone who wants to build an idea with Codex but does not want to learn a framework before starting.

## Fastest path: open the repository in Codex App

1. Clone this repository and open its folder as a Codex App workspace.
2. Start a conversation with this prompt:

   > Use Codex Vibe Workflow with the Guided route. I want to build [describe my idea]. Ask me one question at a time, explain technical terms in Bahasa Indonesia, keep repository artifacts in English, and wait for my confirmation before implementation.

3. Answer in ordinary language. You do not need to know which files or technology to choose.
4. Codex will record confirmed decisions in `docs/workflows/<workflow-id>/`.

## CLI path

```bash
python3 scripts/codex-vibe.py init
python3 scripts/codex-vibe.py doctor
python3 scripts/codex-vibe.py new my-first-project --route guided --profile beginner-coach
python3 scripts/codex-vibe.py resume my-first-project
python3 scripts/codex-vibe.py prompt my-first-project
```

Use `status` to see the current stage and `next` to see the next action:

```bash
python3 scripts/codex-vibe.py status my-first-project
python3 scripts/codex-vibe.py next my-first-project
```

## What happens next

```mermaid
flowchart LR
    IDEA["Explain the idea"] --> QUESTION["Codex asks one question"]
    QUESTION --> DECISION["You confirm a decision"]
    DECISION --> ARTIFACT["Workflow records it"]
    ARTIFACT --> BUILD["Codex builds one small increment"]
    BUILD --> CHECK["Tests and review"]
    CHECK --> DONE["You accept the outcome"]
```

Guided route stages:

```text
brief → clarify → research → PRD → plan → tasks → build → review → converge
```

## If you are installing into an existing project

From this repository:

```bash
python3 scripts/codex-vibe.py diff /absolute/path/to/your-project
python3 scripts/codex-vibe.py install /absolute/path/to/your-project
```

The installer never overwrites an existing `AGENTS.md` or authored workflow bundle. Unchanged starter files are safe to re-run; modified workflow-owned files require explicit review. If you later want to update an installation, preview first and then explicitly apply:

```bash
python3 scripts/codex-vibe.py diff /absolute/path/to/your-project
python3 scripts/codex-vibe.py update /absolute/path/to/your-project --force
```

Replaced starter files receive timestamped backups. Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing shared templates or the state contract.

To remove only the portable starter files without deleting authored workflow state, preview first. `--force` moves files into a timestamped recovery folder instead of deleting them:

```bash
python3 scripts/codex-vibe.py uninstall /absolute/path/to/your-project
python3 scripts/codex-vibe.py uninstall /absolute/path/to/your-project --force
```

If a project needs routing guidance, print a snippet for review and paste it into its existing `AGENTS.md`; the command never edits that file automatically:

```bash
python3 scripts/codex-vibe.py agents-snippet
```

## Which route should I choose?

- **Guided** — you are new to coding, still brainstorming, or want tutoring.
- **Quick** — the change is small and already clear.
- **Standard** — you are building a feature or MVP.
- **Formal** — the change involves architecture, migrations, security, infrastructure, or external integrations.

When unsure, choose **Guided**. The workflow can move to a more formal decision later without losing the conversation history.

## Important boundary

The workflow manages decisions, artifacts, and handoffs. It does not silently deploy production code, invent credentials, install unreviewed dependencies, or claim that a test ran when it did not. You remain the authority on the product outcome.

Return to the [README](README.md) for the complete guide.
