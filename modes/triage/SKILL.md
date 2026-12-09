# /triage - Prioritize Work from the Backlog

Prioritize work from the project backlog.
Cross-references Linear issues with Paper artboards and codebase state to produce an ordered task queue with mode chain recommendations.

## Usage

```
/triage                             # triage full backlog
/triage {area}                      # triage a specific area (e.g. admin, dashboard)
/triage {Linear issue}              # triage a single issue's readiness
```

## What it does

1. **Verifies briefs** are fresh (checks brief-meta.json against HEAD; recommends /scout if stale)
2. **Reads backlog** from Linear (In Progress and Todo issues for the team)
3. **Cross-references** each issue against codebase state and Paper artboards
4. **Classifies readiness**: ready, needs-grill, needs-scout, blocked, stale
5. **Orders by priority**: blocking others > ready > has Paper artboard > small > user priority > age
6. **Recommends mode chains**: the full path from current state to shipped (e.g. /grill-me then /spec then /tdd)
7. **Flags hygiene issues**: missing acceptance criteria, stale references, duplicate intent

## Depends on

Soft prerequisite: `scout` (briefs must exist for a proper triage; without them, falls back to git log and TODOs)

## Hard rules

- Never creates, updates, or closes Linear issues - triage reads and recommends
- Checks brief freshness before triaging; halts if briefs are stale
- Mode chain recommendations never skip hard prerequisites
- CI red on target branch is always the highest priority item
- Output is ephemeral - no files written, no state persisted

## Model

Sonnet orchestrator.

## Exit

Priority-ordered task queue, readiness classifications, mode chain recommendations.
Pick an issue and run the recommended mode chain: `/grill-me`, `/spec`, `/tdd`, `/diagnose`, `/prototype`, or `/extract`.

## Mode reference

Full mode definition: [triage.json](../triage.json)
