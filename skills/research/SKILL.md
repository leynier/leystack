---
name: research
description: Research a question against primary sources in a background agent, present the cited findings as an easy-to-navigate inline HTML page, and save a Markdown copy outside the repository only when the user asks. User-invoked.
disable-model-invocation: true
---

# Research

Answer one question from the sources that own the facts, show the result as a page the user can read and navigate, and leave nothing behind unless the user asks to keep it.

## 1. Frame

State the question, its scope, and the decision it feeds in one or two sentences. Ask only when the question is ambiguous enough to change which sources matter.

## 2. Delegate

Run the reading in a background subagent with a fresh context window, so the main thread stays free. Its brief:

- Use **primary sources**: official documentation, source code, specifications, first-party APIs, changelogs, and release notes. Use secondary write-ups only to locate a primary source, never as the citation.
- Follow every claim back to the source that owns it, and record its URL plus the version, commit, or date it applies to.
- Report conflicting sources and unanswered parts instead of resolving them by guess.
- Do not write files in any repository.
- Return: a short answer, the findings with one citation each, open questions, and the source list.

## 3. Check

Before presenting, confirm every finding has a citation, and reopen the sources behind the claims the answer depends on. Drop or mark any claim you could not confirm.

## 4. Present as an HTML page

Show the findings as a self-contained HTML page, inline when the harness can render one (in T3 Code: `html_preview`, then `html_render`). When it cannot, write the page to a temporary directory outside the repository and give its path. Build the page for reading and navigation:

- The answer first, in two or three sentences.
- A section index that jumps to each part.
- One section per finding, with its citation links next to the claim.
- Tables only where they compare options or versions.
- Open questions and the full source list at the end.
- Colors that follow the light or dark theme.

## 5. Offer to save

After the page, ask whether to keep the research. Only on a yes, convert the same content to Markdown, with citations as links, and save it outside the current repository: ask where, suggesting `~/Documents/research/<yyyy-mm-dd>-<slug>.md`. Never commit it. Write inside a repository only when the user names a path there.
