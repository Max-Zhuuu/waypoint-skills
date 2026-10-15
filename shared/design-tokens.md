# Shared Design Tokens

Machine-readable reference for design token values shared across repos.
For the full token set, read from Paper via `get_tokens` on the Marsoft Portal file.

This file captures the subset of tokens that must stay consistent across repos.
When a token value changes, update here and in Paper's token store.

## Color families

### Dark surfaces (graphite)

| Token | Hex | Use |
|-------|-----|-----|
| graphite-900 | #0d0f14 | Default flat dark surface |
| graphite-950 | #021018 | Top stop in gradients |
| graphite-blue | #041d2e | Cool accent stop |
| graphite-deep | #021220 | Bottom anchor |

### Dark surfaces (navy)

| Token | Hex | Use |
|-------|-----|-----|
| navy-dk | #031523 | Darkest navy stop |
| navy-md | #031828 | Mid navy stop |
| navy-lt | #032138 | Lightest navy stop |

### Gradients

Standard direction: 160deg for both families.
Graphite: `linear-gradient(160deg, #021018 0%, #0d0f14 40%, #041d2e 80%, #021220 100%)`
Navy: `linear-gradient(160deg, #031523 0%, #031828 50%, #032138 100%)`

## Spacing

Section vertical padding: 80px desktop, 48px mobile.
Container max-width: 1200px with 16px side gutters.
Card padding: 24px desktop, 16px mobile.

## Buttons

Three types only: Primary, Glass, Ghost.
Border-radius: 8px (standard), 12px (large).
No translateY on hover.
