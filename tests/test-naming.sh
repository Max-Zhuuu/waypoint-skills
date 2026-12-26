#!/usr/bin/env bash
# MAX-14: Verify naming consistency across mode definitions, SKILL.md directories,
# and the plugin manifest.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ERRORS=0

# ---------------------------------------------------------------------------
# 1. Each modes/*.json (excluding schema files) has a "mode" field matching
#    the JSON filename (sans .json extension).
# ---------------------------------------------------------------------------
echo "--- Check 1: mode field matches filename ---"
for f in "$REPO_ROOT"/modes/*.json; do
  base="$(basename "$f" .json)"
  # Skip schema files
  if [[ "$base" == *.schema ]]; then
    echo "SKIP: $base (schema)"
    continue
  fi

  mode_field=$(python3 -c "
import json, sys
with open(sys.argv[1]) as fh:
    d = json.load(fh)
print(d.get('mode', ''))
" "$f" 2>/dev/null) || {
    echo "FAIL: $f is not valid JSON"
    ERRORS=$((ERRORS + 1))
    continue
  }

  if [[ "$mode_field" != "$base" ]]; then
    echo "FAIL: $f mode field '$mode_field' does not match filename '$base'"
    ERRORS=$((ERRORS + 1))
  else
    echo "OK: $base"
  fi
done

# ---------------------------------------------------------------------------
# 2. For each modes/*/SKILL.md directory, a matching modes/<dirname>.json exists.
#    Exempt: overrides, get-it-done (these are not modes).
# ---------------------------------------------------------------------------
echo ""
echo "--- Check 2: SKILL.md directories have matching JSON ---"
EXEMPT="overrides get-it-done"
for skill_dir in "$REPO_ROOT"/modes/*/; do
  dirname="$(basename "$skill_dir")"
  # Skip if no SKILL.md
  [[ -f "$skill_dir/SKILL.md" ]] || continue
  # Skip exempt directories
  if echo "$EXEMPT" | grep -qw "$dirname"; then
    echo "SKIP: $dirname (exempt)"
    continue
  fi
  json_file="$REPO_ROOT/modes/$dirname.json"
  nested_json="$REPO_ROOT/modes/$dirname/$dirname.json"
  if [[ -f "$json_file" ]]; then
    echo "OK: $dirname (top-level)"
  elif [[ -f "$nested_json" ]]; then
    echo "OK: $dirname (nested)"
  else
    echo "FAIL: modes/$dirname/ has SKILL.md but no modes/$dirname.json or modes/$dirname/$dirname.json"
    ERRORS=$((ERRORS + 1))
  fi
done

# ---------------------------------------------------------------------------
# 3. Each mode listed in .claude-plugin/plugin.json modes array exists as a
#    file and is valid JSON.
# ---------------------------------------------------------------------------
echo ""
echo "--- Check 3: plugin.json modes array entries exist and are valid JSON ---"
PLUGIN_JSON="$REPO_ROOT/.claude-plugin/plugin.json"
if [[ ! -f "$PLUGIN_JSON" ]]; then
  echo "SKIP: .claude-plugin/plugin.json not found"
else
  mode_paths=$(python3 -c "
import json, sys
with open(sys.argv[1]) as fh:
    d = json.load(fh)
for p in d.get('modes', []):
    print(p)
" "$PLUGIN_JSON")

  while IFS= read -r rel_path; do
    [[ -z "$rel_path" ]] && continue
    abs_path="$REPO_ROOT/${rel_path#./}"
    if [[ ! -f "$abs_path" ]]; then
      echo "FAIL: plugin.json references '$rel_path' but file does not exist"
      ERRORS=$((ERRORS + 1))
      continue
    fi
    if ! python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$abs_path" 2>/dev/null; then
      echo "FAIL: plugin.json references '$rel_path' but it is not valid JSON"
      ERRORS=$((ERRORS + 1))
      continue
    fi
    echo "OK: $rel_path"
  done <<< "$mode_paths"
fi

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
echo ""
if [[ $ERRORS -gt 0 ]]; then
  echo "FAILED: $ERRORS error(s)"
  exit 1
else
  echo "PASSED: all naming checks passed"
fi
