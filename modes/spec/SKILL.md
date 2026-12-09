# /spec - Acceptance Criteria and Slice Decomposition

Extract acceptance criteria from grilled decisions, decompose into implementable slices, and write to Linear with enforced templates and dependency ordering.

## Usage

```
/spec {Linear issue or topic}       # spec from a grilled plan
/spec --from-grill                  # auto-detect recent grill output
```

## What it does

1. **Reads grill output** (decisions log, ADRs, glossary entries)
2. **Extracts acceptance criteria** per decision
3. **Decomposes into vertical slices** with dependency ordering
4. **Writes Linear issues** with correct labels, projects, estimates
5. **Verifies dependency graph** is a DAG (no cycles)
6. **Traces each criterion** back to grill decision for auditability

## Requires

Hard prerequisite: `grill` (decisions must exist before speccing)

## Hard rules

- Every acceptance criterion traces to a grill decision
- Slices are vertical (each delivers user-visible value)
- Dependency graph must be a DAG
- Linear issues follow the team's enforced template
- Labels follow mutual exclusion rules from linear_profile
- Execution Brief is a required output (edge case matrix, coverage trace, autonomy/complexity tags, Not Investigated section)

## Model

Opus orchestrator.

## Exit

Linear issues with correct labels/projects/estimates, dependency graph verified, Execution Brief written.
Run `/tdd` to implement the first slice.

## Mode reference

Full mode definition: [spec.json](../spec.json)
