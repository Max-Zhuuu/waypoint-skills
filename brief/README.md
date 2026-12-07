# Waypoint Brief System

The brief system is Layer 1 (Context) of the Waypoint v4 architecture.
It replaces per-skill context gathering with a tiered, cached, file-based context object that modes load selectively.

## Files

| File | Size target | Loaded by | Refresh trigger |
|------|-------------|-----------|-----------------|
| `core.md` | ~2k tokens | every mode (always) | source change (commit hash in brief-meta.json) |
| `domain.md` | ~2k tokens | grill, build, diagnose, prototype, spec | API change (commit hash; cross-repo via sibling folder) |
| `task-{id}.md` | ~1k tokens | per invocation | every invocation |
| `research.md` | ~2k tokens | prototype, extract | on-demand; size-triggered pruning at >2.5k tokens |
| `brief-meta.json` | - | scout (session start) | written on every brief build |

## Tier field

Every brief carries a `tier` field set by scout mode.
Modes read the tier to decide which sections are required - no model inference about project maturity.

| Tier | Meaning |
|------|---------|
| `full` | Linear + CI + Paper + design system |
| `standard` | Linear + CI, no Paper |
| `light` | Code only, no external integrations |

## core.md

Project shape brief.
Always loaded, regardless of mode.
Contains: tokens, font, layout shell, component recipes, control sizes, tier.

For projects with 50+ components, split to `core-{area}.md`, each under 2k tokens.

## domain.md

API and data shape brief.
Contains: API shapes, data values, auth model, segments, Linear profile.

For projects with 200+ endpoints, split to `domain-{segment}.md`, each under 2k tokens.

## task-{id}.md

Per-invocation task brief.
Contains: Linear issue summary, affected files, current diff, Paper artboards (full tier), implementation constraints, environment.

Session-scoped and agent-scoped.
Named `task-{id}-{agent}.md` when multiple agents work the same task.
Read-only after initial build within a single agent lifetime.

Review mode loads a `review_brief` variant that excludes implementation reasoning to prevent bias.

## research.md

Design research cache.
Contains: Mobbin findings, component library patterns, design decisions.

Pruning rules (scout checks on every refresh):
- Trigger: file exceeds 2.5k tokens
- Remove entries whose Linear issues are Done or Cancelled
- Merge duplicates
- Prefer entries referenced by prototype or extract (tracked via `## Referenced: N` annotation)

## brief-meta.json

Staleness detection metadata.
Scout compares stored commit hashes against HEAD on session start.
If any source file changed, the brief is stale and must be refreshed before mode entry.

Schema: `brief-meta.schema.json` in this directory.

Fields:
- `source_commit_hashes` - git commit hash of each source file the brief was built from
- `content_hash` - SHA-256 hex digest of the brief file content
- `build_timestamp` - ISO 8601 timestamp
- `backend_commit_hash` - (optional) commit hash from sibling backend repo for cross-repo briefs

## Validation

The full structural schema for all brief types lives at `modes/brief.schema.json`.
The standalone `brief-meta.schema.json` in this directory validates just the meta file.
