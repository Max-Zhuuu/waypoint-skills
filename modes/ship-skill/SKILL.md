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

`review` (critic pass recommended but not blocking)

## Hard rules

- Never force-push
- PR description includes what changed, test plan, and Linear link
- CI must be watched - don't abandon after push
- If CI fails, diagnose and fix before notifying
- Linear issue status updated throughout

## Model

Sonnet executor.

## Exit

PR URL, CI status, Linear issue link.
If using `/get-it-done`, ship also polls for Greptile/Cursor/human review.

## Mode reference

Full mode definition: [ship.json](../ship.json)
