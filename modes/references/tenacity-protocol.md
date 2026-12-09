# Tenacity Protocol

Graduated escalation for persistent failures.
Loaded on demand by modes that reference this document.

## Escalation Levels

Follow this order when a task fails on the first attempt:

1. **Retry** - same approach, fix typo or timing or flaky conditions (up to 3 retries).
2. **Pivot approach** - try a different strategy entirely.
3. **Isolate** - distinguish whether the fault is your code, the environment, or a dependency.
4. **Reduce scope** - solve a simpler version of the problem first to establish a baseline.
5. **Escalate** - ask the user with full evidence of what was tried at each level.

## Hard Budget

The hard budget is 5 total attempts across all tenacity levels.
After 5 attempts, escalate regardless of progress with a summary of what was tried and what was learned at each attempt.

## Diagnostic Minimum

You must attempt at least one diagnostic level (isolate or reduce scope) before escalating.
Retrying the same approach and pivoting to another without deeper investigation is insufficient evidence for escalation.

## Pre-existing Failures

Pre-existing test failures do not count against the tenacity budget.
Snapshot the test suite state before starting work and isolate any failures that existed before your changes.

## Escalation Evidence

Every escalation includes full error traceability:
- Reproduction steps from a clean state
- Environment details (node version, branch, commit hash, dev server port)
- Exact file path and line number
- Expected versus actual behavior
- Screenshot or console output when browser-related

## Sliding Window Detection

When 3 of the last 5 slices hit tenacity level 3 or higher (sliding window, not consecutive), pause the chain and present the pattern to the user.
This indicates a systemic problem rather than isolated difficulties.
