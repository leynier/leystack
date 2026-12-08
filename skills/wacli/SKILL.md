---
name: wacli
description: Use wacli to search or sync WhatsApp history, or send messages to third parties.
metadata:
  {
    "homepage": "https://wacli.sh",
    "openclaw":
      {
        "emoji": "📱",
        "requires": { "bins": ["wacli"] },
        "install":
          [
            {
              "id": "go",
              "kind": "go",
              "module": "github.com/steipete/wacli/cmd/wacli@latest",
              "bins": ["wacli"],
              "label": "Install wacli (go)",
            },
          ],
      },
  }
---

# wacli

Use `wacli` only when the user explicitly asks to search/sync WhatsApp history or contact a third party. When the user names a WhatsApp recipient for a message they want drafted or sent, reading that one conversation first (to match the user's voice with that recipient) is part of that request; read only, and touch no other chat. Do not use it to answer the user when they are talking to you through WhatsApp; a WhatsApp conversation with the user is not permission to contact someone else.

Read [operations.md](references/operations.md) only when an install, auth, sync, search, backfill, or send command is needed.

## Store and authorization

- Always pass the established store explicitly as `wacli --store "$HOME/.wacli"`; do not rely on a CLI default.
- Before sync, search, backfill, or send, run `--read-only --json auth status` against that store and continue only when `data.authenticated` is true.
- A request that already names the exact recipient, message or file, and operation authorizes that bounded send; do not ask for the same confirmation again. Ask when any of those details is missing, ambiguous, or changes.
- Do not expand a read or send beyond the requested chats, dates, recipients, files, or count.

Keep the store and message data private. Use `--json` when parsing, treat backfill as best-effort because the phone must be online, and resolve JIDs from `chats list` rather than guessing them.
