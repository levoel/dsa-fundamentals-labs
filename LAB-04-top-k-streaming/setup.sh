#!/usr/bin/env bash
# Idempotent setup for LAB-04. Stdlib only.

set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$LAB_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3.13}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  PYTHON_BIN="python3"
fi

if [ ! -d ".venv" ]; then
  echo "Creating .venv using $PYTHON_BIN"
  "$PYTHON_BIN" -m venv .venv
fi

# shellcheck disable=SC1091
. .venv/bin/activate

python -m pip install --upgrade pip --quiet
# Stdlib only — heapq, collections, random.

echo "LAB-04 setup OK. Run:"
echo "  .venv/bin/python templates/solution.py"
