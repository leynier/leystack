# leystack

Agent skills and global instructions by Leynier Gutiérrez González, for any coding agent that loads `SKILL.md` skills (Claude Code, Codex, Cursor, OpenCode, GitHub Copilot, and others).

This repository is generated from a private configuration repository, so pull requests are applied there by hand and synced back.

## Install

Install every skill globally with the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add leynier/leystack --global
```

Pick skills, or list them first:

```bash
npx skills add leynier/leystack --global --skill audio-transcribe
npx skills add leynier/leystack --list
```

Add `--agent <name>` to install for specific agents only, such as `--agent claude-code --agent codex`.

## Skills

| Skill | Description |
| --- | --- |
| [`audio-transcribe`](skills/audio-transcribe/SKILL.md) | Transcribe audio and video (voice notes from Telegram or WhatsApp, meetings, calls, recordings) with the OpenAI transcription API, including long files and optional speaker labels. Use when the user shares or points to an audio/video file and needs its text, a summary, or answers about what was said. |
| [`file-pr`](skills/file-pr/SKILL.md) | File a concise pull request. Use when the user asks to file, open, or create a PR. Adapted from [t3dotgg/tstack](https://github.com/t3dotgg/tstack) (MIT). |
| [`github-issue`](skills/github-issue/SKILL.md) | Draft and create well-formed GitHub issues with the gh CLI, including attachments, sub-issues, dependencies, issue types, templates, and issue artifacts. Use when the user asks to open, file, report, or structure a GitHub issue, or to attach files, link parent/child or blocking issues. |
| [`leaving-pr-comments`](skills/leaving-pr-comments/SKILL.md) | Write and post GitHub comments on the user's behalf, including top-level PR comments, inline review comments, replies to reviewers or bots, and explanations posted before resolving or dismissing feedback. Use whenever a GitHub comment is posted for the user; not for PR descriptions or commit messages. Based on [t3dotgg/tstack](https://github.com/t3dotgg/tstack) (MIT). |
| [`psql`](skills/psql/SKILL.md) | Run PostgreSQL queries and SQL scripts with psql, or diagnose psql connection and execution failures. |
| [`python-run`](skills/python-run/SKILL.md) | Run Python snippets or utility scripts with uv, including temporary dependencies and requested interpreter versions. |
| [`research`](skills/research/SKILL.md) | Research a question against primary sources in a background agent, present the cited findings as an easy-to-navigate inline HTML page, and save a Markdown copy outside the repository only when the user asks. User-invoked. Based on [mattpocock/skills](https://github.com/mattpocock/skills) (MIT). |
| [`review-loop`](skills/review-loop/SKILL.md) | Run an iterative review-and-fix loop with a read-only reviewer on another model, delegated through T3 Code when available and otherwise an external CLI (codex, claude, copilot, cursor, and others). Use when the user asks to review uncommitted changes or a branch and wants the valid findings fixed. |
| [`sol-loop`](skills/sol-loop/SKILL.md) | Use when the user says "sol loop". Adapted from [t3dotgg/tstack](https://github.com/t3dotgg/tstack) (MIT). |
| [`ui-tool-routing`](skills/ui-tool-routing/SKILL.md) | Choose between browse, Agent Browser, Agent Desktop, Argent, and an existing Playwright suite for website, desktop, or device interaction. Use before choosing an automation tool when several of these routes could fit the task, and when browse reports that the user's browser is not connected. |
| [`wacli`](skills/wacli/SKILL.md) | Use wacli to search or sync WhatsApp history, or send messages to third parties. |

## Global instructions

[`AGENTS.md`](AGENTS.md) holds the instructions I give every agent. Copy it to where your agent reads global instructions, for example:

```bash
curl -fsSL https://raw.githubusercontent.com/leynier/leystack/main/AGENTS.md -o ~/.codex/AGENTS.md
curl -fsSL https://raw.githubusercontent.com/leynier/leystack/main/AGENTS.md -o ~/.claude/CLAUDE.md
```

Both commands overwrite the existing file. Some sections name skills from this repository or from the list below.

## Skills I use from other repositories

| Source | Skills | Install |
| --- | --- | --- |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | `find-skills` | `npx skills add vercel-labs/skills --global --skill find-skills` |
| [anthropics/skills](https://github.com/anthropics/skills) | `frontend-design`, `docx`, `xlsx`, `pptx`, `pdf` | `npx skills add anthropics/skills --global --skill frontend-design --skill docx --skill xlsx --skill pptx --skill pdf` |
| [cloudflare/skills](https://github.com/cloudflare/skills) | `cf-cli` | `npx skills add cloudflare/skills --global --skill cf-cli` |
| [leynier/telegram-cli](https://github.com/leynier/telegram-cli) | `clitg` | `npx skills add leynier/telegram-cli --global --skill clitg` |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | `agent-desktop` | `npx skills add vercel-labs/agent-desktop --global --skill agent-desktop` |
| [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | `agent-browser` | `npx skills add vercel-labs/agent-browser --global --skill agent-browser` |
| [software-mansion/argent](https://github.com/software-mansion/argent) | `argent-android-emulator-setup`, `argent-device-interact`, `argent-settings-permissions`, `argent-test-ui-flow`, `argent-create-flow`, `argent-qa-flows`, `argent-screenshot-diff`, `argent-screen-recording`, `argent-native-profiler`, `argent-ios-simulator-setup` | `npx skills add software-mansion/argent --global --skill argent-android-emulator-setup --skill argent-device-interact --skill argent-settings-permissions --skill argent-test-ui-flow --skill argent-create-flow --skill argent-qa-flows --skill argent-screenshot-diff --skill argent-screen-recording --skill argent-native-profiler --skill argent-ios-simulator-setup` |
| [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) | `i-have-adhd` | `npx skills add ayghri/i-have-adhd --global --skill i-have-adhd` |
| [leynier/portifact](https://github.com/leynier/portifact) | `portifact` | `npx skills add leynier/portifact --global --skill portifact` |
| [vercel-labs/portless](https://github.com/vercel-labs/portless) | `portless`, `oauth` | `npx skills add vercel-labs/portless --global --skill portless --skill oauth` |
| [openclaw/gogcli](https://github.com/openclaw/gogcli) | `gog`, `gog-gmail`, `gog-calendar`, `gog-drive`, `gog-docs`, `gog-sheets`, `gog-save-attachments` | `npx skills add openclaw/gogcli --global --skill gog --skill gog-gmail --skill gog-calendar --skill gog-drive --skill gog-docs --skill gog-sheets --skill gog-save-attachments` |
| [mattpocock/skills](https://github.com/mattpocock/skills) | `grilling`, `grill-me`, `grill-with-docs`, `domain-modeling`, `codebase-design`, `prototype`, `diagnosing-bugs`, `wizard`, `to-questionnaire`, `retro`, `writing-for-agents` | `npx skills add mattpocock/skills --global --skill grilling --skill grill-me --skill grill-with-docs --skill domain-modeling --skill codebase-design --skill prototype --skill diagnosing-bugs --skill wizard --skill to-questionnaire --skill retro --skill writing-for-agents` |
| [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills) | `in-your-own-words`, `ketchup`, `bro` | `npx skills add https://github.com/cursor/plugins/tree/main/pstack/skills --global --skill in-your-own-words --skill ketchup --skill bro` |
| [t3dotgg/tstack](https://github.com/t3dotgg/tstack) | `full-send`, `full-stop`, `council`, `babysit-pr`, `modernize`, `takeover` | `npx skills add t3dotgg/tstack --global --skill full-send --skill full-stop --skill council --skill babysit-pr --skill modernize --skill takeover` |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `hyperframes`, `hyperframes-cli`, `media-use` | `npx skills add heygen-com/hyperframes --global --skill hyperframes --skill hyperframes-cli --skill media-use` |

## License

[MIT](LICENSE). Skills adapted from other repositories keep their upstream `LICENSE` file in their folder.
