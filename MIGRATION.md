# Migrating from Waypoint v3 to v4

## What changed

v4 collapses 26 per-skill definitions into 9 modes, each defined by a single JSON file in `modes/`.
The engagement protocol, step arrays, and per-skill SKILL.md files are replaced by structural JSON schemas that modes and agents load directly.
Context gathering moves from ad-hoc per-skill logic to the brief system (Layer 1), built by scout mode and cached as markdown files.

## Skill name mapping

| v3 skill | v4 mode | Notes |
|----------|---------|-------|
| grill-me | grill | Adversarial interview, one question at a time |
| grill-with-docs | grill | Domain grilling folded in; grill loads domain.md from brief |
| tdd | build | Red-green-refactor implementation |
| create | build | Feature creation is now build mode with spec prerequisite |
| breakdown | spec | Slice decomposition is part of spec output |
| diagnose | diagnose | Same name; now follows tenacity layer |
| review | review | Same name; loads review_brief variant |
| spec | spec | Same name; now includes slice output |
| how-to-start | (dispatch) | Routing logic lives in the orchestrator dispatch layer |
| triage | (dispatch) | Same - dispatch routes to the right mode |
| learn | build | Learning happens through build with exploration_matrix |
| improve-codebase-architecture | build | Architecture work is build mode with broader scope |
| prototype | prototype | Same name; design exploration in Paper |
| prot-paper | prototype | Paper prototyping folded into prototype mode |
| from-paper | extract | Paper-to-code extraction |
| to-paper | extract | Reverse direction handled by extract with Paper tools |
| design | prototype | Design system work routes through prototype |
| setup | scout | Project setup context gathered by scout |
| buildout | scout + spec | Greenfield scoping splits into brief-build then spec |
| check-in | scout | Session entry replaced by brief staleness check |
| reorient | scout | State snapshot is now a brief refresh |
| migrate | build | Migration is build mode with a migration-shaped spec |
| ship | ship | Same name; commit, push, PR, CI watch |
| wrapup | ship | Post-implementation resolution folded into ship |

## Invocation changes

Modes declare an `invocable` field that controls how they are entered.

- **dispatch** (default): The orchestrator routes to these modes based on user intent.
  Modes: grill, build, diagnose, prototype, review, spec, ship.
- **direct_only**: Only invoked explicitly by the user or another mode.
  Modes: scout, extract.

There is no `/how-to-start` or `/triage` command.
The orchestrator reads the user's request and dispatches to the right mode directly.

## Brief system

v3 skills each gathered their own context at startup.
v4 replaces this with a layered brief that scout mode builds once and modes load selectively.

| Brief file | Loaded by | Content |
|------------|-----------|---------|
| `core.md` | every mode | Tokens, font, layout shell, component recipes, tier |
| `domain.md` | grill, build, diagnose, prototype, spec | API shapes, auth model, data values |
| `task-{id}.md` | per invocation | Linear issue, affected files, diff, constraints |
| `research.md` | prototype, extract | Mobbin findings, design decisions |
| `brief-meta.json` | scout (session start) | Commit hashes for staleness detection |

Run scout at session start to build or refresh the brief.
If `brief-meta.json` shows stale hashes, scout must run before any mode will proceed.

## Tenacity

v3 had a fixed 2-attempt limit per skill step.
v4 replaces this with a 5-attempt hard budget across all retry levels within a mode.

Before escalating, the agent must attempt `isolate` (narrow the problem) or `reduce_scope` (drop non-essential work).
The tenacity layer is defined in `agents/foundations.json` and referenced by every mode schema.

## Model routing

v4 uses a 2-layer model routing system.

**Layer 1 - Agent type**: Each mode declares an `agent_type` (orchestrator, executor, reviewer) that sets the personality.

**Layer 2 - Mode default**: Each mode declares a `model` tier (haiku, sonnet, opus) for its base work.

| Mode | Agent type | Model |
|------|-----------|-------|
| scout | executor | sonnet |
| grill | reviewer | opus |
| spec | orchestrator | opus |
| build | executor | sonnet |
| diagnose | executor | opus |
| prototype | orchestrator | opus |
| extract | executor | sonnet |
| review | reviewer | opus |
| ship | executor | sonnet |

Individual steps within a mode can escalate to opus via the `opus_steps` array in the mode JSON, regardless of the mode's base model.

## Deleted concepts

| v3 concept | Location | v4 replacement |
|------------|----------|----------------|
| Engagement tiers | `internals/engagement/` | Agent type field on each mode (orchestrator/executor/reviewer) |
| CONCERNS-FORMAT.md | `deprecated/CONCERNS-FORMAT.md` | Brief system tracks unknowns in task briefs; obligations tracked in `agents/foundations.json` |
| skill.json step arrays | `deprecated/task/*/skill.json` | Mode JSON `constraints` array and `fix_preference` ordering |
| process/*.md files | `deprecated/process/` | Mode JSON encodes process rules as `constraints` and `exploration_matrix` |
| Per-skill SKILL.md | `deprecated/task/*/SKILL.md` | Mode JSON is the single source; agents load `agents/foundations.json` for shared rules |
| Routing policy schema | `deprecated/schemas/routing-policy.json` | Dispatch logic in orchestrator; priority routing in `agents/foundations.json` |

## Rollback

The `deprecated/` directory preserves all v3 files.
If you need to reference old skill definitions, step arrays, or process documents, they remain readable there.
No v3 files will be deleted before Phase 5 of the migration is complete.
