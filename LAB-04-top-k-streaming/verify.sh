#!/usr/bin/env bash
# verify.sh — run student solution and check structural markers.

set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$LAB_DIR"

if [ ! -d ".venv" ]; then
  echo "verify: .venv not found. Run ./setup.sh first." >&2
  exit 2
fi

# Small N for verification: 50_000 events, 5_000 users.
OUT="$(.venv/bin/python templates/solution.py --events 50000 --users 5000 --k 10 2>&1)"
echo "$OUT"

fail=0
for marker in "top_k_sort" "top_k_nlargest" "top_k_custom_heap" "top_k:"; do
  if ! echo "$OUT" | grep -q "$marker"; then
    echo "verify: missing marker '$marker' in output." >&2
    fail=1
  fi
done

# All three methods must agree.
if ! echo "$OUT" | grep -q "identical across all three methods: True"; then
  echo "verify: methods disagree on the top-K — answers must match." >&2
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
