# /prototype - Design Exploration in Paper

Design exploration in Paper.
Two+ structurally different variants per interaction class, built from real data and project tokens.

## Usage

```
/prototype {feature or page}        # explore design variants in Paper
/prototype {Linear issue}           # prototype from a spec'd issue
```

## What it does

1. **Reads** the feature scope and existing codebase for real data
2. **Resolves** project tokens, font stack, and design direction
3. **Builds 2+ variants** in Paper with structurally different interaction models
4. **Uses real data** from the codebase (component names, state shapes, content)
5. **Shows motion** as frame strips (Start/Mid/End) since Paper drops CSS transitions
6. **Recommends** a variant with rationale

## Soft requires

`scout` (brief helps scope, but not blocking)

## Hard rules

- Two variants minimum with different interaction models, not just layout tweaks
- Real data from the source, never lorem ipsum
- Project tokens and font only - no new typefaces or raw colors
- Motion as frame strips, never live CSS animation
- Clone existing Paper components rather than rebuilding

## Model

Opus orchestrator.

## Exit

Paper artboards with variant comparison, recommendation report.
Chain to `/extract` to implement the chosen variant.

## Mode reference

Full mode definition: [prototype.json](../prototype.json)
