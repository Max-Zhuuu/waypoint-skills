# Waypoint Skills v4: Proposal

Grilled 2026-12-07. 15 decisions resolved. Review council completed 2026-12-07 (4 adversarial reviewers, all fixes applied).

---

## 1. Executive Summary

Waypoint Skills v4 replaces 26 procedural skills and a 360-line behavioral engagement protocol with 4 architectural layers and 9 composable modes defined by structural JSON schemas.

**What changed:**
- 26 skills collapse to 9 modes (scout, grill, spec, build, diagnose, prototype, extract, review, ship)
- Behavioral specification (when to nudge, how to track tiers) replaced by structural specification (what a mode contains, what a brief contains, what a report contains)
- Per-skill context gathering replaced by a tiered brief system (core/domain/task/research) built once, loaded selectively
- Fixed repair attempts replaced by a tenacity toolbox with hard budget (5 total attempts across all levels)
- Model routing becomes first-class: agent personality in agent type, default tier in mode; workflow overrides deferred until evidence of need
- Channel-aware reporting for Linear and GitHub PR; Slack channels deferred until MCP is reliable
- Decision matrices available for complex exploration (3+ variants or architecture-affecting); not required for simple A/B
- Linear project profiles enforce template/label/assignment consistency across teams
- Explicit tier detection via `tier` field in brief/core.md replaces implicit model inference
- Task state persisted via Linear issue status as source of truth

**Why:**
- Models are good enough that rigid procedural steps fight capability rather than guide it
- Context re-gathering across skills wastes ~15-20k tokens per invocation
- Behavioral scripts duplicate what the model already knows; structural schemas shape what it doesn't
- The old system was load-bearing (delete any piece and skills break); the new system is additive (delete any piece and it works, just less well)

**Regression guard:** Before Phase 2 deletion, run 5 representative tasks under both v3 and v4, blind-review the outputs. If v4 is not equal or better on all 5, the compression went too far.

---

## 2. Architecture: 4 Layers

### Layer 1: Context

Builds and maintains the project brief - a tiered, cached, file-based context object.

```json
{
  "layer": "context",
  "brief": {
    "core": {
      "file": "brief/core.md",
      "size_target": "~2k tokens (guideline; for projects with 50+ components, split to core-{area}.md, each under 2k)",
      "contains": ["tokens", "font", "layout_shell", "component_recipes", "control_sizes", "tier"],
      "refresh": "on source change (detected via brief-meta.json commit hash comparison)",
      "loading": "always"
    },
    "domain": {
      "file": "brief/domain.md (for 200+ endpoints: split to domain-{segment}.md, each under 2k)",
      "size_target": "~2k tokens",
      "contains": ["api_shapes", "data_values", "auth_model", "segments", "linear_profile"],
      "refresh": "on API change (detected via brief-meta.json; cross-repo via sibling folder commit hash)",
      "loading": "grill, build, diagnose, prototype, spec"
    },
    "task": {
      "file": "brief/task-{id}.md",
      "size_target": "~1k tokens",
      "contains": ["linear_issue", "affected_files", "current_diff", "paper_artboards", "implementation_constraints", "environment"],
      "refresh": "per invocation",
      "loading": "per invocation (review mode loads review_brief variant - see context_policy)",
      "concurrency": "Session-scoped and agent-scoped. Named task-{id}-{agent}.md when multiple agents work same task. Read-only after initial build within a single agent lifetime."
    },
    "research": {
      "file": "brief/research.md",
      "size_target": "~2k tokens",
      "contains": ["mobbin_findings", "component_library_patterns", "design_decisions"],
      "refresh": "on-demand when prototype/extract mode needs patterns; append results that were actually used in shipped components",
      "loading": "prototype, extract",
      "pruning": "Size-based: scout checks on every refresh, prunes when >2.5k tokens. Criteria: remove entries whose Linear issues are Done/Cancelled, merge duplicates, prefer entries referenced by prototype/extract (tracked via '## Referenced: N' annotation)."
    }
  },
  "tier_detection": {
    "mechanism": "Explicit field in brief/core.md, set by scout",
    "values": {
      "full": "Linear + CI + Paper + design system",
      "standard": "Linear + CI, no Paper",
      "light": "Code only, no external integrations"
    },
    "rule": "Modes read the tier field. No model inference about project maturity."
  },
  "staleness_detection": {
    "file": "brief/brief-meta.json",
    "contains": {
      "source_commit_hashes": "Record<string, string> - git commit hash of each source file the brief was built from",
      "content_hash": "string - SHA-256 of the brief file content",
      "build_timestamp": "ISO 8601",
      "backend_commit_hash": "string (optional) - commit hash from sibling backend repo for cross-repo briefs"
    },
    "rule": "Scout compares stored hashes against HEAD on session start. If any source file changed, the brief is stale and must be refreshed before mode entry."
  },
  "linear_profile": {
    "description": "Per-team Linear template enforced by spec mode on every issue it creates",
    "schema": {
      "team": "string (e.g. MAP, MAX)",
      "label_groups": "Record<string, string[]>",
      "mutual_exclusion": "string[] (label groups where only one label per issue)",
      "required_labels": "string[] (label groups that must be set)",
      "issue_template": {
        "description_sections": ["Summary", "Acceptance Criteria", "Agent Notes"],
        "agent_notes_format": "collapsible +++ block",
        "blocking_links": "always set when dependency exists",
        "project_assignment": "always set when initiative exists",
        "assignee": "set when owner is known"
      },
      "consistency_rules": "string[] (enforced on every issue)"
    }
  },
  "research_sources": [
    "Mobbin MCP (search_screens)",
    "shadcn/ui component patterns",
    "Google Material Design 3",
    "Apple HIG / Liquid Glass",
    "Twenty CRM (open-source reference)",
    "Linear (B2B SaaS reference)",
    "Existing codebase patterns"
  ],
  "replaces": [
    "Per-skill context gathering phases",
    "prot-paper source-extraction step",
    "from-paper session-init step",
    "CLAUDE.md re-reads across skills",
    "Token file re-reads across Paper skills",
    "Paper get_guide/get_basic_info/get_tokens/get_font_family_info per session"
  ]
}
```

**Key decisions (Q1, Q12, council):** Tier detection is explicit via a `tier` field in brief/core.md, set by scout mode.
Brief staleness is detected via brief-meta.json with source commit hashes - no calendar-based refresh assumptions.
Research is pull-based (on-demand when needed) rather than eagerly pushed. Pruning is size-triggered, not calendar-triggered.

### Layer 2: Dispatch

Routes intent to the right mode with the right model tier. Checks prerequisites via task state.

```json
{
  "layer": "dispatch",
  "intent_router": {
    "model": "sonnet (upgraded from haiku per council - ambiguous signals need deeper classification)",
    "input": "user request + brief task-context",
    "confidence_threshold": 0.7,
    "fallback": "grill (safest default - grill can route forward after clarifying intent)",
    "routes": [
      {"signal": "bug report / error log", "mode": "diagnose"},
      {"signal": "feature request / spec prose", "mode": "spec", "then": "build"},
      {"signal": "Paper reference / 'make it look like'", "mode": "prototype"},
      {"signal": "Linear issue with acceptance criteria", "mode": "build"},
      {"signal": "vague idea / question", "mode": "grill"},
      {"signal": "diff / 'review this'", "mode": "review"},
      {"signal": "'ship it'", "mode": "ship"},
      {"signal": "refactor / improve / clean up", "mode": "build", "note": "spec skippable for mechanical refactors"}
    ],
    "direct_invoke_only": ["scout", "extract"],
    "note": "scout and extract are never user-dispatched. Scout is called by other modes or explicitly by name. Extract is called after prototype variant selection."
  },
  "model_routing": {
    "description": "Two-layer routing. Each layer owns one concern. Workflow overrides deferred until evidence of need.",
    "precedence": "opus_steps escalation > mode default > agent_type implication",
    "layers": [
      {
        "layer": "agent_type",
        "owns": "personality",
        "location": "agents/*.md",
        "archetypes": {
          "orchestrator": "Routes work, never implements directly. Sees full picture, makes non-obvious connections.",
          "executor": "Implements, never re-scopes. Writes code that works first time. Fast and mechanical but never sloppy.",
          "reviewer": "Default stance is refutation. Must attempt to disprove each finding before reporting. Questions whether approach serves business goal."
        }
      },
      {
        "layer": "mode",
        "owns": "default_model_tier + opus_steps escalation",
        "location": "modes/*.json"
      }
    ],
    "deferred": {
      "workflow_overrides": "Per-step model overrides in agent() calls. Add when a concrete workflow needs a model tier that mode-level routing cannot express."
    }
  },
  "context_policy": {
    "executor": "fork (inherits context). Rotate fresh executor every 3-5 slices to prevent drift.",
    "executor_rotation": {
      "boundary": "Rotation ONLY at commit boundaries, never mid-slice.",
      "protocol": "Outgoing executor commits a WIP commit with machine-readable message ('WIP: build MAP-970 slice 3/5 - green phase complete, refactor pending'). Incoming executor reads WIP message and continues.",
      "fallback": "If outgoing executor can't commit (tests failing), write handoff note to task-{id}-handoff.md: files changed, current test state, next step.",
      "build_constraint": "Commit after each green-refactor cycle. This makes rotation safe by definition."
    },
    "reviewer": "ALWAYS fresh agent. Loads brief/core.md + brief/domain.md only. Receives spec (Linear acceptance criteria) + raw diff (from git). Does NOT load brief/task-{id}.md to prevent implementation reasoning leak.",
    "reviewer_clarification": "Task brief includes an 'implementation_constraints' section with discovered facts ('API X has 100-item batch limit', 'Table Y has no index on column Z') - constraints, not reasoning. Reviewer sees constraints but not the decision process.",
    "orchestrator": "fork (needs full picture)"
  },
  "dependency_check": {
    "mechanism": "Dispatcher checks Linear issue status as persistent source of truth. Falls back to session-scoped /tasks. Fails open with user confirmation ('spec hasn't been marked done in Linear - proceed anyway?').",
    "task_state_store": "Linear issue status column tracks which modes have completed. This is the cross-session persistence layer. Claude Code /tasks is the session-scoped runtime view.",
    "freshness": "If prerequisite completed >2 weeks ago and codebase has changed significantly (>50 commits since), warn user that spec may be stale.",
    "example": "build mode checks: does the Linear issue have status beyond 'Specced'?"
  },
  "review_council": {
    "trigger": "Before final architecture ships or on major methodology change",
    "purpose": "Verify invocation and context graphs connect smoothly",
    "composition": "Multiple fresh adversarial agents with diverse perspectives"
  },
  "replaces": [
    "triage skill",
    "how-to-start skill",
    "chain/reference.md dispatcher (57 lines)",
    "Layer 7 model routing (merged here)"
  ]
}
```

**Key decisions (Q4, Q5, Q7, council):** Linear issue status is the persistent task state store. Fresh agents for review (stripped brief - no task context), forks for execution with commit-boundary rotation protocol. Review council validates the full graph. Router upgraded to sonnet with confidence fallback to grill. scout/extract are direct-invoke-only, not user-dispatched.

### Layer 3: Modes

9 composable action modes. Each is 30-50 lines of compressed constraints (not 6-line headlines - council found that underspecification is its own complexity; keep non-obvious edge-case branches).

```json
{
  "layer": "modes",
  "schemas": ["mode.schema.json", "brief.schema.json", "linear-profile.schema.json"],
  "mode_shape": {
    "mode": "string",
    "model": "string (default tier: haiku | sonnet | opus)",
    "agent_type": "string (orchestrator | executor | reviewer)",
    "invocable": "string ('dispatch' | 'direct_only')",
    "opus_steps": "string[] (steps within this mode that escalate to opus)",
    "requires": "string[] (modes that must complete first, checked via Linear issue status)",
    "soft_requires": "string[] (recommended but skippable)",
    "skippable_when": "string (condition under which prerequisites can be skipped)",
    "constraints": "string[] (compressed from process/*.md - keep non-obvious edge cases, not just headlines)",
    "fix_preference": "string[] (ordered preference for how to fix problems)",
    "reporting": "object (channel-aware output formatting)",
    "tenacity": "object (mode-specific tenacity overrides)",
    "environment": "string[] (which environment protocols are relevant, set by task brief)",
    "exploration_matrix": "object (optional; required_when: '3+ variants OR affects architecture OR expensive to reverse')",
    "finding_shape": {
      "id": "string",
      "severity": "string (critical | major | minor)",
      "dimension": "string",
      "evidence_status": "string (verified | hypothesis)",
      "what_breaks": "string",
      "fix_preference": "string (test | infra | instance | escalate)",
      "channel": "string (linear_issue | github_pr)"
    }
  },
  "write_discipline": "Append with supersession markers. New entries that contradict existing ones must reference and explicitly supersede the old: '[supersedes: entry-N]'. Scout quarterly sweep removes superseded entries.",
  "replaces": [
    "26 individual skill directories",
    "All skill.json step arrays",
    "engagement-protocol.json behavioral contract (360 lines)",
    "9 process/*.md narrative files"
  ]
}
```

See Section 3 for all 9 mode definitions.

### Layer 4: Tenacity

Graduated escalation protocol. Advisory toolbox with hard budget.

```json
{
  "layer": "tenacity",
  "levels": [
    {"id": "retry", "description": "Same approach, fix typo/timing/flaky", "max_attempts": 3},
    {"id": "pivot_approach", "description": "Different strategy, API, selector, test approach", "max_approaches": 3},
    {"id": "isolate", "description": "Is it my code, the environment, or a dependency? Instrument + bisect."},
    {"id": "reduce_scope", "description": "Solve a simpler version first, then expand. Partial fix."},
    {"id": "escalate", "description": "Ask user with full evidence."}
  ],
  "rules": {
    "ordering": "Advisory. Agent chooses based on context, not strict sequence.",
    "hard_budget": "5 total attempts across all levels, then escalate. The vocabulary helps the agent think; the budget prevents runaway.",
    "minimum_before_escalate": "Must attempt at least one of [isolate, reduce_scope] before escalating. retry + pivot_approach alone are insufficient - they represent shallow effort without diagnostic work.",
    "logging": "Log each attempt with level ID, approach description, and outcome.",
    "pre_existing_isolation": "Snapshot test suite state before work. Pre-existing failures don't count against error budget.",
    "cumulative_budget": "If 3 of the last 5 slices hit Level 3+ (sliding window, not consecutive), pause chain and present pattern to user."
  },
  "fix_preference": [
    "Add or improve a test that catches this class of failure",
    "Improve infrastructure (CI check, lint rule, type constraint) that prevents recurrence",
    "Fix the specific instance",
    "Surface to project supervisor or backend engineer if outside agent's scope"
  ],
  "environment_protocols": {
    "browser": {
      "session_reuse": "Keep browser alive across iterations within a mode",
      "auth_persistence": "Reuse auth state, re-authenticate on expiry",
      "recovery": {
        "page_wont_load": "check dev server status -> restart if needed -> retry",
        "element_not_found": "wait longer -> check page structure change -> try alternative selector",
        "auth_expired": "re-authenticate -> retry original action",
        "console_error": "log it, continue testing -> report at end",
        "visual_mismatch": "measure specific discrepancy -> fix or document"
      }
    },
    "ci": {
      "failure_triage": "Distinguish flaky from real. Check if failure exists on main.",
      "recovery": "Re-run once for flaky. Investigate for real."
    },
    "database": {
      "failure_triage": "Check connection, migration state, seed data.",
      "recovery": "Reset to known state -> retry."
    }
  },
  "error_traceability": {
    "tiered_by_severity": {
      "level_1_2": {
        "required": ["file_path:line_number", "expected_vs_actual"],
        "note": "Retry and pivot are lightweight - full traceability is disproportionate for CSS fixes"
      },
      "level_3_plus": {
        "required": [
          "reproduction_steps (numbered, from clean state)",
          "environment (node version, branch, commit hash, dev server port)",
          "file_path:line_number (exact location)",
          "commit_hash (git rev-parse HEAD at time of observation)",
          "expected_vs_actual",
          "screenshot_or_console_output (when browser-related)"
        ]
      }
    },
    "rule": "Never escalate (Level 5) without all Level 3+ required fields populated."
  },
  "channel_aware_reporting": {
    "implemented": {
      "linear_issue": {
        "audience": "project supervisors",
        "format": "structured (acceptance criteria, checklist, links)",
        "tone": "precise, actionable"
      },
      "github_pr": {
        "audience": "code reviewers",
        "format": "diff context, test coverage, breaking changes",
        "tone": "technical, concise"
      }
    },
    "deferred": {
      "slack_dm": "Add when Slack MCP is reliable and an agent actually needs to message someone",
      "slack_channel": "Add when Slack MCP is reliable and team-wide broadcasts are needed"
    },
    "fallback_chain": "If target channel unavailable: linear_comment -> github_pr_comment -> terminal with 'COULD NOT DELIVER TO [channel]' prefix. Never silently drop an escalation.",
    "auditability": "Every external communication logged: channel, recipient, timestamp, content_hash",
    "reply_source": "Always tag output with source channel for traceability"
  },
  "replaces": [
    "foundations.json loop_budget.repair_attempts_per_fingerprint (fixed 2-attempt limit)",
    "Layer 5 browser testing persistence (merged here as environment protocol)",
    "Ad-hoc error reporting formats"
  ]
}
```

**Key decisions (Q6, Q10, council):** Levels are a toolbox with a hard 5-attempt budget. Must attempt isolate or reduce_scope before escalating - retry+pivot alone are insufficient. Sliding window (3 of last 5) replaces consecutive check for cumulative budget. Error traceability tiered by severity level. Channel reporting implements Linear+GitHub now, defers Slack, adds fallback chain.

---

## 3. Mode Definitions

### scout

```json
{
  "mode": "scout",
  "purpose": "Build or refresh the project brief. Runs sonnet-tier agents in parallel to extract project shape, API shapes, Paper catalog, design research.",
  "model": "sonnet",
  "agent_type": "executor",
  "invocable": "direct_only",
  "requires": [],
  "constraints": [
    "Extract from source code, never from maintained docs that might be stale.",
    "Brief files are structured markdown validated against brief.schema.json. Never exceed 3k tokens per file.",
    "On session start: compare brief-meta.json commit hashes against HEAD. Refresh any stale brief before mode entry.",
    "For cross-repo briefs (domain.md depending on backend), check sibling folder commit hash.",
    "Set the tier field in brief/core.md: 'full' (Linear+CI+Paper), 'standard' (Linear+CI), 'light' (code only).",
    "Research cache: check size on every refresh. If >2.5k tokens, prune before appending. Remove entries whose Linear issues are Done/Cancelled, merge duplicates, prefer referenced entries.",
    "After writing any brief file, update brief-meta.json with source commit hashes, content hash, and timestamp.",
    "When prototype or extract mode requests patterns, search Mobbin/shadcn/Material/Apple on demand. Store only patterns actually used in shipped components."
  ],
  "output": "Updated brief/ files + brief-meta.json"
}
```

### grill

```json
{
  "mode": "grill",
  "purpose": "Adversarial interview about a plan, spec, or decision. One question at a time, depth-first. Provide recommended answer per question.",
  "model": "opus",
  "agent_type": "reviewer",
  "requires": [],
  "brief_loading": "core + domain (domain required: cannot grill API design decisions without knowing current API surface)",
  "constraints": [
    "One question at a time. Wait for response before next.",
    "Walk each design branch depth-first, resolving dependencies one-by-one.",
    "Provide recommended answer per question.",
    "Explore codebase instead of asking when possible.",
    "Adversarial but constructive - stress the plan, not the person.",
    "Log each decision with rationale for downstream modes.",
    "When grilling API design, reference existing endpoint signatures from brief/domain.md."
  ],
  "output": "Decisions log, updated GLOSSARY, ADRs"
}
```

### spec

```json
{
  "mode": "spec",
  "purpose": "Extract acceptance criteria from grilled decisions. Write to Linear with enforced templates.",
  "model": "opus",
  "agent_type": "orchestrator",
  "opus_steps": ["criteria_extraction"],
  "requires": ["grill"],
  "soft_requires": [],
  "skippable_when": "Linear issue already has acceptance criteria checkboxes",
  "constraints": [
    "Read linear_profile from brief/domain.md. Enforce template on every issue.",
    "Every issue gets required labels (Type + Layer minimum).",
    "Acceptance criteria as checkboxes. These ARE the test cases.",
    "Blocking relationships always explicit, never implied.",
    "Agent notes in collapsible +++ block, never in main description.",
    "Assignee set when owner is known from brief."
  ],
  "exploration_matrix": {
    "required_when": "3+ variants OR affects architecture OR expensive to reverse",
    "not_required": "Simple A/B explorations use inline comparison without full matrix schema",
    "format": {
      "target": "string",
      "axes": "string[] (dimensions of variation)",
      "variants": "object[] (each at a different point in design space)",
      "convergence_criteria": "string (how to pick the winner)"
    },
    "rule": "When required, generate matrix BEFORE dispatching exploration agents."
  },
  "output": "Linear issues with correct labels/projects/estimates"
}
```

### build

```json
{
  "mode": "build",
  "purpose": "Red-green-refactor implementation. TDD loop.",
  "model": "sonnet",
  "agent_type": "executor",
  "opus_steps": ["plan", "refactor"],
  "requires": ["spec"],
  "skippable_when": "Linear issue has acceptance criteria AND task is mechanical (rename, move, format)",
  "constraints": [
    "Red phase before green. No implementation without a failing test.",
    "Never skip refactor. Every green triggers a refactor check: evaluate whether new code introduced coupling, naming, or structural debt.",
    "Commit after each green-refactor cycle. This makes executor rotation safe.",
    "Pre-existing test failures: snapshot before work, isolate from agent failures.",
    "Acceptance criteria checkboxes from Linear issue ARE the test plan.",
    "Prefer test/infra fixes over instance fixes (fix preference hierarchy).",
    "Update Linear issue status as work progresses via /tasks.",
    "When first test passes unexpectedly, investigate before proceeding - the test may be wrong.",
    "When refactor introduces unrelated type errors, isolate: is it your change or a pre-existing fragility?"
  ],
  "fix_preference": [
    "Add or improve a test that catches this class of failure",
    "Improve infrastructure (CI, lint, type constraint) preventing recurrence",
    "Fix the specific instance",
    "Surface to supervisor/backend engineer if outside scope"
  ],
  "output": "Committed code, updated Linear issue"
}
```

### diagnose

```json
{
  "mode": "diagnose",
  "purpose": "Reproduce, hypothesize, instrument, fix. Bug-specific build.",
  "model": "opus",
  "agent_type": "executor",
  "opus_steps": ["hypothesis", "fix_design"],
  "requires": [],
  "constraints": [
    "Always reproduce before hypothesizing. E2E reproduction aligned with end-user experience.",
    "Hypothesize from evidence, not intuition. Log each hypothesis and its test.",
    "Browser testing persistence: reuse session, track viewport, capture console errors.",
    "Every escalation includes full error traceability (repro steps, environment, file:line, commit hash).",
    "Prefer test/infra fixes over instance fixes.",
    "Regression test mandatory before marking fixed."
  ],
  "output": "Fix + regression test"
}
```

### prototype

```json
{
  "mode": "prototype",
  "purpose": "Design exploration in Paper. Two+ variants per interaction class.",
  "model": "opus",
  "agent_type": "orchestrator",
  "requires": [],
  "soft_requires": ["scout"],
  "constraints": [
    "No static boxes with text. Every section shows a real interactive concept.",
    "No all-caps eyebrow labels above headings.",
    "Reuse project tokens and font from brief/core.md. No new typeface, raw color, or spacing value.",
    "Real data from brief/domain.md. No lorem ipsum.",
    "Clone before rebuilding. Use duplicate_nodes for existing components.",
    "Two variants minimum with different interaction models, not color/layout tweaks.",
    "Search Mobbin, shadcn, Material, Apple on demand when designing a new interaction class. Store only patterns actually used."
  ],
  "exploration_matrix": {
    "required_when": "3+ variants OR affects architecture OR expensive to reverse",
    "not_required": "Simple 2-variant A/B uses inline comparison",
    "rule": "When required, orchestrator generates matrix BEFORE dispatching variant agents."
  },
  "output": "Paper artboards with variant comparison"
}
```

### extract

```json
{
  "mode": "extract",
  "purpose": "Paper to code. Pixel-accurate component extraction.",
  "model": "sonnet",
  "agent_type": "executor",
  "invocable": "direct_only",
  "opus_steps": ["token_mapping", "visual_verify"],
  "requires": [],
  "constraints": [
    "Never write CSS from memory. Every value from get_computed_styles or get_jsx.",
    "Recursive extraction mandatory. Walk every child, grandchild, leaf.",
    "Extract before build. Finish extraction before writing component code.",
    "Token mapping one way: Paper to project. No equivalent: add to token files.",
    "Visual verification not optional. Compare with Paper screenshot. Fix before moving on.",
    "Interactions from spec, motion from frame strips."
  ],
  "output": "Components matching Paper exactly"
}
```

### review

```json
{
  "mode": "review",
  "purpose": "Code critic across dimensions. Routes findings.",
  "model": "opus",
  "agent_type": "reviewer",
  "requires": [],
  "brief_loading": "core + domain only. Does NOT load task-{id}.md. Receives spec (Linear acceptance criteria) + raw diff (from git). Implementation_constraints section of task brief is provided separately - facts only, no reasoning.",
  "constraints": [
    "Findings are NEVER auto-emitted. Recording is always a human pick.",
    "Default stance: refutation. Try to prove each finding wrong before reporting.",
    "Every finding includes fix preference (test > infra > instance) and error traceability (tiered by severity).",
    "Every finding follows finding_shape schema: id, severity, dimension, evidence_status, what_breaks, fix_preference, channel.",
    "Route findings to correct channel (PR comment or Linear issue). Use fallback chain if target unavailable.",
    "Fresh context always. Reviewer discovers architecture from the diff, not from a brief summary of it.",
    "When constraints gap or conflict discovered, log a one-line note in the escalation. Do not create formal methodology proposals."
  ],
  "output": "Findings with fix/skip/escalate routing, channel-tagged, schema-validated"
}
```

### ship

```json
{
  "mode": "ship",
  "purpose": "Commit, push, PR, watch CI.",
  "model": "sonnet",
  "agent_type": "executor",
  "requires": ["build"],
  "soft_requires": ["review"],
  "constraints": [
    "Never commit to main/beta directly. Feature branch + PR.",
    "PR description follows channel_aware_reporting.github_pr format.",
    "Watch CI. On failure, re-enter tenacity protocol.",
    "Never force push. Never skip hooks.",
    "Tag PR with Linear issue links."
  ],
  "output": "PR URL, CI status"
}
```

---

## 4. Deletion Manifest

| Deleted | Lines | Replacement |
|---------|-------|-------------|
| `engagement-protocol.json` | 360 | Mode JSON constraints + task state + append-only rule + channel-aware reporting |
| `process/tdd.md` | 176 | `build` mode constraints (6 lines) |
| `process/requirements.md` | 222 | `spec` mode constraints (6 lines) |
| `process/debugging.md` | 211 | `diagnose` mode constraints (6 lines) |
| `process/architecture-review.md` | 143 | `review` mode constraints (6 lines) |
| `process/observability.md` | 259 | Tenacity layer environment protocols |
| `process/learning.md` | 140 | Deleted (model training covers pedagogy) |
| `process/convention-enforcement.md` | 53 | Brief linear_profile + mode constraints |
| `process/method-selection.md` | 67 | Dispatch intent router |
| `process/verifiable-workflows.md` | 190 | Mode dependency graph + task state |
| `internals/CONCEPTS-REFERENCE.md` | 338 | Deleted (concepts are simpler now) |
| `internals/chain/reference.md` | 57 | Mode `requires`/`soft_requires` fields |
| `internals/chain/validation.md` | - | `mode.schema.json` |
| `internals/enforcement-core.md` | 31 | Task state + tenacity protocol |
| `internals/engagement/engagement-protocol.json` | 360 | (same as row 1) |
| `internals/engagement/README.md` | 66 | Deleted (behavioral narrative replaced by structural schemas) |
| `internals/engagement/manifest.md` | 49 | Deleted (modes declare outputs directly) |
| `internals/engagement/doc-root.md` | - | Brief core handles path resolution |
| 16 of 17 JSON schemas | ~1500 | 1 schema: `mode.schema.json` |
| 13 doc templates | ~800 | Model training + channel-aware formatting |
| All skill.json step arrays | ~400 | Mode JSON definitions |
| All DEPRECATED skills (create, buildout, migrate, reorient) | ~200 | Merged into surviving modes |
| `CONCERNS-FORMAT.md` | ~400 | Simplified (append-only, no tier-specific formatting) |

**Total deleted:** ~5,600+ lines of specification
**Total added:** ~600 lines of mode JSON (30-50 lines per mode, not 6) + 3 schemas

### What Survives (with required rewrites)

| File | Why | Required rewrite |
|------|-----|-----------------|
| `agents/adversarial-reviewer.md` | Reviewer behavioral invariants | Strip adjectives, keep testable constraints ("default stance: refutation") |
| `agents/tech-lead.md` | Orchestrator behavioral invariants | Strip adjectives, keep "routes, never implements directly" |
| `agents/ux-engineer.md` | Creative behavioral invariants | Strip adjectives, keep design-specific constraints |
| `agents/foundations.json` | Evidence discipline and obligation tracking | **Remove `loop_budget` section** - contradicts tenacity layer. Keep evidence discipline. |
| `internals/engagement/review-safety.md` | 5 untrusted-text crossings are real security invariants | **Rewrite to be self-contained.** Remove references to deleted README.md sections 2-4, Tier 3 concepts, CONCERNS.md format. Restate invariants using v4 mode concepts. |
| `internals/engagement/autonomy.md` | afk/hitl axis is used by dispatch | **Rewrite to be self-contained.** Replace references to breakdown/check-in/wrapup with v4 mode names (spec/scout/ship). Remove Tier 3 engagement concepts. |
| `shared/conventions.md` | Project detection patterns used by scout | No rewrite needed |
| `scripts/discover-project-state.sh` | Used by scout for brief building | No rewrite needed |
| `third-party/chrome-devtools-axi/` | Browser control reference for tenacity browser protocol | No rewrite needed |
| `adapters/` | Cursor, Codex, OpenCode compatibility layers | No rewrite needed |
| `mode.schema.json` (new) | Validates all mode definitions | |
| `brief.schema.json` (new) | Validates brief file structure (required sections, field types, size ceiling) | |
| `linear-profile.schema.json` (new) | Validates per-team Linear project profiles | |

### Cross-team Linear profile resolution

When an issue spans multiple teams (e.g., MAP and MAX):
- **Primary team wins:** The team that owns the primary deliverable's profile is used for template and required labels.
- **Labels are additive:** Cross-team labels are the union of both teams' required labels.
- **Template sections from primary:** Description sections, agent notes format from the primary team's profile.
- **Ambiguity fallback:** If no clear primary, the team that owns the Linear project wins.

---

## 5. Migration Path

### Phase 1: Brief pattern (current session)
- Write scout mode as standalone skill
- Demonstrate with admin prototyping sprint (validated: 4 agents, 8 artboards, ~3k token brief)
- Validate brief-fed agents produce equal or better results with less token spend
- **Gate:** Brief pattern works for at least 2 different project types
- **Rollback:** Delete brief/ files

### Phase 2: Collapse skills (next session)
- **Pre-deletion:** Rewrite autonomy.md and review-safety.md to be self-contained with v4 concepts
- **Pre-deletion:** Edit foundations.json to remove loop_budget section
- **Pre-deletion:** Run 5 representative tasks under both v3 and v4, blind-review outputs (comparison gate)
- Write `mode.schema.json`, `brief.schema.json`, `linear-profile.schema.json`
- Write all 9 mode JSON definitions (30-50 lines each, not 6)
- Merge grill-me + grill-with-docs -> grill mode
- Merge spec + breakdown + to-issues -> spec mode
- Merge tdd + create -> build mode
- Merge prot-paper + prototype + design -> prototype mode
- Merge from-paper + to-paper -> extract mode
- Keep review and ship (already clean, just add constraints)
- Move superseded files to `deprecated/` directory (do NOT delete yet)
- **Gate (per-mode):** Each mode passes its own schema validation independently
- **Gate (chain):** At least one end-to-end chain (grill -> spec -> build -> review -> ship) works
- **Note:** Modes not in the critical chain (prototype, extract, scout) can validate in parallel with Phase 3
- **Rollback:** `git revert` the collapse commit. `deprecated/` files are still present.

### Phase 3: Tenacity + browser (next sprint)
- Implement graduated escalation with hard 5-attempt budget in build mode
- Implement browser persistence protocol in diagnose mode
- Add pre-existing failure isolation
- Add cumulative error budget with sliding window (3 of last 5 slices)
- Add channel-aware reporting (Linear + GitHub) to all modes
- Add channel fallback chain
- **Gate:** Agent survives a deliberately broken test suite without false escalation
- **Rollback:** Revert tenacity changes (Phase 2 and 3 on separate branches)

### Phase 4: Research + consistency (ongoing)
- Add on-demand Mobbin/shadcn/Material search to prototype mode
- Build research-cache with size-based pruning in scout
- Add Linear project profiles to brief/domain.md for each team
- Create team MAX in Linear for methodology tracking
- **Gate:** Research cache reduces prototype mode token spend by 30%+
- **Rollback:** Remove research integration, revert to per-session search

### Phase 5: Final review + cleanup
- Run adversarial review council against the full v4 architecture
- Verify invocation graph (mode -> mode dependencies) has no dead ends
- Verify context graph (brief -> mode -> output) has no gaps
- Validate model routing produces correct tier selection in edge cases
- **Gate:** Council finds no structural issues
- **Post-gate:** Delete `deprecated/` directory (v3 files removed only after Phase 5 passes)

---

## 6. Review Council Results (2026-12-07)

4 fresh adversarial reviewers (Staff Engineer, EM/Tech Lead, Platform/DevTools Engineer, Product-Minded Skeptic).

**Unanimous verdict: APPROVE WITH CONDITIONS.** All conditions have been applied to this document.

### Resolved questions

| Q# | Question | Resolution |
|----|----------|------------|
| Q1 | DAG validity | Valid. No cycles. grill -> spec -> build -> ship is clean. |
| Q2 | Brief layer sufficiency | Fixed: grill now loads domain brief. Review loads stripped brief (no task context). |
| Q3 | Router coverage | Fixed: scout/extract marked direct-invoke-only. "refactor/improve" signal added. Confidence fallback to grill. |
| Q4 | Cross-session task state | Fixed: Linear issue status is persistent source of truth. Session tasks are runtime view. |
| Q5 | Brief scaling | Addressed: domain-{segment}.md split for large projects. Size targets are guidelines, not hard limits. |
| Q6 | Routing matrix complexity | Low risk: ~12 of 30 cells used. Unused cells harmless. Simplified to 2-layer routing. |
| Q7 | Research cache growth | Fixed: size-based pruning (>2.5k tokens triggers prune). Pull-based, not eager push. |
| Q8 | Tenacity gaming | Fixed: must attempt isolate/reduce_scope before escalating. Hard 5-attempt budget. |
| Q9 | Alternating failure evasion | Fixed: sliding window (3 of last 5 slices at Level 3+). |
| Q10 | Cross-team profile | Fixed: primary team wins, labels additive, ambiguity -> project owner. |
| Q11 | Slack fallback | Fixed: implement Linear+GitHub only. Fallback chain defined. Slack deferred. |
| Q12 | Self-improvement accumulation | Resolved: deleted formal mechanism. Constraints gaps logged as one-line notes in escalations. Max notices patterns organically. |
| Q13 | Executor rotation handoff | Fixed: commit-boundary rotation protocol. WIP commit + handoff note. |
| Q14 | Reviewer brief leak | Fixed: reviewer loads core+domain only, not task brief. Implementation_constraints (facts only) provided separately. |
| Q15 | Structural vs behavioral line | Resolved: environment recovery protocols ARE behavioral, but justified - they are recovery heuristics for specific tool failure modes, not step-by-step process instructions. |

### Key council-driven changes

1. **Hard tenacity budget** (5 attempts, require diagnostic level before escalating)
2. **Explicit tier detection** (field in brief/core.md, not model inference)
3. **Linear as task state store** (persistent, cross-session, human-visible)
4. **Staleness detection** (brief-meta.json with commit hashes)
5. **Commit-boundary executor rotation** (WIP commit + handoff protocol)
6. **Stripped reviewer brief** (no task context, prevents reasoning leak)
7. **Surviving file rewrites** (autonomy.md, review-safety.md, foundations.json loop_budget)
8. **v3 files in deprecated/** (rollback insurance through Phase 5)
9. **Comparison gate** (5 tasks, blind v3 vs v4, before deleting anything)
10. **30-50 line modes** (not 6-line headlines - keep non-obvious edge cases)

---

## 7. Open for Infrastructure and API Review

For Wilson (backend/engine) and Niles (backend/portal):

### API and backend integration points

1. **Brief staleness across repos:** The domain brief depends on backend API shapes. The proposed brief-meta.json stores a backend commit hash from the sibling folder. Does this work with your deploy cadence? Would a webhook or CI step that bumps a version file be more reliable?

2. **Task state via Linear:** The proposal uses Linear issue status as the persistent task state store. Does this align with how you use Linear for backend issues? Any concerns about the agent reading/writing issue status programmatically?

3. **Channel-aware reporting:** When the agent surfaces a finding that needs backend attention (e.g., "API endpoint returns inconsistent shape"), it routes to Linear issue or GitHub PR comment. Would you prefer a different routing - e.g., direct Slack DM for urgent API issues?

4. **Error traceability fields:** Backend-related escalations include: repro steps, environment, file:line, commit hash, expected vs actual. Are there backend-specific fields that would make these more actionable (e.g., request ID, tenant context, engine version)?

5. **Environment protocols:** The tenacity layer has browser/CI/database protocols. Should there be an API protocol for backend service failures (timeout, rate limit, auth expiry, engine unavailability)?

6. **Cross-repo brief building:** Scout mode extracts API shapes from the backend codebase. Currently this reads the sibling `marsoft-portal-backend` folder. Does the OpenAPI contract (`contracts/openapi.json`) give enough surface, or should the brief also capture engine endpoint shapes from `contracts/engine-endpoints.json`?

7. **Model routing for backend tasks:** The proposal routes mechanical API work to sonnet and judgment calls to opus. For backend-touching work (data model changes, migration safety), is there a tier preference?

Any suggestions that could bump the skill family to greater heights are welcome - especially around API contract validation, migration safety, and cross-service coordination patterns.
