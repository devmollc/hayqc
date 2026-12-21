# Contributing

Thanks for helping. Bug reports, fixes and focused features are all welcome. For
anything large, open an issue first so we can agree on the shape before you build it.

## Setup

You need [uv](https://docs.astral.sh/uv/), [just](https://just.systems/) and Docker.

```bash
cp .env.example .env
just setup      # deps, Postgres on port 5533, migrations, CSS
just seed       # example data: admin@hayqc.local / admin123
just dev        # server + Tailwind watcher
```

`just --list` shows every recipe.

## Making a change

- Open your pull request against `main`.
- Add or update tests for behaviour you change. A bug fix should come with a test that
  fails without it.
- Keep the diff focused. Don't reformat files you didn't otherwise touch.
- Update `.env.example` when you add a setting, and the docs when you change
  behaviour they describe.

## Checks

CI runs these, and your pull request needs them green:

```bash
just ci     # ruff check, ruff format --check, manage.py check, makemigrations --check, pytest
```

## Migrations

Deploys can run old code against the new schema for a short window, so:

- Migrations must be backward-compatible with the code already running. Adding a
  table or a nullable column is fine. Dropping or renaming something takes two
  releases: add the new shape first, and remove the old one in a later release.
- Never edit or rename a migration that has been released. Add a new one instead.
- Commit the migration `makemigrations` generates as-is. `*/migrations/*` is
  excluded from ruff on purpose.

## Architecture in brief

- **Postgres does everything:** data and cache. There is no Redis and no job queue.
- **ASGI:** `/mcp` is the MCP SDK's own ASGI app; `config/asgi.py` routes it and sends
  every other path to Django.
- **Frontend:** server-rendered Django templates with HTMX, Alpine and Tailwind.
- The Django app label is `testbench`, and `core.SourceApplication` keeps its HayOps name,
  so database tables match HayOps.

## Security issues

Do not open a public issue. See [SECURITY.md](SECURITY.md).

## License

By contributing, you agree that your contributions are licensed under the
[MIT License](LICENSE).
