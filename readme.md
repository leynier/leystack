<div align="center">

# ⚡ leystack

**The agent skills and global instructions I use every day with Claude Code, Codex, Cursor, and any agent that loads SKILL.md.**

[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e?style=for-the-badge)](license) [![Skills](https://img.shields.io/badge/skills-11-8b5cf6?style=for-the-badge)](#-skills) [![npx skills add](https://img.shields.io/badge/npx-skills%20add-111827?style=for-the-badge&logo=npm)](#-install) [![Website](https://img.shields.io/badge/leynier.dev-visit-f97316?style=for-the-badge)](https://leynier.dev)

**Works with** Claude Code · Codex · Cursor · GitHub Copilot · OpenCode · Amp · Antigravity

[Install](#-install) · [Skills](#-skills) · [Global instructions](#-global-instructions) · [Skills I use](#-skills-i-use-from-other-repositories) · [leynier.dev](https://leynier.dev)

</div>

---

## 🚀 Install

One command installs everything: my 11 skills and every skill listed in [Skills I use](#-skills-i-use-from-other-repositories), globally, for each agent the [skills CLI](https://github.com/vercel-labs/skills) finds on your machine. It only needs Node.js.

```bash
curl -fsSL https://raw.githubusercontent.com/leynier/leystack/main/install.sh | sh
```

On Windows PowerShell:

```powershell
irm https://raw.githubusercontent.com/leynier/leystack/main/install.ps1 | iex
```

The script runs `npx skills add <source> --global --yes` for this repository and for each repository below, keeps going when one source fails, and lists the failures at the end. Read it before running it: [`install.sh`](install.sh) · [`install.ps1`](install.ps1).

### 🤖 Let your agent install it

Paste this into Claude Code, Codex, Cursor, or any coding agent with a terminal:

```text
Install the leystack agent skills on this machine. First read https://raw.githubusercontent.com/leynier/leystack/main/install.sh (or install.ps1 on Windows) and tell me in one line what it will run. Check that Node.js and npx are available; if not, tell me how to install them and stop. Then run `curl -fsSL https://raw.githubusercontent.com/leynier/leystack/main/install.sh | sh` (on Windows PowerShell: `irm https://raw.githubusercontent.com/leynier/leystack/main/install.ps1 | iex`). When it finishes, run `npx skills list --global`, list the installed skills, and report any source that failed with its error.
```

<details>
<summary>Run the commands yourself</summary>

```bash
npx skills add leynier/leystack --global
npx skills add vercel-labs/skills --skill find-skills --global
npx skills add anthropics/skills --skill frontend-design --skill docx --skill xlsx --skill pptx --skill pdf --global
npx skills add cloudflare/skills --skill cf-cli --global
npx skills add leynier/telegram-cli --skill clitg --global
npx skills add vercel-labs/agent-desktop --skill agent-desktop --global
npx skills add vercel-labs/agent-browser --skill agent-browser --global
npx skills add software-mansion/argent --skill argent-android-emulator-setup --skill argent-device-interact --skill argent-settings-permissions --skill argent-test-ui-flow --skill argent-create-flow --skill argent-qa-flows --skill argent-screenshot-diff --skill argent-screen-recording --skill argent-native-profiler --skill argent-ios-simulator-setup --global
npx skills add ayghri/i-have-adhd --skill i-have-adhd --global
npx skills add leynier/portifact --skill portifact --global
npx skills add vercel-labs/portless --skill portless --skill oauth --global
npx skills add openclaw/gogcli --skill gog --skill gog-gmail --skill gog-calendar --skill gog-drive --skill gog-docs --skill gog-sheets --skill gog-save-attachments --global
npx skills add mattpocock/skills --skill grilling --skill grill-me --skill grill-with-docs --skill domain-modeling --skill codebase-design --skill prototype --skill diagnosing-bugs --skill wizard --skill to-questionnaire --skill retro --skill writing-for-agents --global
npx skills add https://github.com/cursor/plugins/tree/main/pstack/skills --skill in-your-own-words --skill ketchup --skill bro --global
npx skills add t3dotgg/tstack --skill full-send --skill full-stop --skill council --skill babysit-pr --skill modernize --skill takeover --global
npx skills add heygen-com/hyperframes --skill hyperframes --skill hyperframes-cli --skill media-use --global
```

</details>

<details>
<summary>Install only some skills, or only for some agents</summary>

```bash
# List my skills
npx skills add leynier/leystack --list

# Install one of them
npx skills add leynier/leystack --global --skill file-pr

# Install for specific agents only
npx skills add leynier/leystack --global --agent claude-code --agent codex
```

</details>

## 🧰 Skills

11 skills, each a self-contained folder in [`skills/`](skills) with its own `SKILL.md`.

### 🔀 Git and GitHub

| Skill | What it does |
| --- | --- |
| [`file-pr`](skills/file-pr/SKILL.md) | Open a concise pull request with a clear title and description.<br><sub>Adapted from [t3dotgg/tstack](https://github.com/t3dotgg/tstack) · MIT</sub> |
| [`github-issue`](skills/github-issue/SKILL.md) | Draft and file well-formed GitHub issues with attachments, sub-issues, and dependencies. |
| [`leaving-pr-comments`](skills/leaving-pr-comments/SKILL.md) | Write PR comments and review replies that read as yours, with no agent attribution.<br><sub>Inspired by [t3dotgg/tstack](https://github.com/t3dotgg/tstack) · MIT</sub> |

### 🔁 Review loops

| Skill | What it does |
| --- | --- |
| [`review-loop`](skills/review-loop/SKILL.md) | Run review-and-fix rounds with a read-only reviewer on another model until it approves. |
| [`sol-loop`](skills/sol-loop/SKILL.md) | Say "sol loop" to have GPT Sol review your changes in a loop before you file a PR.<br><sub>Adapted from [t3dotgg/tstack](https://github.com/t3dotgg/tstack) · MIT</sub> |

### 🗄️ Data and scripts

| Skill | What it does |
| --- | --- |
| [`psql`](skills/psql/SKILL.md) | Run PostgreSQL queries and scripts, and diagnose connection failures. |
| [`python-run`](skills/python-run/SKILL.md) | Run Python snippets and scripts with uv, temporary dependencies included. |

### 🔎 Research and media

| Skill | What it does |
| --- | --- |
| [`research`](skills/research/SKILL.md) | Research a question against primary sources and get the cited findings as an HTML page.<br><sub>Inspired by [mattpocock/skills](https://github.com/mattpocock/skills) · MIT</sub> |
| [`audio-transcribe`](skills/audio-transcribe/SKILL.md) | Transcribe voice notes, meetings, and recordings with OpenAI, with optional speaker labels. |

### 🤖 Automation

| Skill | What it does |
| --- | --- |
| [`ui-tool-routing`](skills/ui-tool-routing/SKILL.md) | Pick the right tool to drive a website, desktop app, or device. |
| [`wacli`](skills/wacli/SKILL.md) | Search, sync, and send WhatsApp messages from the terminal with wacli. |

## 📜 Global instructions

[`AGENTS.md`](AGENTS.md) is the prompt I give every agent: how to scope the work, plan it, report back, use git, and clean up afterwards.

<details>
<summary>12 sections</summary>

- Scope and Completion
- Planning and Tracking
- Communication and Session Titles
- Output Shape
- Git and Pull Requests
- Worktrees
- Clipboard
- Shared Documents
- Cleanup
- Markup Line Breaks
- UI Tool Selection
- Argent

</details>

Copy it to where your agent reads global instructions:

```bash
# Codex
curl -fsSL https://raw.githubusercontent.com/leynier/leystack/main/AGENTS.md -o ~/.codex/AGENTS.md

# Claude Code
curl -fsSL https://raw.githubusercontent.com/leynier/leystack/main/AGENTS.md -o ~/.claude/CLAUDE.md
```

> [!WARNING]
> Both commands overwrite the existing file. Merge by hand if you already have global instructions. Some sections name skills from this repository or from the list below.

## 🩵 Skills I use from other repositories

| Source | Skills |
| --- | --- |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | `find-skills` |
| [anthropics/skills](https://github.com/anthropics/skills) | `frontend-design` `docx` `xlsx` `pptx` `pdf` |
| [cloudflare/skills](https://github.com/cloudflare/skills) | `cf-cli` |
| [leynier/telegram-cli](https://github.com/leynier/telegram-cli) | `clitg` |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | `agent-desktop` |
| [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | `agent-browser` |
| [software-mansion/argent](https://github.com/software-mansion/argent) | `argent-android-emulator-setup` `argent-device-interact` `argent-settings-permissions` `argent-test-ui-flow` `argent-create-flow` `argent-qa-flows` `argent-screenshot-diff` `argent-screen-recording` `argent-native-profiler` `argent-ios-simulator-setup` |
| [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) | `i-have-adhd` |
| [leynier/portifact](https://github.com/leynier/portifact) | `portifact` |
| [vercel-labs/portless](https://github.com/vercel-labs/portless) | `portless` `oauth` |
| [openclaw/gogcli](https://github.com/openclaw/gogcli) | `gog` `gog-gmail` `gog-calendar` `gog-drive` `gog-docs` `gog-sheets` `gog-save-attachments` |
| [mattpocock/skills](https://github.com/mattpocock/skills) | `grilling` `grill-me` `grill-with-docs` `domain-modeling` `codebase-design` `prototype` `diagnosing-bugs` `wizard` `to-questionnaire` `retro` `writing-for-agents` |
| [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills) | `in-your-own-words` `ketchup` `bro` |
| [t3dotgg/tstack](https://github.com/t3dotgg/tstack) | `full-send` `full-stop` `council` `babysit-pr` `modernize` `takeover` |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `hyperframes` `hyperframes-cli` `media-use` |

The [install script](#-install) installs all of them; each row links to its source.

## 🤝 Contributing

> [!NOTE]
> This repository is generated from my private configuration, so I apply pull requests there by hand and sync them back. Issues and ideas are welcome.

## 📄 License

[MIT](license) © 2026 [Leynier Gutiérrez González](https://leynier.dev). Skills adapted from other repositories keep their upstream `LICENSE` file in their folder.

<div align="center">

<sub>Built by <a href="https://leynier.dev">Leynier</a> · ⭐ Star the repo if a skill saves you time</sub>

</div>
