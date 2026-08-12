# Codex Vibe Workflow

<p align="center">
  <strong>Turn an unfinished idea into a verified, shippable increment.</strong><br>
  A Skill-first workflow kit for Codex App—designed for clear decisions, focused context, and safe progress.
</p>

<p align="center">
  <a href="https://github.com/zainalanwar/codex-vibe-workflow/actions/workflows/ci.yml"><img src="https://github.com/zainalanwar/codex-vibe-workflow/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/zainalanwar/codex-vibe-workflow/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea44f?style=flat-square" alt="MIT License"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.9%E2%80%933.12-3776ab?style=flat-square&logo=python&logoColor=white" alt="Python 3.9 through 3.12"></a>
  <a href="https://github.com/zainalanwar/codex-vibe-workflow/releases"><img src="https://img.shields.io/badge/release-0.2.0-8250df?style=flat-square" alt="Release 0.2.0"></a>
  <a href="https://github.com/zainalanwar/codex-vibe-workflow/stargazers"><img src="https://img.shields.io/github/stars/zainalanwar/codex-vibe-workflow?style=flat-square" alt="GitHub stars"></a>
</p>

> New to coding? Start with **Guided**. Codex asks one useful question at a time, explains the terminology, records the decision, and waits for your confirmation before moving forward.

## Why this exists

Vibe coding is fast when the idea is small and obvious. It becomes fragile when the task grows: decisions disappear into chat, context becomes noisy, and implementation starts before the problem is understood.

Codex Vibe Workflow adds a lightweight operating system for that moment. It keeps the conversation human, turns decisions into durable Markdown artifacts, and makes every stage verifiable without forcing every project through a heavyweight specification process.

You bring the idea. The workflow helps you keep the thread from idea to review.

## See the workflow

```mermaid
flowchart LR
    IDEA["Your idea"] --> CHOOSE{"Choose the smallest safe route"}

    CHOOSE --> QUICK["Quick<br/>small fix"]
    CHOOSE --> GUIDED["Guided<br/>beginner + brainstorming"]
    CHOOSE --> STANDARD["Standard<br/>feature or MVP"]
    CHOOSE --> FORMAL["Formal<br/>architecture or risk"]

    QUICK --> QPATH["Brief → Plan → Tasks"]
    GUIDED --> GPATH["Brief → Clarify → Research → PRD"]
    STANDARD --> SPATH["Brief → Research → PRD → Plan"]
    FORMAL --> FPATH["Brief → Research → PRD → TechDesign / Spec"]

    QPATH --> BUILD["Build in small increments"]
    GPATH --> BUILD
    SPATH --> BUILD
    FPATH --> BUILD

    BUILD --> REVIEW["Review, test, and verify"]
    REVIEW --> OUTCOME["A traceable, shippable outcome"]
```

The same state machine is available through the Codex skill and the dependency-free CLI. The CLI manages workflow metadata and Markdown state; it never edits application source files for you.

## What you get

| You bring | The workflow provides | You keep |
| --- | --- | --- |
| An idea, request, or problem | A route matched to the risk and clarity of the task | Authority over product decisions |
| Natural-language answers | Briefs, decisions, research, PRD, plan, tasks, build, and review artifacts | A resumable project history |
| A Codex App workspace | Focused context and explicit handoffs between stages | A clean conversation instead of a prompt pile |
| Beginner questions | Plain-language explanations and one-question-at-a-time guidance | Confidence without needing coding vocabulary |

## Choose your route

| Route | Best for | Lifecycle |
| --- | --- | --- |
| **Guided** ⭐ | Beginners, brainstorming, tutoring, or two-way discovery | `brief → clarify → research → PRD → plan → tasks → build → review → converge` |
| **Quick** | A bounded bug fix, small documentation change, or tiny configuration adjustment | `brief → plan → tasks → build → review` |
| **Standard** | Features, MVPs, and cross-file user flows | `brief → research → PRD → plan → tasks → build → review` |
| **Formal** | Architecture, migrations, security, schema, infrastructure, or external integrations | `brief → research → PRD → TechDesign/spec → plan → tasks → build → review → converge` |

Guided is the recommended starting point when you do not have a coding background. It does not remove engineering discipline; it lowers the language barrier while keeping confirmation and safety gates intact.

## A beginner-friendly conversation loop

```mermaid
flowchart TD
    ASK["Codex asks one high-impact question"] --> EXPLAIN["Codex explains why it matters"]
    EXPLAIN --> ANSWER["You answer in ordinary language"]
    ANSWER --> RECORD["Decision is recorded in 02-clarify.md"]
    RECORD --> CONFIRM["Codex reflects it back for confirmation"]
    CONFIRM --> NEXT["Move to the next decision or stage"]
    NEXT --> ASK
```

In Guided mode, you can speak Bahasa Indonesia while repository-facing artifacts remain English-first for international contributors. Technical identifiers, paths, commands, errors, URLs, and source quotations are preserved exactly.

## Capability profiles

Profiles describe how Codex should behave; they are intentionally independent from model names:

- `beginner-coach` — one question at a time, plain-language explanations, and high confirmation discipline.
- `fast-iteration` — concise context and focused checks for low-risk work.
- `balanced-builder` — the default balance for features and MVPs.
- `deep-review` — deeper evidence and risk analysis for high-impact changes.
- `no-tools` — artifact and manual-instruction mode without claiming execution.

Choose one when creating a workflow:

```bash
python3 scripts/codex-vibe.py new my-first-project \
  --route guided \
  --profile beginner-coach \
  --title "My First Project"
```

See [docs/CAPABILITIES.md](docs/CAPABILITIES.md) for the compatibility contract.

## Quick start

### 1. Clone the workflow kit

```bash
git clone https://github.com/zainalanwar/codex-vibe-workflow.git
cd codex-vibe-workflow
```

Open the cloned folder as a workspace in Codex App. The primary skill is available at `.agents/skills/codex-vibe/SKILL.md`.

### 2. Start a project

For a beginner-friendly first project:

```bash
python3 scripts/codex-vibe.py init
python3 scripts/codex-vibe.py new my-first-project \
  --route guided \
  --title "My First Project"
```

For a feature where the scope is already clear:

```bash
python3 scripts/codex-vibe.py new checkout-flow \
  --route standard \
  --title "Add checkout flow"
```

Inspect the current handoff at any time:

```bash
python3 scripts/codex-vibe.py status my-first-project
python3 scripts/codex-vibe.py next my-first-project
python3 scripts/codex-vibe.py validate my-first-project
```

### 3. Install it into another project

From this repository, copy the portable starter into an existing application repository:

```bash
python3 scripts/codex-vibe.py install /absolute/path/to/your-project
```

The installer performs a conflict preflight, preserves an authored `AGENTS.md`, and is idempotent for unchanged starter files. Modified workflow-owned files require explicit `--force` after review; replacements receive timestamped backups.

Check an installation and continue from a fresh Codex session:

```bash
python3 scripts/codex-vibe.py doctor
python3 scripts/codex-vibe.py resume my-first-project
python3 scripts/codex-vibe.py prompt my-first-project
```

`validate` checks structure. `validate --strict` also rejects unresolved template prompts and empty evidence sections; `complete` always uses this strict gate for the current stage.

## Try it in Codex

Paste this as your first request:

> Use Codex Vibe Workflow with the Guided route. I want to build [describe your idea]. Ask me one question at a time, explain technical terms in Bahasa Indonesia, keep repository artifacts in English, and wait for my confirmation before implementation.

The workflow will help you move through:

1. **Brief** — what outcome matters and what is out of scope.
2. **Clarify** — one decision at a time, with a persistent decision log.
3. **Research** — only evidence that can change the decision.
4. **PRD and plan** — user value, acceptance criteria, and small vertical slices.
5. **Build** — one increment, one focused check, then the next increment.
6. **Review and converge** — tests, safety checks, user acceptance, and documented follow-up.

## Why it is trustworthy

- **Traceable:** decisions and evidence live in Markdown artifacts instead of disappearing into chat history.
- **Focused:** the project map and stage handoffs keep context selective rather than dumping the whole repository into every prompt.
- **Incremental:** implementation is split into small slices with verification after each slice.
- **Safe by default:** the workflow asks before secrets, authentication, dependencies, migrations, infrastructure, destructive actions, and production changes.
- **Composable:** Spec Kit, Superpowers, Agent Skills, and other ecosystems remain available as explicit, narrow supporting choices—not competing lifecycles silently chained together.
- **Portable:** the core CLI uses only the Python 3 standard library; no runtime package installation is required.
- **International-ready:** conversation language follows the user, while public repository artifacts default to English.

## Proof in the repository

The public release is continuously checked with:

- 18 unit tests for route creation, strict validation, guided clarification, installer updates/uninstall, state migration, context packets, and safety guards.
- Python compilation checks for `scripts/codex-vibe.py`.
- Whitespace and public-content checks.
- GitHub Actions on Python 3.9, 3.11, and 3.12.

See the latest [successful CI run](https://github.com/zainalanwar/codex-vibe-workflow/actions) for the current verification result.

## Project map

```text
codex-vibe-workflow/
├── .agents/skills/codex-vibe/   # Primary Codex App skill
├── .codex-vibe/                 # Workflow state and configuration
├── .specify/                    # Explicit Spec Kit integration
├── docs/                        # Workflow guide, decisions, and project map
├── scripts/codex-vibe.py        # Dependency-free state manager
├── templates/codex-vibe/        # Portable stage templates
└── tests/                       # CLI and workflow contract tests
```

Read [WORKFLOW-MATRIX.md](WORKFLOW-MATRIX.md) to see how this workflow relates to the researched repositories and supporting skills.

New users can follow [START-HERE.md](START-HERE.md). The worked [first Guided project](examples/first-guided-project/) shows how ordinary-language decisions become durable workflow artifacts. Supported runtime and migration behavior are documented in [COMPATIBILITY.md](docs/COMPATIBILITY.md).

## Safety boundaries

This is a workflow kit, not an autonomous deployment system. It does not:

- execute the researched repositories;
- silently install dependencies;
- overwrite an existing `AGENTS.md` or authored workflow bundle;
- change application source files just because a stage is complete;
- bypass approval for credentials, production changes, migrations, or destructive operations.

The validator is a structural guard, not a replacement for project-specific tests, code review, security review, or human judgment.

Use `diff` before installing an update. `update --force` is the explicit mutation path and creates timestamped backups for replaced starter files. Symlinked destinations are rejected. Schema v1 state is migrated without dropping custom keys, and JSON output is available for automation.

The reversible `uninstall --force` path moves only portable starter files to `.codex-vibe/removed/<timestamp>/`; it does not delete authored workflow bundles or `AGENTS.md`. Use `agents-snippet` when a project needs a routing block for manual review.

## Contributing

Issues and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md), review [SECURITY.md](SECURITY.md) for sensitive reports, and check [CHANGELOG.md](CHANGELOG.md) for release history.

## License

Distributed under the [MIT License](LICENSE).
