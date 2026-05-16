#!/usr/bin/env bash
# verify.sh — run student solution and check structural markers in output.
# We do NOT match exact numbers: timing is machine-dependent.

set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$LAB_DIR"

if [ ! -d ".venv" ]; then
  echo "verify: .venv not found. Run ./setup.sh first." >&2
  exit 2
fi

OUT="$(.venv/bin/python templates/solution.py --sizes 10000,50000,100000 2>&1)"
echo "$OUT"

# Sanity markers: solution must print a benchmark table with the four columns.
fail=0
for marker in "list.append" "list.insert" "deque.append" "deque.appendleft"; do
  if ! echo "$OUT" | grep -q "$marker"; then
    echo "verify: missing column marker '$marker' in output." >&2
    fail=1
  fi
done

# Must have at least three N rows, one per size.
rows="$(echo "$OUT" | grep -E "^\|[[:space:]]*[0-9]+" | wc -l | tr -d '[:space:]')"
if [ "$rows" -lt 3 ]; then
  echo "verify: expected >= 3 benchmark rows, got $rows." >&2
  fail=1
fi

# Must have a "not implemented" check: TODO stubs should be replaced.
if echo "$OUT" | grep -qi "not implemented"; then
  echo "verify: solution still contains 'not implemented' stubs." >&2
  fail=1
fi

if [ "$fail" -ne 0 ]; then
  echo "verify: FAILED"
  exit 1
fi
echo "verify: OK"
