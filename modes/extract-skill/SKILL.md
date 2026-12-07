# /extract - Paper to Code

Pixel-accurate component extraction from Paper artboards into project framework components.
Exact CSS from get_computed_styles, mapped to project tokens.

## Usage

```
/extract {Paper node ID}            # extract a specific artboard or section
/extract {Paper node ID} --target {component path}
```

## What it does

1. **Reads** the Paper artboard with get_computed_styles and get_jsx
2. **Walks recursively** through every child, grandchild, and leaf node
3. **Maps** Paper token values to project tokens (--m-* prefix)
4. **Builds** framework components with exact CSS values
5. **Wires** interactions from the spec and motion from frame strips
6. **Verifies visually** by loading in browser and comparing with Paper screenshot

## Soft requires

`scout` (brief helps with token mapping, but not blocking)

## Hard rules

- Never write CSS from memory - every value from get_computed_styles or get_jsx
- Recursive extraction is mandatory - missing a 6px gap is a defect
- Extract before you build - finish extraction before writing component code
- Token mapping goes one way: Paper to project
- Visual verification is not optional

## Model

Sonnet executor.

## Exit

Framework components matching Paper artboards exactly, with tokens mapped and interactions wired.
Run `/code-review` for a critic pass.

## Mode reference

Full mode definition: [extract.json](../extract.json)
