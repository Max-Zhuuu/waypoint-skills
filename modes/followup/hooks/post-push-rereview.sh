#!/usr/bin/env bash
# PostToolUse hook for Bash: detect git push to a branch whose PR already has
# a stand-in review or follow-up review comment, and remind the agent to
# run /followup for a delta re-review.
#
# Install: add to .claude/settings.json under hooks.PostToolUse with matcher "Bash"

set -euo pipefail

input="$(cat)"

command="$(echo "$input" | jq -r '.tool_input.command // empty' 2>/dev/null)" || true

if [ -z "$command" ]; then
  exit 0
fi

# Only trigger on git push (not gh pr create - that's self-review's territory)
is_push=false
case "$command" in
  *"git push"*)
    is_push=true
    ;;
esac

if ! "$is_push"; then
  exit 0
fi

# Must be on a feature branch
branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null)" || exit 0
case "$branch" in
  beta|main|master)
    exit 0
    ;;
esac

# Check if there's an open PR for this branch with a review comment
pr_number="$(gh pr view "$branch" --json number --jq .number 2>/dev/null)" || exit 0

if [ -z "$pr_number" ]; then
  exit 0
fi

# Check if the PR has a stand-in review or follow-up review comment
has_review="$(gh pr view "$pr_number" --json comments --jq '
  [.comments[] | select(
    (.body | test("Stand-in review|Follow-up review"))
    and (.author.login != "linear-code")
  )] | length
' 2>/dev/null)" || exit 0

if [ "$has_review" = "0" ] || [ -z "$has_review" ]; then
  exit 0
fi

# Find the last reviewed commit from comments
last_reviewed="$(gh pr view "$pr_number" --json comments --jq '
  [.comments[] | select(
    .body | test("on head `[a-f0-9]+`|delta from `[a-f0-9]+`")
  ) | .body | capture("on head `(?<commit>[a-f0-9]+)`") | .commit] | last
' 2>/dev/null)" || true

current_head="$(git rev-parse HEAD 2>/dev/null)" || exit 0

# If we're at the same commit as the last review, skip
if [ "${last_reviewed:-}" = "${current_head:0:${#last_reviewed}}" ]; then
  exit 0
fi

# Cooldown: once per 10 minutes
marker_dir="${CLAUDE_SESSION_DIR:-/tmp}/followup-markers"
cooldown="$marker_dir/cooldown"
if [ -f "$cooldown" ]; then
  now="$(date +%s)"
  last="$(stat -f %m "$cooldown" 2>/dev/null || stat -c %Y "$cooldown" 2>/dev/null || echo 0)"
  elapsed=$(( now - last ))
  if [ "$elapsed" -lt 600 ]; then
    exit 0
  fi
fi

mkdir -p "$marker_dir"
touch "$cooldown"

cat >&2 <<MSG

--- followup re-review ---
PR #${pr_number} has a stand-in review but HEAD moved since.
Run /followup to:
  1. Delta: diff since last reviewed commit (${last_reviewed:-unknown})
  2. Re-review: focused review on the delta
  3. Comment: post follow-up findings on the PR
  4. Update: patch stale claims in the PR body
Then /ship when clean.
---

MSG

exit 0
