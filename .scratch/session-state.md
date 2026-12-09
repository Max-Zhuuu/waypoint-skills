# Session State - Waypoint v4 Evolution + Admin Prototyping Sprint

## Grill Decisions (15 total, all approved)

1. Tier detection → implicit via brief project-shape
2. Write discipline → one-line append-only rule, delete Claims, git merge
3. Process files → compressed JSON constraint blocks (5-10 lines) in mode JSON
4. Chain dispatcher → lightweight JSON dependency graph + tasks as state bus
5. Model routing → 3 layers: agent type (personality), mode (default tier), workflow (override)
6. Tenacity → advisory toolbox, exhaust 2+ levels before escalating
7. Fresh context → reviewers always fresh, executors fork, rotate every 3-5 slices
8. Decision matrices → first-class artifacts before exploration
9. Coding principles → project CLAUDE.md only, skills provide structure not philosophy
10. 7 layers → 4: Context, Dispatch, Modes, Tenacity
11. Schemas → one mode.schema.json, delete other 16
12. Briefs → tiered (core/domain/task/research), file-based, selective loading, <5k per agent
13. Self-improvement → modes propose never self-modify, human batch review
14. Linear consistency → project profiles in brief enforce templates/labels/assignments
15. Structural spec replaces behavioral spec → additive data schemas, not load-bearing behavior scripts

## Additional Constraints

- Fix preference: test > infra > instance fix > surface to supervisor
- Error traceability: repro steps, environment, file:line, commit hash, expected vs actual
- Channel-aware reporting: Linear/GitHub PR/Slack DM/Slack channel - audience-specific
- Agent personalities: orchestrator=genius perfectionist, executor=10x precision, reviewer=deterministic skeptic
- Auditability: every external comms logged (channel, recipient, timestamp, content hash)
- Self-improvement: proposals → brief/proposals.md → human batch review → Linear team MAX tagged 'methodology'
- Review council round validates invocation + context graph connectivity
- Kill memory for extracted state; briefs replace it
- Linear issue templates reused, tags eagerly assigned, human visibility across projects

## Architecture Summary

4 Layers:
- **Context**: tiered briefs (core/domain/task/research) + design research cache (Mobbin, shadcn, Material, Apple)
- **Dispatch**: intent router (haiku) + model routing + dependency graph + task state bus
- **Modes**: 8 modes (scout, grill, spec, build, diagnose, prototype, extract, review, ship) with JSON constraints
- **Tenacity**: advisory toolbox (retry, pivot, isolate, reduce_scope, escalate) + environment-specific protocols (browser, CI, DB)

## Paper Prototyping Sprint Results (all complete)

8 new artboards on Paper page p-17-0 (file 01M37BAMHZ8DCTS8S9PF933KW9):

| Feature | Variant A (Node ID) | Variant B (Node ID) |
|---------|-------------------|-------------------|
| Profile Page | 4ZZC-0 Settings Card Stack | 4ZZD-0 Split Inspector |
| Per-Analyst Assumptions | 504Y-0 Override Cascade | 504Z-0 Focused Overrides |
| Personalized Landing | 50C1-0 Greeting + Shortcuts | 50C2-0 Command Center |
| Users & Teams Tables | 50C3-0 Dense Data Grid | 50CB-0 Card-List Hybrid |

## Design Research Completed

- Profile page patterns: Magnific, Devin, Databricks, Cal.com, StackAI (Mobbin). shadcn/ui settings, Material 3 account, Linear settings-as-onboarding.
- Data table patterns: Attio, Asana, incident.io, Tailscale, Deel (Mobbin). shadcn data table, Twenty CRM, TanStack, Linear, Notion.

## Scouts Completed

1. Token/style scout → full design brief at .scratch/admin-design-brief.md
2. API shapes scout → all data interfaces with realistic values
3. Paper catalog scout → all 22 existing artboards + clonable components
4. Waypoint audit scout → full 26-skill structure, chain graph, redundancy analysis

## In Progress

- Compiling v4 proposal at .scratch/v4-proposal.md (fork running)
- Review council dispatch: 4 fresh opus agents (staff eng, EM/tech lead, platform eng, product skeptic) pending proposal compilation
- Linear team MAX issues pending council results

## Linear State (from earlier this session)

### I-1 Design System → P-MAP-52 Admin Panel Redesign
19 issues (MAP-970 epic), 4 waves:
- Wave 0: MAP-976 Button, MAP-977 tokens
- Wave 1: MAP-978/979/980 API endpoints (assigned to Niles)
- Wave 2: MAP-981-986 page rebuilds
- Wave 3: MAP-987-989 polish

### I-9 User Preferences & Personalization → P-MAP-54
6 issues: MAP-995 (backend, Niles), MAP-996-1000 (frontend)
Web features behind isBeta flag.

## Uncommitted Code (worktree-admin-review-fixes branch)

- apps/admin/src/components/AdminShell.tsx - sidebar height fix
- apps/admin/src/components/AdminSideNav.tsx - overflow fix
- apps/admin/src/pages/SettingsPage.tsx - input style update
- apps/admin/src/styles/global.css - shadow-card token update
- PR #518 open on this branch

## Key Files

- Design brief: marsoft-portal/.claude/worktrees/admin-review-fixes/.scratch/admin-design-brief.md
- Evolution plan (pre-grill): waypoint-skills/.scratch/evolution-plan.md
- V4 proposal (compiling): waypoint-skills/.scratch/v4-proposal.md
- Session state (this file): waypoint-skills/.scratch/session-state.md

## Memories Saved

- feedback_agent-personalities.md - orchestrator/executor/reviewer archetypes
- project_waypoint-evolution.md - 26 skills → 8 modes with brief pattern
