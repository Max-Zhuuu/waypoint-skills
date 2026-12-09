# Waypoint Skills

A composable skill family for Claude Code agents.
11 modes, 5 architectural layers, one brief system that makes context survive between sessions.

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
/tdd MAP-142
/diagnose order total wrong after discount
/code-review
/scout
```

**Update after a new release:**

```bash
claude plugin marketplace update max-zhu-bv
claude plugin uninstall waypoint-skills@max-zhu-bv
claude plugin install waypoint-skills@max-zhu-bv
```

Adapters for Cursor, OpenCode, and Codex live in `adapters/`.

## How it works

A feature goes from idea to shipped PR through the mode chain.
Each mode produces a concrete artifact that the next mode consumes.

**1. Scout builds context** (`/scout`).
Scans git log, project structure, and existing briefs.
Produces `brief/core.md` and `brief/domain.md` - the cached context that all other modes load instead of re-gathering.

**2. Triage prioritizes work** (`/triage`).
Reads the Linear backlog, cross-references with codebase state, and orders issues by readiness.
Recommends which mode chain to run for each issue.

**3. Grill challenges the plan** (`/grill-me`).
Adversarial interview: finds ambiguities, missing edge cases, and conflicting constraints.
Produces a grilled decisions document with verdicts.

**4. Spec writes acceptance criteria** (`/spec`).
Extracts criteria from the grill output, decomposes into vertical slices, writes Linear issues.
Produces an Execution Brief with edge case matrix, coverage trace, and autonomy tags.
On exit, applies the `broken-down` label to gate the next step.

**5. Build implements via TDD** (`/tdd`).
Checks for the `broken-down` label before starting.
Red-green-refactor per slice, commits with assumption logs.

**6. Review critiques the code** (`/code-review`).
Multi-dimensional review across correctness, performance, and style.
On exit, applies the `in-review` label.

**7. Ship opens the PR** (`/ship`).
Checks for the `in-review` label, pushes, opens the PR, watches CI.

**Parallel tracks** rejoin the main chain at build:
- **Diagnose** (`/diagnose`) enters directly for bugs - reproduce, isolate, fix - then flows through review and ship.
- **Prototype** (`/prototype`) explores design variants in Paper before committing to one.
- **Extract** (`/from-paper`) pulls pixel-accurate components from Paper into code, then feeds into build for tests and a PR.
- **Audit** (`/audit`) scans for context rot and stale references. Findings feed into build for fixes.

## Mode chain

```mermaid
graph LR
    scout["scout<br/><small>sonnet - executor</small>"]
    triage["triage<br/><small>sonnet - orchestrator</small>"]
    grill["grill<br/><small>opus - reviewer</small>"]
    spec["spec<br/><small>opus - orchestrator</small>"]
    build["build<br/><small>sonnet - executor</small>"]
    review["review<br/><small>opus - reviewer</small>"]
    ship["ship<br/><small>sonnet - executor</small>"]
    diagnose["diagnose<br/><small>opus - executor</small>"]
    prototype["prototype<br/><small>opus - orchestrator</small>"]
    extract["extract<br/><small>sonnet - executor</small>"]
    audit["audit<br/><small>opus - reviewer</small>"]

    scout -.->|brief| triage
    scout -.->|brief| grill
    scout -.->|brief| diagnose
    scout -.->|brief| prototype
    scout -.->|brief| audit

    triage -->|dispatches| grill
    triage -->|dispatches| diagnose

    grill -->|requires| spec
    spec -->|"add: broken-down"| build
    build -->|soft_requires| review
    review -->|"add: in-review"| ship

    prototype --> extract
    extract -->|feeds| build
    audit -->|findings| build
    diagnose -->|fix| review

    style spec fill:#0ea5e9,color:#fff
    style build fill:#0ea5e9,color:#fff
    style review fill:#8b5cf6,color:#fff
    style ship fill:#8b5cf6,color:#fff
```

**Label gates** enforce ordering between modes:
- `broken-down` - written by spec on exit, required by build on entry.
  Build will not start without it.
  Spec creates the label on the target Linear team if absent (bootstrap protocol).
- `in-review` - written by review on exit, required by ship on entry.
  Ship will not start without it.

**Edge types:**
- Solid arrows = hard prerequisites (`requires`). The mode will not run without them.
- Dashed arrows = soft prerequisites (`soft_requires`). The mode warns but proceeds.
- Dotted arrows = brief loading. The mode loads context but doesn't block on it.

## Modes

| Mode | Slash command | Purpose | Model | Agent type | Invocable |
|------|---------------|---------|-------|------------|-----------|
| **scout** | `/scout` | Build or refresh the project brief | sonnet | executor | direct_only |
| **triage** | `/triage` | Prioritize backlog, recommend mode chains | sonnet | orchestrator | direct_only |
| **grill** | `/grill-me` | Adversarial interview about a plan or decision | opus | reviewer | dispatch |
| **spec** | `/spec` | Extract acceptance criteria, write Execution Brief to Linear | opus | orchestrator | dispatch |
| **build** | `/tdd` | Red-green-refactor TDD implementation | sonnet | executor | dispatch |
| **diagnose** | `/diagnose` | Reproduce, hypothesize, instrument, fix | opus | executor | dispatch |
| **prototype** | `/prototype` | Design exploration in Paper with 2+ variants | opus | orchestrator | dispatch |
| **extract** | `/from-paper` | Paper to code - pixel-accurate component extraction | sonnet | executor | direct_only |
| **review** | `/code-review` | Code critic across dimensions, routes findings | opus | reviewer | dispatch |
| **ship** | `/ship` | Commit, push, PR, watch CI | sonnet | executor | dispatch |
| **audit** | `/audit` | Scan for context rot and stale references | opus | reviewer | direct_only |

`dispatch` modes are routed to automatically by the intent router or invoked by name.
`direct_only` modes are called explicitly by name - they never appear in automatic routing.

## Architecture overview

Waypoint v4 is organized into 5 layers that stack from context through verification.

### Layer 1: Context (brief system)

Builds and maintains the project brief - a tiered, cached, file-based context object under `brief/`.
Instead of re-gathering context per mode invocation (which wastes 15-20k tokens each time), the brief is built once by scout and loaded selectively by other modes.

```
brief/
  core.md          ~2k tokens   loaded by all modes
  domain.md        ~2k tokens   loaded by grill, spec, build, diagnose, prototype
  task-{id}.md     ~1k tokens   loaded per invocation
  research.md      ~2k tokens   loaded by prototype, extract
  brief-meta.json               staleness tracking via source commit hashes
```

Staleness is detected via commit hash comparison in `brief-meta.json`, not calendar-based assumptions.
Research is pull-based (fetched on demand) with size-based pruning when the cache exceeds 2.5k tokens.

```mermaid
graph TD
    scout["scout mode"]
    core["core.md<br/><small>project identity, tokens, layout</small>"]
    domain["domain.md<br/><small>API shapes, auth model, Linear profile</small>"]
    task["task-{id}.md<br/><small>issue context, affected files, diff</small>"]
    research["research.md<br/><small>design patterns, component library</small>"]

    scout -->|produces| core
    scout -->|produces| domain
    scout -->|produces| research

    core -->|loaded by| all["all 11 modes"]
    domain -->|loaded by| chain["grill, spec, build,<br/>diagnose, prototype"]
    task -->|loaded by| invocation["per invocation"]
    research -->|loaded by| design["prototype, extract"]
```

See [brief/README.md](brief/README.md) for the full specification.

### Layer 2: Dispatch

Routes user intent to the right mode with the right model tier.
A sonnet-class router classifies the request against signal patterns (bug report -> diagnose, feature request -> spec, diff -> review) with a confidence threshold and fallback to grill.
Prerequisite checks use Linear issue labels as the persistent, cross-session state store.

### Layer 3: Modes

11 composable action modes defined as JSON constraint sets (18-40 constraints each).
Each mode declares its model tier, agent type, prerequisites, entry/exit gates, progress tasks, and output shape.

Modes declare structured lifecycle hooks:
- **on_entry.require_labels** - gate check before execution begins.
  Missing labels trigger prerequisite invocation (dispatched) or user confirmation (direct).
- **on_entry.create_tasks** - concrete task checklist created as `/tasks` on entry for progress visibility.
- **on_exit.add_labels** - labels applied to the Linear issue on successful completion.

Thematic constraint groups that exceed the budget (40 per mode) are extracted to `modes/references/` and loaded on demand:

| Reference doc | Shared by | Covers |
|---------------|-----------|--------|
| `tenacity-protocol.md` | diagnose, build | Retry, rotation, failure handling |
| `dispatch-protocol.md` | build, spec | Sub-agent spawning, work chunking |
| `output-protocol.md` | diagnose | Escalation evidence, environment recovery |
| `research-protocol.md` | scout | Research cache population and pruning |
| `exploration-protocol.md` | spec | Exploration matrix, grill decision traceability |

### Layer 4: Tenacity

A graduated escalation protocol with a hard budget of 5 total attempts across all levels.
Levels range from retry (fix typo/timing) through pivot, isolate, and reduce-scope to escalate (ask user with full evidence).
The agent must attempt at least one diagnostic level (isolate or reduce-scope) before escalating - retry and pivot alone are insufficient.

### Layer 5: Verification (CI)

10 property-based invariants enforced on every PR.
Each invariant maps to a failure class identified during adversarial review.

| Invariant | What it catches |
|-----------|-----------------|
| `label_lifecycle` | Labels written but never read (dead labels), or read but never written |
| `constraint_deduplication` | Near-verbatim constraints shared across modes (>85% similarity) |
| `invocable_requires_consistency` | Dispatch modes hard-requiring direct_only modes |
| `on_entry_exit_consistency` | on_entry.require_labels with no matching on_exit.add_labels producer |
| `brief_io_completeness` | Modes declaring brief_loading with no producing mode |
| `hash_reference_completeness` | Content hash stored but never verified, or vice versa |
| `constraint_budget` | Modes exceeding 40 constraints (soft warning) |
| `mode_slash_references_exist` | Slash-command references in constraints pointing to nonexistent modes |
| `model_tier_sanity` | Cheaper models hard-requiring more expensive ones (soft warning) |
| `status_name_consistency` | Mixed status names across constraints ("Code Review" vs "In Review") |

Additional CI checks:
- **test-chain.sh** - mode dependency graph is a DAG, core chain connected, override references valid
- **test-schema-validation.sh** - all mode JSONs valid against `mode.schema.json`
- **test-naming.sh** - mode field matches filename, SKILL.md dirs match JSONs, plugin.json entries valid
- **test-paper-literals.sh** - Paper mode references and deprecated skill checks

**Run the full suite locally:**

```bash
bash tests/test-chain.sh
bash tests/test-mode-invariants.sh
bash tests/test-paper-literals.sh
bash tests/test-naming.sh
bash tests/test-schema-validation.sh
```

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

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how the system works internally: the directory structure, schema validation, adapter split, and structural rules.

## Migration from v3

See [MIGRATION.md](MIGRATION.md) for the full migration guide.

Key changes:
- 26 skills collapsed to 11 modes
- Behavioral specification replaced by structural JSON schemas
- Per-skill context gathering replaced by the tiered brief system
- Fixed repair attempts replaced by the tenacity toolbox with hard budget
- Model routing is first-class: agent type owns personality, mode owns default tier
- Task state persisted via Linear issue labels instead of session-scoped tracking
- 10 property-based invariants enforced in CI
