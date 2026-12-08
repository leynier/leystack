# Review in T3 Code

Read this reference when the session exposes T3 Code's `delegate_task` and `orchestrator_capabilities` tools. Each review round then runs as a delegated review task instead of `run_review.py`; `list_models.py` is not needed. Outside T3 Code, follow [execution.md](execution.md).

## Select the reviewer

- Call `orchestrator_capabilities` once per thread before the first `delegate_task`, and again only after an error or a provider change the user asks for. When the request names a model, pass it as `search` on that first call, because the default listing is a short list per provider (see `omittedModels`) and may leave it out.
- Map the requested reviewer to a provider and model from that catalog, for example `codex` to the OpenAI provider and `claude` to the Claude provider. Pass effort and other settings in `target.options` with the ids the catalog lists.
- With no reviewer named, prefer a strong model from a provider other than the one running this session, so the review is independent. Ask only when several materially different choices remain.
- If the requested provider or model is unavailable, say so and stop. Do not substitute another one unless the user asks.
- Keep the same provider, model, and options on every round.

## Prepare the target

Resolve the target with the rules in [../SKILL.md](../SKILL.md): uncommitted changes (working tree against `HEAD`, including untracked files) or a branch against its base. Record the repository's absolute path and the exact `git diff` command. For a branch, diff from the merge base, not the base branch tip, so changes made only on the base branch do not show up as reversions. Resolve it first with `git merge-base HEAD <base ref>`; if that fails (for example in a shallow clone), fetch the missing history or stop, and never fall back to `git diff HEAD`. Then use `git diff <merge-base sha> HEAD`. For uncommitted changes, give both `git diff --cached HEAD` (staged) and `git diff` (unstaged), because `git diff HEAD` can hide a staged change that the working tree reverts. List untracked files with `git ls-files --others --exclude-standard`, because plain `git status --short` can hide or collapse them.

Before each round, snapshot the checkout so reviewer edits are detectable even in files that were already dirty: `git rev-parse HEAD`, a hash of `git diff --cached --binary HEAD` (the index), a hash of `git diff --binary` (unstaged changes), and hashes of every untracked file, for example `git ls-files --others --exclude-standard -z | xargs -0 sha256sum`.

## Run a round

Start one new `delegate_task` per round with `role: "review"`, `mode: "async"`, the default shared isolation (the reviewer reads this checkout), a new `clientRequestId`, and a short `title`. Never continue an earlier reviewer with `t3_thread_send`, and never use `create_threads` or `t3_thread_launch` for a review.

The child starts with no history, so the brief must stand alone:

```
Review only. Do not edit, create, delete, or rename files, apply patches,
commit, push, comment on PRs, or start subagents.
Repo: <absolute path>
Target: <uncommitted against HEAD | branch from merge base <sha>>
Diff: <exact git diff command(s)>; also read these untracked files: <list from
`git ls-files --others --exclude-standard`>.
Rubric: apply <absolute path to this skill's prompts/rubric.md> and the
repository's instruction files.
Earlier rounds (round 2 onward), one line per finding: <title> at <path:line>,
<fixed | false positive: rationale | still open>. Report only new findings or
ones the changes did not fix.
Reply with only the JSON the rubric specifies.
```

Do not edit the scoped files while the round runs. Wait for the completion notice and follow the `next` step the tool returns; while it runs, do not poll `task_status`, sleep, or start a second reviewer. Accept a round only when the reply parses as the rubric's JSON, with a `findings` array and an `overall_correctness` verdict. A timeout, error, empty reply, prose, or truncated JSON is not a clean review: cancel a still-running task with `task_cancel`. A `cancel_requested` result is not a stop, and no completion notice arrives for a task you cancelled, so check `task_status` a few times over about a minute until it reports a terminal state; if it never does, report the blocker and do not retry. Once it has stopped, compare the snapshot as described below, and only if the checkout is unchanged retry once with a fresh delegate; report the blocker if it fails again.

## After each round

- After every attempt, including a failed or cancelled one, take the same snapshot again and compare. If `HEAD`, the index hash, the unstaged diff hash, or any untracked file hash changed, the reviewer modified the checkout: stop and report a reviewer misconfiguration, and do not build on its changes.
- Classify, fix, validate, and repeat with [loop.md](loop.md). Fix findings in this session; never hand a fix back to the reviewer.
