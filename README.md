# Waypoint Skills

A composable skill family for Claude Code agents.
9 modes, 4 architectural layers, one brief system that makes context survive between sessions.

Most AI-assisted development starts with a prompt and ends with code.
What is missing is the middle - understanding the system you are changing, deciding what to build before building it, and verifying that what you built matches what you decided.
Waypoint Skills enforce that middle with structural schemas rather than behavioral scripts.
Delete any piece and it still works, just less well.

## Quick start

Waypoint Skills ships as a Claude Code plugin.

**Install from marketplace:**

```bash
claude plugin marketplace add max-zhu-bv/waypoint-skills
claude plugin install waypoint-skills@max-zhu-bv
```

**Invoke any mode directly:**

```
/grill should we use a queue or synchronous delivery for notifications?
/spec user notifications with email and in-app
/build MAP-142
/diagnose order total wrong after discount
/review
```

**Update after a new release:**

```bash
claude plugin marketplace update max-zhu-bv
claude plugin uninstall waypoint-skills@max-zhu-bv
claude plugin install waypoint-skills@max-zhu-bv
```

Adapters for Cursor, OpenCode, and Codex live in `adapters/`.

## Architecture overview

Waypoint v4 is organized into 4 layers that stack from context through execution.

### Layer 1: Context

Builds and maintains the project brief - a tiered, cached, file-based context object under `brief/`.
Instead of re-gathering context per skill invocation (which wastes 15-20k tokens each time), the brief is built once by scout mode and loaded selectively by other modes.
Staleness is detected via commit hash comparison in `brief-meta.json`, not calendar-based assumptions.

### Layer 2: Dispatch

Routes user intent to the right mode with the right model tier.
A sonnet-class router classifies the request against signal patterns (bug report -> diagnose, feature request -> spec, diff -> review) with a confidence threshold and fallback to grill.
Prerequisite checks use Linear issue status as the persistent, cross-session task state store.

### Layer 3: Modes

9 composable action modes defined as 30-50 lines of compressed JSON constraints each.
Each mode declares its model tier, agent type, prerequisites, constraints, fix preference, and output shape.
Modes replace the previous 26 procedural skills and 360-line behavioral engagement protocol.

### Layer 4: Tenacity

A graduated escalation protocol with a hard budget of 5 total attempts across all levels.
Levels range from retry (fix typo/timing) through pivot, isolate, and reduce-scope to escalate (ask user with full evidence).
The agent must attempt at least one diagnostic level (isolate or reduce-scope) before escalating - retry and pivot alone are insufficient.

## Modes

| Mode | Purpose | Model | Agent type | Invocable |
|------|---------|-------|------------|-----------|
| **scout** | Build or refresh the project brief | sonnet | executor | direct_only |
| **grill** | Adversarial interview about a plan or decision | opus | reviewer | dispatch |
| **spec** | Extract acceptance criteria, write to Linear with enforced templates | opus | orchestrator | dispatch |
| **build** | Red-green-refactor TDD implementation | sonnet | executor | dispatch |
| **diagnose** | Reproduce, hypothesize, instrument, fix | opus | executor | dispatch |
| **prototype** | Design exploration in Paper with 2+ variants | opus | orchestrator | dispatch |
| **extract** | Paper to code - pixel-accurate component extraction | sonnet | executor | direct_only |
| **review** | Code critic across dimensions, routes findings | opus | reviewer | dispatch |
| **ship** | Commit, push, PR, watch CI | sonnet | executor | dispatch |

**Invocable** indicates how the mode is reached.
`dispatch` modes are routed to automatically by the intent router or invoked by name.
`direct_only` modes (scout, extract) are called by other modes or explicitly by name - they never appear in automatic routing.

The core chain is `grill -> spec -> build -> review -> ship`.
Scout runs at session start to refresh the brief.
Prototype and extract form a parallel design track.

## Brief system

The brief is a tiered, file-based context object that modes load selectively.

| Tier | File | Size target | Loaded by | Contains |
|------|------|-------------|-----------|----------|
| **core** | `brief/core.md` | ~2k tokens | all modes | tokens, font, layout shell, component recipes, project tier |
| **domain** | `brief/domain.md` | ~2k tokens | grill, build, diagnose, prototype, spec | API shapes, data values, auth model, Linear profile |
| **task** | `brief/task-{id}.md` | ~1k tokens | per invocation | Linear issue, affected files, current diff, constraints |
| **research** | `brief/research.md` | ~2k tokens | prototype, extract | Mobbin findings, component library patterns, design decisions |

Scout mode builds and refreshes the brief.
Staleness is tracked via source commit hashes in `brief-meta.json`.
Research is pull-based (fetched on demand) with size-based pruning when the cache exceeds 2.5k tokens.

See [brief/README.md](brief/README.md) for the full specification.

## Agent types

Modes declare one of three agent types that govern personality and context policy:

- **orchestrator** - routes work, never implements directly. Sees the full picture. Forks inherit context.
- **executor** - implements, never re-scopes. Fast and mechanical but never sloppy. Rotated fresh every 3-5 slices at commit boundaries.
- **reviewer** - default stance is refutation. Must attempt to disprove each finding before reporting. Always a fresh agent with stripped context (no task brief, preventing reasoning leak).

Agent behavioral invariants live in `agents/`.

## Reporting

Modes produce channel-aware output:

- **Linear issue** - structured, actionable, for project supervisors
- **GitHub PR** - diff context, test coverage, breaking changes, for code reviewers
- **Fallback chain** - if the target channel is unavailable: Linear comment -> GitHub PR comment -> terminal with prefix

Slack channels are deferred until MCP reliability improves.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how the system works internally: the directory structure, schema validation, adapter split, and structural rules.

## Migration from v3

See [MIGRATION.md](MIGRATION.md) for the full migration guide.

Key changes:
- 26 skills collapse to 9 modes
- Behavioral specification replaced by structural JSON schemas
- Per-skill context gathering replaced by the tiered brief system
- Fixed repair attempts replaced by the tenacity toolbox with hard budget
- Model routing is first-class: agent type owns personality, mode owns default tier
- Task state persisted via Linear issue status instead of session-scoped tracking
