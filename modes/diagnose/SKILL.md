# /diagnose - Bug Diagnosis Loop

Reproduce, hypothesize, instrument, fix.
Bug-specific mode that follows a disciplined diagnosis loop from end-user reproduction through evidence-based hypothesis testing to verified fix with regression coverage.

## Usage

```
/diagnose {Linear issue}            # diagnose from a bug report
/diagnose {description}             # diagnose from inline description
```

## What it does

1. **Reproduces** the bug in an E2E setting matching end-user experience
2. **Forms numbered hypotheses** with expected evidence
3. **Instruments** code to gather evidence (logs, breakpoints, assertions)
4. **Tests each hypothesis** against evidence, pruning false leads
5. **Fixes** the confirmed root cause
6. **Writes regression test** that would have caught it
7. **Commits** fix + test together

## Soft requires

`scout` (brief helps scope, but not blocking)

## Hard rules

- Always start with reproduction, never skip to fix
- Hypotheses are numbered and tracked with evidence
- Fix targets root cause, not symptoms
- Regression test is mandatory
- Diagnosis log preserved for learning
- Every commit message and PR must reference its Linear issue (e.g., MAP-123)
- Every PR description must include a `Linear: MAP-123` line linking to the issue
- Update the Linear issue status throughout diagnosis (In Progress, In Review, Done)

## Model

Opus executor.

## Exit

Fix commit with regression test, diagnosis log with numbered hypotheses and evidence, updated Linear issue status.
Run `/code-review` for a critic pass.

## Mode reference

Full mode definition: [diagnose.json](../diagnose.json)
