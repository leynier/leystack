---
name: psql
description: Run PostgreSQL queries and SQL scripts with psql, or diagnose psql connection and execution failures.
---

# psql

Use the requested database and the repository's connection configuration. Discover the installed client with `psql --version`; consult `psql --help` when a flag is unfamiliar or incompatible. A successful requested query can establish connectivity without an extra probe.

- Include `-X -w` on connections: ignore local psqlrc customization and fail instead of prompting for credentials.
- Use existing `.pgpass` / Windows `pgpass.conf`, or process-scoped secret injection through `PGPASSWORD`. Never put a password in a URI, command argument, logged assignment, or committed script.
- Make host, port, database, and user explicit. Preserve the environment's TLS requirements; do not weaken certificate validation to make a failing connection succeed.
- Use `-v ON_ERROR_STOP=1` for automated queries and scripts so SQL errors fail the process. Use `--csv` for CSV output when supported by the installed client.
- A request to inspect data does not authorize mutations. Honor the user's established scope and the target repository's production rules.

Use [query and export recipes](references/psql-recipes.md) when running SQL files, passing variables, exporting results, or handling credentials. Diagnose the observed failure rather than running a fixed checklist on every invocation. If tooling or credentials are unavailable, complete independent preparation and report the missing prerequisite.
