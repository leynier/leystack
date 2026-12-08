---
name: python-run
description: Run Python snippets or utility scripts with uv, including temporary dependencies and requested interpreter versions.
---

# Python Run

Use `uv run` for ad-hoc Python execution. Respect an explicit user command or an existing project's required runtime instead of replacing its environment. Do not add a version pin unless requested or required by the code; preserve the project's lockfile and dependency conventions.

```bash
uv run python -c "print('Hi')"
uv run script.py
uv run --with pandas --with openpyxl script.py
```

Use `--no-project` for a standalone utility that should not discover or synchronize the current project; omit it when running within the project environment is intended.

Add `-p <version>` when a particular interpreter is required, and one `--with <package>` per temporary dependency. Use the current shell's native paths and quoting. For complex snippets, use a script or quoted heredoc rather than nested command-string escaping. Capture the exit status and report the result; include the exact command when useful for reproduction.
