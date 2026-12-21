# HayQC

Django app for manual QC test suites (the "testbench"), extracted from HayOps. Apps:
`accounts` (email `User`, staff login), `core` (`SourceApplication`, CSP, rate limit, helpers),
`testbench` (models, views, REST API at `/api/`, MCP server at `/mcp`).

Postgres is the database and the cache (`django_cache`, created by `core.0001_initial`).
There is no Redis and no background worker; password-reset email is sent inline.

`core.SourceApplication` keeps its HayOps name, and the app label stays `testbench`, so
table names match HayOps and its data can be copied over (see README, "Moving from HayOps").
Don't rename them.

## ASGI and /mcp

The app image serves ASGI: gunicorn with uvicorn workers on `config/asgi.py`. `/mcp` is the
testbench MCP server, built on the official MCP SDK, which only speaks ASGI; every other path
goes to Django unchanged. `just server` uses runserver, which does not serve `/mcp` --
`docs/TESTBENCH.md` shows how to run it locally.

## Migrations

**Migrations must be backward-compatible with the code already running.** Additive changes
(new nullable column, new table) are fine. Destructive changes are a two-release
expand/contract: add the new shape and write to both in release N, drop the old shape in
release N+1.

**Never edit a migration that has been applied anywhere.** Renaming or rewriting one leaves
`django_migrations` pointing at a name that no longer exists, and the next deploy tries to
re-apply a change already in the schema.

Run `manage.py makemigrations --check --dry-run` before pushing (`just ci` does); a model
change without its migration passes tests locally and fails against a real schema.
`*/migrations/*` is excluded from ruff -- Django writes those.

## Config

`.env.example` is the only env template and lists every variable the app reads -- keep it in
sync when adding a `config(...)` call. Local Postgres is on host port 5533.
