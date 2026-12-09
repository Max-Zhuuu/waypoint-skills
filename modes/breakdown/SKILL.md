# /breakdown - Execution Brief Decomposition

Decompose spec'd issues into execution-ready slices with edge case matrices, coverage traces, autonomy tags, and a "not investigated" ledger.
Makes build mode deterministic by turning acceptance criteria into structured execution contracts.

## Usage

```
/breakdown {Linear issue}           # decompose a spec'd issue
/breakdown --re-decompose           # re-run after spec change (diffs against previous)
```

## What it does

1. **Reads spec** (Linear issue acceptance criteria, agent notes, grill decisions)
2. **Runs bidirectional coverage trace** (every criterion -> slice, every slice -> criterion)
3. **Builds edge case matrix** per slice (zero/one/max boundaries, intersection cases, risk rating)
4. **Tags slices** with autonomy (afk/hitl) and complexity (S/M/L)
5. **Writes execution brief** to the Linear issue as a collapsible section
6. **Sets 'broken-down' label** on the issue (build mode checks for this)
7. **Stores spec content hash** in agent notes (detects spec drift)
8. **Writes "Not Investigated" section** - assumptions, deferred questions, unexplored areas

## The 'broken-down' label

Build mode checks for this label before proceeding. If absent:
- When dispatched (from chain): auto-invokes breakdown
- When user-invoked (`/tdd`): grills the user - "This issue hasn't been broken down. Run /breakdown first, or proceed with assumptions?"

The label is removed when the spec changes (content hash mismatch), forcing re-decomposition.

## Requires

Hard prerequisite: `spec` (acceptance criteria must exist)
Soft prerequisite: `grill` (decisions log enriches edge case discovery)

## Hard rules

- Bidirectional coverage trace must pass before any slices are written
- Every slice has an edge case matrix (even if empty with rationale)
- "Not Investigated" section is never empty
- Per-file slices are forbidden - decompose by concern, not by file
- Spec content hash is stored and checked by build mode

## Model

Opus orchestrator.

## Exit

Execution brief written to Linear issue, 'broken-down' label applied.
Run `/tdd` to implement the first slice.

## Mode reference

Full mode definition: [breakdown.json](../breakdown.json)
