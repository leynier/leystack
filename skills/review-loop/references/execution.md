# Review execution

Read this reference when selecting the target or running the bundled helpers outside T3 Code; in T3 Code, follow [t3-code.md](t3-code.md) instead. Run them with `uv run`; do not invoke them with `python` or `python3`.

Inspect the repository first:

```bash
uv run "$HOME/.agents/skills/review-loop/scripts/review_target.py" --repo . --agent <agent>
```

Use `--uncommitted` when the helper reports staged, unstaged, or untracked changes. When the worktree is clean, resolve an existing PR's actual base from available repository/provider metadata before considering local refs; a feature branch's upstream is often the branch itself and is not automatically a valid base. If no PR/base is available, use the default remote branch only when it is unambiguous; ask the user when candidate bases remain. Verify any explicit base with `git rev-parse --verify` before running the review.

Run the review and capture its output in the temporary log it reports:

```bash
uv run "$HOME/.agents/skills/review-loop/scripts/run_review.py" \
  --agent <agent> --uncommitted
```

For a branch target, replace `--uncommitted` with `--base <ref>`. Reuse the same `--model`, `--effort`, and `--log-file` values on later iterations when they were selected. The helper passes the review rubric to non-Codex reviewers from [../prompts/rubric.md](../prompts/rubric.md) and adds a read-only constraint.

The review subprocess must not modify the worktree. Wait for it to exit before classifying findings or editing. For a non-zero exit, inspect and repair routine in-scope local issues such as a path, flag, or dependency, then retry. If it remains blocked, report the blocker; it is not a clean review.

The equivalent Windows invocations use the skill path under `%USERPROFILE%\.agents\skills\review-loop`:

```powershell
uv run "$HOME\.agents\skills\review-loop\scripts\review_target.py" --repo . --agent <agent>
```

```cmd
uv run "%USERPROFILE%\.agents\skills\review-loop\scripts\review_target.py" --repo . --agent <agent>
```

```powershell
uv run "$HOME\.agents\skills\review-loop\scripts\run_review.py" --agent <agent> --uncommitted
```

```cmd
uv run "%USERPROFILE%\.agents\skills\review-loop\scripts\run_review.py" --agent <agent> --uncommitted
```
