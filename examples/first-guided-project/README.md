# First Guided Project

This example shows what a beginner-friendly workflow looks like when the idea is a small personal task board.

## Starting idea

> I want a simple page where I can write a task, mark it done, and keep the list after I refresh the page.

The user does not need to choose a framework or database first. Guided mode asks the questions that change the smallest useful solution.

## Example decisions

1. **Who is it for?** One person using one browser.
2. **What is the minimum useful outcome?** Add, complete, and remove a task.
3. **What does “keep the list” mean?** Save it in the browser on the same device.
4. **What is explicitly out of scope?** Accounts, sharing, notifications, and cloud sync.

## Resulting route

```text
brief → clarify → research → PRD → plan → tasks → build → review → converge
```

The normalized decisions would be recorded in `02-clarify.md`, and each later stage would refer back to them. The implementation can remain small because the conversation resolved the product boundary before code was changed.

## Recreate it

```bash
python3 scripts/codex-vibe.py init
python3 scripts/codex-vibe.py new task-board \
  --route guided \
  --profile beginner-coach \
  --title "Personal Task Board"
python3 scripts/codex-vibe.py prompt task-board
```

For the complete artifact contract, see [templates/codex-vibe](../../templates/codex-vibe/) and [START-HERE.md](../../START-HERE.md).
