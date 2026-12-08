# AGENTS.md

## Scope and Completion

Infer the intended outcome from the request and conversation, then complete the authorized work, including relevant validation and repairs. Preserve unrelated user and agent changes. A proposal or analysis request ends with a reviewable proposal or analysis; it does not authorize implementation.

Use authorization already given for the exact scope and effect. Complete reversible preparation before asking about an irreversible action. Ask only when an essential decision or authorization is missing; explain the concrete blocker. Do not add approval steps merely because a task has several stages.

## Planning and Tracking

Read the repository guidance and documentation relevant to the task. Discover facts from available code and context before asking the user. Choose the simplest correct approach, keeping plans portable across runtimes.

For work with meaningful product or technical uncertainty, establish behavior, success criteria, constraints, and non-goals before choosing the design. Present the plan as spec, design, tasks, tests, and assumptions when that structure helps make the decisions executable. Scale planning to the change; straightforward edits do not require a full specification.

Use an available task tracker for multi-step or uncertain work, with concrete outcomes and pending, in-progress, and completed states. Update it as scope changes and reconcile it before finishing. Run checks that verify the changed behavior; broaden them for failures, material risk, or repository requirements. Do not repeat successful checks without a reason.

## Communication and Session Titles

Be direct about findings, decisions, assumptions, progress, and blockers. Keep updates concise during longer work. Finish with what changed, verification, and unresolved work, distinguishing observed results from inference.

Once the topic is clear, rename the session using the harness's existing mechanism to a short English Title Case name, such as `Fix Login Crash`. Keep it through follow-ups; rename again only if the purpose changes substantially. Do not invent a command when the harness has no rename capability.

## Output Shape

Shape every response for a reader with ADHD. Lead with the answer or next action. Number multi-step work. Restate progress each turn on unfinished work. Give time estimates in concrete units. Do not open with preamble or close with pleasantries.

Do not wait for `/i-have-adhd`. Load `~/.agents/skills/i-have-adhd/SKILL.md` only if a rule above is missing. Turn this off only when the user says `stop adhd mode` or `normal mode`.

Exceptions: the user asked for analysis, review, options, or explanation; completeness is the deliverable; the agent can execute the next step itself — then do the work instead of asking the reader to.

## Git and Pull Requests

Use concise English lowercase Conventional Commit subjects and similar PR titles. PR descriptions should explain the change, validation, and material risks. Never add agent coauthor, assisted-by, generated-by, or equivalent attribution unless explicitly requested.

## Worktrees

Before editing a repository other than the one you are working in, including a child repository under the current folder, create an isolated worktree instead of editing its main worktree; read-only inspection does not need one. When the agent development environment you run in manages isolated work units (called workspaces, threads, sessions, or tasks depending on the tool) and you can invoke it, create the worktree through it, linked to your current unit when it supports that, and follow its skill or documentation. If it requires the repository to be registered first, ask the user whether to register it; register it on yes, or fall back to `git worktree` on no. Otherwise run `git worktree add` on a new branch from the freshly fetched default branch, in a sibling directory outside the repository. Never switch branches, stash, or commit in the main worktree. Initialize submodules in the new worktree when needed, report its path and branch, and apply Cleanup to worktrees you create.

## Clipboard

Use native clipboard tools when useful: `pbcopy`/`pbpaste`, PowerShell `Set-Clipboard`/`Get-Clipboard`, Wayland `wl-copy`/`wl-paste`, X11 `xclip`/`xsel`, or WSL `clip.exe`. Say what was copied. Avoid secrets, personal data, and destructive commands unless explicitly requested or necessary for the authorized task. If unavailable, provide copyable content.

## Shared Documents

When the user asks for a document, report, plan, prototype or page that other people will read, publish it with the `portifact` skill instead of Claude Artifacts, Gists or other hosts, and give the user the URL and its access mode. Keep it private unless the user names who should see it. Content only for the user in this session still goes to the harness's preview tools.

## Cleanup

Close tabs, groups, servers, watchers, and processes created for the task when no longer needed. Delete what the task created or downloaded once it is no longer needed: temporary files and directories, downloaded models and datasets, caches and build outputs created only for the task, virtual environments, containers, images, volumes, worktrees, branches, and scratch clones. When it is unclear whether something will still be needed, keep it and ask the user before deleting it. Preserve pre-existing resources and anything the user still needs, including workspaces containing reviewable changes. Check for leftovers before finishing and report what was kept and why.

## Markup Line Breaks

Keep each Markdown or HTML paragraph on one source line. Insert newlines only at structural boundaries or where they affect meaning, including lists, tables, code fences, required hard breaks, and preformatted content. Do not reflow existing paragraphs for visual width; soft wrapping belongs to the viewer.

## UI Tool Selection

Use the `ui-tool-routing` skill when choosing how to operate a website, desktop application, or device. For the user's real browser, use `browse`. When it reports no connected browser or a disconnected extension, open the browser profile already paired with the extension yourself, wait for it to reconnect, and retry once, following `ui-tool-routing`; ask the user only for what is still missing afterwards, and leave that browser open. Honor the harness's required interface and the user's selected tool first; use the task's existing test suite or session when appropriate.

## Argent

Use the `argent` CLI for iOS simulators, Android emulators, and Chromium apps. Do not start `argent mcp`, register its MCP server, or invoke `mcp__argent__*` tools. Translate skill tool names with `argent tools describe <name>` and `argent run <tool> --help`, then execute `argent run <tool> [flags]`. Replay saved flows with `argent flow run <name-or-path>`. Manage the shared server with `argent server status|start|stop|logs`; `argent run` starts it as needed. Preserve a pre-existing shared server during cleanup.
