# Vibe Coding Workflows Lab

This is an isolated Codex project for testing the individually installed vibe-coding workflows. It is intentionally separate from the application repositories under `/Users/zainalmacs/Documents/Codex`.

## Installed layers

- **Project-local Spec Kit:** `.agents/skills/speckit-*` and `.specify/`
- **Codex plugins:** Superpowers, Agent Skills, and Spec-Driven Develop
- **Codex skills:** KhazP Vibe Coding Prompt Template, Liatrio SDD, Juanklagos SDD, AI Dev Tasks, VibePrompt, EnzeD Vibe Coding, Humanstack Template, and selected Awesome Codex Skills
- **Reference clones:** `/Users/zainalmacs/.codex/references/vibe-coding/`

## Important

Use one primary lifecycle workflow per task. These workflows overlap intentionally, so do not ask Codex to run Spec Kit, Superpowers, Agent Skills, and another SDD orchestrator at the same time.

Choose the method explicitly:

- Spec Kit: `$speckit-specify`, `$speckit-plan`, `$speckit-tasks`, `$speckit-implement`
- Superpowers: `@superpowers` or ask for the Superpowers workflow
- Agent Skills: `@agent-skills` or name one of its specific skills
- Spec-Driven Develop: `@spec-driven-develop`
- KhazP: `$vibe-workflow`, `$vibe-prd`, `$vibe-techdesign`, `$vibe-build`
- AI Dev Tasks: `$ai-dev-tasks`
- VibePrompt: `$vibeprompt`
- Liatrio SDD: `$liatrio-sdd`
- Juanklagos SDD: `$juanklagos-sdd`
- EnzeD guide: `$enzed-vibe-coding`
- Humanstack: `$humanstack-template`, only when the requested stack is Next.js + FastAPI + Supabase

The lab itself has no application code. Use it to inspect generated artifacts and test routing before applying a selected workflow to a real project.

