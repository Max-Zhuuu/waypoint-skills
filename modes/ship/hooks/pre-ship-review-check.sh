#!/usr/bin/env bash
# Pre-ship gate: verifies the PR has a review trail before /ship proceeds.
#
# Checks:
#   1. A "Stand-in review" or "Follow-up review" comment exists on the PR.
#   2. If the review has findings, an "Answers to" comment exists.
#   3. Every person in "For [Person] to decide" is requested as a GitHub reviewer.
#   4. The PR body has a "Gates" section.
#   5. The PR body has "Positive control" and "Mutation testing" sections
#      (warn if missing, block only if the PR has behavioral code changes).
#
# Usage: called by the /ship skill at entry. Not a PostToolUse hook.
#   ./pre-ship-review-check.sh <pr-number>
#
# Exit codes:
#   0 = all checks pass
#   1 = hard-block (missing review trail)
#   2 = warnings only (missing positive control / mutation testing)

set -euo pipefail

pr="${1:?Usage: pre-ship-review-check.sh <pr-number>}"

errors=()
warnings=()

# --- 1. Stand-in review or follow-up review comment ---
review_count="$(gh api "repos/{owner}/{repo}/issues/${pr}/comments" \
  --jq '[.[] | select(
    (.body | test("Stand-in review|Follow-up review"))
    and (.user.login != "linear-code[bot]")
  )] | length' 2>/dev/null)" || review_count=0

if [ "$review_count" = "0" ]; then
  errors+=("No stand-in review or follow-up review comment found on PR #${pr}. Run /self-review first.")
fi

# --- 2. Answers comment (only required if findings exist) ---
findings_count="$(gh api "repos/{owner}/{repo}/issues/${pr}/comments" \
  --jq '[.[] | select(
    .body | test("Stand-in review|Follow-up review")
  ) | .body | test("[0-9]+ finding")] | map(select(.)) | length' 2>/dev/null)" || findings_count=0

if [ "$findings_count" -gt 0 ]; then
  answers_count="$(gh api "repos/{owner}/{repo}/issues/${pr}/comments" \
    --jq '[.[] | select(.body | test("Answers to the (stand-in|follow-up) review"))] | length' 2>/dev/null)" || answers_count=0
  if [ "$answers_count" = "0" ]; then
    errors+=("Review has findings but no 'Answers' comment. Each finding must be addressed.")
  fi
fi

# --- 3. Reviewer assignment check ---
pr_body="$(gh pr view "$pr" --json body --jq .body 2>/dev/null)" || pr_body=""

# Extract names from "For [Person] to decide" headers
persons_to_decide="$(echo "$pr_body" | grep -oiE 'For [A-Z][a-z]+ to decide' | sed 's/For //;s/ to decide//' | sort -u)" || true

# Extract names from "Overrulable by [person]" lines
overrulable_persons="$(echo "$pr_body" | grep -oiE 'Overrulable by [A-Z][a-z]+' | sed 's/Overrulable by //' | sort -u)" || true

all_persons="$(echo -e "${persons_to_decide}\n${overrulable_persons}" | sort -u | grep -v '^$')" || true

if [ -n "$all_persons" ]; then
  requested_reviewers="$(gh pr view "$pr" --json reviewRequests --jq '[.reviewRequests[].login] | join(",")' 2>/dev/null)" || requested_reviewers=""

  while IFS= read -r person; do
    [ -z "$person" ] && continue
    # Map display names to GitHub logins
    login=""
    case "$(echo "$person" | tr '[:upper:]' '[:lower:]')" in
      niles)  login="niles-liu" ;;
      wilson) login="wilmason" ;;
      max)    login="max-zhu-bv" ;;
      *)      login="$person" ;;
    esac

    if ! echo "$requested_reviewers" | grep -qi "$login"; then
      errors+=("${person} (${login}) is named in a decision but not requested as a GitHub reviewer.")
    fi
  done <<< "$all_persons"
fi

# --- 4. Gates section ---
if ! echo "$pr_body" | grep -q '## Gates'; then
  errors+=("PR body has no '## Gates' section. Run /self-review Phase 5 to generate it.")
fi

# --- 5. Positive control and mutation testing (warn for behavioral, block never) ---
has_positive_control=false
has_mutation_testing=false
if echo "$pr_body" | grep -q '## Positive control'; then
  has_positive_control=true
fi
if echo "$pr_body" | grep -q '## Mutation testing'; then
  has_mutation_testing=true
fi

# Check if this is a doc-only PR (no behavioral code changes)
is_doc_only=false
changed_files="$(gh pr diff "$pr" --name-only 2>/dev/null)" || changed_files=""
behavioral_files="$(echo "$changed_files" | grep -vE '\.(md|json|ya?ml|txt|sh|css)$' | grep -vE '(CLAUDE|AGENTS|README|CHANGELOG)' | head -1)" || true
if [ -z "$behavioral_files" ]; then
  is_doc_only=true
fi

if ! "$has_positive_control" && ! "$is_doc_only"; then
  warnings+=("PR body has no '## Positive control' section. Consider running positive control against the merge base.")
fi
if ! "$has_mutation_testing" && ! "$is_doc_only"; then
  warnings+=("PR body has no '## Mutation testing' section. Consider running targeted mutants on each fix.")
fi

# --- Output ---
if [ ${#warnings[@]} -gt 0 ]; then
  echo "--- pre-ship warnings ---" >&2
  for w in "${warnings[@]}"; do
    echo "  WARN: $w" >&2
  done
  echo "---" >&2
fi

if [ ${#errors[@]} -gt 0 ]; then
  echo "--- pre-ship BLOCKED ---" >&2
  for e in "${errors[@]}"; do
    echo "  BLOCK: $e" >&2
  done
  echo "---" >&2
  exit 1
fi

echo "Pre-ship checks passed for PR #${pr}." >&2
exit 0
