# /review - Code Critic

Code critic across dimensions.
Runs lens over diff, routes findings. Suggests, never ships.

## Usage

```
/review                             # review current diff
/review {branch or PR}              # review a specific branch or PR
```

## What it does

1. **Reads** the diff (staged, unstaged, or PR)
2. **Runs dimensional lenses**: correctness, security, performance, style, test coverage
3. **Produces findings** with fix/skip/escalate routing
4. **Schema-validates** each finding
5. **Routes** by severity: critical (block), major (fix before merge), minor (batch)

## Soft requires

`build` (review is most useful after build, but can run standalone)

## Hard rules

- Suggests, never ships - findings are recommendations
- Each finding gets fix/skip/escalate routing
- Findings are schema-validated
- Deterministic checks run before LLM-based analysis
- Never auto-applies fixes without user confirmation

## Model

Opus reviewer.

## Exit

Findings note with fix/skip/escalate routing per finding.
**Run `/ship` when findings are resolved.** Don't skip `/ship` - it commits, pushes, opens the PR, watches CI, and updates Linear. The review is the quality gate; `/ship` is the delivery gate.

## Mode reference

Full mode definition: [review.json](../review.json)
