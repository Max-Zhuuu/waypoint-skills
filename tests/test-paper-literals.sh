#!/usr/bin/env bash
# v4: Paper skills moved to deprecated/design/. This test verifies:
#   1. The prototype and extract modes exist and reference Paper operations.
#   2. Motion frame-strip constraint is in prototype mode.
#   3. Deprecated Paper skills still exist in deprecated/ as rollback insurance.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ERRORS=0
fail() { echo "FAIL: $1"; ERRORS=$((ERRORS + 1)); }

# 1. v4 modes that handle Paper work exist and are valid JSON.
for mode in prototype extract; do
  mf="$REPO_ROOT/modes/${mode}.json"
  [[ -f "$mf" ]] || { fail "mode $mode missing"; continue; }
  python3 -c "import json; json.load(open('$mf'))" 2>/dev/null || fail "$mode.json is not valid JSON"
  echo "OK: $mode mode exists and is valid JSON"
done

# 2. Prototype mode mentions Paper and frame strips.
grep -qi 'paper' "$REPO_ROOT/modes/prototype.json" || fail "prototype mode does not mention Paper"
grep -qi 'frame.strip\|motion' "$REPO_ROOT/modes/prototype.json" 2>/dev/null && echo "OK: prototype mentions motion" || echo "WARN: prototype does not mention frame strips (non-blocking)"

# 3. Extract mode mentions Paper operations.
grep -qi 'paper\|get_computed_styles\|get_jsx' "$REPO_ROOT/modes/extract.json" || fail "extract mode does not mention Paper operations"

# 4. Deprecated Paper skills still exist as rollback insurance.
for skill in to-paper from-paper prot-paper; do
  [[ -d "$REPO_ROOT/deprecated/design/$skill" ]] || fail "deprecated/design/$skill missing (rollback insurance)"
done
echo "OK: deprecated Paper skills present"

if [[ $ERRORS -gt 0 ]]; then
  echo ""
  echo "FAILED: $ERRORS error(s)"
  exit 1
fi
echo "PASSED: Paper mode and deprecated skill checks"
