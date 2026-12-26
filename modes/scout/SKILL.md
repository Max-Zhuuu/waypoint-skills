# /scout - Build or Refresh the Project Brief

Build or refresh the project brief.
Runs sonnet-tier agents in parallel to extract project shape, API shapes, Paper catalog, and design research.

## Usage

```
/scout                              # refresh all briefs
/scout {path}                       # refresh briefs scoped to a directory
/scout --check                      # staleness check only, no rebuild
```

## What it does

1. **Checks brief-meta.json** for staleness (source_commit_hash vs HEAD)
2. **Extracts** project shape, tokens, API shapes, component recipes, control sizes
3. **Builds** core.md, domain.md, and optionally research.md
4. **Sets tier** (full/standard/light) based on detected integrations (Linear, CI, Paper, design system)
5. **Maintains [[wikilinks]]** between briefs and the graph_edges in brief-meta.json
6. **Updates brief-meta.json** with content hashes, source hashes, and build timestamps

## Brief files

| File | Content | Token ceiling |
|------|---------|---------------|
| core.md | Tokens, font, layout shell, component recipes, control sizes | 3k |
| domain.md | API shapes, data values, auth model, segments, linear profile | 3k |
| task-{id}.md | Per-invocation, session-scoped (built by other modes) | 3k |
| research.md | Pull-based patterns cache (only when prototype/extract requests) | 2.5k |

## Hard rules

- Extract from source code and config, never from README or maintained docs
- Source code wins when code and docs disagree
- Brief files validate against brief.schema.json or are rebuilt from scratch
- Never exceed 3k tokens per brief file
- After writing any brief, immediately update brief-meta.json
- Scout never enters other modes and never implements features
- When triaging issues, cross-reference against open PRs and link Linear issues to their PRs
- Status updates posted to Linear must reference the specific PR or commit that addresses the issue

## Model

Sonnet executor. Parallel sub-agents for different brief sections.

## PR and Linear staleness routing

When scouting issues or triaging, detect stale PRs and issues that need followup:

**Stale PR detection.** For each open PR linked to a scouted Linear issue:
- Read the PR's comments. If the last review comment is older than the latest commit, the PR needs a re-review.
- If a reviewer left unaddressed questions (no answer comment after a reviewer tag), flag it.
- If a cross-PR dependency landed since the last review, flag it.
- If gate counts in the body don't match the current test suite, flag it.

**Stale Linear issue detection.** For each In Progress or In Review issue:
- If it has a linked PR that's been open > 5 days with no review activity, flag it.
- If it has no linked PR but has been In Progress > 7 days, flag it.
- If it was moved to Done but the linked PR is still open (not merged), flag the mismatch.

**Routing.** For each stale item found:
- Add it to the exit output with a concrete `/followup {PR#}` command.
- Group by urgency: unaddressed reviewer questions first, then stale reviews, then stale issues.

Format in exit output:
```
## Followup needed

| PR | Issue | Stale reason | Action |
|----|-------|-------------|--------|
| #718 | MAP-1235 | Reviewer question unanswered (3 days) | `/followup 718` |
| #714 | MAP-1214 | Review predates HEAD by 4 commits | `/followup 714` |
| - | MAP-1100 | In Progress 12 days, no PR | Needs triage |
```

## Exit

Updated brief/ files + brief-meta.json.
Run `/audit` to check for context rot, `/triage` to prioritize work, or proceed to `/grill-me` or `/spec`.
If stale PRs were found, run `/followup {PR#}` for each one.

## Mode reference

Full mode definition: [scout.json](../scout.json)
