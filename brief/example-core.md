# Core Brief

tier: {full|standard|light}

## Tokens

Token prefix: `{--prefix-*}`
Token files: `{path/to/tokens/*.css}`

Key tokens:
- `{--prefix-radius-md}`: {value}
- `{--prefix-shadow-card}`: {value}
- `{--prefix-gap-md}`: {value}

## Font

Primary: {Font Name} ({weights})
Mono: {Mono Font Name}
Type scale: {sm/base/lg/xl/2xl} mapping to {px values}

## Layout Shell

App shell: {sidebar + main | top-nav + content | ...}
Breakpoints: {sm: Npx, md: Npx, lg: Npx}
Navigation: {sidebar nav component, route structure}

## Component Recipes

Component path: `{src/shared/ui/prefix/}`
Naming: {PascalCase, M-prefixed, ...}

Key patterns:
- Data table: {component + composables used}
- Form layout: {component + validation approach}
- Modal/Dialog: {component + trigger pattern}

## Control Sizes

Size scale: {xs, sm, md, lg}
Default: {md}
Applies to: {buttons, inputs, selects, toggles}
