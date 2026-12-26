# /ship - Commit, Push, PR, Watch CI

Commit, push, open PR, watch CI, and ensure the branch lands cleanly.

## Usage

```
/ship                               # ship current branch
/ship --draft                       # open as draft PR
```

## What it does

1. **Pre-flight gate** (runs `hooks/pre-ship-review-check.sh` on the PR):
   - Verifies a "Stand-in review" or "Follow-up review" comment exists
   - Verifies an "Answers" comment exists when findings were reported
   - Verifies every person in "For [Person] to decide" is requested as a GitHub reviewer
   - Verifies the PR body has a "Gates" section
   - Warns if "Positive control" or "Mutation testing" sections are missing (non-doc PRs)
   - **Blocks on any missing review trail artifact.** Run `/self-review` first.
2. **Commits** staged changes with a conventional commit message
3. **Pushes** to remote with upstream tracking
4. **Opens PR** (if not already open) with summary, test plan, and Linear issue link
5. **Watches CI** until green or failed
6. **Updates Linear** issue status to "In Review"

## Requires

Hard prerequisite: `build` (code must be built and tested)

Hard prerequisite: `self-review` (the PR must have a review trail - stand-in review comment, answers, and reviewer tag).
The pre-flight gate checks for this automatically.
If the gate fails, run `/self-review` before retrying `/ship`.

For a draft PR (`/ship --draft`), the pre-flight gate is skipped.

## Hard rules

- Never force-push
- The pre-flight gate must pass before shipping (unless `--draft`)
- Every commit message must reference its Linear issue (e.g., MAP-123)
- PR description must include what changed, test plan, and a `Linear: MAP-123` line
- Refuse to open a PR without a Linear issue link - ask the user which issue it belongs to
- CI must be watched - don't abandon after push
- If CI fails, diagnose and fix before notifying
- Linear issue status updated throughout (In Progress -> In Review -> Done on merge)

## Model

Sonnet executor.

## Exit

PR URL, CI status, Linear issue link.
If using `/get-it-done`, ship also polls for Greptile/Cursor/human review.

If changes are pushed after `/ship` (e.g. reviewer-requested fixes), `/followup` auto-triggers to re-review the delta and post updated comments on the PR.

## Mode reference

Full mode definition: [ship.json](../ship.json)
