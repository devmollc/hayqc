# HayQC - Task Runner

set dotenv-load

# Default: list available recipes
default:
    @just --list

# --- Setup ---

# Install all dependencies
install:
    uv sync --extra dev

# Start Docker services (PostgreSQL)
up:
    docker compose up -d

# Stop Docker services
down:
    docker compose down

# Full project setup: install deps, start services, migrate, build CSS
setup: install up
    sleep 2
    just migrate
    just tailwind

# --- Django ---

# Run the development server. runserver does not serve /mcp; see docs/TESTBENCH.md.
server:
    uv run python manage.py runserver 127.0.0.1:8000

# Run migrations
migrate:
    uv run python manage.py migrate

# Generate new migrations
makemigrations *ARGS:
    uv run python manage.py makemigrations {{ ARGS }}

# Create a superuser
createsuperuser:
    uv run python manage.py createsuperuser

# Open Django shell
shell:
    uv run python manage.py shell

# Fail if a model change has no migration
migrations-check:
    uv run python manage.py makemigrations --check --dry-run

# Run Django system checks
check:
    uv run python manage.py check

# Collect static files
collectstatic:
    uv run python manage.py collectstatic --noinput

# --- Tailwind ---

# Build Tailwind CSS
tailwind:
    uv run python manage.py tailwind build

# Watch Tailwind CSS for changes (dev mode)
tailwind-watch:
    uv run python manage.py tailwind watch

# --- Testing ---

# Run all tests
test *ARGS:
    uv run pytest {{ ARGS }}

# Run tests with verbose output
test-verbose *ARGS:
    uv run pytest -v {{ ARGS }}

# --- Linting ---

# Run ruff linter
lint:
    uv run ruff check .

# Fix linting issues automatically
lint-fix:
    uv run ruff check --fix .

# Format code with ruff
fmt:
    uv run ruff format .

# Check formatting without modifying files
fmt-check:
    uv run ruff format --check .

# --- Development ---

# Run server + tailwind watcher concurrently
dev:
    #!/usr/bin/env bash
    echo "  - HayQC: http://localhost:8000/"
    echo ""
    echo "Press Ctrl+C to stop all services"
    trap 'kill 0' EXIT
    (just tailwind-watch 2>&1 | sed 's/^/[tailwind] /') &
    (just server 2>&1 | sed 's/^/[django]   /') &
    wait

# Reset the database (destructive!)
[confirm("This will destroy all data. Continue?")]
db-reset:
    docker compose down -v
    docker compose up -d
    sleep 2
    just migrate

# Seed example data: dev admin login and an example application (DEBUG only)
seed:
    uv run python manage.py seed_example

# --- CI ---

# Run all CI checks
ci: lint fmt-check check migrations-check test
