# Contributing

How waypoint-skills v4 works internally.
Read this to add or modify modes, briefs, agent personas, or schemas.

## Adding a new mode

1. Create `modes/{name}.json` conforming to `modes/mode.schema.json`.
   Required fields: `mode`, `purpose`, `model`, `agent_type`, `constraints`, `output`.
2. `mode` must be kebab-case and unique across all files in `modes/`.
3. `model` is one of `haiku`, `sonnet`, `opus` - pick the cheapest tier that meets the mode's reasoning needs.
4. `agent_type` is one of `orchestrator`, `executor`, `reviewer` - this selects the persona from `agents/`.
5. `constraints` must have at least three entries.
   Each constraint is a behavioral rule, not an adjective or aspiration.
6. If the mode is user-invocable, set `invocable` to `dispatch` (the default) and add a dispatch route in the orchestrator.
   Set `invocable` to `direct_only` for modes that users invoke explicitly without routing.
7. Use `opus_steps` for steps that escalate to Opus regardless of the mode's base model tier.
8. Use `requires` for hard prerequisites, `soft_requires` for advisory ones.

## Editing a mode

Change fields in the mode's JSON file.
Every edit must still pass validation against `modes/mode.schema.json`.

Common changes:
- **Constraints**: add, remove, or reword.
  Constraints are behavioral guardrails, not descriptions.
  Each must be specific enough that an agent can violate it in a testable way.
- **Model tier**: change `model` when profiling shows the current tier is too weak or too expensive.
- **Agent type**: change `agent_type` to shift the persona.
  This changes how the agent reasons, not what it does - the mode's constraints govern behavior.

## Brief system

The brief system is Layer 1 (Context).
Modes load briefs selectively instead of gathering context themselves.

| Brief | Size target | Loaded by | Schema variant |
|-------|-------------|-----------|----------------|
| `core.md` | ~2k tokens | every mode | `core` |
| `domain.md` | ~2k tokens | grill, build, diagnose, prototype, spec | `domain` |
| `task-{id}.md` | ~1k tokens | per invocation | `task` |
| `research.md` | ~2k tokens | prototype, extract | `research` |

All briefs carry a `tier` field: `full`, `standard`, or `light`.
Tier controls which sections are required - see `modes/brief.schema.json` for conditional requirements per tier.

**To add a new brief tier**: add an enum value to `$defs.tier` in `modes/brief.schema.json`, then add `if/then` conditional blocks in each brief variant that needs tier-specific required sections.

**To add a new brief field**: add it to the `sections.properties` object of the relevant variant in `modes/brief.schema.json`.
If it should be required at certain tiers, add it to the `then.properties.sections.required` array in the matching conditional.

Staleness is tracked by `brief/brief-meta.json`, validated against `brief/brief-meta.schema.json`.

## Agent personas

Persona files live in `agents/`.
Markdown files (`tech-lead.md`, `adversarial-reviewer.md`, `ux-engineer.md`) define how an agent thinks and acts.
`foundations.json` holds the shared decision framework loaded alongside every persona.

Rules for editing persona files:
- Constraints must be behavioral, not adjectives.
  "Scope and plan. Do not write production code." is a constraint.
  "Thorough and detail-oriented" is not.
- Each persona declares a process (ordered steps) and an output format.
- Personas reference `foundations.json` for evidence discipline, obligation tracking, and priority routing.

## Schemas

Three schemas govern v4:

| Schema | Location | Validates |
|--------|----------|-----------|
| `mode.schema.json` | `modes/` | Every `modes/*.json` mode file |
| `brief.schema.json` | `modes/` | Brief file structure (core, domain, task, research, meta) |
| `linear-profile.schema.json` | `modes/` | Per-team Linear project profiles in domain briefs |

When updating a schema:
1. Make the change in the schema file.
2. Validate all existing instances against the updated schema.
3. Fix any files that no longer conform.
4. Update this file if the change affects contributor workflow.

## Deprecation

Retired v3 skill files live in `deprecated/`.
They are kept through Phase 5 of the v3-to-v4 migration as rollback insurance.
After Phase 5 completes, deprecated files are deleted.

Do not add new content to `deprecated/`.
Do not reference deprecated files from active modes or briefs.

## Git hooks

The repo ships a `.githooks/` directory with a pre-commit hook that runs the fast validation tests (categories, chain, mode invariants).
To activate it, point Git at the hooks directory:

```bash
git config core.hooksPath .githooks
```

This runs automatically on every `git commit`.
Slow tests (link checking, paper literals, project state) are skipped here and run in CI only.

## PR process

1. Create a feature branch from `beta`.
2. Make changes and validate schemas locally.
3. Open a PR into `beta`.
4. After verification on `beta`, changes flow to `main` for stable release.
