#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/backend"
PY=".venv/Scripts/python"
[ -x "$PY" ] || PY=".venv/bin/python"

echo "=== 1. Unit tests (pure rules — no server, no DB) ==="
"$PY" -m pytest tests/test_rules.py -v

echo "=== 2. PostgreSQL integration tests (real DB + bound params) ==="
"$PY" -m pytest tests/test_pg_integration.py -v

echo "=== 3. API contract tests (both Memory and PostgreSQL adapters) ==="
"$PY" -m pytest tests/test_api.py -v

echo "=== 4. Black-box End-to-End test (live server -> PostgreSQL) ==="
"$PY" -m pytest tests/test_e2e.py -v
