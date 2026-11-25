#!/bin/sh
# Project checks: lint, format, tests, and schema validation once the package exists.
# Used by the Claude Code PostToolUse hook and the git pre-commit hook.
set -e
exec 1>&2
cd "$(dirname "$0")/.."

uv run ruff check --quiet .
uv run ruff format --check --quiet .
uv run pytest -q --no-header
if [ -d landscape ]; then
  uv run landscape validate
fi
