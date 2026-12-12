# Exploration Protocol

Exploration matrix handling and grill decision traceability.
Loaded on demand by modes that reference this document.

## Exploration Matrix

When the grill produced an exploration matrix (3+ variants, architecture-affecting, or expensive to reverse), include the matrix in the spec's agent notes and reference it from the relevant acceptance criteria.

Generate the exploration matrix BEFORE dispatching any exploration agents.
The matrix defines axes, variants, and convergence criteria so that exploration is bounded, not open-ended.

For simple A/B explorations (two variants, easily reversible), skip the full matrix schema and use inline comparison in the issue description instead.

## Domain Term Integration

When the grill surfaced new domain terms, add them to the project glossary before writing acceptance criteria that use those terms.
Criteria using undefined terms are ambiguous by definition.

## Architecture Decision Traceability

When the grill produced architecture decisions (ADRs), reference them by ID in the relevant issue's description so reviewers can trace why a particular approach was chosen.

## Decision Logging

Log each decision from the grill output that influenced a slice boundary or acceptance criterion, so that build-mode agents can trace why a criterion exists without re-running the grill.

## Open Questions

Open questions from the grill that remain unresolved go into an Open Questions section in the parent issue, with the person to ask and a deadline.
They are not blockers but must be tracked.

## Redundancy Detection

After variant outputs are collected, compare each pair for semantic overlap.
If two variants differ only in surface styling but share the same interaction model, data flow, and state management pattern, flag the redundancy and either regenerate the weaker variant with a tighter constraint or drop it from comparison.
This check prevents wasting evaluation effort on variants that occupy the same point in design-space.
