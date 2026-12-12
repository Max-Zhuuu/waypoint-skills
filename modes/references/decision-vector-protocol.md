# Decision Vector Protocol

Multidimensional assessment for architecture-affecting options.
Loaded on demand by modes that reference this document.

## When to Use

Assess options against the full decision vector when the decision is:
- Architecture-affecting (changes module boundaries, data flow, or service contracts).
- Expensive to reverse (migration required, public API change, data model change).
- Multi-team (requires coordination across teams or repos).
- Three or more variants are under consideration.

For sub-ADR decisions that do not meet these thresholds, the existing structured decision logging format is sufficient.

## Decision Vector Dimensions

Assess each option against these 10 dimensions using qualitative ratings (high/medium/low or a brief factual statement).
Do not use numeric scores.

| Dimension | What it measures |
|---|---|
| Functional coverage | Issue instances demonstrably resolved by this option. |
| Class elimination | Invariant or defect class made impossible or automatically detected. |
| Quality attributes | Security, reliability, latency, operability, and evolvability scenarios affected. |
| Change cost | Files, interfaces, migrations, tests, new dependencies, and rollout steps. |
| Uncertainty | Evidence gaps and assumptions that can materially change ranking. |
| Reversibility | Rollback cost, data irreversibility, public-contract compatibility. |
| Blast radius | Runtime populations, services, tables, consumers, and operators touched. |
| Complexity | New concepts, sources of truth, states, background processes, operational dependencies. |
| Delivery value | Cost of Delay or project priority where meaningful. |
| Proof strength | How directly tests, contracts, or static mechanisms demonstrate the claimed benefit. |

## Assessment Format

For each option, produce one row per dimension with a qualitative rating and a one-line factual justification.

The assessment is a decision aid, not a scoring formula.
Two options with identical ratings may differ on dimensions that matter more for a specific project.
The human or orchestrator decides which dimensions dominate, not a weighted sum.

## Sources

Derived from ATAM (Architecture Tradeoff Analysis Method), CBAM (Cost Benefit Analysis Method), WSJF (Weighted Shortest Job First), and Amazon's one-way/two-way door heuristic.
No single source establishes these 10 dimensions as an optimum; they are a proposed default to be tuned by project experience.
