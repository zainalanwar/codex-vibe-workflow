# Capability Profiles

Capability profiles describe how Codex should behave. They are behavioral contracts, not model names, so the same workflow can be used with different GPT models, Codex sessions, or tool availability.

| Profile | Use when | Behavior |
| --- | --- | --- |
| `beginner-coach` | You are learning, brainstorming, or want tutoring | One question at a time, plain-language explanations, confirmation at major handoffs |
| `fast-iteration` | The task is small, clear, and low risk | Concise context, small slices, focused checks |
| `balanced-builder` | Normal feature or MVP work | Balanced discovery, implementation, verification, and handoffs |
| `deep-review` | Architecture, security, migrations, or production impact | Deeper research, explicit risks, stronger completion evidence |
| `no-tools` | Tools are unavailable or execution is intentionally manual | Produce artifacts and instructions without claiming commands or external changes ran |

## Selecting a profile

Set a default profile in `.codex-vibe/config.json`:

```json
{
  "default_profile": "balanced-builder"
}
```

Override it for one workflow:

```bash
python3 scripts/codex-vibe.py new onboarding --route guided --profile beginner-coach
python3 scripts/codex-vibe.py new payment-migration --route formal --profile deep-review
```

List the available profiles:

```bash
python3 scripts/codex-vibe.py profiles
```

## Model compatibility

Do not map a model name directly to a route. Instead, choose the profile that matches the behavior you need:

- A fast model can still use `deep-review` when the artifact and approval gates are explicit.
- A strong reasoning model can use `fast-iteration` for a bounded documentation change.
- Any model can use `no-tools` when it must not imply execution.

The workflow's safety contract remains active for every profile.
