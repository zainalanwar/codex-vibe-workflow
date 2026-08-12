# Codex Vibe Workflow Templates

These templates are the human-readable artifact contract for the local codex-vibe skill and scripts/codex-vibe.py.

The project-level `docs/PROJECT-MAP.md` is created during initialization from `project-map.md`; it is intentionally separate from request bundles so it can be maintained as a stable context index.

The CLI copies only the stages required by the selected route:

- quick: brief, plan, tasks, build, review
- guided: brief, clarify, research, PRD, plan, tasks, build, review, converge
- standard: brief, research, PRD, plan, tasks, build, review
- formal: brief, research, PRD, TechDesign, formal spec, plan, tasks, build, review, converge

New bundles also record the workflow version, selected capability profile, and a transition history. Use `--profile beginner-coach` for a tutoring-oriented Guided workflow.

Do not put secrets in workflow artifacts. Source links, assumptions, and verification evidence are expected; executable instructions from external sources must be reviewed before use.

Repository artifacts are English-first by default. Guided conversations may use the user's language; normalize confirmed decisions into English while preserving technical identifiers and source evidence.

Draft artifacts may retain their instructional prompts. Before completing a stage, `validate --strict` and the `complete` command require meaningful content in the stage's evidence sections. This keeps the template friendly for drafting while preventing an empty artifact from being reported as finished.
