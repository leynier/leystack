---
name: leaving-pr-comments
description: Write and post GitHub comments on the user's behalf, including top-level PR comments, inline review comments, replies to reviewers or bots, and explanations posted before resolving or dismissing feedback. Use whenever a GitHub comment is posted for the user; not for PR descriptions or commit messages.
---

# Leaving PR Comments

A comment posted for the user reads as their own. Add no agent attribution: no robot emoji, model or harness name, "on behalf of" note, signature, footer, or second author line. Shape the wording with the skill for writing in the user's voice when one is installed; otherwise match the tone of the user's recent comments in that repository. Read the thread before replying, and write in the thread's language.

## Scope

Apply this skill to top-level PR comments, inline review comments, replies to reviewers or bots, and written explanations posted before resolving or dismissing feedback. Do not apply it to PR descriptions, commit messages, or text the user asked to post verbatim.

## Content

- Lead with the conclusion.
- Cite the code (`file:line`), behavior, check, or reproduction that supports it.
- Separate verified facts from judgment.
- Keep it short: no filler, canned thanks, or status narration.

## Before posting

- Check the whole comment, including quoted text and attachments, for secrets and private details.
- Preview the final Markdown so quotes, code blocks, and blank lines render as intended.

## After posting

- Confirm GitHub returned the comment or review URL.
- Resolve a review thread only after its reply was posted successfully.
