# /self-review - Stand-in Review and Ship Gate

Automatically runs after `/tdd` or ultracode.
Gathers context, runs a two-pass review, hardens each finding as a fix-then-test commit pair, verifies with mutation testing and positive control, drafts a PR body the reviewer can act on, then suggests `/ship`.

## Usage

```
/self-review                        # run on current branch
/self-review {PR#}                  # run on an existing PR
```

Normally you don't invoke this directly - it triggers automatically after `/tdd` completes or when an ultracode workflow finishes.

## Phases

### 1. Gather

Fork a tech-lead to build a one-page context brief. The brief feeds the reviewer - without it, findings lack context.

The tech-lead fork:
- Reads the full diff against the base branch (`git diff origin/<base>..HEAD`)
- Loads the Linear issue (from branch name or commit messages)
- Reads CLAUDE.md files for every directory the diff touches
- Maps affected trust boundaries (auth, tenancy, billing, engine) and test layers (unit, structural, integration, e2e)
- Identifies deployment impact: config changes, migration needs, feature flags, ops steps
- Produces a context brief under 500 words

### 2. Review (two passes, depth-gated)

**Classify the diff** using the review depth protocol (`modes/references/review-depth-protocol.md`).
Scan every changed file and check whether any touches trust-sensitive code (auth, SQL, secrets, boot guards, races, outbound network, billing).
The classification determines depth for both passes.

**Pass 1: Stand-in review.**

*Deep review* (any trust-sensitive file in the diff):
Fork a fresh opus reviewer agent with the raw diff and affected source files.
Brief it with the code and the Linear issue, NOT your analysis or conclusions.
Cap at 10 findings.
Each finding needs a concrete failure scenario with inputs and expected-vs-actual.

*Skim review* (standard code only):
Run `/code-review high` with the context brief.
Collect findings with severity (critical, major, minor) and routing (fix, escalate, for-[person]).

**Pass 2: Tidy read.** After the stand-in review, read the diff yourself - the full diff, not just the files the review flagged.
Look for what an automated reviewer misses: naming inconsistencies, comment/code drift, edge cases the tests don't cover, trust boundary crossings.
Add any new findings to the list with provenance "tidy read".

### 3. Harden (fix-then-test pairs)

Each finding becomes a **fix commit followed by a hardening test commit**.
This is not optional - the test commit exists to prove the fix works and to kill mutants that survived without it.

**For critical and major findings:**

1. Fix in its own commit.
   - Message: `fix: [F-N] behavioral description of what was wrong`
   - The description is a falsifiable predicate, not a code-change summary.

2. Test in the next commit.
   - Message: `test: [F-N] what the test proves that nothing else did`
   - The test commit message explains what was wrong with the existing coverage that let this finding survive.
   - If a mutant of the fix would survive the existing tests, this commit kills it.

3. Verify the fix doesn't break existing tests before moving to the next finding.

**For minor findings:** batch fixes into one commit, batch tests into one commit.

**For escalated findings:** don't fix. Log them in the PR body under "Open questions" routed to the right person.

### 4. Verify (mutation testing + positive control)

**Mutation testing.** For each critical/major fix:
- Write 1-3 targeted mutations of the changed source lines.
- Each mutant has a **name** describing what it inverts
  (e.g. "M1: xms_edov read as truthy", "M2: the compare made case-sensitive").
- Run the test suite against each mutant.
- Every mutant must be killed. A surviving mutant means step 3's test commit is incomplete - go back and harden.
- List every mutant and what killed it (by specific test name) in the PR body's Mutation testing section.
  See `modes/references/review-depth-protocol.md` for the table format.

**Positive control.** For every fix commit:
- Check out the merge base's source files (just the changed ones, via `git show <base>:<file>`).
- Run the new tests against them.
- They must fail - this proves the tests catch the original bug, not just the current code shape.
- Also run the positive control against each review-fix commit individually, not just the final head.

**Skip conditions:**
- Comment-only or doc-only changes: skip mutation testing entirely (no behavioral code to mutate).
- If the code review produced zero findings: skip the fix loop, still run positive control if new tests exist.

### 5. Draft (PR body)

The PR body is the artifact the reviewer reads. Build it from a template, filling each section from the work above.

**PR body template:**

```markdown
## Summary

[1-3 sentences: what the user sees, not what the code does. Opens with the problem, ends with the worked example from the Linear issue if one exists.]

## Deployment impact

[What ops must do before or after merge. What happens if they don't. What to verify.
If nothing: "No deployment impact. No migration, no new config, no manual step."]

## Decisions

[Decisions the author made. Two kinds:

1. Decisions in the author's own domain: stated as facts, no "overrulable" tag.
   The author's judgment IS the decision.
2. Decisions outside the author's domain: labeled "overrulable by [person]"
   where [person] is the domain owner.]

- **C1, [description]:** [what was decided and why].
- **C2, [description]:** [what was decided and why]. Overrulable by [person].

## Review findings and fixes

[What the stand-in review found and what became of each finding.]

| ID | Source | Severity | Description | Status |
|----|--------|----------|-------------|--------|
| F-1 | stand-in review | High | [description] | Fixed ([commit]) |
| F-2 | tidy read | Nit | [description] | Fixed ([commit]) |
| F-3 | stand-in review | Medium | [description] | Escalated to [person] |

## Pre-existing issues fixed here

[Bugs found in code this PR touches that existed before the PR.
Each explains why it's fixed here rather than in a separate PR.]

## Gates

[Every test suite with exact pass counts, on the final commit, against a named base.]

| Suite | Count | Status |
|-------|-------|--------|
| [suite] | [N] passed | pass |

## Mutation testing

[Summary: N mutants, N killed, 0 survived. Or "Skipped: [reason]".]

| ID | Mutation | Killed by |
|----|----------|-----------|
| M1 | [what was inverted] | [specific test name that fails] |
| M2 | [what was inverted] | [specific test name that fails] |

[Skipped: [reason, if any mutants were not applicable]]

## Positive control

[For each fix: which tests fail on the merge base, confirming they catch the original bug.
Or "Skipped: no behavioral code changed."]

## Held-out tests

[Tests written but not registered, because they depend on an overrulable decision.
Each names the test, the decision it depends on, and who decides.]

| Test | Depends on | Decided by |
|------|-----------|------------|
| [test name] | C1 | [person] |

[If none: "No held-out tests. Every test rests on a decided choice."]

## For [Person] to decide

[Decisions that need human approval, routed to the domain owner who is NOT the PR author.
Each is a checkbox the reviewer checks to approve.
Each has: the question, options, and a recommendation.

Domain routing:
- UX, copy, frontend visuals: Max
- API, auth, tenancy: Wilson or Niles
- Engine, valuation: Niles
- Architecture, test strategy: Niles
- Ops, deploy, infra: Wilson or Niles

Backend changes (apps/api, packages/db, apps/gateway) always request Niles as reviewer.

IMPORTANT: if the PR author owns the domain, the decision is DECIDED, not a question.
Only decisions outside the author's domain appear here. A PR by Max about UX copy has
no "For Max to decide" section - those are stated as facts under Decisions.]

- [ ] **Q1:** [question]. Recommendation: [answer].
- [ ] **Q2:** [question]. Recommendation: [answer].
```

**PR title:** A behavioral assertion, not a code-change description.
- Good: "a Microsoft user's portal address follows the email Microsoft verifies for them"
- Bad: "fix(api): add email sync to SSO exchange"

**Omit empty sections.** If there are no held-out tests, no deployment impact, no pre-existing fixes, leave those sections out entirely rather than writing "None."

### 6. Post (PR comments)

After the PR body is written, post three structured comments on the PR.
These form the trail that `/followup` builds on.

**Comment 1: Stand-in review.**

```markdown
Stand-in review by a Claude agent, on head `[commit]` in its own copy.

[Summary: N findings, or "No findings."]

1. **[Severity]: [description].** (`[file]:[line]`)
   - [What it checked, how the finding was verified.]
   - [Mutant or reproduction that confirms it.]

[What it checked / Not checked sections if relevant.]
```

**Comment 2: Answers** (only if there were findings).

```markdown
Answers to the stand-in review above, one per finding:

1. **Fixed in [commit].** [What the fix does. What the new test proves.]
2. **Fixed in [commit].** [Same format.]
3. **For [person].** [Why escalated, recommendation.]
```

**Comment 3: Reviewer tag.**

```markdown
@[reviewer] this one is yours[: scope summary]. [N] boxes in the body under
"For [Person] to decide": [list the decisions briefly]. [What holds / nothing holds.]
The choices you can overrule, C1 to C[N], are in the body.
```

If multiple reviewers own different parts, post one tag comment per reviewer.

Domain routing for the tag (same as Phase 5):
- UX, copy, frontend visuals: Max
- API, auth, tenancy: Wilson or Niles
- Engine, valuation: Niles
- Architecture, test strategy: Niles
- Ops, deploy, infra: Wilson or Niles

Backend changes (apps/api, packages/db, apps/gateway) always tag Niles.

**Enforce reviewer assignment on GitHub.**
After posting the reviewer tag comment, run `gh pr edit {PR#} --add-reviewer {login}`
for every person tagged in a "For [Person] to decide" section or an overrulable decision.
The auto-reviewer hook only covers backend file detection; this step covers all domain routing.
If nobody outside the author's domain is involved, no reviewer is added.

This is not optional. A PR that routes decisions to someone without requesting their review
on GitHub is invisible to that person.

### 7. Exit

Fixed branch with:
- Commit-per-finding audit trail (each finding traceable to its fix and test commits)
- Mutation testing results (or skip justification)
- Positive control results (or skip justification)
- PR body in the template above
- Three structured comments posted on the PR (stand-in review, answers, reviewer tag)

**Always suggest `/ship` next.** The self-review is the quality gate; `/ship` is the delivery gate. Don't skip it.
**If changes are pushed after `/ship`**, `/followup` picks up the re-review cycle automatically.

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
- Each finding fix is its own commit followed by a test commit. The commit message is a behavioral predicate.
- Mutation testing is mandatory for critical findings, recommended for major, skip for minor/doc-only.
- The positive control runs per fix commit, not just the final head.
- Open questions are routed to specific people by domain ownership, not dumped generically.
- Decisions are labeled (C1, C2...). Decisions in the author's own domain are stated as facts. Decisions outside the author's domain are marked "overrulable by [person]". Never route a decision back to the PR author.
- Held-out test registrations: when a test depends on an overrulable decision, write the test but don't register it until the decision is confirmed.
- The PR body follows the template in Phase 5. Empty sections are omitted, not stubbed.
- Every person named in "For [Person] to decide" or an overrulable decision must be requested as a GitHub reviewer via `gh pr edit --add-reviewer`. The comment @-mention is not enough.

## Model

Opus reviewer for the stand-in review and tidy read.
Sonnet executor for the fix loop.
Tech-lead (opus) for context gathering.

## Mode reference

Full mode definition: [self-review.json](../self-review.json)
