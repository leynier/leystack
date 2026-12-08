# psql Recipes

Unless noted, `psql` flags are the same from Bash, PowerShell, and CMD. Use `./path/file.sql` on Unix-like shells and `.\path\file.sql` or quoted Windows paths from PowerShell/CMD. Use existing `.pgpass` credentials or securely inject `PGPASSWORD` into the child process before these commands; never write a secret value into shell command text.

## Connectivity Probes

```bash
psql -X -w -h <host> -p 5432 -U <user> -d <database> -c "SELECT version();"
psql -X -w -h <host> -p 5432 -U <user> -d <database> -c "SELECT current_database();"
```

## Inspect Databases and Tables

```bash
psql -X -w -h <host> -p 5432 -U <user> -d postgres -c "SELECT datname FROM pg_database ORDER BY 1;"
psql -X -w -h <host> -p 5432 -U <user> -d <database> -c "SELECT schemaname, tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog', 'information_schema') ORDER BY 1, 2 LIMIT 50;"
```

## Execute SQL Files

```bash
psql -X -w -h <host> -p 5432 -U <user> -d <database> -v ON_ERROR_STOP=1 -f ./sql/001-create-report.sql
psql -X -w -h <host> -p 5432 -U <user> -d <database> -v ON_ERROR_STOP=1 -f ./sql/migration.sql
```

## Use Script Variables

Command:

```bash
psql -X -w -h <host> -p 5432 -U <user> -d <database> -v ON_ERROR_STOP=1 -v schema=public -v days_back=7 -f ./sql/activity.sql
```

`activity.sql` example:

```sql
SELECT COUNT(*) AS events
FROM :"schema".user_events
WHERE created_at >= CURRENT_TIMESTAMP - (:'days_back')::int * INTERVAL '1 day';
```

## Export CSV

```bash
psql -X -w -q -h <host> -p 5432 -U <user> -d <database> -v ON_ERROR_STOP=1 --csv -c "SELECT id, name, email FROM users;" -o ./users.csv
```

Flags:

- `--csv`: CSV format with RFC-style quoting.
- `-q`: suppress banners that would mix into the file.
- `-o`: write query output to a file.

Client-side file copy when the result should land on the machine running `psql`:

```bash
psql -X -w -h <host> -p 5432 -U <user> -d <database> -c "\copy (SELECT id, name, email FROM users) TO './users.csv' WITH CSV HEADER"
```

## CI Fail-Fast Pattern

```bash
psql -X -w -q -h <host> -p 5432 -U <user> -d <database> -v ON_ERROR_STOP=1 -f ./sql/healthcheck.sql
```

Behavior:

- `-v ON_ERROR_STOP=1` stops on the first SQL error and exits 3 for script errors.
- `-w` fails instead of prompting when no password is available.

## Safe Credential Handling

Prefer:

- `~/.pgpass` on Unix or `%APPDATA%\postgresql\pgpass.conf` on Windows (`hostname:port:database:username:password`).
- Secret-managed `PGPASSWORD` for the process in CI.

Keep passwords off the command line and out of URIs, shared scripts, and logs.
