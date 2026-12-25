# /self-review - Stand-in Review and Ship Gate

Automatically runs after `/tdd` or ultracode.
Forks a tech-lead for context gathering, runs `/code-review`, fixes each finding in its own commit, verifies with mutation testing, then suggests `/ship`.

## Usage

```
/self-review                        # run on current branch
/self-review {PR#}                  # run on an existing PR
```

Normally you don't invoke this directly - it triggers automatically after `/tdd` completes or when an ultracode workflow finishes.

## What it does

1. **Context gathering** (tech-lead fork):
   - Reads the full diff against the base branch
   - Loads the Linear issue (from branch name or commit messages)
   - Reads CLAUDE.md files for the touched directories
   - Maps affected trust boundaries and test layers
   - Produces a one-page context brief for the reviewer

2. **Stand-in review** (code-review):
   - Runs `/code-review high` with the context brief
   - Collects findings with severity routing

3. **Fix loop** (commit-per-finding):
   - For each finding (critical first, then major):
     - Fix in its own commit
     - Commit message names the finding: `fix: [F-1] description`
     - Add a regression test if the finding is testable
     - Verify the fix doesn't break existing tests
   - Minor findings are batched into one commit
   - Skip findings routed to `escalate` - log them for the human reviewer

4. **Mutation testing** (verify the tests catch the fix):
   - For each critical/major fix, write 1-2 behavioral mutants
   - Run the test suite against each mutant
   - Report kill rate
   - Positive control: run new tests against the merge base to prove they catch the original bug

5. **PR body generation** (Niles format):
   - Title as behavioral assertion ("the system now does X")
   - Labeled decisions (C1, C2...) with "overrulable by [reviewer]"
   - Gates table with exact test counts per suite
   - Mutant analysis summary
   - Open questions routed to specific reviewers by domain

6. **Suggest `/ship`**

## Auto-trigger

This skill installs a PostToolUse hook on `Bash` that watches for:
- `gh pr create` completing successfully
- `git push` to a feature branch after `/tdd` or ultracode

The hook writes a marker file, and the skill's exit message tells the agent to run `/self-review`.
The hook script is at `hooks/post-push-review.sh`.

## Requires

Soft prerequisite: `build` or `/tdd` (implementation must be done).

## Hard rules

- Never merge, force-push, or close PRs. This skill reviews and fixes, then hands to `/ship`.
- Each finding fix is its own commit with a descriptive message naming the finding ID.
- Mutation testing is mandatory for critical findings, recommended for major, skip for minor.
- The positive control (new tests against merge base) must pass for every critical fix.
- Open questions are routed to specific reviewers by domain ownership, not dumped generically.
- PR title is a behavioral assertion, not a code-change description.
- Decisions are labeled (C1, C2...) and marked "overrulable by [person]" when the reviewer has domain authority.
- Held-out test registrations: when a test depends on an overrulable decision, write the test but don't register it until the decision is confirmed.

## Model

Opus reviewer for the stand-in review.
Sonnet executor for the fix loop.
Tech-lead (opus) for context gathering.

## Exit

Fixed branch with commit-per-finding audit trail, mutation testing results, and a PR body in Niles format.

**Always suggest `/ship` next.** The self-review is the quality gate; `/ship` is the delivery gate. Don't skip it.

## Mode reference

Full mode definition: [self-review.json](../self-review.json)
