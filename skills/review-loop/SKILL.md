---
name: review-loop
description: Run an iterative review-and-fix loop with a read-only reviewer on another model, delegated through T3 Code when available and otherwise an external CLI (codex, claude, copilot, cursor, and others). Use when the user asks to review uncommitted changes or a branch and wants the valid findings fixed.
---

# Review Loop

Use this skill when the user asks for a review of uncommitted changes or a branch and wants actionable findings fixed. The reviewer is read-only; the active agent classifies findings, edits files, validates fixes, and commits only when requested or required by the selected review target.

In T3 Code (`delegate_task` and `orchestrator_capabilities` are available), run every review round as a delegated review task and read [t3-code.md](references/t3-code.md); it replaces the CLI scripts. Elsewhere, use the bundled scripts described in [execution.md](references/execution.md).

## Select the review

- Reuse the reviewer, model, effort, and base already named in the request or current session.
- If one is missing, use the repository's configured or CLI default when the choice is unambiguous (in T3 Code, follow the reviewer selection in [t3-code.md](references/t3-code.md)). Ask only when multiple materially different choices remain.
- Inspect the target before running the review. Use `--uncommitted` when staged, unstaged, or untracked changes exist. For a clean branch, resolve an existing PR's actual base from available repository/provider metadata before considering local refs; do not treat a feature branch's upstream as its PR base. If no PR/base is available, infer the default remote branch only when it is unambiguous, and ask otherwise. Verify an explicitly supplied ref.
- Outside T3 Code, read [reviewer-options.md](references/reviewer-options.md) only when selecting a reviewer/model/effort or resolving a missing catalog.
- Read [execution.md](references/execution.md) when choosing the target or invoking the bundled scripts outside T3 Code.

## Review and fix

- Run the same reviewer, model, effort, and target on every iteration. The reviewer must not edit, create, delete, rename, or apply patches; stop and report a reviewer misconfiguration if it changes the worktree.
- After each review with findings, classify every item as valid, justified false positive, or needs evidence before editing. A dedicated planning subagent is optional; use one when available and proportionate, otherwise classify in the current agent. Read [loop.md](references/loop.md) for classification, validation, and commit rules.
- Fix only valid findings with the smallest scoped change. Record concise reasons for false positives. Inspect the relevant code path before deciding a finding needs evidence.
- Run targeted checks after each fix and broader checks when repository guidance or blast radius requires them. Re-run the same review target with the same options.
- If a command or required check fails, inspect and repair routine in-scope local issues such as a path, flag, or dependency, then retry. If it remains blocked, document the blocker and stop; do not claim the review is clean.

## Completion

- Stop when the latest review has no actionable findings, including when every reported item is a justified false positive. Report those rationales instead of calling the raw output clean.
- For an uncommitted target, do not commit unless the user requested it. For a clean branch target, commit each fix batch before repeating the review and include only relevant files.
- Create or update a goal only when the user explicitly requests one and the runtime supports it. Reuse a matching active goal; do not replace an unrelated goal.
- For CLI reviewers, archive non-ephemeral reviewer sessions when the reviewer prints a session id. Do not delete internal session files by path.
