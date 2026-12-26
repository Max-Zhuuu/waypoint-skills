#!/usr/bin/env bash
# PostToolUse hook for Bash: detect git push / gh pr create on a feature branch
# and remind the agent to run /self-review.
#
# This hook fires on every Bash call. It checks whether the command was a
# git push or gh pr create on a non-main/non-beta branch. If so, it writes
# a marker and emits a reminder message on stderr.
#
# Install: add to .claude/settings.json under hooks.PostToolUse with matcher "Bash"
# The self-review skill's JSON describes the full entry.

set -euo pipefail

# Read the tool input from stdin (Claude Code passes JSON on stdin for PostToolUse)
input="$(cat)"

# Extract the command that was run
command="$(echo "$input" | jq -r '.tool_input.command // empty' 2>/dev/null)" || true

if [ -z "$command" ]; then
  exit 0
fi

# Check if this was a git push or gh pr create
is_push=false
case "$command" in
  *"git push"*|*"gh pr create"*)
    is_push=true
    ;;
esac

if ! "$is_push"; then
  exit 0
fi

# Check we're on a feature branch (not beta or main)
branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null)" || exit 0
case "$branch" in
  beta|main|master)
    exit 0
    ;;
esac

# Check if /tdd or ultracode was active this session (marker file)
marker_dir="${CLAUDE_SESSION_DIR:-/tmp}/self-review-markers"
tdd_marker="$marker_dir/tdd-active"
review_done="$marker_dir/review-done-$(git rev-parse HEAD 2>/dev/null || echo unknown)"

# If review was already done for this commit, skip
if [ -f "$review_done" ]; then
  exit 0
fi

# Cooldown: don't remind more than once per 10 minutes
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

# Emit reminder on stderr (shown to the agent as a message)
cat >&2 <<'MSG'

--- self-review reminder ---
You just pushed a feature branch. Run /self-review to:
  1. Gather: fork tech-lead for context brief
  2. Review: /code-review high + tidy read
  3. Harden: fix-then-test commit pairs per finding
  4. Verify: mutation testing + positive control
  5. Draft: PR body with decisions, gates, mutants
  6. Post: stand-in review + answers + reviewer tag comments
Then /ship to deliver. /followup handles re-reviews after.
---

MSG

exit 0
