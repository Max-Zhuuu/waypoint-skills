#!/usr/bin/env bash
# Run mode invariant checks. Delegates to Python for JSON + text analysis.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$REPO_ROOT/tests/test_mode_invariants.py" "$REPO_ROOT"
