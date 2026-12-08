---
name: ui-tool-routing
description: Choose between browse, Agent Browser, Agent Desktop, Argent, and an existing Playwright suite for website, desktop, or device interaction. Use before choosing an automation tool when several of these routes could fit the task, and when browse reports that the user's browser is not connected.
---

# UI Tool Routing

Honor the harness's required interface and the user's explicit tool selection first. This routing guide does not override either or authorize new external actions.

## Choose the route

| Task or existing context | Prefer | Read next |
| --- | --- | --- |
| Run or repair a project's established Playwright tests | That project's test suite | Its repository guidance and test configuration |
| Continue an established Argent flow or a cross-target scenario | Argent, within that target's supported capabilities | The relevant Argent skill |
| Operate a mobile simulator/emulator, native gestures, or native profiling | Argent, unless the harness requires its device interface | The relevant Argent setup, interaction, flow, recording, or profiler skill |
| Operate the user's signed-in browser or an existing personal tab, including handoffs for login, 2FA, CAPTCHA, or payment | browse | `browse --help` (its agent guide) and `browse <tool> --help`; run `browse status` when setup is unclear |
| The real browser is closed or its extension is offline ("No browser is connected", `Extension: disconnected`) | Open the paired browser yourself, then retry the same tool | `references/reopen-browser.md` |
| browse still cannot reach the browser after reopening it (relay down, extension unpaired, incompatible protocol) | Report the gap and its fix | `browse status --json` (`nextStep`), then `references/reopen-browser.md` step 5 |
| Automate a web page in a new isolated session, or an explicitly exposed Electron CDP target | Agent Browser | The `agent-browser` skill; load `agent-browser skills get core`, or its Electron guide |
| Operate native desktop controls, window chrome, or a system file dialog outside the page | Agent Desktop | The `agent-desktop` skill and `agent-desktop skills get platform` |

For ordinary web automation, start with an isolated Agent Browser session unless the task needs the user's existing session. A new browser cannot inherit the user's login state. Use browse when that existing state matters; do not copy a browser profile or enable remote debugging on a personal profile as hidden setup.

## Check capability, then act

- Read the chosen tool's installed-version guide before its first action. Use `agents-config tools status --skill <skill> --json` when dependency readiness is unclear; an installed binary does not prove authentication, desktop permission, or device connectivity.
- Use Argent's specific capability guides. Its Chromium/Electron route is not a promise of mobile recording, screenshot diff, or native profiling support. iOS simulation is macOS-only; native desktop input and capture depend on OS/session permissions, and Wayland may refuse pointer or window operations.
- browse runs its relay on port 19989 (`OPENCODE_BROWSER_PORT=19989`, set in the user environment; agents use the browse CLI, not an MCP server); every paired extension has `localhost:19989` as its relay address. If browse reports no relay or an extension on another port, the variable is missing from the environment.
- When browse reports no connected browser, do not ask the user to open it. Follow `references/reopen-browser.md`: open the profile already paired with the extension, detached, poll for up to 30 seconds, and retry once. Report the specific missing piece only if it still does not connect. Leave the browser open afterwards; it is the user's.
- When browse fails for a task that does not need the user's signed-in session, Agent Browser can do it in an isolated browser; state the browse failure when switching. A task that needs the user's session waits for browse to be repaired; never work around it with remote debugging or a copied profile.
- Use the tool that already owns the target when it meets the task. Do not attach a second controller to the same tab or device merely to change APIs.
- Observe the exact target, act on current references, and verify the intended effect. An ambiguous or expired reference calls for a new observation. A timeout or an uncertain delivery calls for checking live state before retrying or switching tools.
- When a web flow opens a system dialog, cross into Agent Desktop only for that surface, then return to the page-owning tool. Never substitute raw desktop input for a denied page action without the needed authorization.
- Keep the selected session scoped to the task. Close resources created for it and preserve the user's pre-existing browsers, device servers, apps, and sessions.
