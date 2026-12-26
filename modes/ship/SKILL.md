# /ship - Commit, Push, PR, Watch CI

Commit, push, open PR, watch CI, and ensure the branch lands cleanly.

## Usage

```
/ship                               # ship current branch
/ship --draft                       # open as draft PR
```

## What it does

1. **Commits** staged changes with a conventional commit message
2. **Pushes** to remote with upstream tracking
3. **Opens PR** with summary, test plan, and Linear issue link
4. **Watches CI** until green or failed
5. **Updates Linear** issue status to "In Review"

## Requires

Hard prerequisite: `build` (code must be built and tested)

## Soft requires

`self-review` or `review` (stand-in review with commit-per-finding is preferred; plain critic pass is acceptable)

## Hard rules

- Never force-push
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
