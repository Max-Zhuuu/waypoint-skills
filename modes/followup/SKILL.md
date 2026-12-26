# /followup - Re-review and PR Comment Cycle

Re-reviews a PR after new commits, reviewer comments, or dependency changes.
Posts structured comments on the PR (stand-in review, answers, reviewer tag, follow-ups) and keeps the PR body's claims current.

## Usage

```
/followup                           # re-review the current branch's PR
/followup {PR#}                     # re-review a specific PR
/followup --check                   # check if re-review is needed, don't run
```

Triggers three ways:
1. **Push hook**: automatically on `git push` to a branch with a reviewed PR.
2. **Scout/audit routing**: when `/scout` or `/audit` finds a stale PR, they output `/followup {PR#}`.
3. **Manual**: invoke directly when you know a PR needs re-review.

## Phases

### 1. Delta

Determine what changed since the last review.

- Read the PR's comments to find the last stand-in review or follow-up comment.
  Extract the reviewed head commit from the comment (format: "on head `[commit]`").
- Compute the delta diff: `git diff <last-reviewed-commit>..HEAD`.
- If the delta is empty: skip. Post nothing.
- Read any new reviewer comments since the last review comment.
  Collect open questions, requested changes, and approvals.

### 2. Re-review (focused)

Run the review cycle on the delta only, not the full PR diff.

**If the delta is small (< 200 lines changed):**
- Read the delta yourself. No need for a full `/code-review` pass.
- Check each change against the original review's findings: does it fix what was flagged?
  Does it introduce new issues?
- Cross-check any claims in the PR body that the delta might have invalidated
  (gate counts, test results, deployment impact, decisions).

**If the delta is large (>= 200 lines changed):**
- Run `/code-review high` on the delta, scoped to the changed files.
- Then tidy-read the delta for naming drift, trust boundary crossings, stale claims.

**Always:**
- Check the gates: run the test suites and compare counts to what the PR body says.
  If counts changed, note the new counts.
- Check cross-PR dependencies: has a related PR merged since the last review?
  If so, check whether any claim in the PR body is now stale
  (e.g. "X doesn't exist yet" when another PR added it).

### 3. Comment

Post structured comments on the PR. Each comment type has a specific format.

**Follow-up review comment** (always posted if there are findings):

```markdown
Follow-up review on `[new-head-commit]`, delta from `[last-reviewed-commit]`.

[N findings on the delta / No new findings on the delta.]

1. **[Severity]: [description].** (`[file]:[line]`)
   - [What changed and why it matters.]
   - Status: [fixed in [commit] / open / for [person]]

[If reviewer comments were addressed:]
Reviewer questions addressed:
- [Q from reviewer]: [answer, with commit ref if a code change was made]

[If cross-PR dependencies changed:]
Cross-PR update:
- PR #[N] landed since the last review. [What changed and what's now stale.]

[If gates changed:]
Updated gates:
| Suite | Was | Now | Status |
|-------|-----|-----|--------|
| [suite] | [old count] | [new count] | [pass/fail] |
```

**Answers comment** (posted after fixing findings from the follow-up review):

```markdown
Answers to the follow-up review above, one per finding:

1. **Fixed in [commit].** [What the fix does and what test proves it.]
2. **For [person].** [Why it's escalated and what the recommendation is.]
```

**Reviewer tag comment** (posted when new decisions need routing):

```markdown
@[reviewer] [N] new items since the last review:
- [Description of what needs attention, with checkbox refs]
- [Any updated deployment impact]
Nothing else holds the PR.
```

**Enforce reviewer assignment.**
After posting a reviewer tag, run `gh pr edit {PR#} --add-reviewer {login}` for every
person tagged. A PR that routes decisions to someone without requesting their review
on GitHub is invisible to that person. If the reviewer is already assigned, the command
is a no-op.

### 4. Update (PR body maintenance)

If the follow-up review found stale claims in the PR body, update them.

- **Gate counts:** update the Gates table with current numbers.
- **Cross-PR claims:** rewrite lines that reference a PR that has since landed.
- **Decision status:** if a reviewer approved a decision (checked a box), note it.
- **Mutation/positive control:** if new behavioral code was added, run mutation testing
  on just the new code and append results.

Do not rewrite the entire PR body. Use `gh api` PATCH to edit only the stale sections.
Add a comment noting what changed in the body: "Updated the PR body: [what changed]."

### 5. Exit

After posting comments:
- If findings were fixed: suggest pushing the fixes and re-running `/followup`.
- If no findings: note the PR is clean at the new head.
- If reviewer questions remain unanswered: list them.
- If a cross-PR dependency needs attention: note it.

## Comment Posting Order

The self-review skill posts the initial set when the PR opens:
1. Stand-in review (findings)
2. Answers (fixes)
3. Reviewer tag (decisions for the reviewer)

This followup skill adds to that trail:
4. Follow-up review (delta findings or "clean")
5. Answers (if fixes were made)
6. Reviewer tag (if new decisions emerged)
7. Further follow-ups (as more changes land)

Each comment references the previous review's commit, so the trail is traceable.

## Hook Trigger

The hook fires on `git push` to a branch whose PR already has a stand-in review comment.
It checks:
1. Is there an open PR for this branch?
2. Does the PR have a comment containing "Stand-in review" or "Follow-up review"?
3. Is HEAD different from the last reviewed commit?

If all three: emit a reminder to run `/followup`.

The hook also fires when:
- `gh pr comment` is detected (a reviewer posted something)
- A related PR merges (detected by watching `git fetch` + checking base branch)

## Cross-PR Dependency Tracking

When the PR body mentions another PR by number:
- On each followup, check if that PR's state changed (merged, closed, updated).
- If merged: check whether the claim about it is now stale.
- Post a follow-up comment noting the dependency change.

Format:
```markdown
Cross-PR update:
- PR #717 merged since the last review (was open).
  This PR's body says "[quote from body]" which is now [stale/confirmed].
  [What to do about it.]
```

## Hard rules

- Never merge, force-push, or close PRs. Followup reviews and comments only.
- Each comment is a new comment, not an edit of the previous one. The trail is append-only.
- The reviewer tag always @-mentions the right person. Domain routing follows the self-review skill's table.
- Backend changes (apps/api, packages/db, apps/gateway) always tag Niles.
- Never route a question back to the PR author.
- Gate counts must be verified by actually running the suites, not estimated.
- Cross-PR claims are checked by reading the other PR's state, not assumed.
- Every person tagged in a reviewer comment must be requested as a GitHub reviewer via `gh pr edit --add-reviewer`. The @-mention is not enough.

## Model

Opus reviewer for the re-review.
Sonnet executor for the fix loop and comment posting.

## Mode reference

Full mode definition: [followup.json](../followup.json)
