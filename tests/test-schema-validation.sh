#!/usr/bin/env bash
# Validate JSON data files against their JSON Schemas using Python jsonschema.
#
# Checks:
#   - modes/*.json (excluding *schema*) against modes/mode.schema.json
#   - modes/overrides/*.json (excluding *schema*) against modes/overrides/override.schema.json
#   - **/linear-profile.json against modes/linear-profile.schema.json (if schema exists)
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ERRORS=0

validate() {
  local schema="$1"
  local datafile="$2"

  result=$(python3 -c "
import json, jsonschema, sys
with open(sys.argv[1]) as f:
    schema = json.load(f)
with open(sys.argv[2]) as f:
    data = json.load(f)
try:
    jsonschema.validate(data, schema)
    print('OK')
except jsonschema.ValidationError as e:
    print('FAIL: ' + e.message)
" "$schema" "$datafile" 2>&1)

  if [[ "$result" == OK ]]; then
    echo "OK: $datafile"
  else
    echo "FAIL: $datafile - ${result#FAIL: }"
    ERRORS=$((ERRORS + 1))
  fi
}

# --- modes/*.json against mode.schema.json ---
mode_schema="$REPO_ROOT/modes/mode.schema.json"
if [[ ! -f "$mode_schema" ]]; then
  echo "FAIL: mode schema not found at $mode_schema"
  exit 1
fi

while IFS= read -r f; do
  [[ -z "$f" ]] && continue
  basename="$(basename "$f")"
  [[ "$basename" == *schema* ]] && continue
  # Skip overrides and references (handled separately or not modes)
  case "$f" in
    */overrides/*|*/references/*|*/hooks/*) continue ;;
  esac
  # Only validate files that have a "mode" key
  python3 -c "import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if 'mode' in d else 1)" "$f" 2>/dev/null || continue
  validate "$mode_schema" "$f"
done < <(find "$REPO_ROOT/modes" -name "*.json" -not -path "*/node_modules/*" | sort)

# --- modes/overrides/*.json against override.schema.json ---
override_schema="$REPO_ROOT/modes/overrides/override.schema.json"
if [[ -f "$override_schema" ]]; then
  for f in "$REPO_ROOT"/modes/overrides/*.json; do
    [[ ! -f "$f" ]] && continue
    basename="$(basename "$f")"
    [[ "$basename" == *schema* ]] && continue
    validate "$override_schema" "$f"
  done
else
  echo "SKIP: override schema not found at $override_schema"
fi

# --- **/linear-profile.json against linear-profile.schema.json ---
lp_schema="$REPO_ROOT/modes/linear-profile.schema.json"
if [[ -f "$lp_schema" ]]; then
  while IFS= read -r f; do
    [[ -z "$f" ]] && continue
    validate "$lp_schema" "$f"
  done < <(find "$REPO_ROOT" -name "linear-profile.json" -not -path "*/node_modules/*" 2>/dev/null)
else
  echo "SKIP: linear-profile schema not found at $lp_schema"
fi

echo ""
if [[ $ERRORS -gt 0 ]]; then
  echo "FAILED: $ERRORS schema validation error(s)"
  exit 1
else
  echo "PASSED: all JSON files valid against their schemas"
fi
