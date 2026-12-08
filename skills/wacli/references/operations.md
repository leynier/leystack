# wacli operations

Read this reference only for the command family needed by the current request. Prefix every command with the explicit established store:

```bash
wacli --store "$HOME/.wacli"
```

Install and inspect:

```bash
command -v wacli || go install github.com/steipete/wacli/cmd/wacli@latest
wacli --store "$HOME/.wacli" --read-only --json auth status
wacli --store "$HOME/.wacli" --read-only doctor
```

Authenticate only when the user requests it and the existing session is not authenticated:

```bash
wacli --store "$HOME/.wacli" auth
```

Sync and search:

```bash
wacli --store "$HOME/.wacli" sync --follow
wacli --store "$HOME/.wacli" chats list --limit 20 --query "name or number"
wacli --store "$HOME/.wacli" messages search "query" --limit 20 --chat <jid>
wacli --store "$HOME/.wacli" messages search "invoice" --after 2025-01-01 --before 2025-12-31
```

Backfill a bounded chat:

```bash
wacli --store "$HOME/.wacli" history backfill --chat <jid> --requests 2 --count 50
```

Direct JIDs look like `<number>@s.whatsapp.net` and group JIDs like `<id>@g.us`; resolve them with `chats list` instead of guessing.

Send the exact user-authorized content:

```bash
wacli --store "$HOME/.wacli" send text --to "+14155551212" --message "Hello! Are you free at 3pm?"
wacli --store "$HOME/.wacli" send text --to "1234567890-123456789@g.us" --message "Running 5 min late."
wacli --store "$HOME/.wacli" send file --to "+14155551212" --file "$HOME/Documents/agenda.pdf" --caption "Agenda"
```
