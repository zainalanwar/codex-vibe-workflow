## What changed?

<!-- Describe the user outcome and the smallest change that delivers it. -->

## Why?

<!-- Explain the problem, decision, or evidence behind the change. -->

## Verification

- [ ] `python3 -m unittest discover -s tests -v`
- [ ] `python3 -m py_compile scripts/codex-vibe.py`
- [ ] `git diff --check`
- [ ] `python3 scripts/codex-vibe.py doctor`
- [ ] Relevant workflow bundle passes `validate --strict`

## Safety and compatibility

- [ ] No secrets, private paths, or proprietary project data added.
- [ ] Route, artifact, schema, or completion-gate changes are documented.
- [ ] Existing `AGENTS.md` and authored workflow bundles remain protected.
- [ ] Any migration or backup behavior is explained.

## Follow-up

<!-- Record any accepted follow-up, known limitation, or release note. -->
