# Reviewer options

Read this reference only when the request does not already establish a reviewer, model, or effort, or when a live catalog is needed.

Supported reviewer ids are `codex`, `claude`, `copilot`, `cursor`, `agy`, `opencode`, `pi`, `amp`, `grok`, and `fx`. Use the bundled listing when availability or accepted flags are unclear:

```bash
uv run "$HOME/.agents/skills/review-loop/scripts/run_review.py" --list-agents
```

Reuse an exact reviewer, model, and effort from the request or current session. Otherwise let the selected CLI use its configured/default model when that is sufficient; query the live catalog only when no usable default exists or the user asks for a choice:

```bash
uv run "$HOME/.agents/skills/review-loop/scripts/list_models.py" --agent <agent> --json
```

On Windows, use the corresponding `%USERPROFILE%\.agents\skills\review-loop\scripts\list_models.py` path from PowerShell or CMD.

Pass an explicitly selected model as `--model` and effort as `--effort` on every iteration when the reviewer supports them. `copilot`, `amp`, and `fx` may not accept a model; follow the listing rather than forcing one. Do not add review instructions through these flags.
