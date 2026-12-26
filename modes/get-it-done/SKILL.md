# /get-it-done - Monolithic Build Override

Activates the `monolithic` tenacity override on build mode for complex, branch-scoped implementations that span multiple sessions.

## Usage

```
/get-it-done MAP-970
/get-it-done MAP-970 --overnight
```

## What it does

1. **Reads** the Linear issue (or accepts inline scope if no issue)
2. **Creates a worktree** for isolated work if not already in one
3. **Plans slices** from acceptance criteria (Opus planner)
4. **Activates monolithic override**: rotation suppressed, tenacity budget 15, Fable orchestrator + Opus executor
5. **Writes initial session state** to `.waypoint/session-state-{id}.json`
6. **Enters build mode** with the override active
7. **After each green-refactor-commit**: updates session state file
8. **On compaction**: auto-continues from last checkpoint without user input
9. **On ship**: runs pre-ship review gate, pushes PR, awaits review (stand-in agent/Greptile/human), re-enters build on critical/major findings

## Activation

```
/get-it-done {linear-id}              # standard: runs until done or blocked
/get-it-done {linear-id} --overnight  # unattended: 8h max, Linear progress per slice
/get-it-done --resume                 # resume from existing .waypoint/session-state-*.json
```

## Session state

The skill writes `.waypoint/session-state-{id}.json` after every cycle.
Schema defined in `modes/overrides/monolithic.json`.
Key fields: `current_slice`, `checkpoint_commit`, `tests`, `next_step`, `decisions`.

On resume (new session or post-compaction):
1. Read state file
2. Verify checkpoint commit matches git log
3. Run test suite
4. Continue from `next_step`

## Hard rules

- User must confirm activation (never auto-activates)
- Worktree required - will not run in main checkout
- Commits after every green-refactor cycle (checkpoints, not rotation)
- Tenacity sliding window still applies: 5 of last 10 slices at Level 3+ pauses for user
- 8-hour max for overnight runs
- Review findings: critical/major auto-fixed, minor batched for user
- Every commit message and PR must reference its Linear issue (e.g., MAP-123)
- Every PR description must include a `Linear: MAP-123` line linking to the issue
- Update the Linear issue status as slices complete and on PR open/merge

## Override reference

Full override definition: [monolithic.json](../overrides/monolithic.json)
Override schema: [override.schema.json](../overrides/override.schema.json)

## Exit

- All slices committed and PR approved: clean up worktree, update Linear to Done
- Blocked: write state file, update Linear, pause for user
- Tenacity exhausted: escalate with full evidence per standard protocol
- User says stop: checkpoint, commit WIP, update Linear, exit cleanly
