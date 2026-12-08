---
name: github-issue
description: Draft and create well-formed GitHub issues with the gh CLI, including attachments, sub-issues, dependencies, issue types, templates, and issue artifacts. Use when the user asks to open, file, report, or structure a GitHub issue, or to attach files, link parent/child or blocking issues.
---

# GitHub Issue

Write issues a teammate can act on without asking follow-up questions. Use `gh` (2.103+ for the flags below); check `gh --version` and `gh issue create --help` when a flag is missing, because older builds lack attachments, relationships, and artifacts.

## Workflow

1. **Resolve the repository.** Use the repo the user names, else the current checkout (`gh repo view --json nameWithOwner`). Pass `-R OWNER/REPO` whenever the target is not the current directory.
2. **Search for duplicates first.** `gh issue list -R OWNER/REPO --state all --search "<keywords>" --limit 20`. If one matches, propose commenting on or reopening it instead of creating a new one.
3. **Read the repo conventions.** List templates (`gh api repos/OWNER/REPO/contents/.github/ISSUE_TEMPLATE --jq '.[].name'`), labels (`gh label list -R OWNER/REPO`), and issue types (`gh api orgs/OWNER/issue-types --jq '.[].name'` for org repos). List milestones and projects only when the user asks for them. Use only labels and types that exist; never create labels unasked.
4. **Gather evidence.** Reproduce or collect the error output, versions, commit SHA, URLs, screenshots, or recordings. Never paste secrets, tokens, customer personal data, or full production logs; redact them.
5. **Draft and show it.** Present the title, body, labels, type, assignees, attachments, and relationships to the user. Create the issue only after the user confirms, unless the user already authorized creating it as written.
6. **Create, then verify.** Write the body to a temp file, create with `--body-file`, then `gh issue view <number> -R OWNER/REPO` to check rendering and attachments. Delete the temp file. Report the issue URL.

## Title

Imperative or symptom-first, specific, under ~80 characters: `Login fails with 500 when email has uppercase letters`, not `Bug in login`. Add no prefixes like `[BUG]` unless the repo uses them.

## Body

Use the repo template when one exists. Otherwise pick the matching shape:

```markdown
## Summary
One or two sentences: what is wrong or needed, and who is affected.

## Steps to reproduce        <!-- bugs -->
1. ...
2. ...

## Expected behavior
## Actual behavior
Error text in a fenced block; screenshots attached below.

## Environment               <!-- only what matters -->
App version / commit, OS, browser, account or tenant (redacted).

## Context                   <!-- features and tasks -->
Why this matters, links to related issues, PRs, threads, docs.

## Acceptance criteria
- [ ] Observable, testable outcome
- [ ] ...
```

Keep each paragraph on one line. Link related work with `#123` or full URLs. State unknowns explicitly instead of guessing.

## gh features for issues

**Attachments (images and videos).** `--attach` uploads files to GitHub and works on `gh issue create`, `gh issue edit`, and `gh issue comment`. Up to 50 files per command. Format: `--attach './file.png#Alt text'`; without `#alt` the filename is used. If the body references the file as `![alt](./login.png)`, gh rewrites that link to the uploaded URL; unreferenced attachments are appended to the body. On `edit` without a body flag, the existing body is kept and attachments are appended. If some uploads fail, the issue is still created or updated with the ones that succeeded; check the output and retry the failed ones with `gh issue edit --attach`.

```bash
gh issue create -R OWNER/REPO -t "Checkout button overlaps footer on mobile" \
  -F /tmp/issue-body.md -l bug --type Bug \
  --attach './before.png#Current layout at 390px' --attach ./repro.mp4
gh issue comment 42 -R OWNER/REPO --attach './after.png#Fixed layout'
```

`--attach` accepts images and videos only. For logs, HARs, PDFs, or other files, paste a redacted excerpt in a fenced block, link a gist (`gh gist create --secret file.log`), or use issue artifacts.

**Issue artifacts (preview, may change).** Markdown documents, HTML documents, and links attached to an issue, separate from the body: `gh issue artifact create|list|view|edit|download|delete`. Run `gh issue artifact create --help` before first use. Use them for long reports, specs, or investigation write-ups that would bloat the body. These are not GitHub Actions artifacts.

**Sub-issues and parents.** `gh issue create --parent 100` creates a sub-issue. `gh issue edit 123 --parent 100`, `--remove-parent`, `gh issue edit 100 --add-sub-issue 123,124`, `--remove-sub-issue`. Use them to split epics into tracked tasks instead of task lists in the body.

**Dependencies.** `gh issue create --blocked-by 200 --blocking 300`; on edit: `--add-blocked-by`, `--add-blocking`, `--remove-blocked-by`, `--remove-blocking`. Numbers or URLs, comma-separated.

**Issue types.** `--type Bug|Feature|Task` (names defined by the org) on create; `gh issue edit --type`, `--remove-type`.

**Templates.** `-T "Bug report"` starts the body from a repo template by name; fill every section.

**Recovery.** If create fails after you typed content, `gh issue create --recover <file>` restores the input from the failed run.

**Other.** `-a @me` self-assigns, `-m` milestone, `-p` project (needs `gh auth refresh -s project`), `gh issue develop 42 --checkout` creates a linked branch, `gh issue pin`, `gh issue transfer`.

## Cleanup

Remove temp body files and local screenshots or recordings created only for the issue once it is verified. Keep files the user provided.
