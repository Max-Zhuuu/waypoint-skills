# Waypoint Skills v4: Evolution Plan

## Problem Statement

The current 26 skills are procedural scripts that:
1. Re-gather the same context (tokens, conventions, CLAUDE.md, Paper state) across every invocation
2. Use rigid step sequences that fight against improving model capabilities
3. Don't route between model tiers (everything runs at the session's model)
4. Give up too easily on failures (2 repair attempts, no cumulative error budget)
5. Have no structured browser testing persistence
6. Don't integrate design research (Mobbin, component libraries) into the creative flow

## Design Principles

1. **Minimal lines, maximum exploration** - Skills are directives, not procedures. 10-30 lines that point the model at the right angles, not 200-line step-by-step scripts.
2. **Context once, use everywhere** - A scout/brief pattern replaces per-skill extraction. The brief is cached and incremental.
3. **Model routing is first-class** - Each phase declares its tier: haiku (classify), sonnet (extract/mechanical), opus (judge/create).
4. **Don't stop until impossible** - Graduated tenacity: try harder before escalating. Distinguish "different approach needed" from "truly blocked."
5. **Progressive exploration** - Skills eagerly discover good context: Mobbin, shadcn, Material, existing Paper artboards, codebase patterns.
6. **Code-tests-infra as documentation** - The codebase IS the spec. Tests ARE acceptance criteria. Skills read the system, not maintained docs.

## Architecture

### Layer 1: Context Engine (replaces per-skill extraction)

One module that builds a **Project Brief** - a structured, cached context object:

```
brief/
  project-shape.md    # stable: tokens, components, routes, API shapes (refresh weekly)
  task-context.md     # volatile: relevant diff, Linear state, Paper artboards (refresh per-task)
  research-cache.md   # discovered: Mobbin screens, component library patterns (append-only)
```

**How it works:**
- `project-shape` is built by sonnet-tier scouts reading the codebase. Cached in .scratch/.
- `task-context` is built on-demand when a skill is invoked. Includes the Linear issue, relevant files, current git state.
- `research-cache` accumulates design research across sessions. Mobbin findings, shadcn patterns, etc.

The brief replaces: reading CLAUDE.md, reading token files, reading Paper guide + basic info + tokens + font info, reading API modules, reading convention docs. That's ~15-20k tokens saved per skill invocation.

### Layer 2: Intent Router (replaces triage + how-to-start)

One entry point that accepts any input and routes to the right action mode:

| Input Signal | Route | Model |
|-------------|-------|-------|
| Bug report / error log | **diagnose** | opus |
| Feature request / spec prose | **spec** then **build** | opus |
| "Make it look like X" / Paper ref | **prototype** | opus |
| Linear issue with acceptance criteria | **build** directly | sonnet for mechanical, opus for judgment |
| Vague idea / question | **grill** | opus |
| "Review this" / diff | **review** | opus |
| "Ship it" | **ship** | sonnet |

The router is haiku-tier (fast classification). It reads the brief's task-context to decide.

### Layer 3: Action Modes (replaces 12 task skills)

Collapse 26 skills into ~8 composable modes. Each mode is a short directive (10-30 lines) plus model tier annotations.

#### Mode: scout
Builds or refreshes the brief. Runs sonnet-tier agents in parallel to extract project shape, API shapes, Paper catalog, design research.
- **Replaces:** prot-paper source-extraction, from-paper session-init, every skill's context-gathering phase
- **Model:** sonnet (extraction is mechanical)
- **Output:** Updated brief files

#### Mode: grill
Adversarial interview about a plan, spec, or decision. One question at a time, depth-first.
- **Replaces:** grill-me, grill-with-docs, spec's grill phase
- **Model:** opus (judgment, adversarial probing)
- **Input:** Brief + the thing to grill
- **Output:** Decisions, updated GLOSSARY, ADRs

#### Mode: spec
Extract acceptance criteria from a grilled plan. Writes to Linear.
- **Replaces:** spec's write phase, breakdown, to-issues
- **Model:** opus for criteria, sonnet for Linear API calls
- **Input:** Brief + grilled decisions
- **Output:** Linear issues with correct labels/projects/estimates

#### Mode: build
Red-green-refactor implementation. The TDD loop.
- **Replaces:** tdd, create
- **Model:** sonnet for red-green cycles, opus for plan + refactor
- **Input:** Brief + Linear issue (acceptance criteria ARE the tests)
- **Tenacity:** See tenacity protocol below
- **Output:** Committed code, updated Linear issue

#### Mode: diagnose
Reproduce, hypothesize, instrument, fix. Bug-specific build.
- **Replaces:** diagnose
- **Model:** opus for hypothesis, sonnet for instrumentation
- **Input:** Brief + bug report/error
- **Tenacity:** Browser testing persistence protocol
- **Output:** Fix + regression test

#### Mode: prototype
Design exploration in Paper. Two+ variants per interaction class.
- **Replaces:** prot-paper, prototype, design
- **Model:** opus (creative direction)
- **Input:** Brief (includes research-cache with Mobbin/shadcn patterns) + direction card
- **Research:** Eagerly searches Mobbin, references shadcn/Material/Apple patterns before designing
- **Output:** Paper artboards with variant comparison

#### Mode: extract
Paper to code. Pixel-accurate component extraction.
- **Replaces:** from-paper, to-paper
- **Model:** sonnet for CSS extraction, opus for token mapping + verify
- **Input:** Brief + Paper node IDs + target component paths
- **Output:** Components matching Paper exactly

#### Mode: review
Code critic across dimensions. Routes findings.
- **Replaces:** review, wrapup
- **Model:** opus (finding quality)
- **Input:** Brief + diff
- **Output:** Findings with fix/skip/escalate routing

#### Mode: ship
Commit, push, PR, watch CI.
- **Replaces:** ship
- **Model:** sonnet (mechanical)
- **Input:** Brief + committed changes
- **Output:** PR URL, CI status

### Layer 4: Tenacity Protocol

**Principle: Don't stop until impossible.**

#### Graduated escalation (replaces fixed 2-attempt limit):
```
Level 1: Retry with same approach (typo, timing, flaky)     - up to 3 attempts
Level 2: Try different approach (different test strategy, different API, different selector) - up to 3 approaches
Level 3: Isolate the problem (is it my code, the environment, a dependency?) - instrument + bisect
Level 4: Reduce scope (can I solve a simpler version first?) - partial fix
Level 5: Escalate with evidence (here's what I tried, here's what I learned) - ask user
```

Each level requires exhausting the previous level first. The agent logs what it tried at each level.

#### Pre-existing failure isolation:
Before starting work, snapshot the test suite state. Any failure present in the snapshot is pre-existing and doesn't count against the agent's error budget. The agent's job is to not make it worse AND fix its own failures.

#### Cumulative error budget:
Across a chain (spec -> build -> build -> build), failures accumulate. If 3 consecutive slices have failures at Level 3+, pause the chain and present the pattern to the user. Don't blindly continue.

### Layer 5: Browser Testing Persistence

**Principle: The browser session is a first-class test environment, not a one-shot tool.**

#### Environment awareness:
- Detect running dev servers (port scan, process list)
- Track viewport state across iterations
- Capture and accumulate console errors
- Detect and recover from navigation errors (page crash, timeout, auth expiry)

#### Session reuse:
- Keep the browser session alive across test iterations within a mode
- Reuse authentication state (don't re-login for every check)
- Track which pages have been visited and their state

#### Visual regression:
- Screenshot before change, screenshot after
- Structured comparison (not just "looks right")
- Track visual state across the session for regression detection

#### Don't-give-up protocol for browser:
```
Page won't load -> check dev server status -> restart if needed -> retry
Element not found -> wait longer -> check if page structure changed -> try alternative selector
Auth expired -> re-authenticate -> retry the original action
Console error -> log it, continue testing -> report at end
Visual mismatch -> measure the specific discrepancy -> fix or document
```

### Layer 6: Design Research Integration

**Principle: Eagerly discover good context before creating.**

When entering prototype or extract mode:
1. Search Mobbin for relevant screens (3-5 queries per interaction class)
2. Reference shadcn/ui component patterns for the interaction type
3. Check Material Design 3 guidelines for the pattern category
4. Note Apple HIG patterns (especially Liquid Glass for glass morphism / depth)
5. Check if the codebase already has a similar pattern

Research findings go into `research-cache.md` and are reused across sessions.

The model should actively seek inspiration, not wait to be told. "I'm designing a data table - let me check how Twenty CRM, Linear, and Notion handle this" is the default behavior.

### Layer 7: Model Routing

Each mode declares which steps run at which tier:

| Tier | Cost | Use for |
|------|------|---------|
| **haiku** | $$ | Intent classification, format validation, quick routing |
| **sonnet** | $$$ | File reading, extraction, mechanical transforms, test execution, Linear API calls, search queries |
| **opus** | $$$$ | Judgment (review findings, spec criteria, hypothesis), creativity (prototyping, design direction), adversarial (grilling, verification) |

**Default:** If not annotated, the step runs at the session's model. The routing is advisory - the orchestrator (workflow or main loop) picks the model per agent() call.

**Agent dispatch rule:**
- Forks inherit the parent model (use for judgment tasks that need conversation context)
- Fresh agents default to sonnet (use for mechanical tasks with self-contained prompts)
- Explicitly set opus for creative/judgment agents
- Never use haiku for anything that writes code or makes decisions

## Migration Path

### Phase 1: Brief pattern (this session)
- Write the scout mode as a standalone skill
- Demonstrate with the admin prototyping sprint (already in progress)
- Validate that brief-fed agents produce equal or better results with less token spend

### Phase 2: Collapse skills (next session)
- Merge grill-me + grill-with-docs -> grill mode
- Merge spec + breakdown + to-issues -> spec mode  
- Merge tdd + create -> build mode
- Merge prot-paper + prototype + design -> prototype mode
- Merge from-paper + to-paper -> extract mode
- Keep review and ship as-is (already clean)

### Phase 3: Tenacity + browser (next sprint)
- Implement graduated escalation in build mode
- Implement browser persistence protocol in diagnose mode
- Add pre-existing failure isolation
- Add cumulative error budget across chains

### Phase 4: Research integration (ongoing)
- Add Mobbin search to prototype mode
- Add component library reference patterns
- Build research-cache accumulation
- Add "eagerly discover" behavior to all creative modes

## What Gets Deleted

- All skill.json step arrays (replaced by mode directives)
- engagement-protocol.json 360-line contract (replaced by 3 principles: minimal lines, don't stop, progressive exploration)
- 9 process/*.md files (methodology is in the model's training, not in maintained docs)
- 17 JSON schemas (over-specification for what should be judgment calls)
- 13 doc templates (the model knows how to write docs)
- chain/reference.md dispatcher (replaced by intent router)
- All DEPRECATED skills

## What Survives

- agents/ (adversarial-reviewer, tech-lead, ux-engineer) - useful personas
- internals/engagement/review-safety.md - untrusted-text crossings are real
- internals/engagement/autonomy.md - afk/hitl axis is useful
- shared/conventions.md - project detection patterns
- scripts/discover-project-state.sh - useful for brief building
- chrome-devtools-axi - browser control reference
- adapters/ - cursor, codex, opencode compatibility

## Open Questions

1. Should the brief be a file or in-memory? File persists across sessions but can go stale. Memory is fresh but costs context.
2. How aggressive should model routing be? Routing every step is complex. Maybe just route at the mode level (prototype=opus, build=sonnet+opus, ship=sonnet)?
3. Should tenacity levels be configurable per project? Maritime admin vs a quick script have different persistence needs.
4. How does the research-cache interact with memory? Should Mobbin findings become memories?
5. What's the right size for the brief? The current admin brief is ~3k tokens. Too small misses nuance, too large wastes context.
