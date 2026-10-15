# Variant Switcher

Renders component variants side-by-side with token diffs.
Used by design skills (/design, /prototype, /from-paper) to compare visual options.

## How it works

The switcher is an HTML template published as a Claude Code artifact.
Skills populate it by setting `window.__SWITCHER_DATA` before the script runs.

```js
window.__SWITCHER_DATA = {
  title: "Button Variants",
  subtitle: "Comparing glass tiers",
  variants: [
    {
      name: "Heavy glass",
      source: "Paper tokens",
      tokens: {
        "--blur": "32px",
        "--bg-opacity": "0.12",
        "--border-opacity": "0.20"
      },
      html: '<button class="btn">Click me</button>'
    },
    {
      name: "Light glass",
      source: "Code (main.css)",
      tokens: {
        "--blur": "12px",
        "--bg-opacity": "0.06",
        "--border-opacity": "0.10"
      },
      html: '<button class="btn">Click me</button>'
    }
  ]
};
```

## Data shape

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | no | Page heading |
| `subtitle` | string | no | Subheading |
| `variants` | array | yes | Array of variant objects |

Each variant:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | no | Variant label (defaults to "Variant A/B/C") |
| `source` | string | no | Where this variant came from ("Paper", "Code", etc.) |
| `tokens` | object | no | CSS custom properties as key-value pairs |
| `html` | string | no | HTML to render in the preview pane |

## Token diff

When variants have tokens, the switcher renders a diff table showing:
- Token name
- Value per variant (with color swatches for color values)
- Match/mismatch status

## Typical workflow

1. Skill reads tokens from Paper via `get_tokens`
2. Skill reads tokens from repo CSS
3. Skill builds variant data with both token sets + component HTML
4. Skill publishes switcher.html as artifact with data injected
5. User compares variants visually and in the token diff
6. Mismatches flagged for resolution
