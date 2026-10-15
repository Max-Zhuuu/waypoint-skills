# Shared Conventions

Cross-repo conventions that apply to all BV projects.
Synced to `~/.claude/shared/conventions.md` and available from any repo.

## Design system

### Glass morphism tiers

| Tier | Blur | Background opacity | Border opacity | Use |
|------|------|--------------------|----------------|-----|
| Heavy | 32px | 0.12 | 0.20 | Primary cards, modals |
| Medium | 20px | 0.08 | 0.15 | Secondary surfaces |
| Light | 12px | 0.06 | 0.10 | Subtle depth, overlays |

### Shadows

Light mode: neumorphic shadows on glass elements, not borders.
Dark mode: standard drop shadows.
Never hover-lift (translateY) on buttons or chips - background/border/color transitions only.

### Typography over icons

Icons feel like artificial content. Use typography, whitespace, and real imagery instead.
Exception: universally understood system icons (close, menu, search, arrow).

### Opacity scales

Text: 1.0 / 0.9 / 0.85 / 0.7 / 0.6 / 0.5 / 0.3
Borders: 0.05 / 0.12 / 0.20 / 0.40 / 0.50

### Motion

Easing: Snappy, Smooth, Spring, Apple, Bouncy (named curves only).
Duration bands: instant 100-200ms, quick 200-400ms, medium 400-800ms, slow 720ms-1s.
Every JS animation checks `prefers-reduced-motion` at init.

## Naming

### CSS

BEM-like but flat: `.component-element--modifier`.
Tailwind v4 for utility classes, custom CSS for component styles.

### Files

Components: PascalCase (`SectionHeader.astro`).
Utilities: camelCase (`getRoutes.ts`).
Data files: kebab-case (`vessel-types.yml`).

## Architecture

### Content structure

All content in YAML, not hardcoded in components.
Translations: one YAML file per language under `i18n/data/`.
Content collections: one YAML file per entry under `data/`.

### Routing

Single dynamic catch-all route (`[...path].astro`).
Page map defines URL -> component + layout mapping.
All routes have trailing slashes.
