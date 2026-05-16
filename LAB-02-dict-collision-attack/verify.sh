#!/usr/bin/env bash
# verify.sh — run student solution and check structural markers.

set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$LAB_DIR"

if [ ! -d ".venv" ]; then
  echo "verify: .venv not found. Run ./setup.sh first." >&2
  exit 2
fi

# Verify runs with small N to stay fast even with BadHash.
OUT="$(.venv/bin/python templates/solution.py --sizes 100,500,2000 2>&1)"
echo "$OUT"

fail=0
for marker in "int" "BadHash" "insert" "lookup"; do
  if ! echo "$OUT" | grep -q "$marker"; then
    echo "verify: missing marker '$marker' in output." >&2
    fail=1
  fi
done

rows="$(echo "$OUT" | grep -E "^\|[[:space:]]*[0-9]+" | wc -l | tr -d '[:space:]')"
if [ "$rows" -lt 6 ]; then
  echo "verify: expected >= 6 benchmark rows (3 sizes x 2+ types), got $rows." >&2
  fail=1
fi

if echo "$OUT" | grep -qi "not implemented"; then
  echo "verify: solution still contains 'not implemented' stubs." >&2
  fail=1
fi

if [ "$fail" -ne 0 ]; then
  echo "verify: FAILED"
  exit 1
fi
echo "verify: OK"
