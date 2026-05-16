#!/usr/bin/env bash
# verify.sh — run student solution and check structural markers.

set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$LAB_DIR"

if [ ! -d ".venv" ]; then
  echo "verify: .venv not found. Run ./setup.sh first." >&2
  exit 2
fi

# Smaller N for verify, to keep CI/local checks under a few seconds.
OUT="$(.venv/bin/python templates/solution.py --n 50000 2>&1)"
echo "$OUT"

fail=0
for marker in "LinkedList" "list\[int\]" "array.array" "sum ms" "bytes/elem"; do
  if ! echo "$OUT" | grep -Eq "$marker"; then
    echo "verify: missing marker '$marker' in output." >&2
    fail=1
  fi
done

rows="$(echo "$OUT" | grep -Ec "^\|[[:space:]]*(LinkedList|list\[int\]|array\.array)")"
if [ "$rows" -lt 3 ]; then
  echo "verify: expected 3 container rows, got $rows." >&2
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
