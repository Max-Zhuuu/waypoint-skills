# Review Council Synthesis - Waypoint Skills v4

Reviewed 2026-12-07 by 4 fresh adversarial agents (Staff Engineer, EM/Tech Lead, Platform/DevTools Engineer, Product Skeptic).

**Unanimous verdict: APPROVE WITH CONDITIONS**

---

## Convergent Findings (flagged by 2+ reviewers)

### CRITICAL: Executor rotation loses uncommitted work (4/4 reviewers)

Rotation "every 3-5 slices" has no handoff protocol.
Mid-refactor uncommitted changes, in-memory understanding, partially-written components - all lost.

**Fix:** Commit after each green-refactor cycle. Rotation only at commit boundaries. If outgoing executor can't commit (tests failing), write handoff note to task-{id}-handoff.md. Never rotate mid-slice.

### CRITICAL: Task state persistence undefined (3/4)

"Tasks are the state bus" but the proposal never names the store.
Claude Code /tasks is session-scoped. Linear is persistent. Files on disk are ambiguous.
Cross-session dependency checks (build requires spec) have no way to verify.

**Fix:** Linear issue status is the persistent source of truth. Session-scoped tasks are the runtime view. Dispatcher checks Linear first, falls back to session tasks, fails open with user confirmation.

### STRUCTURAL: Surviving files reference deleted concepts (1/4 but verified)

autonomy.md references: breakdown, check-in, wrapup, Tier 3, engagement-protocol.json - all deleted.
review-safety.md references: README.md sections 2-4, Tier 3, CONCERNS.md format - all deleted.
foundations.json loop_budget (repair_attempts_per_fingerprint: 2) contradicts tenacity layer (max_attempts: 3).

**Fix:** Rewrite both .md files to be self-contained with v4 concepts. Edit foundations.json to remove loop_budget and redirect to tenacity layer.

### HIGH: Tenacity "2+ levels" is gameable (3/4)

retry + trivial pivot satisfies the rule without diagnostic work.
Agent can burn 6 attempts (3 retry + 3 "pivot") without ever trying isolate or reduce_scope.

**Fix:** "Must attempt at least one of [isolate, reduce_scope] before escalating." Plus hard budget: 5 total attempts across all levels, then escalate. The vocabulary helps the agent think; the budget prevents runaway.

### HIGH: Alternating failure pattern evades cumulative budget (3/4)

Level 3, Level 1, Level 3, Level 1... never triggers "3 consecutive Level 3+" pause.
Flaky environments produce exactly this pattern.

**Fix:** Change to "3 of the last 5 slices at Level 3+" (sliding window).

### HIGH: Channel-aware reporting has no fallback chain (3/4)

Slack MCP is not available in every session. Agent determines Slack DM is the correct channel, MCP is down - escalation silently dropped.

**Fix (option A):** Fallback chain: slack_dm -> linear_comment -> github_pr_comment -> terminal with "COULD NOT DELIVER" prefix.
**Fix (option B, Product Skeptic):** Implement only Linear + GitHub. Add Slack when MCP is reliable and needed.

### HIGH: Brief staleness is undetectable (2/4)

No hash, no watcher, no git-diff trigger. "Refresh weekly or on token change" but nothing detects the change.
Domain brief depends on backend repo - nothing bridges that repo boundary.

**Fix:** brief-meta.json alongside each brief file: source commit hash, content hash, build timestamp. Scout compares against HEAD on session start.

### MEDIUM: Research pruning has no mechanism (3/4)

"Append-only, pruned quarterly" but no calendar, no cron, no trigger.
After a year: 20-40k tokens. The 2k target is fiction.

**Fix (consensus):** Size-based trigger: scout checks research.md size on every refresh, prunes when >2.5k tokens. Prune criteria: remove entries whose Linear issues are Done/Cancelled, merge duplicates, prefer referenced entries.
**Fix (Product Skeptic):** Invert to pull-based: prototype mode searches on demand, research.md stores only patterns actually used in shipped components.

### MEDIUM: Schema validation gap (2/4)

mode.schema.json validates modes, but briefs, linear_profile, exploration_matrix have no schema.
16 of 17 output schemas deleted. findings-note-format.json loss means review mode findings are unstructured across sessions.

**Fix:** Add brief.schema.json and linear-profile.schema.json at minimum. Keep or compress findings-note-format.json into mode.schema.json as a finding_shape field.

### MEDIUM: Dispatch router gaps (2/4)

scout and extract have no route. "Refresh brief" and "extract Paper design to code" fall through.
Haiku may not distinguish "feature request" from "vague idea" reliably.
Count mismatch: "~8 modes" but 9 defined (including ship separately).

**Fix:** Mark scout and extract as direct-invoke-only with an invocable: "direct_only" flag. Add confidence threshold to router - below 0.7, default to grill. Add catch-all "refactor/improve" signal -> build.

### MEDIUM: Reviewer brief leaks implementation reasoning (2/4)

affected_files and paper_artboards reveal the implementer's architectural approach before the reviewer forms independent opinion. Contradicts "must not see implementer's reasoning."

**Fix:** Reviewer loads core + domain briefs only. Receives spec (Linear acceptance criteria) + raw diff. No task-{id}.md.

### MEDIUM: Grill doesn't load domain brief (1/4 but verified)

Grill -> spec chain: grill runs without API shapes, auth model, data values.
Makes decisions about API design blind, then spec discovers conflicts.

**Fix:** Add grill to domain brief loading list. Domain brief is ~2k tokens - cheap insurance.

### MEDIUM: Model routing conflict resolution undefined (1/4)

3 layers (agent_type, mode, workflow) but no precedence when they conflict.

**Fix:** One-line rule: workflow override > opus_steps escalation > mode default > agent_type implication. Document in dispatch layer.

### LOW: Append-only produces contradictions (1/4)

Entry 1: "Button height 32px." Entry 4: "Button height 36px." Both persist. Agent reads both.

**Fix:** Append with supersession markers: `[supersedes: entry-7]`. Quarterly sweep removes superseded entries.

### LOW: Decision matrices premature (2/4)

Frontloads process for small tasks. No evidence of past need.

**Fix:** Make conditional: required_when "3+ variants OR affects architecture OR expensive to reverse." Simple A/B -> inline comparison.

### LOW: Self-improvement proposals lack forcing function (2/4)

No review cadence, no owner, no cap, no expiration.

**Fix (EM):** Cap at 5 pending. When 5 exist, triage before creating. Surface after 2 weeks unreviewed.
**Fix (Product Skeptic):** Delete the mechanism entirely. Max notices patterns from escalations.

### LOW: No rollback plan for migration (2/4)

5,600 lines deleted with no revert strategy.

**Fix:** Keep v3 files in deprecated/ through Phase 5. Delete only after council passes.

---

## Product Skeptic's Minimum Viable v4

The sharpest simplification proposal - ship this subset, defer the rest:

1. **Brief pattern** - as proposed (highest-value change)
2. **5 modes, not 9** - scout (utility), plan (grill+spec), build (absorbs extract+diagnose), review, ship
3. **2-layer model routing** - agent_type + mode (no workflow layer)
4. **Tenacity with hard budget** - 5-level vocabulary + 5 total attempts max
5. **Task state = Linear issue status** - explicit, not implicit
6. **Explicit tier detection** - `tier` field in brief/core.md, not model inference
7. **2 reporting channels** - Linear + GitHub (defer Slack)
8. **No decision matrices** - defer until evidence of need
9. **No self-improvement proposals** - defer entirely
10. **No eager research** - pull-based when needed, not push-based
11. **Rollback plan per phase** - defined before Phase 2
12. **Comparison gate** - 5 representative tasks, blind v3 vs v4, before deleting v3

---

## Blocking Conditions (must resolve before Phase 2)

| # | Finding | Fix |
|---|---------|-----|
| 1 | Executor rotation handoff | Commit at green-refactor boundaries, rotation only at commits |
| 2 | Task state undefined | Linear issue status = persistent source of truth |
| 3 | Surviving files broken | Rewrite autonomy.md, review-safety.md, edit foundations.json |
| 4 | Tenacity gameable | Require isolate/reduce_scope + hard 5-attempt budget |
| 5 | No rollback plan | Keep v3 in deprecated/ through Phase 5 |

## Should-Fix Before Phase 3

| # | Finding | Fix |
|---|---------|-----|
| 6 | Alternating failure evasion | Sliding window: 3 of last 5 |
| 7 | Channel fallback | Implement Linear+GitHub only, or add fallback chain |
| 8 | Brief staleness | brief-meta.json with commit hashes |
| 9 | Dispatch gaps | Mark scout/extract direct-invoke-only, confidence fallback |
| 10 | Reviewer brief leak | Strip task context from reviewer |
| 11 | Grill needs domain brief | Add to loading list |
| 12 | Model routing precedence | One-line rule |
| 13 | Schema gap | Add brief.schema.json |

## Can Defer to Phase 4+

| # | Finding | Fix |
|---|---------|-----|
| 14 | Research pruning | Size-based trigger or pull-based inversion |
| 15 | Append-only contradictions | Supersession markers |
| 16 | Decision matrices | Make conditional or delete |
| 17 | Self-improvement | Cap at 5 or delete |
| 18 | Brief scaling | Domain-{segment}.md split for large projects |
