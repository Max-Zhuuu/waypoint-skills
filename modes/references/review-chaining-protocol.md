# Review Chaining Protocol

Review-loop mechanics for the monolithic override.
Loaded on demand by modes that reference this document.

## Review Await

After ship mode pushes a PR, the agent writes a state file with `blocked_on` set to `awaiting-review` and exits cleanly.
The PR is left open for external review (Greptile, Cursor BugBot, human reviewer, or any configured pipeline).

## Review Polling

A scheduled task or /loop picks up the work when review comments land on the PR.
The agent reads the PR comments and classifies each finding.

## Finding Triage on Review Return

When external review findings arrive:
- **Critical or major findings**: re-enter build mode, address the finding, re-push, and re-enter the review-await cycle.
- **Minor findings**: log in Linear as acknowledged. During overnight runs, minor findings are not auto-fixed to avoid unnecessary churn.

## Re-entry into Build

After addressing review findings, the agent commits the fix, re-pushes to the same PR branch, and re-enters the review-await state.
Each review-fix cycle counts as one tenacity attempt against the cumulative budget.

## Non-Auto-Fix Rule

During unattended overnight runs, minor review findings are logged but not automatically fixed.
The agent acknowledges them in a Linear comment and continues to the next slice.
Auto-fixing minor findings overnight risks introducing regressions without a human available to review.
