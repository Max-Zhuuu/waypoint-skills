# /audit - Context Rot Elimination

Deep pass of existing code against documentation. Detects stale briefs, phantom references, doc-code contradictions, and orphaned context.

## Usage

```
/audit                        # module breadth (default)
/audit --breadth workspace    # full workspace sweep
/audit --breadth directory src/shared/ui
/audit --breadth file brief/core.md
```

## What it does

1. **Reads brief-meta.json** for the context graph (graph_edges)
2. **Deterministic checks** (fast, high-confidence):
   - Dead links and broken `[[wikilinks]]`
   - Stale commit hashes (source changed since brief was built)
   - Missing files referenced in docs
   - Changed function signatures referenced in specs
3. **Semantic checks** (Opus, hypothesis until confirmed):
   - Doc claims vs code behavior
   - Brief-to-brief contradictions
   - Pattern drift (brief describes a pattern the codebase moved away from)
4. **Produces findings** ordered by impact (core.md drift > task brief drift)

## Finding types

| Type | Meaning | Default action |
|------|---------|----------------|
| stale | Doc behind code | fix (scout refresh or manual) |
| phantom | Doc describes deleted code | delete |
| contradiction | Doc and code disagree | flag for review |
| gap | Code with no doc where expected | flag |
| dead_ref | Broken link/path/wikilink | fix path or delete |
| orphan | Doc unreachable from any index | delete or link |

## PR body and Linear staleness checks

When auditing, also check open PRs and Linear issues for context rot:

**PR body staleness.** For each open PR in the repo:
- Read the PR body. Check gate counts against current test suite output.
  If counts diverged, it's a `stale` finding on the PR body.
- Check cross-PR references: if the body mentions "PR #N" and that PR merged or closed,
  the claim is potentially stale.
- Check "Left to do" or "Open questions" sections: if the referenced work was done
  (commit exists, issue closed), the section is stale.

**Linear issue staleness.** For each In Progress or In Review issue on the team:
- If the issue has been in the same state > 7 days with no comment or PR activity, flag it.
- If the issue is Done but its PR is still open, flag the mismatch.
- If the issue's acceptance criteria reference a PR that was superseded, flag it.

**Finding types (added):**

| Type | Meaning | Default action |
|------|---------|----------------|
| pr_stale | PR body claims don't match current state | `/followup {PR#}` |
| issue_stale | Linear issue stuck or mismatched | Triage or `/followup` |

**Routing.** Route each `pr_stale` finding with a concrete `/followup {PR#}` command.
Route `issue_stale` findings to `/scout` for triage or directly to the assignee.

## Hard rules

- Never auto-fixes. Produces findings; user decides.
- Deterministic findings are "verified"; semantic findings are "hypothesis"
- Spawns parallel sub-agents at workspace breadth (one per module)
- If brief-meta.json has no graph_edges, recommends running `/scout` first
- PR and Linear staleness checks are deterministic (timestamp and state comparisons), not semantic

## Exit

Summary table: files checked, findings by type/confidence, top 5 highest-impact, recommended next actions.
If stale PRs were found, include `/followup {PR#}` commands in the recommendations.
