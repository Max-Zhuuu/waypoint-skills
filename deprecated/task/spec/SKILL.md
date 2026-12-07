---
name: spec
description: "Grill scope and acceptance criteria, output spec. Use when starting feature or requirements vague."
status: stable
---

Read [skill.json](./skill.json). Initialize checklists. Execute steps sequentially.
Process: [process/requirements.md](../../process/requirements.md).
Detects recently-grilled docs, skips own grill phase if current.

See [engagement protocol](../../internals/engagement/README.md).

## Exit
- /breakdown to decompose into slices.
- Remind: downstream skills that produce code (/tdd, /create) must pass the local verification gate (typecheck + lint + tests all green) before every commit. CI failures from locally catchable issues are a process failure.

## Engagement
See engagement protocol.
