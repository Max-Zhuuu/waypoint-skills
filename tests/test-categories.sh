#!/usr/bin/env bash
# Verify skill-categories.txt and plugin.json are consistent with the v4 mode structure.
#   1. Every listed category directory exists.
#   2. plugin.json mode entries point to existing JSON files.
#   3. plugin.json schema entries point to existing JSON files.
#   4. CI triggers on the modes directory.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LIST="$REPO_ROOT/skill-categories.txt"
ERRORS=0
fail() { echo "FAIL: $1"; ERRORS=$((ERRORS + 1)); }

[[ -f "$LIST" ]] || { echo "FAIL: skill-categories.txt missing"; exit 1; }
categories=$(grep -vE '^[[:space:]]*(#|$)' "$LIST" | tr -d '\r')

# 1. Every listed category directory exists.
while IFS= read -r c; do
  [[ -d "$REPO_ROOT/$c" ]] || fail "category '$c' in skill-categories.txt has no directory"
done <<<"$categories"

# 2. plugin.json mode entries point to valid JSON files.
plugin="$REPO_ROOT/.claude-plugin/plugin.json"
while IFS= read -r e; do
  path="$REPO_ROOT/$e"
  [[ -f "$path" ]] || fail "plugin.json modes lists '$e', which does not exist"
  python3 -c "import json; json.load(open('$path'))" 2>/dev/null || fail "plugin.json modes '$e' is not valid JSON"
done < <(python3 -c 'import json,sys; [print(s.removeprefix("./")) for s in json.load(open(sys.argv[1])).get("modes",[])]' "$plugin")

# 3. plugin.json schema entries point to valid JSON files.
while IFS= read -r e; do
  path="$REPO_ROOT/$e"
  [[ -f "$path" ]] || fail "plugin.json schemas lists '$e', which does not exist"
  python3 -c "import json; json.load(open('$path'))" 2>/dev/null || fail "plugin.json schemas '$e' is not valid JSON"
done < <(python3 -c 'import json,sys; [print(s.removeprefix("./")) for s in json.load(open(sys.argv[1])).get("schemas",[])]' "$plugin")

# 4. plugin.json override entries point to valid JSON files.
while IFS= read -r e; do
  [[ -z "$e" ]] && continue
  path="$REPO_ROOT/$e"
  [[ -f "$path" ]] || fail "plugin.json overrides lists '$e', which does not exist"
  python3 -c "import json; json.load(open('$path'))" 2>/dev/null || fail "plugin.json overrides '$e' is not valid JSON"
done < <(python3 -c 'import json,sys; [print(s.removeprefix("./")) for s in json.load(open(sys.argv[1])).get("overrides",[])]' "$plugin")

# 5. CI runs on modes directory changes.
ci="$REPO_ROOT/.github/workflows/test-skills.yml"
grep -qF "'modes/**'" "$ci" || fail "test-skills.yml paths miss 'modes/**'"
grep -qF 'skill-categories.txt' "$ci" || fail "test-skills.yml paths miss 'skill-categories.txt'"

if [[ $ERRORS -gt 0 ]]; then
  echo ""
  echo "FAILED: $ERRORS error(s)"
  exit 1
fi
echo "PASSED: skill categories consistent ($(wc -l <<<"$categories" | tr -d ' ') categories)"
