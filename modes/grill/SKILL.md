# /grill-me - Adversarial Plan Interview

Adversarial interview about a plan, spec, or decision.
One question at a time, depth-first. Provides recommended answer per question.

## Usage

```
/grill-me {plan or topic}           # start grilling a plan
/grill-me {Linear issue}            # grill from a Linear issue's scope
```

## What it does

1. **Reads** the plan, spec, or decision document
2. **Walks each design branch depth-first**, resolving dependencies one-by-one
3. **Asks one question at a time**, waiting for the answer before continuing
4. **Provides a recommended answer** per question
5. **Stress-tests** assumptions, edge cases, and cross-cutting concerns
6. **Logs decisions** with rationale to GLOSSARY.md and docs/adr/

## Hard rules

- Adversarial but constructive - stress the plan, not the person
- One question at a time, never batching
- Explore codebase instead of asking when possible
- When source code and documentation disagree, source code is the authority
- Each decision gets a rationale entry

## Model

Opus reviewer.

## Exit

Decisions log with rationale, updated GLOSSARY.md, ADRs in docs/adr/.
Run `/spec` to extract acceptance criteria from grilled decisions.

## Mode reference

Full mode definition: [grill.json](../grill.json)
