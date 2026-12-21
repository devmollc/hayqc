# HayQC

HayQC was extracted from [HayOps](https://github.com/devmollc/hayops), where it was the
`/testbench/` feature. It is a standalone Django app for keeping a shared manual QC
script for each of your applications, with a REST API and an MCP server so Claude can
read and update the scripts. Released under the [MIT license](LICENSE).

## Features

**QC testbench** (`/`) — a shared manual regression script per application: areas of
test cases, named test runs, live claims ("working on it"), pass/fail/blocked results
with notes kept as each case's history, and prefilled GitHub issues for failures. Cases
are edited in the UI, imported and exported as JSON, or managed through a
token-authenticated REST API (`/api/`).

**MCP server** (`/mcp`) — lets Claude download, validate and update an application's QC
suite, with a best-practice guide and the suite's JSON schema. It is built on the official
MCP SDK, which only speaks ASGI, so the app runs as ASGI. Setup and usage:
[docs/TESTBENCH.md](docs/TESTBENCH.md).

Around that: staff-only email/password sign-in with password reset, personal API tokens
(`/tokens/`), the Django admin (where applications are created), a health check at
`/ht/`, and an in-app guide at `/help/`.

## Stack

Django 5.2 · PostgreSQL (data and cache) · HTMX 2 + Alpine 3 + Tailwind
(django-tailwind-cli) · DRF (REST API) · MCP Python SDK (`/mcp`) · gunicorn with uvicorn
workers (ASGI) · Docker. There is no Redis and no background worker.

## Local development

Requires [uv](https://docs.astral.sh/uv/), [just](https://just.systems/) and Docker.

```bash
cp .env.example .env
just setup          # install deps, start Postgres, migrate, build CSS
just seed           # dev admin login and an example application
just dev            # dev server + Tailwind watcher
```

Then open <http://localhost:8000/> and sign in as `admin@hayqc.local` / `admin123`.

Notes:
- Docker maps Postgres to host port **5533**; `.env` must contain `DATABASE_PORT=5533`.
- Password-reset email prints to the console in development.
- `just seed` refuses to run unless `DEBUG=True`; its admin password is public.
- `just server` (runserver) does not serve `/mcp`; see [docs/TESTBENCH.md](docs/TESTBENCH.md)
  for running the ASGI app locally.
- Applications are created in the Django admin (Source applications). Every active
  application gets its own board.
- An application whose slug is `admin`, `help`, `accounts`, `api`, `ht` or `tokens` would be
  shadowed by that route; pick another slug.

## Testing

```bash
just test           # pytest; fixtures live in the root conftest.py
just ci             # lint + format check + django check + migration check + tests
```

If you run suites in parallel, isolate the test database per run:
`DATABASE_NAME=hayqc_<name> uv run pytest ...`.

## Deployment

The app ships as one Docker image (`Dockerfile`): it runs `migrate`, then gunicorn with
uvicorn workers on `config.asgi:application`. Provide Postgres and the environment
variables below; `.env.example` lists every variable the app reads.

Pushing to the `test` branch runs `.github/workflows/deploy-test.yml`: CI, then build the
image to GHCR and run the `TEST_DEPLOY_COMMAND` repository variable on `TEST_SERVER_HOST`
over SSH (`SERVER_USER`, secret `TEST_SERVER_SSH_KEY`). Drop the workflow if you deploy
another way.

- Required in production: `SECRET_KEY`, `ALLOWED_HOSTS` (the serving host, plus
  `localhost` for a container health check), `CSRF_TRUSTED_ORIGINS`, `ADMIN_DOMAIN`
  (the serving host; `/mcp` only answers on it), `SITE_URL`, the `DATABASE_*` variables,
  and `EMAIL_BACKEND`/`EMAIL_HOST*`/`DEFAULT_FROM_EMAIL` if you want password reset to work.
- Production settings redirect to HTTPS, so health checks need `X-Forwarded-Proto: https`.
- Behind a CDN or reverse proxy, set `CLIENT_IP_HEADER` (e.g. `HTTP_CF_CONNECTING_IP`) so
  login rate limits see real client addresses, but only if the app is unreachable except
  through that proxy.

## Moving from HayOps

Table names are unchanged, so existing data copies over as-is. In HayQC, run `migrate`
first, then copy rows from the HayOps database into the same tables:

- `core_sourceapplication`: only the columns HayQC keeps (`id`, `created_at`,
  `updated_at`, `name`, `slug`, `is_active`, `github_repo`); the rest are HayOps-only.
- `accounts_user`: all rows (test results, claims and API tokens point at users).
- every `testbench_*` table.

Copy them in that order, keep the ids, and afterwards reset each table's id sequence
(`SELECT setval(pg_get_serial_sequence('<table>', 'id'), max(id)) FROM <table>`).
`pg_dump --data-only -t accounts_user -t 'testbench_*'` covers the whole tables;
use `\copy (SELECT id, created_at, updated_at, name, slug, is_active, github_repo FROM
core_sourceapplication) ...` for the trimmed one.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities privately as
described in [SECURITY.md](SECURITY.md), not in public issues.

## License

[MIT](LICENSE).
