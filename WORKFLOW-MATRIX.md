# Workflow Matrix

The local default is Codex Vibe Workflow. Other workflows remain installed as explicit alternatives or focused support; they are not chained automatically.

| Layer | Installed as | Entry point | Role |
|---|---|---|---|
| Codex Vibe Workflow | Project-local skill + standard-library CLI | codex-vibe; scripts/codex-vibe.py | Default route selection, capability profile, artifact state, context packets, incremental build, review |
| GitHub Spec Kit | Project-local Codex skills | speckit-* | Explicit formal specification, plan, tasks, implement, converge |
| Superpowers | Codex plugin | superpowers | Explicit interactive brainstorming, TDD, review, branch completion |
| Agent Skills | Codex plugin | agent-skills or named skill | Focused production engineering capabilities |
| Spec-Driven Develop | Codex plugin | spec-driven-develop | Explicit large migration/refactor and findings-first review |
| KhazP Vibe Coding Prompt Template | Six Codex skills | vibe-* | Supporting research, PRD, TechDesign, and build patterns |
| AI Dev Tasks | Local Codex skill | ai-dev-tasks | Supporting PRD to granular task breakdown |
| VibePrompt | Local Codex skill | vibeprompt | Supporting prompt/context library |
| Liatrio SDD | Local Codex skill | liatrio-sdd | Explicit SDD phase workflow |
| Juanklagos SDD | Local Codex skill | juanklagos-sdd | Explicit approval-gated SDD |
| EnzeD Vibe Coding | Local Codex skill | enzed-vibe-coding | Supporting memory-bank and plan-first patterns |
| Humanstack Template | Local Codex skill + reference clone | humanstack-template | Explicit Next.js + FastAPI + Supabase starter |
| Awesome Codex Skills | Selected local skills | matching skill name | Focused plan, migration, PR/CI, and web testing support |

## Route policy

- Quick tasks should not pay the cost of a formal specification.
- Guided is the beginner/two-way route: one question per turn, plain-language explanations, confirmed decisions, and user acceptance through final convergence.
- Public repository artifacts default to English; conversation may follow the user's language, with technical identifiers preserved.
- Standard feature work should produce research, requirements, a plan, and verification evidence.
- Formal/high-risk work may hand off to Spec Kit, but the handoff must be explicit and recorded in the workflow bundle.
- A task uses one primary lifecycle. Supporting skills must not create a second plan or state machine.
- Capability profiles (`beginner-coach`, `fast-iteration`, `balanced-builder`, `deep-review`, `no-tools`) adjust interaction and verification behavior without binding the workflow to a model name.
- `prompt` and `resume` are continuity helpers for Codex sessions; they do not create a second lifecycle.
