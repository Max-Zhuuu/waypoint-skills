# /tdd - TDD Implementation

Red-green-refactor implementation driven by TDD.
Turns spec'd acceptance criteria into committed, tested code through vertical slices.

## Usage

```
/tdd {Linear issue}                 # build from spec'd acceptance criteria
/tdd --slice 1                      # build a specific slice
```

## What it does

1. **Checks for Execution Brief** (looks for >>> Execution Brief section and spec content hash)
   - If missing and dispatched: auto-invokes `/spec --re-decompose`
   - If missing and user-invoked: grills the user before proceeding
   - If stale (spec changed): warns and recommends `/spec --re-decompose`
2. **Reads Execution Brief** (edge case matrix, coverage trace, autonomy/complexity tags)
3. **For each slice**, runs red-green-refactor:
   - **Red**: write a failing test for the acceptance criterion
   - **Green**: write the minimum code to pass
   - **Refactor**: clean up without changing behavior
3. **Commits** after each green-refactor cycle
4. **Updates Linear** issue status as slices complete

## Requires

Hard prerequisite: `spec` (acceptance criteria and Execution Brief must be spec'd)

## Hard rules

- Never skip the red phase - test must fail first
- Minimum code to pass, then refactor
- Commit after every green-refactor cycle
- No features beyond what the acceptance criterion requires
- Tests are the specification; code is the implementation
- Every commit message and PR must reference its Linear issue (e.g., MAP-123)
- Every PR description must include a `Linear: MAP-123` line linking to the issue
- Update the Linear issue status as slices complete (In Progress, In Review, Done)

## Model

Sonnet executor.

## Tenacity override

Use `/get-it-done` to activate monolithic override for complex, multi-session builds.

## Exit

Committed code with passing tests, updated Linear issue status.
**Run `/self-review` next** - it auto-triggers after `/tdd`: gathers context, runs a two-pass review, hardens each finding as a fix-then-test pair, verifies with mutation testing and positive control, then drafts a PR body and suggests `/ship`.

If `/self-review` doesn't auto-trigger (e.g. no hook installed), run it manually or fall back to `/code-review` then `/ship`.

If changes are pushed after the initial review, `/followup` handles the re-review cycle: delta review, follow-up comments, and PR body maintenance.

## Mode reference

Full mode definition: [build.json](../build.json)
