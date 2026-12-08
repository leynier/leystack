# Review loop decisions

Read this reference after a review reports findings or before a branch fix is committed.

- Classify each finding as valid, justified false positive, or needs evidence before editing.
- A planning subagent is optional. When used, pass only the review output, selected target, relevant diff, repository instructions, and prior false-positive notes. Otherwise perform the same classification in the current agent.
- For needs-evidence findings, inspect the code path and applicable instructions. Keep a short rationale for every false positive; do not expect the next reviewer to know those decisions. If the same unchanged item recurs, finish with the rationale when the evidence establishes a false positive; ask only when the decision or supporting evidence remains unresolved.
- Fix valid findings with the smallest scoped change, then run targeted checks and any broader repository gates required by the change. Re-run the review with the same reviewer, model, effort, and target.
- If review or validation fails, inspect and repair routine in-scope local issues, then retry. If it remains blocked, document the blocker and stop; it is not a clean review. If the latest run has no actionable findings, finish. If all output is justified false positive, report the rationales and do not call the raw output clean.
- When a clean worktree is reviewed with `--base`, commit each fix batch before repeating the review, limited to relevant files and the repository's commit rules. For `--uncommitted`, do not commit unless explicitly requested.
