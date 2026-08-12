# Example Artifact Output

This is a compact illustration of the decisions a Guided conversation records. It is intentionally not a fake claim that an application was built; the build and review evidence must come from the actual project.

## `01-brief.md`

```markdown
## User Outcome

A single user can add, complete, remove, and refresh a short personal task list.

## Scope

### In scope

- One browser user.
- Add, complete, remove, and persist tasks locally.

### Affected areas

- A small page and browser-local persistence.

## Non-Goals

- Accounts, sharing, notifications, cloud sync, and multi-device access.
```

## `02-clarify.md`

```markdown
### Question 1

- Question: Should the first version support multiple users or one person on one device?
- Why it matters: User accounts and cloud storage add authentication and data-security work.
- Answer (original wording, if nuance matters): Just me, on my own browser.
- Decision (normalized English): The MVP is single-user and local-first.
- Status: confirmed
```

## `03-prd.md`

```markdown
## Acceptance Criteria

- [x] A user can add a non-empty task.
- [x] A user can mark a task complete and see the state after refresh.
- [x] A user can remove a task.
```

## Handoff rule

The next stage is not “write everything.” It is the smallest verified slice that satisfies the confirmed acceptance criteria. If a new request changes the boundary, return to clarification and record the decision rather than silently expanding the build.
